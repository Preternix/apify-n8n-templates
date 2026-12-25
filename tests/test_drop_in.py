"""Offline checks for drop-in/: every n8n, Make and MCP file, the guide and the prices behind them. Standard library only."""
import json
import pathlib
import re
import subprocess
import sys
import unittest
from decimal import Decimal
from urllib.parse import parse_qs, urlparse

ROOT = pathlib.Path(__file__).resolve().parent.parent
DROP = ROOT / "drop-in"
DATA = json.loads((DROP / "markets.json").read_text(encoding="utf-8"))
MARKETS = DATA["markets"]
MORE = DATA["more"]
JOBS = MARKETS + MORE
PLANS = ["Free", "Starter", "Scale", "Business"]
# n8n core nodes these files may use, with the versions they were run on.
N8N_NODES = {
    "manualTrigger": 1, "scheduleTrigger": 1.2, "code": 2, "httpRequest": 4.2, "if": 2.2, "wait": 1.1, "convertToFile": 1.1,
    "stickyNote": 1,
}
MAKE_MODULES = {"http:ActionSendData": 3, "builtin:BasicFeeder": 1, "google-sheets:addRow": 2}


def load(kind, market):
    return json.loads((DROP / kind / f"{market['slug']}.json").read_text(encoding="utf-8"))


def smallest_gap(market):
    return min(Decimal(str(old)) / Decimal(str(new)) for old, new in market["prices"].values())


class DataTests(unittest.TestCase):
    def test_every_platform_is_covered(self):
        platforms = {m["market"] for m in MARKETS}
        self.assertEqual(platforms, {"Google Maps", "Instagram", "TikTok", "YouTube", "LinkedIn", "Facebook", "Meta Ad Library",
                                     "Reddit", "Amazon"})

    def test_actor_ids_and_prices(self):
        self.assertEqual(len({m["actorId"] for m in JOBS}), len(JOBS))
        for m in JOBS:
            with self.subTest(market=m["slug"]):
                self.assertRegex(m["actorId"], r"^[A-Za-z0-9]{17}$")
                self.assertRegex(m["actor"], r"^deepmine/[a-z0-9-]+$")
                self.assertNotIn("deepmine/", m["replaces"])
                self.assertEqual(list(m["prices"]), PLANS)
                ours = [new for _, new in m["prices"].values()]
                self.assertEqual(ours, sorted(ours, reverse=True), "a higher plan never costs more")
                self.assertGreater(smallest_gap(m), 1)
                self.assertIn(m["key"], m["columns"])
                self.assertEqual(len(m["columns"]), len(set(m["columns"])))

    def test_files_match_the_data(self):
        done = subprocess.run([sys.executable, str(ROOT / "scripts" / "build_drop_in.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)


class N8nTests(unittest.TestCase):
    def test_structure(self):
        for m in JOBS:
            with self.subTest(market=m["slug"]):
                flow = load("n8n", m)
                self.assertIs(flow["active"], False)
                nodes = {n["name"]: n for n in flow["nodes"]}
                self.assertEqual(len(nodes), len(flow["nodes"]), "node names must be unique")
                self.assertEqual(len({n["id"] for n in flow["nodes"]}), len(nodes), "node IDs must be unique")
                for n in flow["nodes"]:
                    kind = n["type"].removeprefix("n8n-nodes-base.")
                    self.assertEqual(N8N_NODES.get(kind), n["typeVersion"], n["name"])
                    self.assertNotIn("credentials", n)
                    self.assertEqual(len(n["position"]), 2)
                    self.assertIsInstance(n["parameters"], dict)
                for source, outputs in flow["connections"].items():
                    self.assertIn(source, nodes)
                    for link in (link for branch in outputs["main"] for link in branch):
                        self.assertIn(link["node"], nodes)
                        self.assertEqual((link["type"], link["index"]), ("main", 0))
                # Every step is reachable from the manual trigger.
                seen, queue = set(), ["Run Manually"]
                while queue:
                    name = queue.pop()
                    if name not in seen:
                        seen.add(name)
                        queue += [link["node"] for branch in flow["connections"].get(name, {}).get("main", []) for link in branch]
                steps = {n["name"] for n in flow["nodes"] if n["type"] != "n8n-nodes-base.stickyNote"}
                self.assertEqual(steps - seen, {"Every Monday"})

    def test_run_is_capped_and_uses_the_permanent_id(self):
        for m in JOBS:
            with self.subTest(market=m["slug"]):
                nodes = {n["name"]: n["parameters"] for n in load("n8n", m)["nodes"]}
                url = nodes["Start Actor Run"]["url"].lstrip("=")
                self.assertEqual(urlparse(url).path, f"/v2/acts/{m['actorId']}/runs")
                query = parse_qs(urlparse(url).query)
                self.assertEqual(query["memory"], ["512"])
                self.assertEqual(query["maxTotalChargeUsd"], ["{{ $json.maxChargeUsd }}"])
                code = nodes["Settings"]["jsCode"]
                self.assertIn(f"maxChargeUsd: {DATA['capUsd']:.2f},", code)
                sent = json.loads(re.search(r"\n    input: (\{.*\}),\n  \},", code, re.S)[1])
                self.assertEqual(sent, m["input"])
                for name in ("Start Actor Run", "Get Run Status", "Read Dataset"):
                    self.assertEqual(nodes[name]["genericAuthType"], "httpBearerAuth")

    def test_overview_note(self):
        for m in JOBS:
            with self.subTest(market=m["slug"]):
                note = next(n["parameters"]["content"] for n in load("n8n", m)["nodes"] if n["name"] == "Overview")
                self.assertIn(f"{int(smallest_gap(m))}x cheaper than {m['replaces']}", note)
                self.assertIn("$0 start fee. No login or cookies.", note)
                self.assertIn(f"`{m['replaces'].replace('/', '~')}` to `{m['actor'].replace('/', '~')}`", note)
                amounts = [Decimal(x) for x in re.findall(r"\$(\d+\.\d+)", note)]
                want = [Decimal(str(m["prices"][plan][i])) for plan in ("Starter", "Business") for i in (1, 0)]
                self.assertEqual(amounts, want)
                self.assertTrue(100 <= len(note.split()) <= 300)


class MakeTests(unittest.TestCase):
    def test_structure(self):
        for m in JOBS:
            with self.subTest(market=m["slug"]):
                bp = load("make", m)
                flow = bp["flow"]
                self.assertEqual([x["id"] for x in flow], [1, 2, 3])
                self.assertEqual({x["module"]: x["version"] for x in flow}, MAKE_MODULES)
                self.assertTrue(all({"parameters", "mapper", "metadata"} <= set(x) for x in flow))
                self.assertIn("scenario", bp["metadata"])
                for ref in re.findall(r"\{\{(\d+)\.", json.dumps(bp)):
                    self.assertIn(int(ref), (1, 2, 3))

    def test_call_and_columns(self):
        for m in JOBS:
            with self.subTest(market=m["slug"]):
                call, feeder, sheet = load("make", m)["flow"]
                url = urlparse(call["mapper"]["url"])
                self.assertEqual(url.path, f"/v2/acts/{m['actorId']}/run-sync-get-dataset-items")
                query = parse_qs(url.query)
                self.assertEqual(query["maxTotalChargeUsd"], [f"{DATA['capUsd']:.2f}"])
                self.assertEqual(query["fields"], [",".join(m["columns"])])
                self.assertEqual(json.loads(call["mapper"]["data"]), m["input"])
                self.assertEqual(call["mapper"]["headers"], [{"name": "Authorization", "value": "Bearer REPLACE_WITH_YOUR_APIFY_API_TOKEN"}])
                self.assertEqual(feeder["mapper"]["array"], "{{1.data}}")
                self.assertIsNone(sheet["parameters"]["__IMTCONN__"])
                self.assertEqual(sheet["mapper"]["spreadsheetId"], "REPLACE_WITH_YOUR_SPREADSHEET_ID")
                self.assertEqual(list(sheet["mapper"]["values"].values()), [f"{{{{2.{c}}}}}" for c in m["columns"]])


class McpTests(unittest.TestCase):
    def tools(self, url):
        parsed = urlparse(url)
        self.assertEqual((parsed.scheme, parsed.netloc), ("https", "mcp.apify.com"))
        return parse_qs(parsed.query)["tools"][0].split(",")

    def test_one_file_per_job(self):
        for m in JOBS:
            with self.subTest(market=m["slug"]):
                (name, server), = load("mcp", m)["mcpServers"].items()
                self.assertRegex(name, r"^[a-z0-9-]+$")
                self.assertEqual(set(server), {"type", "url"})
                self.assertEqual(self.tools(server["url"]), ["call-actor", m["actor"]])

    def test_all_jobs(self):
        want = ["call-actor"] + [m["actor"] for m in MARKETS]
        (server,) = json.loads((DROP / "mcp" / "all-jobs.json").read_text())["mcpServers"].values()
        self.assertEqual(self.tools(server["url"]), want)
        (desktop,) = json.loads((DROP / "mcp" / "claude-desktop.json").read_text())["mcpServers"].values()
        self.assertEqual((desktop["command"], desktop["args"][:2]), ("npx", ["-y", "mcp-remote"]))
        self.assertEqual(self.tools(desktop["args"][2]), want)


class TextTests(unittest.TestCase):
    def test_renamed_fields_are_named(self):
        for m in MORE:
            with self.subTest(market=m["slug"]):
                note = next(n["parameters"]["content"] for n in load("n8n", m)["nodes"] if n["name"] == "Overview")
                self.assertEqual("It reads the same input as" in note, m["sameInput"])
                self.assertEqual(bool(re.search("becomes? `", note)), not m["sameInput"])
                guide = (DROP / "README.md").read_text(encoding="utf-8")
                row = next(line for line in guide.splitlines() if line.startswith(f"| {m['label']} | `{m['replaces']}`"))
                amounts = [Decimal(x) for x in re.findall(r"\$(\d+\.\d+)", row)]
                self.assertEqual(amounts, [Decimal(str(v)) for plan in ("Starter", "Business") for v in m["prices"][plan]])

    def test_readmes_quote_the_data(self):
        for name in ("README.md", "drop-in/README.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            gaps = [smallest_gap(m) for m in MARKETS]
            self.assertIn(f"**{int(min(gaps))}x to {int(max(gaps))}x cheaper than the most used Actor", "\n".join(text.split("\n## ")[:2]))
            for m in MARKETS:
                with self.subTest(file=name, market=m["slug"]):
                    row = next(line for line in text.splitlines() if line.startswith("| ") and f"`{m['replaces']}`" in line and f"[`{m['actor']}`]" in line)
                    amounts = [Decimal(x) for x in re.findall(r"\$(\d+\.\d+)", row)]
                    self.assertEqual(amounts, [Decimal(str(v)) for plan in ("Starter", "Business") for v in m["prices"][plan]])
                    self.assertIn(f"**{int(smallest_gap(m))}x**", row)


if __name__ == "__main__":
    unittest.main()
