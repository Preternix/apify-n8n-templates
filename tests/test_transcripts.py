"""Offline checks for transcripts/: the n8n, Make and MCP files, the guide and the prices behind them. Standard library only."""
import json
import pathlib
import re
import subprocess
import sys
import unittest
from urllib.parse import parse_qs, urlparse

ROOT = pathlib.Path(__file__).resolve().parent.parent
FOLDER = ROOT / "transcripts"
DATA = json.loads((FOLDER / "jobs.json").read_text(encoding="utf-8"))
JOBS = DATA["jobs"]
PLANS = ["Free", "Starter", "Scale", "Business"]
N8N_NODES = {"manualTrigger": 1, "scheduleTrigger": 1.2, "code": 2, "httpRequest": 4.2, "if": 2.2, "wait": 1.1, "convertToFile": 1.1, "stickyNote": 1}
MAKE_MODULES = {"http:ActionSendData": 3, "builtin:BasicFeeder": 1, "google-sheets:addRow": 2}


def load(kind, job):
    return json.loads((FOLDER / kind / f"{job['slug']}.json").read_text(encoding="utf-8"))


class TranscriptTests(unittest.TestCase):
    def test_actor_ids_and_prices(self):
        self.assertEqual({job["actor"]: job["actorId"] for job in JOBS}, {
            "deepmine/instagram-reel-transcript-scraper": "7Ae1kR1WSkTo8VchS", "deepmine/youtube-transcript-scraper": "OWaOXhgz5ctv4lyHA"})
        for prices in [job["prices"] for job in JOBS] + [DATA["johnvc"]]:
            self.assertEqual(list(prices), PLANS)
            self.assertEqual(list(prices.values()), sorted(prices.values(), reverse=True), "a higher plan never costs more")

    def test_files_match_the_data(self):
        done = subprocess.run([sys.executable, str(ROOT / "scripts" / "build_transcripts.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_n8n(self):
        for job in JOBS:
            with self.subTest(job=job["slug"]):
                flow = load("n8n", job)
                self.assertIs(flow["active"], False)
                nodes = {n["name"]: n for n in flow["nodes"]}
                self.assertEqual(len(nodes), len(flow["nodes"]))
                self.assertTrue(all("credentials" not in n for n in flow["nodes"]))
                for source, outputs in flow["connections"].items():
                    self.assertIn(source, nodes)
                    self.assertTrue(all(link["node"] in nodes for branch in outputs["main"] for link in branch))
                seen, queue = set(), ["Run Manually"]
                while queue:
                    name = queue.pop()
                    if name not in seen:
                        seen.add(name)
                        queue += [link["node"] for branch in flow["connections"].get(name, {}).get("main", []) for link in branch]
                steps = {n["name"] for n in flow["nodes"] if n["type"] != "n8n-nodes-base.stickyNote"}
                self.assertEqual(steps - seen, {"Every Monday"})
                for n in flow["nodes"]:
                    self.assertEqual(N8N_NODES.get(n["type"].removeprefix("n8n-nodes-base.")), n["typeVersion"], n["name"])
                url = urlparse(nodes["Start Actor Run"]["parameters"]["url"].lstrip("="))
                self.assertEqual(parse_qs(url.query)["memory"], ["512"])
                self.assertEqual(url.path, f"/v2/acts/{job['actorId']}/runs")
                self.assertEqual(parse_qs(url.query)["maxTotalChargeUsd"], ["{{ $json.maxChargeUsd }}"])
                code = nodes["Settings"]["parameters"]["jsCode"]
                self.assertIn(f"maxChargeUsd: {DATA['capUsd']:.2f},", code)
                self.assertEqual(json.loads(re.search(r"\n    input: (\{.*\}),\n  \},", code, re.S)[1]), job["input"])
                self.assertTrue(nodes["Read Dataset"]["parameters"]["url"].endswith("&fields=" + ",".join(job["fields"])))
                read = nodes["Make Passages"]["parameters"]["jsCode"]
                self.assertLessEqual(set(re.findall(r"\brow\.(\w+)", read)), set(job["fields"]), "reads only the fields it asks for")

    def test_make(self):
        for job in JOBS:
            with self.subTest(job=job["slug"]):
                flow = load("make", job)["flow"]
                self.assertEqual({x["module"]: x["version"] for x in flow}, MAKE_MODULES)
                call, feeder, sheet = flow
                self.assertEqual(sheet["mapper"]["spreadsheetId"], "REPLACE_WITH_YOUR_SPREADSHEET_ID")
                if job["source"] == "instagram":
                    self.assertEqual(sheet["filter"]["conditions"], [[{"a": "{{2.status}}", "b": "transcribed", "o": "text:equal"}]])
                url = urlparse(call["mapper"]["url"])
                self.assertEqual(url.path, f"/v2/acts/{job['actorId']}/run-sync-get-dataset-items")
                query = parse_qs(url.query)
                self.assertEqual(query["maxTotalChargeUsd"], [f"{DATA['capUsd']:.2f}"])
                self.assertEqual(json.loads(call["mapper"]["data"]), job["make"]["input"])
                self.assertEqual(call["mapper"]["headers"][0]["value"], "Bearer REPLACE_WITH_YOUR_APIFY_API_TOKEN")
                self.assertIsNone(sheet["parameters"]["__IMTCONN__"])
                used = set(re.findall(r"\b2\.(\w+)", json.dumps(sheet)))
                self.assertEqual(used, set(query["fields"][0].split(",")))
                self.assertEqual(len(sheet["mapper"]["values"]), len(job["make"]["columns"]))
                self.assertEqual(feeder["mapper"]["array"], "{{1.data}}")

    def test_mcp(self):
        def tools(url):
            self.assertEqual(urlparse(url).netloc, "mcp.apify.com")
            return parse_qs(urlparse(url).query)["tools"][0].split(",")

        for job in JOBS:
            (server,) = load("mcp", job)["mcpServers"].values()
            self.assertEqual(tools(server["url"]), ["call-actor", job["actor"]])
        want = ["call-actor"] + [job["actor"] for job in JOBS]
        (every,) = json.loads((FOLDER / "mcp" / "all-transcripts.json").read_text())["mcpServers"].values()
        (desktop,) = json.loads((FOLDER / "mcp" / "claude-desktop.json").read_text())["mcpServers"].values()
        self.assertEqual(tools(every["url"]), want)
        self.assertEqual(tools(desktop["args"][2]), want)

    def test_prices_and_claims(self):
        text = (FOLDER / "README.md").read_text(encoding="utf-8")
        youtube = next(job for job in JOBS if job["slug"] == "youtube")
        gap = min(DATA["johnvc"][plan] / youtube["prices"][plan] for plan in PLANS)
        self.assertEqual(re.findall(r"(\d+)x cheaper", text), [str(int(gap))], "one multiple, and it holds on every plan")
        root = (ROOT / "README.md").read_text(encoding="utf-8").split("\n## Transcripts for AI agents and RAG\n")[1].split("\n## ")[0]
        self.assertEqual(re.findall(r"(\d+)x cheaper", root), [str(int(gap))])
        business = [job["prices"]["Business"] for job in reversed(JOBS)]
        self.assertEqual([float(x) for x in re.findall(r"\$(\d+\.\d+)", root)], business)
        known = {DATA["capUsd"], 0} | {p for j in JOBS for p in j["prices"].values()} | {o[p] for o in DATA["others"] for p in ("Starter", "Business")}
        for amount in re.findall(r"\$(\d+(?:\.\d+)?)", text):
            self.assertIn(float(amount), known)
        for other in DATA["others"]:
            if other["actor"].startswith("johnvc"):
                self.assertEqual([other[p] for p in ("Starter", "Business")], [DATA["johnvc"][p] for p in ("Starter", "Business")])


if __name__ == "__main__":
    unittest.main()
