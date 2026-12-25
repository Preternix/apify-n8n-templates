"""Compare drop-in/markets.json with the public Apify Store API. Reads only: no token, no Actor runs.

Exits 1 if a list price or an Actor ID differs. Also lists price changes that are already announced.
"""
import json
import pathlib
import sys
import time
import urllib.request
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
TIERS = {"Free": "FREE", "Starter": "BRONZE", "Scale": "SILVER", "Business": "GOLD"}


def fetch(actor):
    url = "https://api.apify.com/v2/acts/" + actor.replace("/", "~")
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=40) as response:
                return json.load(response)["data"]
        except OSError:
            if attempt == 4:
                raise
            time.sleep(2 ** attempt)


def result_prices(record, now):
    """List price per 1,000 results on each plan, and the start dates of announced changes."""
    entries = sorted(record["pricingInfos"], key=lambda entry: entry["startedAt"])
    active = [entry for entry in entries if entry["startedAt"] <= now][-1]
    events = active["pricingPerEvent"]["actorChargeEvents"].values()
    primary = next(event for event in events if event.get("isPrimaryEvent"))
    tiers = primary["eventTieredPricingUsd"]
    prices = {plan: round(tiers[tier]["tieredEventPriceUsd"] * 1000, 6) for plan, tier in TIERS.items()}
    return prices, [entry["startedAt"][:10] for entry in entries if entry["startedAt"] > now]


def main():
    data = json.loads((ROOT / "drop-in" / "markets.json").read_text(encoding="utf-8"))
    markets = data["markets"] + data["more"]
    now = datetime.now(timezone.utc).isoformat()
    wrong, notes = [], []
    for market in markets:
        for side, actor in enumerate((market["replaces"], market["actor"])):
            record = fetch(actor)
            live, announced = result_prices(record, now)
            for plan, price in live.items():
                if abs(price - market["prices"][plan][side]) > 1e-6:
                    wrong.append(f"{actor} {plan}: file ${market['prices'][plan][side]}, live ${price}")
            if side and (record["id"] != market["actorId"] or record.get("isDeprecated")):
                wrong.append(f"{actor}: Actor ID or status changed")
            notes += [f"{actor}: price change announced for {day}" for day in announced]
    print("\n".join(wrong + notes) if wrong or notes else "")
    print(f"{len(markets) * 2} Actors read, {len(wrong)} differences")
    sys.exit(bool(wrong))


if __name__ == "__main__":
    main()
