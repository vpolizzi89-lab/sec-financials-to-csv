# sec-financials-to-csv

Pull annual or quarterly **SEC XBRL financials by ticker** and save them as a CSV, with a year-over-year revenue change and net margin printed in the terminal. It uses the Apify Actor [SEC EDGAR API: Filings & XBRL Financials by Ticker/CIK](https://apify.com/classical_warbler/xbrl-company-financials), which reads the official SEC data.sec.gov APIs. No SEC key is needed.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export APIFY_TOKEN="<your Apify API token>"
```

## Run

```bash
python fetch_financials.py AAPL MSFT --period annual --max-rows 6 --out financials.csv
```

Options: `--period annual|quarterly|both`, `--max-rows N` (the run stops there and you pay per row), `--max-cost USD` (a hard spending cap for the run, default 0.05), `--out FILE`.

## What you get

A CSV with one row per period: ticker, company name, fiscal year and period, period start and end, form, filing date, currency, revenue, net income, operating income, total assets, total liabilities, stockholders' equity, cash, operating cash flow, diluted EPS, shares outstanding and the accession number. A value is empty when the company does not report it under a mapped XBRL tag. Nothing is calculated by the Actor; the growth and margin columns in the terminal table are computed by this script from the returned numbers.

## Tested

One live run on Dec 14, 2026 ET with `python fetch_financials.py AAPL --period annual --max-rows 3` (apify-client 3.6.0, Python 3.13): status SUCCEEDED, 3 rows, exit code 0. Output is saved in `example-output/` (`financials.csv`, `run.log`).

```text
ticker period end            revenue       yoy   net margin
AAPL   2024-09-28    391,035,000,000       n/a        24.0%
AAPL   2025-09-27    416,161,000,000     +6.4%        26.9%
AAPL   2026-09-26    478,834,000,000    +15.1%        27.6%
```

## Cost

The Actor charges $0.004 per record ($4 per 1,000) plus a small start event (about $0.0002 at the default 4 GB). The test above was 3 records. Error rows are not charged. See the Actor page for current pricing.

## Notes

- Figures are the first-reported values for each period; later restatements are not applied. Check the filing (accession number in the CSV) before relying on a number.
- This is not investment advice. The Actor and this example are not affiliated with or endorsed by the SEC.

## License

MIT, see LICENSE.
