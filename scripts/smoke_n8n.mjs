// Import and run every drop-in and transcript n8n workflow in a throwaway local n8n. Nothing leaves this machine:
// api.apify.com is replaced by a stand-in on 127.0.0.1 and the token is a dummy, so no Actor runs and nothing is billed.
//   npm install -g n8n && node scripts/smoke_n8n.mjs        N8N_CLI=/path/to/n8n/bin/n8n picks another install
import { execFile } from 'node:child_process';
import { once } from 'node:events';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';

const root = join(dirname(fileURLToPath(import.meta.url)), '..', 'drop-in');
const transcripts = join(root, '..', 'transcripts');
const { markets: main, more, capUsd } = JSON.parse(await readFile(join(root, 'markets.json'), 'utf8'));
const { jobs, capUsd: transcriptCapUsd } = JSON.parse(await readFile(join(transcripts, 'jobs.json'), 'utf8'));
const markets = [
  ...[...main, ...more].map((m) => ({ ...m, capUsd, file: join(root, 'n8n', `${m.slug}.json`) })),
  ...jobs.map((j) => ({ ...j, capUsd: transcriptCapUsd, transcripts: true, file: join(transcripts, 'n8n', `${j.slug}.json`), slug: `transcripts-${j.slug}`, saved: `${j.slug}-transcripts.jsonl` })),
];
// Two made-up rows per transcript job: one with a transcript and one without.
const transcriptRows = {
  instagram: [
    { shortCode: 'AAA', reelUrl: 'https://www.instagram.com/reel/AAA/', authorUsername: 'one', status: 'transcribed', transcript: 'First sentence. Second one.' },
    { shortCode: 'BBB', reelUrl: 'https://www.instagram.com/reel/BBB/', authorUsername: 'one', status: 'transcriptUnavailable', transcript: null },
  ],
  youtube: [
    { videoId: 'CCC', videoUrl: 'https://www.youtube.com/watch?v=CCC', title: 'Video', transcript: [{ start: 61.4, end: 63, duration: 1.6, text: 'Hello there.' }] },
    { videoId: 'DDD', videoUrl: 'https://www.youtube.com/watch?v=DDD', title: 'No lines', transcript: [] },
  ],
};
const cli = process.env.N8N_CLI;
const scratch = await mkdtemp(join(tmpdir(), 'n8n-drop-in-'));
const n8n = (...args) => promisify(execFile)(cli ? process.execPath : 'n8n', cli ? [cli, ...args] : args, {
  timeout: 180_000,
  maxBuffer: 32 * 1024 * 1024,
  env: { ...process.env, N8N_USER_FOLDER: scratch, N8N_DIAGNOSTICS_ENABLED: 'false', N8N_VERSION_NOTIFICATIONS_ENABLED: 'false',
    N8N_SSRF_PROTECTION_ENABLED: 'false', N8N_RUNNERS_ENABLED: 'false', N8N_DEFAULT_BINARY_DATA_MODE: 'default', N8N_ENCRYPTION_KEY: 'local-smoke-only' },
});

const seen = {};
const server = createServer(async (req, res) => {
  let body = '';
  for await (const chunk of req) body += chunk;
  const url = new URL(req.url, 'http://local');
  const [, , kind, id] = url.pathname.split('/');
  const reply = (status, value) => { res.writeHead(status, { 'content-type': 'application/json' }); res.end(JSON.stringify(value)); };
  if (req.headers.authorization !== 'Bearer smoke-token') return reply(401, { error: 'token' });
  if (kind === 'acts') {
    const market = markets.find((m) => m.actorId === id);
    if (!market) return reply(404, { error: 'unknown Actor ID' });
    seen[id] = { input: JSON.parse(body), cap: Number(url.searchParams.get('maxTotalChargeUsd')), memory: url.searchParams.get('memory'), polls: 0 };
    return reply(201, { data: { id, status: 'READY' } });
  }
  if (kind === 'actor-runs') {
    seen[id].polls += 1;  // still running on the first look, finished on the second
    return reply(200, { data: { id, status: seen[id].polls > 1 ? 'SUCCEEDED' : 'RUNNING', defaultDatasetId: id } });
  }
  if (kind === 'datasets') {
    const market = markets.find((m) => m.actorId === id);
    seen[id].fields = url.searchParams.get('fields');
    if (market.transcripts) return reply(200, transcriptRows[market.source]);
    const row = Object.fromEntries(market.columns.map((name) => [name, `${name} value`]));
    return reply(200, [row, { ...row, extra: 1, list: [1, 2] }, { noResults: true }]);
  }
  return reply(404, { error: url.pathname });
});
server.listen(0, '127.0.0.1');
await once(server, 'listening');
const local = `http://127.0.0.1:${server.address().port}/v2`;

let failed = 0;
try {
  const files = join(scratch, 'workflows');
  await mkdir(files);
  await writeFile(join(scratch, 'credentials.json'), JSON.stringify([{ id: 'smoke00000000001', name: 'Apify token', type: 'httpBearerAuth', data: { token: 'smoke-token' } }]));
  await n8n('import:credentials', `--input=${join(scratch, 'credentials.json')}`);
  for (const [index, market] of markets.entries()) {
    const workflow = JSON.parse((await readFile(market.file, 'utf8')).replaceAll('https://api.apify.com/v2', local));
    workflow.id = `smoke${String(index).padStart(11, '0')}`;
    for (const node of workflow.nodes) if (node.type === 'n8n-nodes-base.httpRequest') node.credentials = { httpBearerAuth: { id: 'smoke00000000001', name: 'Apify token' } };
    await writeFile(join(files, `${market.slug}.json`), JSON.stringify(workflow));
  }
  await n8n('import:workflow', '--separate', `--input=${files}`);
  for (const [index, market] of markets.entries()) {
    const { stdout, stderr } = await n8n('execute', '--rawOutput', `--id=smoke${String(index).padStart(11, '0')}`).catch((error) => error);
    let problem = '';
    try {
      const { runData, error } = JSON.parse(stdout.slice(stdout.indexOf('{'))).data.resultData;
      if (error) throw new Error(error.message);
      const call = seen[market.actorId];
      const rows = runData[market.transcripts ? 'Make Passages' : 'Pick Columns'][0].data.main[0];
      const file = runData[market.transcripts ? 'Save as JSONL' : 'Save as CSV'][0].data.main[0][0].binary.data;
      if (market.transcripts) {
        const lines = Buffer.from(file.data, 'base64').toString('utf8').trimEnd().split('\n').map((line) => JSON.parse(line));
        const want = market.source === 'youtube' ? 'https://www.youtube.com/watch?v=CCC&t=61s' : 'https://www.instagram.com/reel/AAA/';
        if (rows.length !== 1 || lines.length !== 1 || lines[0].url !== want || !lines[0].text) problem = `wrong passages: ${JSON.stringify(lines)}`;
        else if (file.fileName !== market.saved) problem = `wrong file name ${file.fileName}`;
        else if (call.fields !== market.fields.join()) problem = 'wrong dataset fields';
        else if (JSON.stringify(call.input) !== JSON.stringify(market.input) || call.cap !== market.capUsd || call.memory !== '512') problem = 'wrong request';
        else if (call.polls !== 2) problem = `polled ${call.polls} times`;
      } else if (rows.length !== 2 || Object.keys(rows[0].json).join() !== market.columns.join()) problem = 'wrong rows';
      else if (file.fileName !== `${market.slug}.csv` || !file.mimeType.includes('csv')) problem = 'no CSV file';
      else if (JSON.stringify(call.input) !== JSON.stringify(market.input) || call.cap !== market.capUsd || call.memory !== '512') problem = 'wrong request';
      else if (call.polls !== 2) problem = `polled ${call.polls} times`;
    } catch (error) {
      problem = `${error.message}\n${String(stderr ?? '').slice(-800)}`;
    }
    failed += problem ? 1 : 0;
    console.log(problem ? 'FAIL' : 'PASS', market.slug, problem);
  }
} finally {
  server.close();
  await rm(scratch, { recursive: true, force: true });
}
console.log(`${markets.length - failed} of ${markets.length} workflows imported, ran and saved their file`);
process.exit(failed ? 1 : 0);
