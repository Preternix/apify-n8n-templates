"""Build drop-in/ (n8n, Make and MCP files and the guide) from drop-in/markets.json. Standard library only.

python3 scripts/build_drop_in.py          write the files
python3 scripts/build_drop_in.py --check  exit 1 if a committed file differs from what this script writes
"""
import json
import pathlib
import sys
import uuid

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "drop-in"
DATA = json.loads((OUT / "markets.json").read_text(encoding="utf-8"))
CAP = DATA["capUsd"]
CHECKED = DATA["pricesChecked"]
PLANS = ("Free", "Starter", "Scale", "Business")
API = "https://api.apify.com/v2"
# call-actor is loaded too, because it is the tool that takes a spend cap (callOptions.maxTotalChargeUsd).
MCP = "https://mcp.apify.com/?tools=call-actor,"


def money(value):
    """At least two decimals, up to four, without extra zeros."""
    text = f"{value:.4f}".rstrip("0")
    whole, _, cents = text.partition(".")
    return f"${whole}.{cents.ljust(2, '0')}"


def ratios(market):
    """How many times lower the list price is on each plan, rounded down."""
    return [int(old / new * 10 + 1e-9) / 10 for old, new in (market["prices"][p] for p in PLANS)]


def label(market):
    return market.get("label") or f"{market['market']} {market['unit']}"


def same(market):
    """True when one input runs on both Actors. The other jobs say which fields to rename."""
    return market.get("sameInput", True)


def times(value):
    return f"{int(value)}x"


def cheaper(market):
    """The smallest gap over the four plans, so the claim holds on every plan."""
    return times(min(ratios(market)))


def pair(market, plan):
    old, new = market["prices"][plan]
    return f"{money(old)} to **{money(new)}**"


def uid(market, name):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"https://preternix.com/drop-in/{market['slug']}/{name}"))


def dump(value):
    return json.dumps(value, indent=2, ensure_ascii=False) + "\n"


def js(value, depth=0):
    """JSON as an indented JavaScript literal that a person can edit in the Settings node."""
    return json.dumps(value, indent=2, ensure_ascii=False).replace("\n", "\n" + "  " * depth)


SETTINGS = """// {hint}
return [{{
  json: {{
    // The most one run can cost, in USD.
    maxChargeUsd: {cap:.2f},
    // Rows to read from the finished run.
    maxRows: 1000,
    // Columns in the CSV, in this order. Use [] to keep every column.
    columns: {columns},
    input: {input},
  }},
}}];
"""

CHECK_RUN = """// Continue only when the Apify run finished with a dataset.
// TIMED-OUT keeps the rows saved before the time limit, so they are still read.
const run = $input.first().json.data;
if (!run || !run.id) throw new Error('Apify did not return run details.');
if (!['SUCCEEDED', 'TIMED-OUT'].includes(run.status) || !run.defaultDatasetId) {
  throw new Error(`Apify run ${run.id} ended with ${run.status}. Log: https://console.apify.com/view/runs/${run.id}`);
}
return [{ json: { runId: run.id, status: run.status, datasetId: run.defaultDatasetId } }];
"""

PICK = """// Keep the chosen columns. Lists and objects become text so every value fits in one CSV cell.
const { columns } = $('Settings').first().json;
const cell = (v) => (v === null || v === undefined ? '' : typeof v === 'object' ? JSON.stringify(v) : v);
const out = [];
for (const item of $input.all()) {
  const rows = item.json.body;
  if (!Array.isArray(rows)) throw new Error('Expected an array of dataset rows from Apify.');
  for (const row of rows) {
    if (row.noResults === true) continue;
    const names = columns.length ? columns : Object.keys(row);
    out.push({ json: Object.fromEntries(names.map((name) => [name, cell(row[name])])) });
  }
}
if (!out.length) throw new Error('The run finished without rows. Check the input in Settings.');
return out;
"""


def overview(m):
    link = f"[{m['replaces']}](https://apify.com/{m['replaces']})"
    reads = f"It reads the same input as {link}." if same(m) else f"It does the job of {link} with its own field names."
    stays = "Your input stays." if same(m) else m["kept"]
    old, new = m["prices"]["Starter"]
    old_b, new_b = m["prices"]["Business"]
    return f"""## {m['market']} data to CSV, {cheaper(m)} cheaper than {m['replaces']}

Runs [{m['title']}](https://apify.com/{m['actor']}) on Apify and gives you a CSV file. {reads}

**Price per 1,000 {m['unit']}:** {money(new)} on Starter (was {money(old)}), {money(new_b)} on Business (was {money(old_b)}). $0 start fee. No login or cookies. List prices, checked {CHECKED}.

### Already calling {m['replaces']} from n8n?
Change one part of the URL: `{m['replaces'].replace('/', '~')}` to `{m['actor'].replace('/', '~')}`. {stays}

### How it works
1. **Settings** holds your input, the spend cap and the columns.
2. The workflow starts the run, waits for it and reads the rows.
3. **Save as CSV** gives you `{m['slug']}.csv` to download or pass on.

### Setup
1. Create an **HTTP Bearer Auth** credential with your Apify API token (Apify Console, Settings, API and Integrations).
2. Select it on **Start Actor Run**, **Get Run Status** and **Read Dataset**.
3. Click **Execute workflow**. Activate it to run every Monday."""


def n8n(m, custom=None):
    """The drop-in workflow of one job. build_transcripts.py passes its own Settings, last steps and notes as custom."""
    custom = custom or {}

    def node(name, kind, version, position, parameters, **extra):
        return {"parameters": parameters, "id": uid(m, name), "name": name, "type": f"n8n-nodes-base.{kind}",
                "typeVersion": version, "position": position, **extra}

    def http(name, position, url, **parameters):
        options = parameters.pop("options")
        return node(name, "httpRequest", 4.2, position, {
            "authentication": "genericCredentialType", "genericAuthType": "httpBearerAuth", "url": url, **parameters,
            "options": options})

    def note(name, position, content, width, height, color=7):
        return node(name, "stickyNote", 1, position, {"content": content, "height": height, "width": width, "color": color})

    settings = custom.get("settings")
    if not settings:
        hint = (f"Paste the input you already use for {m['replaces']} here. The names below work on both Actors." if same(m)
                else f"These are the field names of {m['actor']}. Coming from {m['replaces']}? The note on the left says what to rename.")
        settings = SETTINGS.format(hint=hint, cap=CAP, columns=json.dumps(m["columns"], ensure_ascii=False).replace('"', "'"),
                                   input=js(m["input"], 2))
    active = {
        "conditions": {
            "options": {"caseSensitive": True, "leftValue": "", "typeValidation": "strict", "version": 2},
            "conditions": [{
                "id": uid(m, "still-active"),
                "leftValue": "={{ ['READY', 'RUNNING', 'TIMING-OUT', 'ABORTING'].includes($json.data.status) }}",
                "rightValue": "", "operator": {"type": "boolean", "operation": "true", "singleValue": True}}],
            "combinator": "and"},
        "options": {}}
    nodes = [
        node("Run Manually", "manualTrigger", 1, [0, 200], {}),
        node("Every Monday", "scheduleTrigger", 1.2, [0, 0],
             {"rule": {"interval": [{"field": "cronExpression", "expression": "0 7 * * 1"}]}}),
        node("Settings", "code", 2, [220, 100], {"mode": "runOnceForAllItems", "jsCode": settings}),
        http("Start Actor Run", [440, 100],
             f"={API}/acts/{m['actorId']}/runs?timeout=1800&memory=512&maxTotalChargeUsd={{{{ $json.maxChargeUsd }}}}",
             method="POST", sendBody=True, specifyBody="json", jsonBody="={{ JSON.stringify($json.input) }}",
             options={"timeout": 30000}),
        http("Get Run Status", [660, 100], f"={API}/actor-runs/{{{{ $json.data.id }}}}?waitForFinish=60",
             options={"timeout": 75000}),
        node("Run Still Active?", "if", 2.2, [880, 100], active),
        node("Wait 5 Seconds", "wait", 1.1, [880, -100], {"resume": "timeInterval", "amount": 5, "unit": "seconds"},
             webhookId=uid(m, "wait-webhook")),
        node("Check Run Finished", "code", 2, [1100, 200], {"mode": "runOnceForAllItems", "jsCode": CHECK_RUN}),
        http("Read Dataset", [1320, 200],
             f"={API}/datasets/{{{{ $json.datasetId }}}}/items?clean=true&format=json&limit={{{{ $('Settings').first().json.maxRows }}}}{custom.get('fields', '')}",
             options={"response": {"response": {"fullResponse": True, "responseFormat": "json"}}, "timeout": 60000}),
        *(custom["steps"](node) if custom else [
            node("Pick Columns", "code", 2, [1540, 200], {"mode": "runOnceForAllItems", "jsCode": PICK}),
            node("Save as CSV", "convertToFile", 1.1, [1760, 200],
                 {"operation": "csv", "binaryPropertyName": "data", "options": {"fileName": f"{m['slug']}.csv"}})]),
        note("Overview", [-620, -260], custom.get("overview") or overview(m), 520, custom.get("overviewHeight", 800), 1),
        note("Note: Start the run", [-60, -100],
             "## 1. Start the run\nYour input and the spend cap are in Settings.", 640, 460),
        note("Note: Wait for the run", [620, -260],
             "## 2. Wait for the run\nA failed run stops here with a link to its log.", 640, 620),
        note("Note: Read the rows", [1280, 40],
             custom.get("readNote") or "## 3. Read the rows\nAdd Google Sheets, Slack or a CRM node after Pick Columns to send rows on.",
             custom.get("readWidth", 660), 320),
    ]
    links = [("Run Manually", "Settings"), ("Every Monday", "Settings"), ("Settings", "Start Actor Run"),
             ("Start Actor Run", "Get Run Status"), ("Get Run Status", "Run Still Active?"),
             ("Wait 5 Seconds", "Get Run Status"), ("Check Run Finished", "Read Dataset"),
             *(custom.get("links") or [("Read Dataset", "Pick Columns"), ("Pick Columns", "Save as CSV")])]

    def to(name):
        return [{"node": name, "type": "main", "index": 0}]

    connections = {source: {"main": [to(target)]} for source, target in links}
    connections["Run Still Active?"] = {"main": [to("Wait 5 Seconds"), to("Check Run Finished")]}
    return {"name": custom.get("name") or f"{m['market']} data to CSV (drop-in for {m['replaces']})", "nodes": nodes, "connections": connections,
            "active": False, "settings": {"executionOrder": "v1", "timezone": "UTC", "executionTimeout": 2400},
            "pinData": {}, "meta": {"templateCredsSetupCompleted": False}, "tags": []}


def make(m):
    def at(x, name):
        return {"designer": {"x": x, "y": 0, "name": name}}

    url = (f"{API}/acts/{m['actorId']}/run-sync-get-dataset-items?timeout=280&memory=512&maxTotalChargeUsd={CAP:.2f}"
           f"&format=json&clean=true&fields={','.join(m['columns'])}")
    return {
        "name": f"{m['market']} data to Google Sheets (drop-in for {m['replaces']})",
        "flow": [
            {"id": 1, "module": "http:ActionSendData", "version": 3,
             "parameters": {"handleErrors": True, "useNewZLibDeCompress": True},
             "mapper": {
                 "url": url, "serializeUrl": False, "method": "post",
                 "headers": [{"name": "Authorization", "value": "Bearer REPLACE_WITH_YOUR_APIFY_API_TOKEN"}],
                 "qs": [], "bodyType": "raw", "parseResponse": True, "authUser": "", "authPass": "", "timeout": "300",
                 "shareCookies": False, "ca": "", "rejectUnauthorized": True, "followRedirect": True,
                 "useQuerystring": False, "gzip": True, "useMtls": False, "contentType": "application/json",
                 "data": json.dumps(m["input"], indent=2, ensure_ascii=False), "followAllRedirects": False},
             "metadata": at(0, f"Run {m['title']}")},
            {"id": 2, "module": "builtin:BasicFeeder", "version": 1, "parameters": {}, "mapper": {"array": "{{1.data}}"},
             "metadata": at(300, "One bundle per row")},
            {"id": 3, "module": "google-sheets:addRow", "version": 2, "parameters": {"__IMTCONN__": None},
             "filter": {"name": "Has data", "conditions": [[{"a": f"{{{{2.{m['key']}}}}}", "o": "exist"}]]},
             "mapper": {
                 "from": "drive", "mode": "select", "spreadsheetId": "REPLACE_WITH_YOUR_SPREADSHEET_ID",
                 "sheetId": "Sheet1", "includesHeaders": True, "insertDataOption": "INSERT_ROWS",
                 "valueInputOption": "USER_ENTERED", "insertUnformatted": False,
                 "values": {str(i): f"{{{{2.{c}}}}}" for i, c in enumerate(m["columns"])}},
             "metadata": at(600, "Add the row to Google Sheets")},
        ],
        "metadata": {
            "instant": False, "version": 1,
            "scenario": {"roundtrips": 1, "maxErrors": 3, "autoCommit": True, "autoCommitTriggerLast": True,
                         "sequential": False, "slots": None, "confidential": False, "dataloss": False, "dlq": False,
                         "freshVariables": False},
            "designer": {"orphans": []}},
    }


def mcp_url(markets):
    return MCP + ",".join(m["actor"] for m in markets)


def remote(name, markets):
    """Claude Code (.mcp.json) and Cursor (mcp.json) read this form."""
    return {"mcpServers": {name: {"type": "http", "url": mcp_url(markets)}}}


def bridge(name, markets):
    """Claude Desktop's config file starts local commands only, so mcp-remote carries the connection."""
    return {"mcpServers": {name: {"command": "npx", "args": ["-y", "mcp-remote", mcp_url(markets)]}}}


def job_rows(markets):
    return [f"| {label(m)} | `{m['replaces']}` | [`{m['actor']}`](https://apify.com/{m['actor']}) | {pair(m, 'Starter')} | "
            f"{pair(m, 'Business')} | **{cheaper(m)}** | [n8n](n8n/{m['slug']}.json), [Make](make/{m['slug']}.json), [MCP](mcp/{m['slug']}.json) |"
            for m in markets]


def guide(markets, more):
    low = times(min(min(ratios(m)) for m in markets))
    high = times(max(min(ratios(m)) for m in markets))
    lines = [
        "# Drop-in templates for n8n, Make, Claude and Cursor", "",
        f"**{low} to {high} cheaper than the most used Actor for the same job. $0 start fee. No login or cookies.** "
        "Change one Actor ID and keep your input.", "",
        "```diff", f"- {API}/acts/compass~crawler-google-places/runs", f"+ {API}/acts/deepmine~google-maps-scraper/runs", "```", "",
        "## Pick your job", "",
        f"USD per 1,000 results, Apify Store list prices checked {CHECKED}. \"Cheaper\" is the smallest gap over the Free, Starter, Scale and Business plans, rounded down.", "",
        "| Job | You use today | Change to | Starter | Business | Cheaper | Files |", "|---|---|---|---:|---:|---:|---|"]
    lines += job_rows(markets) + [
        "", "### Five more jobs, new prices since December 24, 2026", "",
        "Here the Actor on the left is one people switch from, not always the most used one. Three of these jobs need a field renamed, see below.", "",
        "| Job | You use today | Change to | Starter | Business | Cheaper | Files |", "|---|---|---|---:|---:|---:|---|"] + job_rows(more) + [
        "", "Start fees and optional charges of the other Actors are left out, so their real bill can be higher. Some smaller Actors on Apify Store list lower prices for a single job.", "",
        "## n8n: import and run, no other account needed", "",
        "1. In n8n, open **Workflows**, choose **Import from File** and pick a file from [`n8n/`](n8n/). You can also open the file, copy all of it and paste it on the canvas.",
        "2. Create an **HTTP Bearer Auth** credential with your Apify API token. Select it on the three HTTP nodes.",
        "3. Click **Execute workflow**. **Save as CSV** holds the file.", "",
        f"Each workflow imports inactive, stops the run at ${CAP:.2f} and holds no tokens. Edit **Settings** to paste your own input or raise the cap.", "",
        "## Make: import a blueprint", "",
        "1. Open **Scenarios**, **Create a new scenario**, then **...** and **Import Blueprint**. Pick a file from [`make/`](make/).",
        "2. In the HTTP module, replace `REPLACE_WITH_YOUR_APIFY_API_TOKEN` and keep `Bearer ` in front.",
        "3. Connect Google Sheets, pick your spreadsheet and give the sheet the header row listed for your job below.", "",
        "The scenario waits up to 5 minutes for the rows. The tests check the blueprints offline. They have not been import-tested in a Make account yet, so open an issue if one does not load.", "",
        "## Claude and Cursor: add one MCP address", "",
        "| Client | Where | What to paste |", "|---|---|---|",
        "| Claude (web and desktop) | Settings, Connectors, Add custom connector | The address below. Sign in to Apify when asked. |",
        "| Claude Code | `.mcp.json` in your project, then `/mcp` | Any file from [`mcp/`](mcp/) |",
        "| Cursor | `~/.cursor/mcp.json` or `.cursor/mcp.json` | Any file from [`mcp/`](mcp/) |",
        "| Claude Desktop config file | Settings, Developer, Edit Config | [`mcp/claude-desktop.json`](mcp/claude-desktop.json), needs Node.js |", "",
        f"The first {len(markets)} jobs in one address:", "", "```text", mcp_url(markets), "```", "",
        "`call-actor` is the tool that accepts a spend cap, so keep it. For one job, leave out the other Actors: fewer tools leave more room in the context window. Each file in [`mcp/`](mcp/) does that for you.", "",
        "## The jobs", ""]
    for m in markets + more:
        lines += [
            f"### {label(m)}: {cheaper(m)} cheaper than {m['replacesName']}", "",
            "```diff", f"- {m['replaces']}", f"+ {m['actor']}", "```", "",
            f"- **Permanent Actor ID:** `{m['actorId']}`",
            "- **Price per 1,000:** " + ", ".join(f"{p} {pair(m, p)}" for p in PLANS) + ".",
            f"- **{'Your input stays' if same(m) else 'Rename'}:** {m['kept']}",
            f"- **Included in the price:** {m['included']}",
            f"- **Know before you switch:** {m['watch']}",
            f"- **Ask your assistant:** \"{m['ask']}\"",
            f"- **Header row for Make:** `{', '.join(m['columns'])}`",
            f"- **Files:** [n8n](n8n/{m['slug']}.json), [Make](make/{m['slug']}.json), [MCP](mcp/{m['slug']}.json). [Switch guide]({m['guide']})", ""]
    lines += [
        "## Check them yourself", "",
        "```bash", "python3 -m unittest discover -s tests", "python3 scripts/build_drop_in.py --check", "python3 scripts/check_live_prices.py", "```", "",
        "The first two work offline. The last one reads the public Apify Store API, needs no token, starts no runs and tells you if a price or an Actor ID has moved. "
        "`node scripts/smoke_n8n.mjs` imports and runs every n8n file in a local n8n against a stand-in for Apify.", "",
        "Running more than 100,000 rows a month? Write to enterprise@preternix.com."]
    return "\n".join(lines) + "\n"


def build():
    markets, more = DATA["markets"], DATA["more"]
    files = {"README.md": guide(markets, more), "mcp/all-jobs.json": dump(remote("preternix-apify", markets)),
             "mcp/claude-desktop.json": dump(bridge("preternix-apify", markets))}
    for m in markets + more:
        files[f"n8n/{m['slug']}.json"] = dump(n8n(m))
        files[f"make/{m['slug']}.json"] = dump(make(m))
        files[f"mcp/{m['slug']}.json"] = dump(remote(f"apify-{m['slug']}", [m]))
    return files


def main():
    files = build()
    if "--check" in sys.argv:
        have = {str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file()} - {"markets.json"}
        bad = sorted(have ^ set(files)) + [f for f in sorted(have & set(files)) if (OUT / f).read_text(encoding="utf-8") != files[f]]
        if bad:
            sys.exit("Run scripts/build_drop_in.py. Different: " + ", ".join(bad))
        print(f"{len(files)} drop-in files match markets.json")
        return
    for name, text in files.items():
        path = OUT / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    print(f"wrote {len(files)} files")


if __name__ == "__main__":
    main()
