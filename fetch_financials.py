#!/usr/bin/env python3
"""Fetch annual (or quarterly) XBRL financials for stock tickers from the Apify Actor
classical_warbler/xbrl-company-financials and write them to a CSV file.

Usage:
    export APIFY_TOKEN=...        # your Apify API token
    python fetch_financials.py AAPL MSFT --period annual --max-rows 6 --out financials.csv
"""
import argparse
import csv
import os
import sys
from decimal import Decimal

from apify_client import ApifyClient

ACTOR = "classical_warbler/xbrl-company-financials"
COLUMNS = [
    "ticker", "companyName", "fiscalYear", "fiscalPeriod", "periodStart", "periodEnd",
    "form", "filedDate", "currency", "revenue", "netIncome", "operatingIncome",
    "totalAssets", "totalLiabilities", "stockholdersEquity", "cash",
    "operatingCashFlow", "epsDiluted", "sharesOutstanding", "accessionNumber",
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tickers", nargs="+", help="tickers or CIKs, for example AAPL MSFT 320193")
    ap.add_argument("--period", choices=["annual", "quarterly", "both"], default="annual")
    ap.add_argument("--max-rows", type=int, default=10, help="maximum rows for the whole run (you pay per row)")
    ap.add_argument("--max-cost", default="0.05", help="stop the run if it would cost more than this many USD")
    ap.add_argument("--out", default="financials.csv")
    args = ap.parse_args()

    token = os.environ.get("APIFY_TOKEN")
    if not token:
        print("Set the APIFY_TOKEN environment variable first.", file=sys.stderr)
        return 2

    client = ApifyClient(token)
    run_input = {
        "mode": "financials",
        "companies": args.tickers,
        "periodType": args.period,
        "maxItems": args.max_rows,
    }
    run = client.actor(ACTOR).call(run_input=run_input, max_total_charge_usd=Decimal(args.max_cost), logger=None)
    if run is None:
        print("The run did not finish.", file=sys.stderr)
        return 1
    print("Run %s finished with status %s" % (run.id, run.status))

    rows, errors = [], []
    for item in client.dataset(run.default_dataset_id).iterate_items():
        (rows if item.get("recordType") == "financials" else errors).append(item)
    for e in errors:
        print("  error row: %s %s" % (e.get("errorCode"), e.get("errorMessage")), file=sys.stderr)
    if not rows:
        print("No financial rows came back.", file=sys.stderr)
        return 1

    rows.sort(key=lambda r: (r.get("ticker") or "", r.get("periodEnd") or ""))
    with open(args.out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    print("Wrote %d rows to %s" % (len(rows), args.out))

    # Year-over-year change per ticker, computed here from the returned numbers only.
    print("\n%-6s %-10s %18s %9s %12s" % ("ticker", "period end", "revenue", "yoy", "net margin"))
    previous = {}
    for r in rows:
        rev, ni, t = r.get("revenue"), r.get("netIncome"), r.get("ticker")
        prev = previous.get(t)
        yoy = "%+.1f%%" % ((rev / prev - 1) * 100) if rev and prev else "n/a"
        margin = "%.1f%%" % (ni / rev * 100) if rev and ni is not None else "n/a"
        print("%-6s %-10s %18s %9s %12s" % (t, r.get("periodEnd"), format(rev, ",") if rev else "n/a", yoy, margin))
        if rev:
            previous[t] = rev
    return 0


if __name__ == "__main__":
    sys.exit(main())
