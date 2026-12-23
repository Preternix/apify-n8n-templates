# Instagram Reel and YouTube transcripts for AI agents and RAG

**YouTube transcripts from $0.29 per 1,000 and Instagram Reels from $0.29 per 1,000 reels read, cut into passages with links and ready to index.** $0 start fee. No login or cookies. Works in n8n, Make, Claude and Cursor.

| | Instagram Reels | YouTube |
|---|---|---|
| Actor | [`deepmine/instagram-reel-transcript-scraper`](https://apify.com/deepmine/instagram-reel-transcript-scraper) | [`deepmine/youtube-transcript-scraper`](https://apify.com/deepmine/youtube-transcript-scraper) |
| Per 1,000 on Free | $0.45 (reels) | $0.39 (transcripts) |
| Per 1,000 on Starter | $0.45 (reels) | $0.39 (transcripts) |
| Per 1,000 on Scale | $0.39 (reels) | $0.35 (transcripts) |
| Per 1,000 on Business | $0.29 (reels) | $0.29 (transcripts) |
| You give it | Reel links, handles, profile links and keywords | Video, Shorts, channel and playlist links, and search words |
| Where the text comes from | The transcript Instagram already has for a reel, as plain text without timestamps. The Actor does not transcribe audio itself. | The video's own captions, made by people first, then YouTube's automatic ones, with a start time for every line. |
| What is charged | Each reel that is returned is one charge, with or without a transcript. In a run on December 21, 2026, 10 of 20 reels from @natgeo and @nasa had one. Try 20 reels of your own creators first. | Each transcript is one charge. A video without captions is free and is listed in a separate dataset of the run. |
| Citations | `url` opens the reel. There is no start time. | `url` opens the video at the second the passage starts. |
| Files | [n8n](n8n/instagram-reels.json), [Make](make/instagram-reels.json), [MCP](mcp/instagram-reels.json) | [n8n](n8n/youtube.json), [Make](make/youtube.json), [MCP](mcp/youtube.json) |

List prices on Apify Store, checked December 22, 2026.

## What a passage looks like

The n8n workflows write one JSON object per line. A made-up example:

```json
{"id":"yt-VIDEO_ID-0003","text":"The passage, up to 1,200 characters.","source":"youtube","url":"https://www.youtube.com/watch?v=VIDEO_ID&t=184s","title":"Video title","author":"Channel name","publishedAt":"2026-12-01T15:00:00Z","language":"en","views":120000,"startSeconds":184,"passage":3,"passages":14}
```

With the same settings a passage keeps its `id` from run to run, so your own import script can upsert by `id`. Change `chunkChars` and `overlapChars` in **Settings** to fit your model.

## n8n: a JSONL file, no other account needed

1. In n8n, open **Workflows**, choose **Import from File** and pick a file from [`n8n/`](n8n/).
2. Create an **HTTP Bearer Auth** credential with your Apify API token. Select it on the three HTTP nodes.
3. Put your links in **Settings** and click **Execute workflow**. **Save as JSONL** holds the file.
4. To index the passages, connect your vector store node (Pinecone, Qdrant, Supabase, Postgres) to **Make Passages**, set to insert documents. In its document loader, load `text` and add `id`, `url`, `title`, `author` and `publishedAt` as metadata. An insert adds new records every time, so clear the index before you load the same videos again.

Each workflow imports inactive, stops the run at $0.10 and holds no tokens.

## Make: one Google Sheets row per transcript

1. Open **Scenarios**, **Create a new scenario**, then **...** and **Import Blueprint**. Pick a file from [`make/`](make/).
2. In the HTTP module, replace `REPLACE_WITH_YOUR_APIFY_API_TOKEN` and keep `Bearer ` in front. Put your own handles or links in its request content.
3. Connect Google Sheets, pick your spreadsheet and give the sheet this header row:
   - Instagram Reels: `reelUrl, authorUsername, postedAt, plays, transcriptLanguage, transcript`
   - YouTube: `videoUrl, title, channelName, publishedAt, viewCount, languageCode, transcriptText`

A transcript is cut at 45,000 characters, because a Google Sheets cell holds 50,000. The tests check the blueprints offline. They have not been import-tested in a Make account yet, so open an issue if one does not load.

To write YouTube transcripts straight into Pinecone from Make, use [this blueprint](../make-blueprints/make-youtube-transcripts-rag-pinecone.json).

## Claude and Cursor: ask for transcripts in a chat

Add this address in Claude under Settings, Connectors, Add custom connector, and sign in to Apify when asked:

```text
https://mcp.apify.com/?tools=call-actor,deepmine/instagram-reel-transcript-scraper,deepmine/youtube-transcript-scraper
```

For Claude Code (`.mcp.json`) and Cursor (`.cursor/mcp.json`), copy [`mcp/all-transcripts.json`](mcp/all-transcripts.json). For the Claude Desktop config file, copy [`mcp/claude-desktop.json`](mcp/claude-desktop.json), which needs Node.js.

Then ask:

- "Get the transcripts of the last 20 reels from natgeo and list the main topics with links. Cap the run at $0.10."
- "Get the transcripts of the 10 newest videos of the TED channel on YouTube and answer my questions with links to the right second. Cap the run at $0.10."

## Already using another transcript Actor?

**YouTube:** 6x cheaper than `johnvc/YoutubeTranscripts` on every plan from Free to Business, and it reads the same input JSON.

```diff
- johnvc/YoutubeTranscripts
+ deepmine/youtube-transcript-scraper
```

| Actor | Where the text comes from | Starter, per 1,000 | Business, per 1,000 |
|---|---|---:|---:|
| **`deepmine/youtube-transcript-scraper`** | YouTube's captions | **$0.39** transcripts | **$0.29** transcripts |
| `johnvc/YoutubeTranscripts` | YouTube's captions | $2.50 videos | $2.00 videos |
| `pintostudio/youtube-transcript-scraper` | YouTube's captions, from one video link | $10.00 results | $10.00 results |
| **`deepmine/instagram-reel-transcript-scraper`** | Instagram's own transcript, plain text | **$0.45** reels | **$0.29** reels |
| `steadyfetch/instagram-reel-transcript-scraper` | Transcribes the audio itself, with timestamps, and reads on-screen text on silent reels. Reels with neither are free | $14.00 transcripts | $10.00 transcripts |

- **From johnvc:** a `channel` returns a charged transcript for every video here, up to 100 if `max_videos` is left out. `list_only` stops the run at no charge. Videos without captions are free and go to a separate dataset, not into your rows. `output_formats` gives one subtitle format per run. `translate_to` uses YouTube's own translation, which YouTube often refuses; put the language code in `languages` instead.
- **From SteadyFetch:** these two do different work. SteadyFetch listens to the audio, so it covers reels Instagram has no transcript for, and it gives timestamps. Stay there if you need either one.
- Start fees and optional charges of the other Actors are left out. Some smaller Actors on Apify Store list lower prices.

## Check them yourself

```bash
python3 -m unittest discover -s tests
python3 scripts/build_transcripts.py --check
node scripts/smoke_n8n.mjs
```

The first two work offline. The last one imports and runs every n8n file in a local n8n against a stand-in for Apify, so no Actor starts and nothing is billed.

Need more than 100,000 transcripts a month? Write to enterprise@preternix.com.
