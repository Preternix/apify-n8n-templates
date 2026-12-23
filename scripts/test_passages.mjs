// Runs the Make Passages node of both transcript workflows on made-up rows. Offline, no n8n needed. Exits 1 on a failure.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..', 'transcripts', 'n8n');
const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor;
const run = async (name, rows, settings = {}) => {
  const node = JSON.parse(readFileSync(join(root, `${name}.json`), 'utf8')).nodes.find((n) => n.name === 'Make Passages');
  const items = await new AsyncFunction('$input', '$', node.parameters.jsCode)(
    { all: () => [{ json: { body: rows } }] },
    () => ({ first: () => ({ json: { chunkChars: 1200, overlapChars: 150, ...settings } }) }));
  return items.map((item) => item.json);
};
const reel = (transcript, more = {}) => ({ shortCode: 'AAA', reelUrl: 'https://www.instagram.com/reel/AAA/', authorUsername: 'one', status: 'transcribed', caption: 'A caption', transcript, ...more });
const video = (transcript, more = {}) => ({ videoId: 'CCC', videoUrl: 'https://www.youtube.com/watch?v=CCC', title: 'T', channelName: 'C', transcript, ...more });
const letters = (text) => text.replace(/\s+/g, '');

// Every word survives, passages stay within the limit, IDs are unique and in order.
const sentences = Array.from({ length: 300 }, (_, i) => `Sentence number ${i} has a few words.`);
let out = await run('instagram-reels', [reel(sentences.join(' '))], { overlapChars: 0 });
assert.ok(out.length > 5 && out.every((p) => p.text.length <= 1200));
assert.equal(letters(out.map((p) => p.text).join('')), letters(sentences.join('')));
assert.equal(new Set(out.map((p) => p.id)).size, out.length);
assert.deepEqual([out[0].id, out[0].passage, out[0].passages], ['ig-AAA-0001', 1, out.length]);
assert.ok(!('startSeconds' in out[0]) && out[0].url === 'https://www.instagram.com/reel/AAA/');

// With an overlap, each passage starts with the end of the one before it.
out = await run('instagram-reels', [reel(sentences.join(' '))]);
for (let i = 1; i < out.length; i += 1) assert.ok(out[i - 1].text.includes(out[i].text.slice(0, 30)), `passage ${i + 1} overlaps`);
assert.ok(out.every((p) => p.text.length <= 1200));

// No punctuation, no spaces, and a text that is only punctuation.
const words = Array.from({ length: 900 }, (_, i) => `word${i}`).join(' ');
out = await run('instagram-reels', [reel(words)], { overlapChars: 0 });
assert.ok(out.every((p) => p.text.length <= 1200 && !/^\d|d$/.test(p.text)), 'cut between words');
assert.equal(letters(out.map((p) => p.text).join('')), letters(words));
out = await run('instagram-reels', [reel('漢'.repeat(3000))], { overlapChars: 0 });
assert.equal(out.map((p) => p.text).join(''), '漢'.repeat(3000));
assert.equal((await run('instagram-reels', [reel('... Hello')])).map((p) => p.text).join(), '... Hello');

// Reels without a transcript and repeated reels are left out. Nothing at all is an error.
out = await run('instagram-reels', [reel('Hi.'), reel('Hi.'), reel(null, { shortCode: 'B', status: 'transcriptUnavailable' }), reel(null, { shortCode: 'C', status: 'noSpeech', caption: null })]);
assert.equal(out.length, 1);
await assert.rejects(run('instagram-reels', [reel(null, { status: 'noSpeech' })]), /None of the 1 rows/);
await assert.rejects(run('instagram-reels', [reel('Hi.')], { overlapChars: 1200 }), /overlapChars/);

// YouTube passages link to the second they start, also for a link without a question mark.
const lines = Array.from({ length: 400 }, (_, i) => ({ start: i * 2.5, end: i * 2.5 + 2, duration: 2, text: `Line ${i} of the talk.` }));
out = await run('youtube', [video(lines), video([], { videoId: 'D' }), video(null, { videoId: 'E' })]);
assert.equal(out[0].url, 'https://www.youtube.com/watch?v=CCC&t=0s');
for (const p of out) {
  const first = Number(p.text.match(/^Line (\d+)/)[1]);
  assert.equal(p.startSeconds, Math.floor(first * 2.5));
  assert.equal(p.url, `https://www.youtube.com/watch?v=CCC&t=${p.startSeconds}s`);
}
assert.ok(lines.every((line) => out.some((p) => p.text.includes(line.text))));
out = await run('youtube', [video([{ start: 5.9, text: 'Hi' }], { videoUrl: 'https://youtu.be/CCC' })]);
assert.equal(out[0].url, 'https://youtu.be/CCC?t=5s');

// Broken rows and lines are left out. They never stop the run or take the place of a good row.
out = await run('instagram-reels', [null, reel(5), reel('   '), reel('Hi.'), reel('No code.', { shortCode: null }), reel('Yes.', { shortCode: 'B' })]);
assert.deepEqual(out.map((p) => p.text), ['Hi.', 'Yes.']);
out = await run('youtube', [null, video([null, { start: 1 }, { start: 2, text: 'Real' }]), video([{ start: 1, text: 'No link' }], { videoId: 'N', videoUrl: null })]);
assert.deepEqual(out.map((p) => p.text), ['Real', 'No link']);
assert.ok(out[0].url.endsWith('&t=2s') && out[1].url === null);

// The link uses the first line that says something and has a time.
const startOf = async (transcript) => (await run('youtube', [video(transcript)]))[0].startSeconds;
assert.equal(await startOf([{ start: 0, text: '  ' }, { start: 50, text: 'Speech' }]), 50);
assert.equal(await startOf([{ text: 'Hello' }, { start: 42, text: 'World' }]), 42);
assert.equal(await startOf([{ start: -3, text: 'Hello' }]), undefined);

// Emoji stay whole, also with a limit of one character, and the overlap shrinks before it goes away.
for (const chunkChars of [1, 2, 9, 10]) {
  out = await run('instagram-reels', [reel(`A${'\u{1f600}'.repeat(10)}`)], { chunkChars, overlapChars: 0 });
  assert.ok(out.every((p) => p.text.isWellFormed()));
  assert.equal(out.map((p) => p.text).join(''), `A${'\u{1f600}'.repeat(10)}`);
}
out = await run('instagram-reels', [reel('Hi.', { caption: `${'A'.repeat(119)}\u{1f600}\u{1f600}` })]);
assert.ok(out[0].title.isWellFormed());
out = await run('youtube', [video(Array.from({ length: 15 }, (_, i) => ({ start: i, text: `Word${i}` })))], { chunkChars: 30, overlapChars: 25 });
for (let i = 1; i < out.length; i += 1) assert.ok(out[i - 1].text.includes(out[i].text.split(' ')[0]), `passage ${i + 1} overlaps`);
assert.ok(out.every((p) => p.text.length <= 30));
console.log('Make Passages: all checks pass');
