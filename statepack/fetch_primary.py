#!/usr/bin/env python3
"""
fetch_primary.py — central tier-1 pulls for the Sept-2019 repo-crisis state pack.

Pulls, directly from primary APIs (no scraping, no secondary sources):
  1. NY Fed reference rates w/ percentiles + volumes, 2019-09-03..2019-10-11:
     SOFR, BGCR, TGCR (secured); EFFR, OBFR (unsecured).
  2. NY Fed repo operation results 2019-09-17..2019-10-11 (announcements dataset).
  3. FRED weekly/daily H.4.1 + market series (CSV endpoints, no key needed).
  4. Treasury FiscalData DTS: daily operating cash balance + deposits detail
     (tax-receipt lines) for the window.
  5. TreasuryDirect auction results Aug-Oct 2019 (sizes, issue dates; the 9/16
     settling coupons and the bill ramp).

Outputs -> statepack/primary/*.json (+ raw FRED CSVs under statepack/primary/fred/).
Also emits statepack/primary/rate_tables.json in the deliverable's normalized shape.

Every output file records its source URL(s) and fetch timestamp. These are the
build's tier-1 backbone and the QA spot-check corpus.
"""
import csv
import datetime as dt
import io
import json
import os
import sys
import time
import urllib.request
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "primary")
FRED_DIR = os.path.join(OUT, "fred")
os.makedirs(FRED_DIR, exist_ok=True)

START, END = "2019-09-03", "2019-10-11"
UA = {"User-Agent": "sept2019-statepack-build/1.0 (research; contact: davidzech27@gmail.com)"}


def fetch(url, retries=4, as_json=True):
    last = None
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read().decode("utf-8", errors="replace")
            return json.loads(data) if as_json else data
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"fetch failed after {retries}: {url} ({last})")


def save(name, obj):
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1)
    print(f"  wrote {os.path.relpath(path, HERE)}")


def stamp(url_or_urls):
    urls = url_or_urls if isinstance(url_or_urls, list) else [url_or_urls]
    return {"source_urls": urls, "fetched_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}


# ---------------------------------------------------------------- 1. NY Fed rates
def nyfed_rates():
    out = {}
    for kind, code in [("secured", "sofr"), ("secured", "bgcr"), ("secured", "tgcr"),
                       ("unsecured", "effr"), ("unsecured", "obfr")]:
        url = (f"https://markets.newyorkfed.org/api/rates/{kind}/{code}/search.json"
               f"?startDate={START}&endDate={END}")
        js = fetch(url)
        rows = sorted(js.get("refRates", []), key=lambda r: r["effectiveDate"])
        out[code] = {"meta": stamp(url), "rows": rows}
        print(f"  {code.upper()}: {len(rows)} days")
    save("nyfed_rates_raw.json", out)

    def norm(row, has_pct=True):
        d = {
            "date": row["effectiveDate"],
            "rate_pct": row.get("percentRate"),
            "volume_usd_bn": row.get("volumeInBillions"),
        }
        if has_pct:
            d.update({
                "p1": row.get("percentPercentile1"),
                "p25": row.get("percentPercentile25"),
                "p75": row.get("percentPercentile75"),
                "p99": row.get("percentPercentile99"),
            })
        d["target_range_low"] = row.get("targetRateFrom")
        d["target_range_high"] = row.get("targetRateTo")
        return {k: v for k, v in d.items() if v is not None or k in ("date", "rate_pct")}

    rate_tables = {
        "meta": {
            **stamp([f"https://markets.newyorkfed.org/api/rates/{k}/{c}/search.json?startDate={START}&endDate={END}"
                     for k, c in [("secured", "sofr"), ("secured", "bgcr"), ("secured", "tgcr"),
                                  ("unsecured", "effr"), ("unsecured", "obfr")]]),
            "notes": ("NY Fed official reference-rate history. Percentiles are volume-weighted "
                      "1st/25th/75th/99th. Rates are published the NEXT business day (~8:00am ET "
                      "secured / ~9:00am ET unsecured) - vintage matters for replay."),
            "units": {"rate_pct": "percent", "volume_usd_bn": "USD_bn"},
            "window": [START, END],
        },
        "sofr_daily": [norm(r) for r in out["sofr"]["rows"]],
        "effr_daily": [norm(r) for r in out["effr"]["rows"]],
        "bgcr_tgcr_daily": [
            {"date": b["effectiveDate"],
             "bgcr": norm(b), "tgcr": norm(t)}
            for b, t in zip(out["bgcr"]["rows"], out["tgcr"]["rows"])
        ],
        "obfr_daily": [norm(r) for r in out["obfr"]["rows"]],
    }
    save("rate_tables.json", rate_tables)
    return out


# ---------------------------------------------------------------- 2. NY Fed repo ops
def nyfed_repo_ops():
    candidates = [
        f"https://markets.newyorkfed.org/api/rp/results/search.json?startDate=2019-09-17&endDate={END}",
        f"https://markets.newyorkfed.org/api/rp/repo/all/results/search.json?startDate=2019-09-17&endDate={END}",
        f"https://markets.newyorkfed.org/api/rp/all/all/results/search.json?startDate=2019-09-17&endDate={END}",
    ]
    for url in candidates:
        try:
            js = fetch(url)
        except RuntimeError as e:
            print(f"  (endpoint miss: {url.split('/api/')[1].split('?')[0]} -> {e})", file=sys.stderr)
            continue
        ops = js.get("repo", {}).get("operations") or js.get("operations") or []
        if ops:
            ops = sorted(ops, key=lambda o: (o.get("operationDate", ""), o.get("operationId", "")))
            save("nyfed_repo_ops.json", {"meta": stamp(url), "operations": ops})
            print(f"  repo ops: {len(ops)} operations")
            return ops
    print("  !! repo ops endpoint not found — logged as open question", file=sys.stderr)
    save("nyfed_repo_ops.json", {"meta": stamp(candidates), "operations": [],
                                 "error": "no endpoint variant returned operations"})
    return []


# ---------------------------------------------------------------- 3. FRED series
FRED_SERIES = {
    # H.4.1 factors (Wednesday levels / week averages)
    "WRESBAL":    "Reserve balances with Federal Reserve Banks, week average, USD_bn",
    "WRBWFRBL":   "Reserve balances with Federal Reserve Banks, Wednesday level, USD_bn",
    "WALCL":      "Fed total assets, Wednesday level, USD_mn",
    "TREAST":     "SOMA US Treasury securities held outright, Wednesday level, USD_mn",
    "WSHOMCB":    "SOMA MBS held outright, Wednesday level, USD_mn",
    "WTREGEN":    "Treasury General Account, Wednesday level, USD_bn",
    "WLRRAFOIAL": "Reverse repos: foreign official accounts (foreign repo pool), Wednesday level, USD_mn",
    "WCURCIR":    "Currency in circulation, Wednesday level, USD_bn",
    "RRPONTSYD":  "ON RRP treasury sold by Fed (takeup), daily, USD_bn",
    # admin + market rates
    "IOER":       "Interest on excess reserves, daily, percent",
    "DFEDTARU":   "Fed funds target range upper, daily, percent",
    "DFEDTARL":   "Fed funds target range lower, daily, percent",
    "DPCREDIT":   "Discount window primary credit rate, daily, percent",
    "SOFR":       "SOFR (FRED mirror, cross-check), daily, percent",
    "EFFR":       "EFFR (FRED mirror, cross-check), daily, percent",
    "DTB4WK":     "4-week T-bill secondary market, daily, percent",
    "DTB3":       "3-month T-bill secondary market, daily, percent",
    "DGS2":       "2y CMT, daily, percent",
    "DGS10":      "10y CMT, daily, percent",
}


def fred():
    summary = {}
    for sid, desc in FRED_SERIES.items():
        url = (f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}"
               f"&cosd=2019-06-01&coed=2019-12-31")
        try:
            text = fetch(url, as_json=False)
        except RuntimeError as e:
            print(f"  !! FRED {sid} failed: {e}", file=sys.stderr)
            summary[sid] = {"error": str(e), "desc": desc, **stamp(url)}
            continue
        with open(os.path.join(FRED_DIR, f"{sid}.csv"), "w", encoding="utf-8") as f:
            f.write(text)
        rows = list(csv.DictReader(io.StringIO(text)))
        datecol = "observation_date" if rows and "observation_date" in rows[0] else "DATE"
        obs = [{"date": r[datecol], "value": (None if r[sid] in (".", "") else float(r[sid]))}
               for r in rows]
        in_window = [o for o in obs if START <= o["date"] <= END]
        summary[sid] = {"desc": desc, "n_obs_jun_dec": len(obs), "n_in_window": len(in_window),
                        "window_obs": in_window, **stamp(url)}
        print(f"  FRED {sid}: {len(obs)} obs ({len(in_window)} in window)")
    save("fred_series.json", summary)
    return summary


# ---------------------------------------------------------------- 4. Treasury DTS
def dts():
    base = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service"
    url1 = (f"{base}/v1/accounting/dts/operating_cash_balance"
            f"?filter=record_date:gte:{START},record_date:lte:{END}&page[size]=400")
    js1 = fetch(url1)
    save("dts_cash_balance.json", {"meta": stamp(url1), "data": js1.get("data", [])})
    print(f"  DTS cash-balance rows: {len(js1.get('data', []))}")

    url2 = (f"{base}/v1/accounting/dts/deposits_withdrawals_operating_cash"
            f"?filter=record_date:gte:2019-09-12,record_date:lte:2019-09-20"
            f"&page[size]=900")
    js2 = fetch(url2)
    save("dts_deposits_sep12_20.json", {"meta": stamp(url2), "data": js2.get("data", [])})
    print(f"  DTS deposits/withdrawals rows (9/12-9/20): {len(js2.get('data', []))}")
    return js1.get("data", []), js2.get("data", [])


# ---------------------------------------------------------------- 5. TreasuryDirect auctions
def auctions():
    candidates = [
        ("search dateFieldName=auctionDate",
         "https://www.treasurydirect.gov/TA_WS/securities/search?startDate=2019-08-01&endDate=2019-10-11"
         "&dateFieldName=auctionDate&format=json"),
        ("search dateFieldName=issueDate",
         "https://www.treasurydirect.gov/TA_WS/securities/search?startDate=2019-08-01&endDate=2019-10-15"
         "&dateFieldName=issueDate&format=json"),
    ]
    for label, url in candidates:
        try:
            js = fetch(url)
        except RuntimeError as e:
            print(f"  (auction endpoint miss [{label}]: {e})", file=sys.stderr)
            continue
        if isinstance(js, list) and js:
            keep = [{k: s.get(k) for k in (
                "cusip", "securityType", "securityTerm", "auctionDate", "issueDate",
                "maturityDate", "offeringAmount", "totalAccepted", "totalTendered",
                "primaryDealerAccepted", "directBidderAccepted", "indirectBidderAccepted",
                "somaAccepted", "highYield", "highDiscountRate", "highInvestmentRate",
                "bidToCoverRatio", "competitiveAccepted", "noncompetitiveAccepted")}
                for s in js]
            save("treasurydirect_auctions.json", {"meta": stamp(url), "count": len(keep), "data": keep})
            print(f"  auctions [{label}]: {len(keep)} securities")
            return keep
    print("  !! TreasuryDirect endpoints failed — logged as open question", file=sys.stderr)
    save("treasurydirect_auctions.json", {"meta": stamp([u for _, u in candidates]), "data": [],
                                          "error": "no endpoint variant returned data"})
    return []


# ---------------------------------------------------------------- summary
def key_values(rates_raw, ops, fred_sum, cash_rows, auction_rows):
    def rate_on(code, date):
        for r in rates_raw[code]["rows"]:
            if r["effectiveDate"] == date:
                return r
        return {}

    s16, s17, s18 = (rate_on("sofr", d) for d in ("2019-09-16", "2019-09-17", "2019-09-18"))
    e17 = rate_on("effr", "2019-09-17")
    print("\n=== KEY VALUES (brief-anchor cross-checks) ===")
    print(f"SOFR 9/16: {s16.get('percentRate')} (p99 {s16.get('percentPercentile99')}) | "
          f"9/17: {s17.get('percentRate')} (p99 {s17.get('percentPercentile99')}, "
          f"vol {s17.get('volumeInBillions')}bn) | 9/18: {s18.get('percentRate')}")
    print(f"EFFR 9/17: {e17.get('percentRate')} (target {e17.get('targetRateFrom')}-{e17.get('targetRateTo')})")
    ops17 = [o for o in ops if o.get("operationDate") == "2019-09-17"]
    if ops17:
        for o in ops17:
            print(f"Repo op 9/17: offered {o.get('totalAmtSubmitted')} submitted / "
                  f"{o.get('totalAmtAccepted')} accepted (max {o.get('maximumOfferingAmt') or o.get('totalAmtOffered')})")
    wrb = fred_sum.get("WRBWFRBL", {}).get("window_obs") or fred_sum.get("WRESBAL", {}).get("window_obs") or []
    print("Reserves (Wed levels in window):", [(o['date'], o['value']) for o in wrb])
    tga = {r.get("record_date"): r.get("open_today_bal") or r.get("close_today_bal")
           for r in cash_rows if "Federal Reserve Account" in (r.get("account_type") or "")}
    for d in ("2019-09-13", "2019-09-16", "2019-09-17", "2019-09-18", "2019-09-30"):
        if d in tga:
            print(f"TGA {d}: {tga[d]} (USD_mn)")
    settling = [a for a in auction_rows or [] if a.get("issueDate", "").startswith("2019-09-16")]
    if settling:
        tot = sum(float(a.get("totalAccepted") or a.get("offeringAmount") or 0) for a in settling)
        print(f"Securities issued 2019-09-16: {len(settling)} (total accepted ~{tot/1e9:.1f}bn)")


def main():
    print("1. NY Fed reference rates...")
    rates_raw = nyfed_rates()
    print("2. NY Fed repo operation results...")
    ops = nyfed_repo_ops()
    print("3. FRED series...")
    fred_sum = fred()
    print("4. Treasury DTS...")
    cash_rows, _dep = dts()
    print("5. TreasuryDirect auctions...")
    auction_rows = auctions()
    key_values(rates_raw, ops, fred_sum, cash_rows, auction_rows)
    print("\nDone -> statepack/primary/")


if __name__ == "__main__":
    main()
