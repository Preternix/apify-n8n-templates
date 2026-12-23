"""Build transcripts/ (n8n, Make and MCP files and the guide) from transcripts/jobs.json. Standard library only.

python3 scripts/build_transcripts.py          write the files
python3 scripts/build_transcripts.py --check  exit 1 if a committed file differs from what this script writes
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_drop_in as base  # noqa: E402

OUT = base.ROOT / "transcripts"
DATA = json.loads((OUT / "jobs.json").read_text(encoding="utf-8"))
JOBS = DATA["jobs"]
CAP = DATA["capUsd"]
CHECKED = DATA["pricesChecked"]
money = base.money
MAKE_CELL = 45000  # a Google Sheets cell holds 50,000 characters

SETTINGS = """// What to read, and how to cut it.
return [{{
  json: {{
    // The most one run can cost, in USD.
    maxChargeUsd: {cap:.2f},
    // Rows to read from the finished run.
    maxRows: {rows},
    // Longest passage, in characters, and how much of it the next passage repeats.
    chunkChars: 1200,
    overlapChars: 150,
    input: {input},
  }},
}}];
"""

READ = {
    "instagram": """// Reels without a transcript are left out. Instagram's text has no times, so it is cut at the end of a sentence.
const read = (row) => row.shortCode && row.status === 'transcribed' && typeof row.transcript === 'string' ? {
  id: `ig-${row.shortCode}`,
  parts: (row.transcript.match(/[^.!?\\u3002\\uff01\\uff1f]*[.!?\\u3002\\uff01\\uff1f]+\\s*|[^.!?\\u3002\\uff01\\uff1f]+$/g) ?? []).map((text) => ({ text })),
  meta: {
    source: 'instagram', url: row.reelUrl, title: whole(String(row.caption ?? ''), 120), author: row.authorUsername,
    publishedAt: row.postedAt, language: row.transcriptLanguage, views: row.plays,
  },
} : null;
""",
    "youtube": """// Every line of a caption track has a start time, so each passage links to the second it starts.
const read = (row) => row.videoId && Array.isArray(row.transcript) ? {
  id: `yt-${row.videoId}`,
  parts: row.transcript.filter((line) => typeof line?.text === 'string' && line.text.trim())
    .map((line) => ({ text: `${line.text} `, start: line.start })),
  meta: {
    source: 'youtube', url: row.videoUrl, title: row.title, author: row.channelName,
    publishedAt: row.publishedAt, language: row.languageCode, views: row.viewCount,
  },
} : null;
""",
}

CHUNK = """// One item per passage: id, text and flat metadata, the shape vector stores take.
// With the same settings a passage keeps its ID from run to run, so an import script can upsert by it.
const { chunkChars, overlapChars } = $('Settings').first().json;
if (!(chunkChars > 0) || !(overlapChars >= 0) || overlapChars >= chunkChars) {
  throw new Error('In Settings, overlapChars must be smaller than chunkChars.');
}
const tidy = (text) => text.replace(/\\s+/g, ' ').trim();
const size = (parts) => parts.reduce((sum, part) => sum + part.text.length, 0);
// The first `length` characters, without cutting an emoji in half.
const whole = (text, length) => {
  const code = text.charCodeAt(length - 1);
  const half = text.length > length && code >= 0xd800 && code <= 0xdbff;
  return text.slice(0, half ? (length > 1 ? length - 1 : length + 1) : length);
};

%(read)s
// A part longer than a passage is cut between words, or inside a text without spaces.
const short = (part) => {
  const out = [];
  let rest = part.text;
  while (rest.length > chunkChars) {
    const space = rest.lastIndexOf(' ', chunkChars - 1);
    const piece = space > 0 ? rest.slice(0, space + 1) : whole(rest, chunkChars);
    out.push({ ...part, text: piece });
    rest = rest.slice(piece.length);
  }
  return [...out, { ...part, text: rest }];
};

const passages = (parts) => {
  const out = [];
  let open = [];
  for (const part of parts.flatMap(short)) {
    if (open.length && size(open) + part.text.length > chunkChars) {
      out.push(open);
      // Repeat the last parts of the passage that fit in overlapChars and still leave room for the next part.
      let from = open.length;
      while (from > 1 && size(open.slice(from - 1)) <= overlapChars) from -= 1;
      open = open.slice(from);
      while (open.length && size(open) + part.text.length > chunkChars) open = open.slice(1);
    }
    open.push(part);
  }
  if (open.length) out.push(open);
  return out;
};

const out = [];
const seen = new Set();
let rows = 0;
for (const item of $input.all()) {
  if (!Array.isArray(item.json.body)) throw new Error('Expected an array of dataset rows from Apify.');
  for (const row of item.json.body) {
    rows += 1;
    const doc = row && read(row);
    if (!doc || seen.has(doc.id)) continue;
    const list = passages(doc.parts).map((parts) => ({
      text: tidy(parts.map((p) => p.text).join('')),
      start: parts.find((p) => Number.isFinite(p.start) && p.start >= 0)?.start,
    })).filter((p) => p.text);
    if (list.length) seen.add(doc.id);
    list.forEach((passage, index) => {
      const at = doc.meta.url && passage.start !== undefined ? Math.floor(passage.start) : null;
      const url = at === null ? doc.meta.url : `${doc.meta.url}${doc.meta.url.includes('?') ? '&' : '?'}t=${at}s`;
      out.push({ json: {
        id: `${doc.id}-${String(index + 1).padStart(4, '0')}`,
        text: passage.text,
        ...doc.meta, url, ...(at === null ? {} : { startSeconds: at }), passage: index + 1, passages: list.length,
      } });
    });
  }
}
if (!out.length) throw new Error(`None of the ${rows} rows has a transcript. Try other links in Settings.`);
return out;
"""

JSONL = """// One JSON object per line.
return [{ json: { jsonl: $input.all().map((item) => JSON.stringify(item.json)).join('\\n') + '\\n' } }];
"""


def prices(job):
    return ", ".join(f"{money(job['prices'][p])} on {p}" for p in base.PLANS)


def overview(job):
    return f"""## {job['market']} transcripts for AI search

Reads {job['market']} transcripts on Apify, cuts them into passages and gives you a JSONL file for a vector store or an AI agent.

**Price per 1,000 {job['unit']}:** {prices(job)}. $0 start fee. No login or cookies. List prices, checked {CHECKED}.

**Where the text comes from:** {job['where']}

**What is charged:** {job['charged']}

### Setup
1. Create an **HTTP Bearer Auth** credential with your Apify API token (Apify Console, Settings, API and Integrations).
2. Select it on **Start Actor Run**, **Get Run Status** and **Read Dataset**.
3. Put your links in **Settings** and click **Execute workflow**.

### Send it to a vector store
Connect your vector store node to **Make Passages**, set to insert documents, with your embeddings node. In its document loader, load `text` as the data and add `id`, `url`, `title`, `author` and `publishedAt` as metadata.

Actor: [{job['title']}](https://apify.com/{job['actor']})"""


def n8n(job):
    code = {"mode": "runOnceForAllItems"}
    file = f"{job['slug']}-transcripts.jsonl"
    return base.n8n({**job, "slug": f"transcripts/{job['slug']}"}, {
        "name": f"{job['market']} transcripts to JSONL for AI search",
        "settings": SETTINGS.format(cap=CAP, rows=job["maxRows"], input=base.js(job["input"], 2)),
        "fields": "&fields=" + ",".join(job["fields"]),
        "steps": lambda node: [
            node("Make Passages", "code", 2, [1540, 200], {**code, "jsCode": CHUNK % {"read": READ[job["source"]]}}),
            node("Join Lines", "code", 2, [1760, 200], {**code, "jsCode": JSONL}),
            node("Save as JSONL", "convertToFile", 1.1, [1980, 200],
                 {"operation": "toText", "sourceProperty": "jsonl", "binaryPropertyName": "data", "options": {"fileName": file}})],
        "links": [("Read Dataset", "Make Passages"), ("Make Passages", "Join Lines"), ("Join Lines", "Save as JSONL")],
        "overview": overview(job), "overviewHeight": 1060,
        "readNote": "## 3. Cut into passages\nConnect a vector store node to Make Passages to index them.", "readWidth": 880})


def make(job):
    spec = job["make"]
    fields = list(dict.fromkeys([*spec["columns"], "status"] if job["source"] == "instagram" else spec["columns"]))
    blueprint = base.make({**job, "input": spec["input"], "columns": fields, "key": spec["text"], "replaces": ""})
    blueprint["name"] = f"{job['market']} transcripts to Google Sheets"
    sheet = blueprint["flow"][2]
    sheet["filter"] = spec["filter"]
    sheet["mapper"]["values"] = {
        str(i): f"{{{{substring(2.{c}; 0; {MAKE_CELL})}}}}" if c == spec["text"] else f"{{{{2.{c}}}}}" for i, c in enumerate(spec["columns"])}
    return blueprint


def guide():
    ig, yt = JOBS
    others = {j["slug"]: [o for o in DATA["others"] if o["job"] == j["slug"]] for j in JOBS}
    multiple = base.times(min(int(DATA["johnvc"][p] / yt["prices"][p] * 10 + 1e-9) / 10 for p in base.PLANS))
    lines = [
        "# Instagram Reel and YouTube transcripts for AI agents and RAG", "",
        f"**YouTube transcripts from {money(yt['prices']['Business'])} per 1,000 and Instagram Reels from {money(ig['prices']['Business'])} per 1,000 reels read, cut into passages with links and ready to index.** "
        "$0 start fee. No login or cookies. Works in n8n, Make, Claude and Cursor.", "",
        "| | Instagram Reels | YouTube |", "|---|---|---|",
        f"| Actor | [`{ig['actor']}`](https://apify.com/{ig['actor']}) | [`{yt['actor']}`](https://apify.com/{yt['actor']}) |",
        *(f"| Per 1,000 on {p} | {money(ig['prices'][p])} (reels) | {money(yt['prices'][p])} (transcripts) |" for p in base.PLANS),
        *(f"| {label} | {ig[key]} | {yt[key]} |" for label, key in (
            ("You give it", "accepts"), ("Where the text comes from", "where"), ("What is charged", "charged"), ("Citations", "cite"))),
        "| Files | [n8n](n8n/instagram-reels.json), [Make](make/instagram-reels.json), [MCP](mcp/instagram-reels.json) | [n8n](n8n/youtube.json), [Make](make/youtube.json), [MCP](mcp/youtube.json) |",
        "", f"List prices on Apify Store, checked {CHECKED}.", "",
        "## What a passage looks like", "",
        "The n8n workflows write one JSON object per line. A made-up example:", "",
        "```json",
        '{"id":"yt-VIDEO_ID-0003","text":"The passage, up to 1,200 characters.","source":"youtube","url":"https://www.youtube.com/watch?v=VIDEO_ID&t=184s","title":"Video title","author":"Channel name","publishedAt":"2026-12-01T15:00:00Z","language":"en","views":120000,"startSeconds":184,"passage":3,"passages":14}',
        "```", "",
        "With the same settings a passage keeps its `id` from run to run, so your own import script can upsert by `id`. Change `chunkChars` and `overlapChars` in **Settings** to fit your model.", "",
        "## n8n: a JSONL file, no other account needed", "",
        "1. In n8n, open **Workflows**, choose **Import from File** and pick a file from [`n8n/`](n8n/).",
        "2. Create an **HTTP Bearer Auth** credential with your Apify API token. Select it on the three HTTP nodes.",
        "3. Put your links in **Settings** and click **Execute workflow**. **Save as JSONL** holds the file.",
        "4. To index the passages, connect your vector store node (Pinecone, Qdrant, Supabase, Postgres) to **Make Passages**, set to insert documents. In its document loader, load `text` and add `id`, `url`, `title`, `author` and `publishedAt` as metadata. An insert adds new records every time, so clear the index before you load the same videos again.", "",
        f"Each workflow imports inactive, stops the run at {money(CAP)} and holds no tokens.", "",
        "## Make: one Google Sheets row per transcript", "",
        "1. Open **Scenarios**, **Create a new scenario**, then **...** and **Import Blueprint**. Pick a file from [`make/`](make/).",
        "2. In the HTTP module, replace `REPLACE_WITH_YOUR_APIFY_API_TOKEN` and keep `Bearer ` in front. Put your own handles or links in its request content.",
        "3. Connect Google Sheets, pick your spreadsheet and give the sheet this header row:"]
    lines += [f"   - {j['market']}: `{', '.join(j['make']['columns'])}`" for j in JOBS]
    lines += [
        "", f"A transcript is cut at {MAKE_CELL:,} characters, because a Google Sheets cell holds 50,000. The tests check the blueprints offline. They have not been import-tested in a Make account yet, so open an issue if one does not load.", "",
        "To write YouTube transcripts straight into Pinecone from Make, use [this blueprint](../make-blueprints/make-youtube-transcripts-rag-pinecone.json).", "",
        "## Claude and Cursor: ask for transcripts in a chat", "",
        "Add this address in Claude under Settings, Connectors, Add custom connector, and sign in to Apify when asked:", "",
        "```text", base.mcp_url(JOBS), "```", "",
        "For Claude Code (`.mcp.json`) and Cursor (`.cursor/mcp.json`), copy [`mcp/all-transcripts.json`](mcp/all-transcripts.json). For the Claude Desktop config file, copy [`mcp/claude-desktop.json`](mcp/claude-desktop.json), which needs Node.js.", "",
        "Then ask:", ""]
    lines += [f"- \"{j['ask']}\"" for j in JOBS]
    lines += [
        "", "## Already using another transcript Actor?", "",
        f"**YouTube:** {multiple} cheaper than `johnvc/YoutubeTranscripts` on every plan from Free to Business, and it reads the same input JSON.", "",
        "```diff", "- johnvc/YoutubeTranscripts", f"+ {yt['actor']}", "```", "",
        "| Actor | Where the text comes from | Starter, per 1,000 | Business, per 1,000 |", "|---|---|---:|---:|"]
    for job in (yt, ig):
        own = "YouTube's captions" if job is yt else "Instagram's own transcript, plain text"
        lines.append(f"| **`{job['actor']}`** | {own} | **{money(job['prices']['Starter'])}** {job['unit']} | **{money(job['prices']['Business'])}** {job['unit']} |")
        lines += [f"| `{o['actor']}` | {o['how']} | {money(o['Starter'])} {o['unit']} | {money(o['Business'])} {o['unit']} |" for o in others[job["slug"]]]
    lines += [
        "", "- **From johnvc:** a `channel` returns a charged transcript for every video here, up to 100 if `max_videos` is left out. `list_only` stops the run at no charge. Videos without captions are free and go to a separate dataset, not into your rows. `output_formats` gives one subtitle format per run. `translate_to` uses YouTube's own translation, which YouTube often refuses; put the language code in `languages` instead.",
        "- **From SteadyFetch:** these two do different work. SteadyFetch listens to the audio, so it covers reels Instagram has no transcript for, and it gives timestamps. Stay there if you need either one.",
        "- Start fees and optional charges of the other Actors are left out. Some smaller Actors on Apify Store list lower prices.", "",
        "## Check them yourself", "",
        "```bash", "python3 -m unittest discover -s tests", "python3 scripts/build_transcripts.py --check", "node scripts/smoke_n8n.mjs", "```", "",
        "The first two work offline. The last one imports and runs every n8n file in a local n8n against a stand-in for Apify, so no Actor starts and nothing is billed.", "",
        "Need more than 100,000 transcripts a month? Write to enterprise@preternix.com."]
    return "\n".join(lines) + "\n"


def build():
    files = {"README.md": guide(), "mcp/all-transcripts.json": base.dump(base.remote("transcripts", JOBS)),
             "mcp/claude-desktop.json": base.dump(base.bridge("transcripts", JOBS))}
    for job in JOBS:
        files[f"n8n/{job['slug']}.json"] = base.dump(n8n(job))
        files[f"make/{job['slug']}.json"] = base.dump(make(job))
        files[f"mcp/{job['slug']}.json"] = base.dump(base.remote(f"{job['slug']}-transcripts", [job]))
    return files


def main():
    files = build()
    if "--check" in sys.argv:
        have = {str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file()} - {"jobs.json"}
        bad = sorted(have ^ set(files)) + [f for f in sorted(have & set(files)) if (OUT / f).read_text(encoding="utf-8") != files[f]]
        if bad:
            sys.exit("Run scripts/build_transcripts.py. Different: " + ", ".join(bad))
        print(f"{len(files)} transcript files match jobs.json")
        return
    for name, text in files.items():
        path = OUT / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    print(f"wrote {len(files)} files")


if __name__ == "__main__":
    main()
