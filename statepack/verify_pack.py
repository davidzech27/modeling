#!/usr/bin/env python3
"""
verify_pack.py — deep structural + consistency audit of t0_state_pack.json.

Checks beyond value spot-checks:
  1. Entry-level schema: required keys, tier in 1..4, parseable asof, units whitelist,
     value-with-no-source, duplicate ledger field names within a node.
  2. Rate tables: exact business-day calendar 9/03..10/11, no null rates,
     BGCR/TGCR date alignment (zip-misalignment guard), volumes present.
  3. Edges: canonical-class coverage, reported_by/dedupe fields, segment vocabulary.
  4. Line matrix: cells sum to the stated total, per-cell tier+sources, Sep-30 flagged.
  5. Tape: asof within [pre-window context .. window_end], key dates present.
  6. Coverage table in meta matches an independent recount; conflicts.md mirror count.
  7. Vintage audit: scan outlook_md (and charter_md outside calibration sections)
     for post-t0 facts stated as knowledge — keyword hits printed WITH context for
     human adjudication (a hit is a candidate, not automatically a violation).
Exit code 0 always; findings printed for triage.
"""
import datetime as dt
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
pack = json.load(open(os.path.join(HERE, "t0_state_pack.json")))
findings = {"error": [], "warn": [], "info": []}


def add(level, msg):
    findings[level].append(msg)


UNITS_OK = {"USD_bn", "USD_mn", "USD_tn", "percent", "count", "date", "text", "days",
            "bp", "ratio", "USD_bn_net_short_notional", "document", "percent_of_aum",
            "USD_bn_per_day", "x_leverage", "years", "hours", "contracts", None}

# ---------- 1. entry-level schema
for nid, nd in pack["nodes"].items():
    seen_fields = {}
    for i, e in enumerate(nd["ledger"]):
        f = e.get("field", f"<idx{i}>")
        if e.get("tier") not in (1, 2, 3, 4):
            add("error", f"{nid}.ledger.{f}: tier={e.get('tier')!r}")
        u = e.get("units")
        if u not in UNITS_OK and not (isinstance(u, str) and re.match(r"^[A-Za-z_/% ]+$", u)):
            add("warn", f"{nid}.ledger.{f}: unusual units {u!r}")
        a = e.get("asof", "")
        if not re.match(r"^\d{4}(-\d{2}){0,2}", str(a)):
            add("warn", f"{nid}.ledger.{f}: non-date asof {a!r}")
        if e.get("value") is not None and not e.get("sources"):
            add("error", f"{nid}.ledger.{f}: value without sources survived build")
        key = (f, str(e.get("asof")))
        if f in seen_fields and seen_fields[f] != str(e.get("asof")):
            add("info", f"{nid}: field name '{f}' repeated with different asof "
                        f"({seen_fields[f]} vs {e.get('asof')}) — consumers must key on (field, asof)")
        seen_fields.setdefault(f, str(e.get("asof")))

# ---------- 2. rate tables
def expected_bdays():
    d0, d1 = dt.date(2019, 9, 3), dt.date(2019, 10, 11)
    days, d = [], d0
    while d <= d1:
        if d.weekday() < 5:
            days.append(d.isoformat())
        d += dt.timedelta(days=1)
    return days


exp = expected_bdays()
for tbl in ("sofr_daily", "effr_daily", "obfr_daily"):
    got = [r["date"] for r in pack["rate_tables"][tbl]]
    if got != exp:
        add("error", f"rate_tables.{tbl}: calendar mismatch (got {len(got)} days; "
                     f"missing {sorted(set(exp) - set(got))}; extra {sorted(set(got) - set(exp))})")
    for r in pack["rate_tables"][tbl]:
        if r.get("rate_pct") is None:
            add("error", f"rate_tables.{tbl}.{r['date']}: null rate")
        if r.get("volume_usd_bn") is None:
            add("warn", f"rate_tables.{tbl}.{r['date']}: null volume")
for r in pack["rate_tables"]["bgcr_tgcr_daily"]:
    if not (r["date"] == r["bgcr"]["date"] == r["tgcr"]["date"]):
        add("error", f"bgcr_tgcr_daily {r['date']}: BGCR/TGCR date misalignment "
                     f"({r['bgcr']['date']} vs {r['tgcr']['date']})")

# ---------- 3. edges
segs_ok = {"triparty", "GCF", "FICC_DVP", "sponsored", "uncleared_bilateral", "fed_funds",
           None, "sponsored_DVP", "triparty_ex_GCF"}
n_unmapped = 0
for e in pack["edges"]:
    if "reported_by" not in e:
        add("error", f"edge {e.get('edge_family')} {e.get('from_class')}->{e.get('to_class')}: no reported_by")
    if e.get("segment") not in segs_ok:
        add("warn", f"edge segment vocabulary: {e.get('segment')!r} "
                    f"({e.get('edge_family')} {e.get('from_class')}->{e.get('to_class')})")
    for side in ("from_class_canonical", "to_class_canonical"):
        if e.get(side) == "UNMAPPED":
            n_unmapped += 1
if n_unmapped:
    add("info", f"edges: {n_unmapped} side(s) intentionally raw (named counterparties, e.g. line matrix)")

# ---------- 4. line matrix
lm = pack["line_matrix"]
tot = sum(c["stock_usd_bn"] or 0 for c in lm["aug31_realized"])
add("info", f"line_matrix aug31: {len(lm['aug31_realized'])} cells, sum {round(tot, 1)}")
for c in lm["aug31_realized"]:
    if c.get("stock_usd_bn") is not None and not c.get("sources"):
        add("error", f"line_matrix cell {c.get('to_dealer')}: value without sources")
    if c.get("tier") not in (1, 2, 3, 4):
        add("warn", f"line_matrix cell {c.get('to_dealer')}: tier {c.get('tier')!r}")
if "POST-EVENT" not in lm.get("sep30_warning", ""):
    add("error", "sep30 matrix missing the hindsight-firewall warning")

# ---------- 5. tape
key_dates = {"2019-09-17", "2019-09-18", "2019-09-20", "2019-10-04", "2019-10-08",
             "2019-10-09", "2019-10-11"}
tape_dates = {t.get("asof") for t in pack["tape_index"]}
missing = key_dates - tape_dates
if missing:
    add("error", f"tape_index missing key dates: {sorted(missing)}")
for t in pack["tape_index"]:
    a = t.get("asof", "")
    if not ("2019-09-01" <= a <= "2019-10-11"):
        add("warn" if a < "2019-09-13" else "error",
            f"tape entry outside window: {a} ({str(t.get('notes'))[:60]})")

# ---------- 6. coverage recount + conflicts mirror
for nid, c in pack["meta"]["coverage"].items():
    nd = pack["nodes"][nid]
    if c["ledger_fields"] != len(nd["ledger"]):
        add("error", f"meta.coverage {nid}: ledger count {c['ledger_fields']} != {len(nd['ledger'])}")
mirror = open(os.path.join(HERE, "conflicts.md")).read().count("\n- ")
if abs(mirror - len(pack["conflicts"])) > 1:
    add("warn", f"conflicts.md mirror has {mirror} bullets vs {len(pack['conflicts'])} in pack")

# ---------- 7. vintage audit (candidates for human adjudication)
POST_T0 = [
    (r"5\.25", "the 9/17 SOFR print"),
    (r"\b2\.30\b", "the 9/17 EFFR breach print"),
    (r"\b1\.80\b", "post-9/18 IOER"),
    (r"9[/-]1[789]|September 1[789]", "stress-day dates"),
    (r"repo operation|open market operation|\bOMO\b", "Fed ops (none existed pre-9/17)"),
    (r"technical difficult", "9/17 op stumble"),
    (r"bill purchase|balance sheet expansion|60 billion per month", "10/11 announcement"),
    (r"October 1[01]", "window-end events"),
    (r"Aramco|Abqaiq|drone", "9/14 attack (post-t0)"),
    (r"spik(e|ed|ing)", "spike language"),
    (r"breach", "breach language"),
    (r"1,?39[0-9]|1\.39", "reserve trough"),
    (r"53\.15|53 billion", "op takeup"),
]
print("=" * 74)
print("VINTAGE AUDIT — keyword candidates in outlook_md (and charter beliefs)")
print("=" * 74)
hits_total = 0
for nid, nd in pack["nodes"].items():
    texts = {"outlook_md": nd.get("outlook_md", "")}
    ch = nd.get("charter_md", "")
    cal = re.split(r"#+\s*calibration", ch, flags=re.I)[0]  # exclude calibration-notes onward
    texts["charter_md(pre-calibration)"] = cal
    for where, text in texts.items():
        for pat, why in POST_T0:
            for m in re.finditer(pat, text, re.I):
                s = max(0, m.start() - 90)
                ctx = re.sub(r"\s+", " ", text[s:m.end() + 110])
                hits_total += 1
                print(f"\n[{nid} :: {where}] ({why})\n   ...{ctx}...")
print(f"\n{hits_total} candidate hit(s) — each needs human adjudication (mention of an "
      "expectation is fine; assertion of a realized post-t0 fact is a violation)")

# ---------- report
print("\n" + "=" * 74)
for lvl in ("error", "warn", "info"):
    print(f"{lvl.upper()}: {len(findings[lvl])}")
    for m in findings[lvl]:
        print(f"  - {m}")
