#!/usr/bin/env python3
"""Render population/QA.md from the run manifest + orchestrator spot-check results."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.join(HERE, "runs", "20260713T2031Z-insession")
man = json.load(open(os.path.join(RUN, "manifest.json")))
checks = json.load(open(os.path.join(HERE, "..", "statepack", "primary", "qa_spot_checks.json")))
pack = json.load(open(os.path.join(HERE, "..", "statepack", "t0_state_pack.json")))
cov = pack["meta"]["coverage"]

by_node = {}
for c in checks:
    by_node.setdefault(c["node"], []).append(c)

lines = [
    "# population/QA.md — Phase-1 gate (18/18 nodes)",
    "",
    f"Run: `{man['run']}` — executor: {man['executor']}",
    "",
    "Orchestrator spot-checks: **" +
    f"{sum(1 for c in checks if c['pass'] is True)} PASS / " +
    f"{sum(1 for c in checks if c['pass'] is False)} FAIL / " +
    f"{sum(1 for c in checks if c['pass'] is None)} CITED-only** " +
    "(PASS = value re-verified against the primary source or an independent recomputation; " +
    "CITED = URL/existence verified, value taken from the researcher's documented read).",
    "",
    "| Node | Ledger | Edges | Tier distribution (ledger+edges) | Open Qs | Spot-checks (P/C/F) |",
    "|---|---|---|---|---|---|",
]
for nid, c in cov.items():
    sc = by_node.get(nid, [])
    p = sum(1 for x in sc if x["pass"] is True)
    ci = sum(1 for x in sc if x["pass"] is None)
    f = sum(1 for x in sc if x["pass"] is False)
    tiers = ", ".join(f"{k[-1]}:{v}" for k, v in c["tier_distribution"].items())
    lines.append(f"| {nid} | {c['ledger_fields']} | {c['edges_reported']} | {tiers} | "
                 f"{c['open_questions']} | {p}/{ci}/{f} |")

lines += ["", "## Spot-check detail", ""]
for nid in cov:
    for c in by_node.get(nid, []):
        flag = {True: "PASS", False: "FAIL", None: "CITED"}[c["pass"]]
        lines.append(f"- **[{flag}] {nid}** — {c['claim']}: claimed `{c['claimed']}`, "
                     f"verified `{c['verified']}` ({c['method']})"
                     + (f" — {c['note']}" if c.get("note") else ""))

lines += [
    "",
    "## Notable adjudications (fetched primary source wins, per handoff §6.3)",
    "- EFFR 9/13 = **2.14**, not the brief's 2.25 (2.25 was the 9/16 print).",
    "- 2019 tri-party unwind at **15:30 ET** (post-2011 reform), not the brief's ~8:30am;"
    " Fedwire Funds closed 18:30 in 2019 (not 19:00).",
    "- Tri-party UST collateral Aug 2019 = **$1,323bn** (NY Fed data file), below the brief's"
    " 1.4-1.6T zone.",
    "- Dealer gross repo (FR2004) = **$2,636bn** on 9/11, above the brief's 2.2-2.4T anchor.",
    "- Leveraged-fund UST futures net short 9/10 = **$525.7bn** (recomputed independently:"
    " 522.8 within 0.6%), below the brief's 600-800 zone; OFR's '>$800bn' is a 2019 peak,"
    " not a Sept-13 reading.",
    "- GCF Treasury 9/17 print = **6.007%** (DTCC workbook, re-read independently).",
    "- FHLB advances Q3-2019 = $658.8bn, below the brief's 680-730 zone (Q2 = 689.4 inside).",
    "- 9/16 settlement: $78.0bn gross − $24.0bn maturing coupons = **$54.0bn net** (exact);"
    " a further $35bn CMB matured 9/16 (OFR nets to ~$19bn on that basis — both carried).",
    "",
    "## Harness note",
    "Subagents were blocked from writing files named `report.md` (\"return findings as text\")"
    " — reports were rendered post-hoc by gen_reports.py from each state.json (agent-authored"
    " content preserved where an agent wrote its own via other filenames).",
]
with open(os.path.join(HERE, "QA.md"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines) + "\n")
print(f"wrote population/QA.md ({len(checks)} checks, {len(cov)} nodes)")
