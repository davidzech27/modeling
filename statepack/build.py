#!/usr/bin/env python3
"""
build.py — Phase-2 reconciliation: population state.json files + central primary pulls
  -> the single deliverable statepack/t0_state_pack.json (+ per-node intermediates).

Steps (handoff §6, as amended):
  1. Load & schema-validate every population/runs/<run>/<NODE>/state.json.
  2. Normalize entries (defaults, class-name canonicalization) and inject central-pull
     tier-1 ledger entries into N10/N06/N31/MH-REPO/MH-FF where the researcher deferred
     to the orchestrator's pulls.
  3. Global edge dedupe: same (family, segment, from, to) cell reported from both
     endpoints -> keep the lower tier; both tier-1 and >10% apart -> conflicts entry,
     resolved by source hierarchy (Fed/NYFed/Treasury > SEC/FFIEC/DTCC/CFTC > OFR/ICI
     > post-mortems/academic > press), loser recorded in resolution_note.
  4. Conservation closures (repo cash, fed funds, reserves) with STUB-AMBIENT as the
     repo residual — residual outside its bracket is REPORTED, never forced.
  5. line_matrix (Aug-31 realized, headroom note, Sep-30 kept aside for validation).
  6. Emit statepack/t0_state_pack.json per the amended single-file structure, plus
     per-node intermediates under statepack/t0_state_pack/nodes/, conflicts.md,
     population/QA.md support data.

Honesty rules enforced here: entries with a non-null value but no sources are
downgraded to tier 4 with an open question; tiers never improve during merge;
every dedupe decision is logged.
"""
import argparse
import datetime as dt
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PRIMARY = os.path.join(HERE, "primary")
POP_RUNS = os.path.join(ROOT, "population", "runs")
OUT_JSON = os.path.join(HERE, "t0_state_pack.json")
OUT_NODES = os.path.join(HERE, "t0_state_pack", "nodes")

NODE_IDS = ["N10", "N06", "N11", "N12", "N15", "N16", "N17", "N31", "N21", "N02",
            "N14", "N46", "MH-REPO", "MH-FF", "MH-UST", "STUB-ROW", "STUB-AMBIENT", "TAPE"]

REQUIRED_KEYS = ["schema_version", "node_id", "node_name", "asof_target", "ledger", "dist",
                 "edges", "charter_md", "outlook_md", "relationship_memos", "intraday_clock",
                 "validation_anchors", "open_questions", "conflicts", "sources_master"]

T0, WINDOW_END = "2019-09-13", "2019-10-11"

# --------------------------------------------------------------------------- utils

def jload(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def now_utc():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


# Source hierarchy for tier-1 vs tier-1 conflicts (lower rank wins).
HIERARCHY = [
    (0, r"federalreserve\.gov|newyorkfed\.org|treasurydirect\.gov|fiscaldata\.treasury\.gov|home\.treasury\.gov|treasury\.gov"),
    (1, r"sec\.gov|ffiec\.gov|dtcc\.com|cftc\.gov|fhlb-of\.com|fhfa\.gov"),
    (2, r"ofr\.treasury\.gov|financialresearch\.gov|ici\.org|fred\.stlouisfed\.org|stlouisfed\.org"),
    (3, r"bis\.org|imf\.org|nber\.org|ssrn\.com|\.edu"),
]


def source_rank(urls):
    best = 9
    for u in urls or []:
        for rank, pat in HIERARCHY:
            if re.search(pat, u or "", re.I):
                best = min(best, rank)
                break
        else:
            best = min(best, 4)  # press/other
    return best


# Canonical counterparty classes for edge cells.
CLASS_IDS = {
    "n10": "N10_fed", "n06": "N06_treasury", "n11": "N11_banks", "n11-tiera": "N11_banks",
    "n11-tierb": "N11_banks", "n12": "N12_fbo", "n15": "N15_fhlb", "n16": "N16_gse",
    "n17": "N17_mmf", "n31": "N31_dealers", "n21": "N21_hf", "n02": "N02_corp",
    "n14": "N14_bny", "n46": "N46_ficc", "mh-ff": "MHFF_hub", "mh-repo": "MHREPO_hub",
    "mh-ust": "MHUST_hub", "stub-row": "ROW_foreign", "stub-ambient": "AMBIENT_cash",
    "u.s. treasury": "N06_treasury", "us treasury": "N06_treasury", "treasury": "N06_treasury",
    "n17_mmf": "N17_mmf", "n21_basis_hedge_funds": "N21_hf", "federalreserve": "N10_fed",
    "primarydealer": "N31_dealers", "fbo_branches": "N12_fbo", "domestic_banks": "N11_banks",
}
# ORDER MATTERS (V3 audit): specific institutions before generic "banks"; RoW
# foreign-official before the Fed (foreign CENTRAL BANKS must not canonicalize to N10).
CLASS_RULES = [
    ("N15_fhlb",       r"fhlb|home loan"),
    ("N16_gse",        r"\bgse\b|fannie|freddie|housing.*enterprise"),
    ("N12_fbo",        r"\bfbo\b|foreign bank|branches.*foreign|foreign.*branch"),
    ("N14_bny",        r"\bbny\b|bank of new york|tri-?party agent|clearing bank"),
    ("N46_ficc",       r"\bficc\b|\bccp\b|clearing corp|\bdtcc\b"),
    ("N17_mmf",        r"\bmmfs?\b|money market fund|money fund|govt fund|prime fund"),
    ("N31_dealers",    r"primary ?dealer|\bdealers?\b|broker-?dealer"),
    ("N21_hf",         r"hedge fund|\bhfs?\b|leveraged fund|relative.?value|basis fund"),
    ("N02_corp",       r"corporate treasur|corporations?\b|nonfinancial corp|tax ?payer"),
    ("ROW_foreign",    r"foreign official|foreign central|central banks?\b.*(foreign|international)|"
                       r"international monetary|\brow\b|rest.of.world|foreign account"),
    ("N06_treasury",   r"treasur(y|ies) general|us treasury(?! (bill|note|bond|securit))|\btga\b|fiscal"),
    ("N10_fed",        r"\bfed(eral ?reserve)?\b|\bfrb\b|\bsoma\b|\bdesk\b"),
    ("N11_banks",      r"commercial bank|domestic bank|\bbanks?\b(?! holding)|g-?sib|depositor"),
    ("AMBIENT_cash",   r"ambient|sec(urities)? ?lend|muni|lgip|other cash|corporates?.direct"),
    ("ALL_agents",     r"all.?agents|public|market participants"),
]


def canon_class(raw):
    if raw is None:
        return "UNMAPPED", None
    s = str(raw).strip().lower()
    base = s.split("(")[0].strip()
    if s in CLASS_IDS:
        return CLASS_IDS[s], raw
    if base in CLASS_IDS:
        return CLASS_IDS[base], raw
    # underscore-separated labels ("N17_MMF", "fbo_branches") defeat \b word
    # boundaries — match against a space-normalized variant too (V3 audit)
    s2 = re.sub(r"[_/]+", " ", s)
    for cid, pat in CLASS_RULES:
        if re.search(pat, s, re.I) or re.search(pat, s2, re.I):
            return cid, raw
    return "UNMAPPED", raw


SEG_MAP = {
    "triparty": "triparty", "tri-party": "triparty", "tri_party": "triparty",
    "gcf": "GCF", "ficc_dvp": "FICC_DVP", "dvp": "FICC_DVP", "ficc dvp": "FICC_DVP",
    "sponsored": "sponsored", "uncleared_bilateral": "uncleared_bilateral",
    "bilateral": "uncleared_bilateral", "uncleared bilateral": "uncleared_bilateral",
    "fed_funds": "fed_funds", "fedfunds": "fed_funds", "ff": "fed_funds",
    None: None, "": None, "null": None, "none": None,
}


def canon_seg(raw):
    if raw is None:
        return None
    return SEG_MAP.get(str(raw).strip().lower(), str(raw).strip())


# --------------------------------------------------------------------------- load

# ---------------------------------------------------------------------------
# Citation repairs (V5 audit; see DECISIONS.md D14). Old URL -> (new URL, reason).
SOURCE_REPAIRS = {
    "https://www.fhlb-of.com/ofweb_userWeb/pageBuilder/fhlbank-financial-data-36":
        ("https://www.fhlb-of.com/ofweb_userWeb/resources/2019Q2CFR.pdf",
         "cited page is a JS nav shell; direct Q2-2019 Combined Financial Report PDF "
         "content-verified by V5 ('Advances totaled $689.4 billion at June 30, 2019'; "
         "Q3 figures: .../resources/2019Q3CFR.pdf)"),
    "https://www.fhlb-of.com/ofweb_userWeb/resources/":
        ("https://www.fhlb-of.com/ofweb_userWeb/resources/2019Q2CFR.pdf",
         "cited page is a soft-error shell; repointed to the Q2-2019 CFR PDF"),
}
# Note-text repairs: (node, wrong text, corrected text, reason).
NOTE_REPAIRS = [
    ("N21", "Baker/Haynes/et al.", "Glicoes/Iorio/Monin/Petrasek",
     "author attribution corrected — FEDS 'Quantifying Treasury Cash-Futures Basis "
     "Trades' (2024-03-08) citation_author metadata; 'Baker/Haynes' appear nowhere in "
     "the document (V5 audit)"),
]
# Retrospective-flag normalization (V5 audit): sources whose publication demonstrably
# POSTDATES the window (2019-10-11) — an entry citing ONLY these must be retrospective.
POST_WINDOW_PATTERNS = [
    r"feds-notes/what-happened-in-money-markets",           # 2020-02-27
    r"epr_2021|epr/2021", r"sr918", r"sr974", r"sr1140",    # 2020-2022 staff reports
    r"OFRBr_2020_01", r"OFRwp-23-04",
    r"quantifying-treasury-cash-futures-basis-trades",       # 2024
    r"AB-2018-07-FHLB-Liquidity-Guidance\.pdf",              # /2023-06/ file path
    r"CPMI-IOSCO-Quantitative-Disclosure-Results-2019-Q4",   # published Q1-2020
    r"r_qt1912",                                             # BIS QR 2019-12-08
    r"libertystreeteconomics\.newyorkfed\.org/202[0-9]",
    r"federalreserve\.gov/econres/notes/feds-notes/.*-202[0-9]",
    r"nber\.org/papers/", r"omo2019-pdf\.pdf",               # OMO annual report (2020)
    r"fool\.com/earnings/call-transcripts/2019/10",          # 2019-10-16 (post-window)
    r"wallstreetonparade\.com/2019/1[12]",
    r"releases/z1/2019(1[12])",                              # Dec-2019 Z.1 release
    r"/20(2[0-9])[/-]",                                      # generic 2020+ path dates
]
# Sources demonstrably in-window or earlier (an entry citing ONLY these is NOT retrospective).
IN_WINDOW_PATTERNS = [
    r"operating_policy_19(0[1-9]|10)",                       # NY Fed 2019 Jan-Oct statements
    r"pressreleases/monetary2019(0[1-9]|10)",
    r"ecb\.mp190912", r"press-releases/sm7\d\d",
    r"releases/h41/2019(09|10(0[1-9]|1[01])?)",
    r"rules/final/2010",
]


def _src_class(url):
    for pat in POST_WINDOW_PATTERNS:
        if re.search(pat, url or "", re.I):
            return "post"
    for pat in IN_WINDOW_PATTERNS:
        if re.search(pat, url or "", re.I):
            return "in"
    return "ambiguous"


def repair_citations(nodes, conflicts):
    """Apply V5 citation repairs + retrospective-flag normalization (DECISIONS D14)."""
    n_src, n_note, n_retro_t, n_retro_f = 0, 0, 0, 0
    for nid, st in nodes.items():
        for section in ("ledger", "edges", "dist"):
            for e in st.get(section, []):
                srcs = e.get("sources") or []
                for i, u in enumerate(list(srcs)):
                    if u in SOURCE_REPAIRS:
                        new, why = SOURCE_REPAIRS[u]
                        srcs[i] = new
                        e["notes"] = (str(e.get("notes", "")) +
                                      f" | [citation-repair] was {u} — {why}").strip(" |")
                        n_src += 1
                e["sources"] = list(dict.fromkeys(srcs))
                for rn, wrong, right, why in NOTE_REPAIRS:
                    if rn == nid and wrong in str(e.get("notes", "")):
                        e["notes"] = str(e["notes"]).replace(wrong, right) + \
                            f" | [attribution-repair] {why}"
                        n_note += 1
                # retrospective normalization (skip entries with no sources)
                if not srcs or "retrospective" not in e:
                    continue
                classes = {_src_class(u) for u in srcs}
                if classes == {"post"} and e.get("retrospective") is False:
                    e["retrospective"] = True
                    e["notes"] = (str(e.get("notes", "")) +
                                  " | [retro-flag corrected: all cited sources postdate "
                                  "the window — V5 audit]").strip(" |")
                    n_retro_t += 1
                elif classes == {"in"} and e.get("retrospective") is True:
                    e["retrospective"] = False
                    e["notes"] = (str(e.get("notes", "")) +
                                  " | [retro-flag corrected: all cited sources are "
                                  "contemporaneous (in-window) — V5 audit]").strip(" |")
                    n_retro_f += 1
    if n_src or n_note or n_retro_t or n_retro_f:
        conflicts.append({
            "where": "BUILD citation repairs (V5 audit)",
            "detail": (f"{n_src} source URLs repointed from nav-shell pages to the verified "
                       f"CFR PDFs; {n_note} author attribution corrected; retrospective flag "
                       f"normalized on {n_retro_t} entries (all-post-window sources -> true) "
                       f"and {n_retro_f} entries (all-in-window sources -> false). FRED/API "
                       "evergreen sources left to researcher judgment (legitimately "
                       "ambiguous). Every touched entry carries an inline repair marker."),
            "resolution": "mechanical normalization to the README's stated rule",
        })
    return n_src, n_note, n_retro_t, n_retro_f


# ---------------------------------------------------------------------------
# V2 cross-node reconciliations (see DECISIONS.md D15).
VALUE_CORRECTIONS = [
    ("N11", r"^SOFR, 2019-09-13", 2.43, 2.20,
     "V2 audit: 2.43 is the 2019-09-16 SOFR print, not t0 — 9/13 SOFR was 2.20 "
     "(rate_tables.sofr_daily; confirmed by MH-REPO sofr_t0 and the QA spot-checks)"),
]
TIER_ADJUSTMENTS = [
    ("MH-FF", r"reserve_balances_level_mid_sept", 3,
     "V2 audit: this $1,340bn 'lowest since 2012' figure from the FEDS note is flagged "
     "by N10's own conflicts log as likely erroneous vs the H.4.1 primary read "
     "(Wed 9/18 level 1,385.4; week avg 1,394.1); N11 carries 1,390 per Afonso et al. "
     "('lowest since 2011'). H.4.1 wins on the source hierarchy — downgraded from "
     "tier 1 (read-off of a secondary claim) to tier 3."),
]
RECONCILIATION_NOTES = [
    ("STUB-AMBIENT", r"gse_repo_assets_q3_2019_excluded_context",
     "V2 reconciliation: N16 (Fannie+Freddie money-market placement, 9/30) 74.363 + "
     "N15 (FHLB fed funds sold 55.944 + resale agreements 52.597, 9/30) = 182.904 = "
     "97.8% of this Z.1 L.207 'GSE' figure; the ~4.2 residual plausibly reflects other "
     "Z.1 GSE-sector members not modeled as nodes (Farm Credit System, FICO)."),
    ("N17", r"^repo_total_sept30$",
     "V2 reconciliation: same-date Z.1 L.207 MMF repo (STUB-AMBIENT context) is "
     "1,172.5 — the 3.7% gap vs this Crane/N-MFP 1,216 is source METHODOLOGY "
     "(fund-level tabulation vs Flow-of-Funds sector construction), not vintage; the "
     "larger Aug-31 gap (1,293 vs 1,172.5) is genuinely month-end-vs-quarter-end."),
    ("N10", r"reserve_balances_stress_trough",
     "V2 basis note: this value is WRESBAL (H.4.1 WEEK-AVERAGE for the week ended "
     "9/18), not WRBWFRBL (Wednesday LEVEL, 1,385.4 for the same week — see the "
     "central-pull reserve_balances_wed_level entry). Both tier-1 H.4.1 series; do "
     "not treat as interchangeable point-in-time levels."),
    ("N10", r"^tga_balance_t0$",
     "V2 naming note: nearest pre-t0 H.4.1 Wednesday reading (9/11), not the literal "
     "9/13 value — see N06 tga_closing_balance_daily for the exact-date figure "
     "(215.579 close on 9/13)."),
    ("N17", r"ficc_sponsored_repo_counterparty_aug31",
     "V2 consumer guidance: this tier-1 MMF-side sponsored exposure (204.8 Aug-31 / "
     "201.5 Sep-30) implies total FICC sponsored-program size was AT LEAST ~200bn in "
     "Sept 2019, since MMFs were the dominant sponsored cash lender; N46's ~100-185 "
     "and N21's 142.5 'program total' figures are anchor/literature-derived tier-3 "
     "and likely stale — use this figure for MMF-side sponsored cash supply, treat "
     "those as soft floor-checks; MH-REPO's 150 is the hedge-fund BORROWING side "
     "(Oct 2019), a different leg."),
    ("N21", r"ficc_sponsored_repo_total_outstanding_est",
     "V2 cross-ref: N17's tier-1 MMF-side sponsored lending (204.8/201.5) implies the "
     "program total was at least ~200bn — this anchor-midpoint estimate is likely low; "
     "see N17.ficc_sponsored_repo_counterparty_aug31 guidance."),
    ("N17", r"govt_mmf_aum_growth_apr_aug2019_nyfed",
     "V2 cross-ref: MH-REPO carries 251 for the identical Apr-Aug window (EPR 2021, "
     "total industry) vs this 264 (SR918, government funds only) — consistent only if "
     "prime/muni AUM shrank ~13 concurrently; unconfirmed, flagged."),
    ("MH-REPO", r"mmf_aum_growth_aprAug2019",
     "V2 cross-ref: N17 carries 264 for the identical window (SR918, government-only "
     "vs this total-industry 251); see N17 note."),
    ("N06", r"sept16_coupon_maturing_refunded",
     "V2 provenance note: the 24.0 comes from TreasuryDirect's "
     "estimatedAmountOfPubliclyHeldMaturingSecuritiesByType field, which is NOT in "
     "statepack/primary/treasurydirect_auctions.json (that pull kept a reduced field "
     "set) — independently re-verifiable only with a fresh TreasuryDirect API call; "
     "indirectly corroborated by reproducing the widely-cited 54.0 net exactly."),
]
V2_RESOLUTIONS = [
    {"where": "9/16 settlement net figure — dual basis (V2 #6)",
     "detail": ("78.0 gross − 24.0 maturing coupons = 54.0 (Treasury net-new-cash "
                "convention, matches FEDS note); 78.0 − 24.0 − 35.0 CMB maturing same "
                "morning = 19.0 (OFR WP23-04 all-cash-flows convention). 54 and 19 "
                "differ by exactly the 35.0 CMB (MH-UST). The 24.0 is Treasury's own "
                "auction-record field, not an unidentified 2016-vintage bond — "
                "MH-UST's related open question can be closed."),
     "resolution": "RESOLVED: both conventions correct under their own definitions"},
    {"where": "tri-party UST anchor vs $300bn/day (MH-REPO researcher conflict) (V2 #11)",
     "detail": ("MH-REPO could not reconcile the brief's '~1.4-1.6T tri-party UST "
                "collateral' anchor against its $300bn/day activity figure — but N14's "
                "tier-1 STOCK read answers it: tri-party UST collateral VALUE was "
                "1,323.29 on 2019-08-09 (NY Fed tri-party data workbook, independently "
                "re-read). Stock ~1.3T vs flow ~0.3T/day are different bases."),
     "resolution": "RESOLVED: see N14.tripartyrepo_UST_collateral_value_aug2019"},
    {"where": "reserve trough retrospective figures (V2 #12)",
     "detail": ("MH-FF 1,340 ('lowest since 2012', FEDS note) vs N11 1,390 ('lowest "
                "since 2011', Afonso et al.) vs H.4.1 primary (Wed 9/18 level 1,385.4; "
                "week avg 1,394.1). N10's conflicts log already flags the 1,340 as "
                "likely erroneous."),
     "resolution": "H.4.1 primary wins (source hierarchy); MH-FF entry downgraded to "
                   "tier 3 with cross-reference"},
    {"where": "FICC sponsored program size (V2 #7)",
     "detail": ("N17 tier-1 MMF-side exposure 204.8 (8/31) / 201.5 (9/30) vs N46 "
                "~100-185 (tier 3) vs N21 142.5 (tier 3, anchor midpoint) vs MH-REPO "
                "150 (HF borrowing side, Oct 2019). The tier-1 MMF figure implies "
                "program total >= ~200bn."),
     "resolution": "consumer guidance added to N17/N21 entries; tier-3 totals retained "
                   "as labeled soft checks, not caps"},
]


def apply_v2_reconciliations(nodes, conflicts):
    applied = 0
    for nid, pat, wrong, right, why in VALUE_CORRECTIONS:
        for e in nodes.get(nid, {}).get("ledger", []):
            if re.search(pat, e.get("field", "")) and fnum(e.get("value")) == wrong:
                e["value"] = right
                e["notes"] = (str(e.get("notes", "")) +
                              f" | [value-corrected from {wrong}] {why}").strip(" |")
                conflicts.append({"where": f"{nid}.{e['field']}",
                                  "value_a": wrong, "sources_a": e.get("sources", []),
                                  "value_b": right,
                                  "sources_b": ["rate_tables.sofr_daily (NY Fed API central pull)"],
                                  "resolution": why})
                applied += 1
    for nid, pat, new_tier, why in TIER_ADJUSTMENTS:
        for e in nodes.get(nid, {}).get("ledger", []):
            if re.search(pat, e.get("field", "")):
                old = e.get("tier")
                e["tier"] = new_tier
                e["notes"] = (str(e.get("notes", "")) +
                              f" | [tier {old}->{new_tier}] {why}").strip(" |")
                applied += 1
    for nid, pat, note in RECONCILIATION_NOTES:
        for e in nodes.get(nid, {}).get("ledger", []):
            if re.search(pat, e.get("field", "")):
                e["notes"] = (str(e.get("notes", "")) + " | [V2-reconciliation] " + note).strip(" |")
                applied += 1
                break
    conflicts.extend(V2_RESOLUTIONS)
    return applied


# ---------------------------------------------------------------------------
# Vintage sanitization (populated from the V1 hindsight audit; see DECISIONS.md D12).
# Redactions live in statepack/vintage_redactions.json (generated by
# gen_redactions.py from V1's adjudicated findings, reviewed by the orchestrator).
# Each entry: {node, section: outlook_md|charter_md|memos, text, replacement, reason}.
# Removed text is preserved verbatim in the node's `vintage_redactions` list so the
# researcher artifact remains auditable — nothing is silently destroyed.

def load_vintage_redactions():
    path = os.path.join(HERE, "vintage_redactions.json")
    if os.path.exists(path):
        return jload(path)
    return []


def apply_vintage_redactions(nodes, conflicts):
    cuts = load_vintage_redactions()
    n_applied = 0
    for cut in cuts:
        nid = cut["node"]
        if nid not in nodes:
            continue
        st = nodes[nid]
        st.setdefault("vintage_redactions", [])
        target, repl = cut["text"], cut.get("replacement", "")
        applied = False
        if cut.get("section") == "memos":
            for m in st.get("relationship_memos", []):
                if target in str(m.get("memo_md", "")):
                    m["memo_md"] = str(m["memo_md"]).replace(target, repl, 1)
                    st["vintage_redactions"].append({
                        "from": f"relationship_memos[{m.get('counterparty', '?')}]",
                        "removed": target, "replacement": repl, "reason": cut["reason"]})
                    applied = True
                    break
        else:
            for key in ([cut["section"]] if cut.get("section") in ("outlook_md", "charter_md")
                        else ("outlook_md", "charter_md")):
                text = st.get(key, "")
                if target in text:
                    st[key] = text.replace(target, repl, 1)
                    st["vintage_redactions"].append({
                        "from": key, "removed": target,
                        "replacement": repl, "reason": cut["reason"]})
                    applied = True
                    break
        if applied:
            n_applied += 1
        else:
            conflicts.append({"where": f"{nid} vintage redaction",
                              "detail": f"redaction target not found in {cut.get('section')}: "
                                        f"{target[:100]}...",
                              "resolution": "NOT APPLIED — investigate before shipping"})
    if n_applied:
        conflicts.append({
            "where": "BUILD vintage sanitization (V1 audit)",
            "detail": (f"{n_applied} surgical redactions applied to outlook_md/charter_md/"
                       "relationship_memos per the V1 hindsight audit (5 VIOLATION nodes had "
                       "memos narrating the realized Fed path; ~6 charter clauses sat outside "
                       "calibration sections; outlook disclaimers named realized prints in "
                       "negation). Every removal is preserved verbatim in the node's "
                       "vintage_redactions list."),
            "resolution": "vintage discipline enforced at build; raw state.json untouched"})


def latest_run_dir():
    runs = sorted(glob.glob(os.path.join(POP_RUNS, "*")))
    if not runs:
        sys.exit("no population runs found")
    return runs[-1]


def load_nodes(run_dir, problems):
    nodes, missing = {}, []
    for nid in NODE_IDS:
        path = os.path.join(run_dir, nid, "state.json")
        if not os.path.exists(path):
            missing.append(nid)
            continue
        try:
            st = jload(path)
        except json.JSONDecodeError as e:
            problems.append(f"{nid}: state.json parse error: {e}")
            missing.append(nid)
            continue
        for k in REQUIRED_KEYS:
            if k not in st:
                problems.append(f"{nid}: missing top-level key '{k}' (defaulted)")
                st[k] = [] if k.endswith(("s", "clock")) or k in ("ledger", "dist", "edges") else ""
        st["node_id"] = nid
        nodes[nid] = st
    return nodes, missing


def normalize_entries(nodes, problems, open_qs):
    """Defaults + honesty enforcement (value w/o source -> tier 4 + open question)."""
    for nid, st in nodes.items():
        for section in ("ledger", "edges"):
            for e in st.get(section, []):
                e.setdefault("retrospective", False)
                e.setdefault("notes", "")
                e.setdefault("sources", [])
                e.setdefault("tier", 4)
                try:
                    e["tier"] = int(e["tier"])
                except (TypeError, ValueError):
                    e["tier"] = 4
                val = e.get("value", e.get("stock_value"))
                if val is not None and not e["sources"]:
                    e["tier"] = 4
                    e["notes"] = (e["notes"] + " | AUTO-DOWNGRADED to tier 4: no source URL").strip(" |")
                    open_qs.append({"node": nid, "question":
                                    f"{section} entry '{e.get('field', e.get('edge_family'))}' had a value but no source; downgraded to tier 4"})
        for e in st.get("edges", []):
            seg_raw = e.get("segment")
            e["segment"] = canon_seg(seg_raw)
            # some researchers used `segment` as a free-text label (e.g. MH-UST yield
            # snapshots); normalize: non-vocabulary labels move into notes
            VOCAB = {"triparty", "GCF", "FICC_DVP", "sponsored", "sponsored_DVP",
                     "uncleared_bilateral", "fed_funds", "triparty_ex_GCF", None}
            if e["segment"] not in VOCAB:
                e["notes"] = f"[label:{e['segment']}] " + str(e.get("notes", ""))
                e["segment"] = None
            fc, fr = canon_class(e.get("from_class"))
            tc, tr = canon_class(e.get("to_class"))
            e["from_class_canonical"], e["to_class_canonical"] = fc, tc
            if e.get("edge_family") != "E38":
                for side, c in (("from", fc), ("to", tc)):
                    if c == "UNMAPPED":
                        problems.append(f"{nid}: uncanonicalized {side}_class "
                                        f"'{e.get(side + '_class')}' (kept raw — fine for "
                                        f"named-counterparty cells like the line matrix)")


# --------------------------------------------------------------------------- central-pull injection

def fnum(x):
    try:
        return None if x is None else float(x)
    except (TypeError, ValueError):
        return None


def fred_val(fred, sid, date):
    for o in fred.get(sid, {}).get("window_obs", []):
        if o["date"] == date:
            return o["value"]
    return None


def inject_central(nodes, conflicts):
    """Add orchestrator tier-1 entries; where the researcher also reported the same
    field, keep both reconciled: agreement -> keep researcher entry (note cross-check);
    disagreement >1% -> central pull wins, conflict logged."""
    fred = jload(os.path.join(PRIMARY, "fred_series.json"))
    rates = jload(os.path.join(PRIMARY, "rate_tables.json"))
    ops = jload(os.path.join(PRIMARY, "nyfed_repo_ops.json"))["operations"]
    dts = jload(os.path.join(PRIMARY, "dts_cash_balance.json"))["data"]
    deps = jload(os.path.join(PRIMARY, "dts_deposits_sep12_20.json"))["data"]
    auc = jload(os.path.join(PRIMARY, "treasurydirect_auctions.json"))["data"]

    FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}"
    NYF_RATES = "https://markets.newyorkfed.org/api/rates/{k}/{c}/search.json"

    def add(nid, field, value, units, asof, sources, notes, tier=1, retro=True):
        if nid not in nodes:
            return
        entry = {"field": field, "value": value, "units": units, "asof": asof, "tier": tier,
                 "retrospective": retro, "sources": sources,
                 "notes": f"[central-pull] {notes}"}
        led = nodes[nid]["ledger"]
        for existing in led:
            if existing.get("field") == field:
                ev, nv = fnum(existing.get("value")), fnum(value)
                if ev is not None and nv is not None and nv != 0 and abs(ev - nv) / abs(nv) > 0.01:
                    conflicts.append({
                        "where": f"{nid}.ledger.{field}",
                        "value_a": ev, "sources_a": existing.get("sources", []),
                        "value_b": nv, "sources_b": sources,
                        "resolution": "central primary pull wins (direct API read-off)",
                        "loser_recorded": f"researcher value {ev} kept in notes",
                    })
                    existing["notes"] = (existing.get("notes", "") +
                                         f" | SUPERSEDED by central pull {nv} ({asof}); researcher value {ev} retained here for audit").strip(" |")
                    existing["value"], existing["asof"] = value, asof
                    existing["tier"] = 1
                    existing["sources"] = list(dict.fromkeys(existing.get("sources", []) + sources))
                else:
                    existing["notes"] = (existing.get("notes", "") +
                                         f" | cross-checked vs central pull ({value} @ {asof}): agree").strip(" |")
                return
        led.append(entry)

    # ---- N10: H.4.1 / admin-rate backbone (Wed 9/11 pre-t0 level + 9/18 trough week)
    for sid, field, units, note in [
        ("WRBWFRBL", "reserve_balances_wed_level", "USD_mn", "H.4.1 reserve balances, Wednesday level"),
        ("WALCL", "fed_total_assets_wed_level", "USD_mn", "H.4.1 total assets"),
        ("TREAST", "soma_ust_holdings_wed_level", "USD_mn", "SOMA UST held outright"),
        ("WSHOMCB", "soma_mbs_holdings_wed_level", "USD_mn", "SOMA MBS held outright"),
        ("WTREGEN", "tga_wed_level", "USD_mn", "TGA Wednesday level"),
        ("WLRRAFOIAL", "foreign_repo_pool_wed_level", "USD_mn", "reverse RP w/ foreign official accts"),
        ("WCURCIR", "currency_in_circulation_wed_level", "USD_mn", "currency in circulation"),
    ]:
        v = fred_val(fred, sid, "2019-09-11")
        if v is not None:
            add("N10", field, v, units, "2019-09-11", [FRED_URL.format(sid=sid)],
                f"{note}; nearest Wednesday BEFORE t0. 9/18 value: {fred_val(fred, sid, '2019-09-18')}")
    for sid, field in [("IOER", "ioer_rate"), ("DFEDTARU", "target_range_upper"),
                       ("DFEDTARL", "target_range_lower"), ("DPCREDIT", "discount_window_primary_credit")]:
        v = fred_val(fred, sid, T0)
        if v is not None:
            add("N10", field, v, "percent", T0, [FRED_URL.format(sid=sid)], "admin rate at t0", retro=False)
    rrp_t0 = fred_val(fred, "RRPONTSYD", T0)
    add("N10", "on_rrp_takeup_t0", rrp_t0, "USD_bn", T0,
        [FRED_URL.format(sid="RRPONTSYD")], "ON RRP takeup on t0 (daily)")

    repo_ops = [o for o in ops if o.get("operationType") == "Repo"]
    tot_repo = sum(fnum(o.get("totalAmtAccepted")) or 0 for o in repo_ops) / 1e9
    add("N10", "repo_ops_window_summary",
        round(tot_repo, 2), "USD_bn", WINDOW_END,
        ["https://markets.newyorkfed.org/api/rp/results/search.json?startDate=2019-09-17&endDate=2019-10-11"],
        f"{len(repo_ops)} repo operations 9/17-10/11, total accepted (ON+term, gross across days); "
        f"9/17: {[fnum(o.get('totalAmtAccepted'))/1e9 for o in repo_ops if o.get('operationDate')=='2019-09-17']}; "
        "full per-op detail in statepack/primary/nyfed_repo_ops.json")

    # ---- N06: TGA daily path + tax receipts + settlement
    tga = {}
    for r in dts:
        if "Federal Reserve Account" in (r.get("account_type") or ""):
            d = r.get("record_date")
            v = fnum(r.get("close_today_bal") or r.get("open_today_bal"))
            if d and v is not None:
                tga[d] = v / 1000.0  # USD_mn -> USD_bn
    key_dates = ["2019-09-13", "2019-09-16", "2019-09-17", "2019-09-18", "2019-09-30", "2019-10-11"]
    dts_url = ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/"
               "operating_cash_balance?filter=record_date:gte:2019-09-03,record_date:lte:2019-10-11")
    entry = {"field": "tga_closing_balance_daily", "value": tga.get(T0), "units": "USD_bn",
             "asof": T0, "tier": 1, "retrospective": True, "sources": [dts_url],
             "notes": "[central-pull] DTS Federal Reserve Account closing balance; value = t0; "
                      "key dates: " + ", ".join(f"{d}={tga.get(d)}" for d in key_dates),
             "daily_series": [{"date": d, "close_usd_bn": v} for d, v in sorted(tga.items())]}
    if "N06" in nodes:
        nodes["N06"]["ledger"].append(entry)

    tax16, tax17 = 0.0, 0.0
    for r in deps:
        if (r.get("transaction_type") or "").lower() != "deposits":
            continue
        cat = (r.get("transaction_catg") or "") + " " + (r.get("transaction_catg_desc") or "")
        # DTS books corporate estimated taxes as "Cash FTD's Received" (Federal Tax Deposits)
        if re.search(r"tax|ftd", cat, re.I):
            amt = (fnum(r.get("transaction_today_amt")) or 0) / 1000.0
            if r.get("record_date") == "2019-09-16":
                tax16 += amt
            elif r.get("record_date") == "2019-09-17":
                tax17 += amt
    dep_url = ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/"
               "deposits_withdrawals_operating_cash?filter=record_date:gte:2019-09-12,record_date:lte:2019-09-20")
    add("N06", "tax_deposits_2019_09_16", round(tax16, 2), "USD_bn", "2019-09-16", [dep_url],
        f"sum of DTS deposit lines matching tax/FTD on 9/16 (incl. Cash FTD's Received + "
        f"individual not-withheld + small excise lines); 9/17 companion: {round(tax17, 2)}")

    settling = [a for a in auc if (a.get("issueDate") or "").startswith("2019-09-16")]
    gross = sum((fnum(a.get("totalAccepted")) or 0) for a in settling) / 1e9
    pd_take = sum((fnum(a.get("primaryDealerAccepted")) or 0) for a in settling) / 1e9
    td_url = ("https://www.treasurydirect.gov/TA_WS/securities/search?startDate=2019-08-01"
              "&endDate=2019-10-11&dateFieldName=auctionDate&format=json")
    add("N06", "coupon_settlement_2019_09_16_gross", round(gross, 2), "USD_bn", "2019-09-16", [td_url],
        "3y ($38.0) + 10y reopen ($24.0) + 30y reopen ($16.0) issued 9/16; "
        f"primary-dealer takedown {round(pd_take, 2)}bn; net-new-cash = gross minus maturing "
        "(~$54bn commonly cited; maturing amount is researcher-side)")

    # ---- N31: auction takedown + op usage
    if "N31" in nodes:
        nodes["N31"]["ledger"].append({
        "field": "auction_takedown_2019_09_16", "value": round(pd_take, 2), "units": "USD_bn",
        "asof": "2019-09-16", "tier": 1, "retrospective": True, "sources": [td_url],
        "notes": "[central-pull] primaryDealerAccepted across the three coupons settling 9/16 "
                 f"(gross issuance {round(gross, 2)}bn); dealers also absorb bill settlements same day"})

    # ---- MH-REPO / MH-FF: headline prints from the rate tables (tables themselves are top-level)
    def find_rate(tbl, date):
        for r in rates[tbl]:
            if r["date"] == date:
                return r
        return {}
    s13, s16, s17 = (find_rate("sofr_daily", d) for d in (T0, "2019-09-16", "2019-09-17"))
    add("MH-REPO", "sofr_t0", s13.get("rate_pct"), "percent", T0,
        [NYF_RATES.format(k="secured", c="sofr")],
        f"t0 print (published next bus. day); p99={s13.get('p99')}, vol={s13.get('volume_usd_bn')}bn. "
        f"9/16: {s16.get('rate_pct')} (p99 {s16.get('p99')}); 9/17: {s17.get('rate_pct')} (p99 {s17.get('p99')}). "
        "Full daily table with percentiles: top-level rate_tables.sofr_daily", retro=False)
    e13, e17 = (find_rate("effr_daily", d) for d in (T0, "2019-09-17"))
    add("MH-FF", "effr_t0", e13.get("rate_pct"), "percent", T0,
        [NYF_RATES.format(k="unsecured", c="effr")],
        f"t0 print; vol={e13.get('volume_usd_bn')}bn. 9/17 breach print: {e17.get('rate_pct')} vs target "
        f"{e17.get('target_range_low')}-{e17.get('target_range_high')}. Full table: rate_tables.effr_daily",
        retro=False)
    return rates


# --------------------------------------------------------------------------- edge dedupe

def _parse_asof(a):
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", str(a or ""))
    if not m:
        return None
    try:
        return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def dedupe_edges(nodes, conflicts):
    """Two-stage dedupe.

    The handoff's rule targets CROSS-ENDPOINT duplicates: the same economic cell
    (family, segment, from, to) reported by BOTH endpoints. It must NOT collapse one
    reporter's distinct observations (three different auctions settling the same day;
    the Aug-31 vs Sep-30 line matrices). So a merge fires only when:
      - same (family, segment, canonical from, canonical to), AND
      - different reporting node, AND
      - both stock values non-null, AND
      - asof dates within 45 days (same observable, different reporting date) or equal.
    Everything else stays a distinct cell. Tape (E38) entries never merge.
    """
    def side_key(e, side):
        c = e.get(f"{side}_class_canonical")
        if c and c != "UNMAPPED":
            return c
        return "RAW:" + re.sub(r"\s+", " ", str(e.get(f"{side}_class", "")).strip().lower())

    out = []
    index = {}  # base_key -> list of positions in out

    def merge(keep, new, nid, base_key):
        va, vb = fnum(keep.get("stock_value")), fnum(new.get("stock_value"))
        a, b = keep, new
        if a["tier"] != b["tier"]:
            winner, loser = (a, b) if a["tier"] < b["tier"] else (b, a)
            note = f"lower tier wins (t{winner['tier']} over t{loser['tier']})"
        elif abs(va - vb) <= 0.10 * max(abs(va), abs(vb), 1e-9):
            winner, loser = (a, b) if source_rank(a.get("sources")) <= source_rank(b.get("sources")) else (b, a)
            note = f"values within 10% ({va} vs {vb}); source hierarchy tiebreak"
        else:
            ra, rb = source_rank(a.get("sources")), source_rank(b.get("sources"))
            winner, loser = (a, b) if ra <= rb else (b, a)
            note = "tier-tie >10% apart: source hierarchy decides"
            conflicts.append({
                "where": f"edge {base_key}",
                "value_a": va, "sources_a": a.get("sources", []), "reporter_a": a["reported_by"],
                "value_b": vb, "sources_b": b.get("sources", []), "reporter_b": [nid],
                "resolution": f"hierarchy rank {min(ra, rb)} wins",
                "loser_recorded": f"losing value {fnum(loser.get('stock_value'))} in resolution_note",
            })
        winner["sources"] = list(dict.fromkeys(winner.get("sources", []) + loser.get("sources", [])))
        winner["reported_by"] = sorted(set(keep["reported_by"] + [nid]))
        winner["resolution_note"] = (
            f"cross-endpoint dedupe {winner['reported_by']}; {note}; "
            f"other side reported {fnum(loser.get('stock_value'))} (tier {loser.get('tier')}, "
            f"asof {loser.get('asof')}) with notes: {str(loser.get('notes'))[:200]}")
        return winner

    for nid, st in nodes.items():
        for e in st.get("edges", []):
            e2 = dict(e)
            e2["reported_by"] = [nid]
            if e.get("edge_family") == "E38":
                out.append(e2)
                continue
            base_key = (e.get("edge_family"), e.get("segment"),
                        side_key(e, "from"), side_key(e, "to"))
            merged = False
            # cross-endpoint merging applies to funding-STOCK families only; event-scoped
            # flow cells (E10 settlements, E39 taxes, E26 futures, E33 margin) are often
            # reported at different granularity by the two endpoints (single tranche vs
            # aggregate) and must never be conflated (V6 audit remediation #2)
            MERGEABLE = {"E02", "E05", "E06", "E08"}
            for pos in (index.get(base_key, []) if e.get("edge_family") in MERGEABLE else []):
                keep = out[pos]
                if nid in keep["reported_by"]:
                    continue  # same reporter: distinct observation, never merge
                va, vb = fnum(keep.get("stock_value")), fnum(e2.get("stock_value"))
                if va is None or vb is None:
                    continue  # descriptive/null cells stay separate
                da, db = _parse_asof(keep.get("asof")), _parse_asof(e2.get("asof"))
                if da and db and abs((da - db).days) > 45:
                    continue  # different observation windows — keep both vintages
                if max(va, vb) > 2.0 * min(va, vb):
                    # >2x apart = different observables at different scope (e.g. one
                    # endpoint's all-counterparty aggregate vs the other's specific
                    # sub-cell), not a same-cell disagreement — keep both (V3-class
                    # scope-mismatch guard)
                    continue
                out[pos] = merge(keep, e2, nid, base_key)
                merged = True
                break
            if not merged:
                index.setdefault(base_key, []).append(len(out))
                out.append(e2)
    return out


# --------------------------------------------------------------------------- conservation

def find_field(nodes, nid, pattern, prefer_asof=None):
    """First ledger value whose field matches regex; prefer entries at prefer_asof."""
    hits = []
    for e in nodes.get(nid, {}).get("ledger", []):
        if re.search(pattern, e.get("field", ""), re.I):
            v = fnum(e.get("value"))
            if v is not None:
                hits.append((e.get("asof", ""), v, e))
    if not hits:
        return None, None
    if prefer_asof:
        for a, v, e in hits:
            if a == prefer_asof:
                return v, e
    return hits[0][1], hits[0][2]


def dist_partition(nodes, nid, dim_pattern, name_pattern):
    for d in nodes.get(nid, {}).get("dist", []):
        if re.search(dim_pattern, str(d.get("dimension", "")), re.I):
            for p in d.get("partitions", []):
                if re.search(name_pattern, str(p.get("name", "")), re.I):
                    return fnum(p.get("value"))
    return None


def conservation(nodes, edges, fred):
    res = {}

    # --- repo cash: three-way reconciliation around the dealer complex ---
    dealer_gross, _ = find_field(nodes, "N31", r"gross_repo_securities_out_all_collateral",
                                 prefer_asof="2019-09-11")
    dealer_reverse, _ = find_field(nodes, "N31", r"gross_reverse_repo_securities_in",
                                   prefer_asof="2019-09-11")
    mmf_repo, _ = find_field(nodes, "N17", r"^repo_total_aug31$")
    gse, _ = find_field(nodes, "N16", r"combined_money_market_placement_interpolated")
    if gse is None:
        gse, _ = find_field(nodes, "N16", r"combined_money_market_placement")
    ambient_decomp, _ = find_field(nodes, "STUB-AMBIENT", r"ambient_total_decomposition")
    gcf = dist_partition(nodes, "MH-REPO", r"^segment$", r"^GCF$")
    dvp = dist_partition(nodes, "MH-REPO", r"^segment$", r"FICC_DVP")
    sponsored, _ = find_field(nodes, "N17", r"ficc_sponsored_repo_counterparty_aug31")

    known = [v for v in (mmf_repo, gse, ambient_decomp) if v is not None]
    supply_known = sum(known) if len(known) == 3 else None
    implied_netting = (dealer_gross - supply_known) if (dealer_gross and supply_known) else None
    interdealer_proxy = (gcf or 0) + (dvp or 0)
    gap = (implied_netting - interdealer_proxy) if (implied_netting is not None and interdealer_proxy) else None
    residual_as_built = (dealer_gross - interdealer_proxy - (mmf_repo or 0) - (gse or 0)) \
        if (dealer_gross and interdealer_proxy) else None
    # V4 red-team correction: sponsored repo is a sub-channel of FICC DVP (MH-REPO §1.3) AND
    # sits inside the MMF supply figure (line_matrix: 1,293 = triparty 1,088.2 + sponsored
    # 204.8) — the as-built formula subtracts it twice. Correcting either way adds it back.
    residual_sponsored_corrected = (round(residual_as_built + sponsored, 1)
                                    if (residual_as_built is not None and sponsored) else None)
    # month-end Fed ON RRP inside the MMF repo figure (not dealer-facing)
    rrp_aug30 = None
    try:
        with open(os.path.join(PRIMARY, "fred", "RRPONTSYD.csv"), encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("2019-08-30"):
                    rrp_aug30 = float(line.strip().split(",")[1])
    except (OSError, ValueError):
        pass

    res["repo_cash"] = {
        "formula": ("Three-way reconciliation (bases labeled; see DECISIONS.md D9/D12): "
                    "(1) dealer external funding need = FR2004 gross repo (stock, 9/11) minus "
                    "interdealer volumes (GCF 2018 ADV + FICC DVP daily activity — flow basis); "
                    "(2) external suppliers = MMF (N-MFP/Crane 8/31 stock) + GSE (10-Q "
                    "interpolated) + AMBIENT (residual per handoff, bracket [200,500]); "
                    "(3) STUB-AMBIENT's independent Z.1 decomposition cross-checks the residual. "
                    "N21's borrowing sits inside dealer gross reverse-repo (intermediated) and "
                    "is NOT added to demand; the Fed foreign repo pool is cash AT the Fed, "
                    "excluded; Fed repo ops were zero pre-9/17 (verified)."),
        "dealer_gross_repo_stock_usd_bn_20190911": dealer_gross,
        "dealer_gross_reverse_repo_stock_usd_bn_20190911": dealer_reverse,
        "dealer_net_financing_usd_bn": (round(dealer_gross - dealer_reverse, 1)
                                        if dealer_gross and dealer_reverse else None),
        "interdealer_proxy_flow_usd_bn": {"GCF_adv_2018": gcf, "FICC_DVP_daily": dvp,
                                          "total": interdealer_proxy,
                                          "memo_sponsored_inside_DVP": sponsored},
        "supply_mmf_usd_bn_aug31": mmf_repo,
        "supply_gse_usd_bn_t0interp": gse,
        "ambient_residual_sensitivity_usd_bn": {
            "as_built": (round(residual_as_built, 1) if residual_as_built is not None else None),
            "sponsored_double_subtraction_corrected": residual_sponsored_corrected,
            "as_built_plus_fed_rrp_adjustment": (round(residual_as_built + rrp_aug30, 1)
                                                 if (residual_as_built is not None and rrp_aug30)
                                                 else None),
            "gcf_2019_vintage_adjustment_range": "+25 to +65 (GCF shrank through 2019; stale "
                                                  "2018 ADV overstates the subtraction)",
        },
        "ambient_bracket_usd_bn": [200, 500],
        "bracket_test": {
            "as_built_in_bracket": (None if residual_as_built is None
                                    else bool(200 <= residual_as_built <= 500)),
            "sponsored_corrected_in_bracket": (None if residual_sponsored_corrected is None
                                               else bool(200 <= residual_sponsored_corrected <= 500)),
            "independent_decomposition_in_own_prior_300_400": (
                None if ambient_decomp is None else bool(300 <= ambient_decomp <= 400)),
        },
        "ambient_independent_decomposition_usd_bn": ambient_decomp,
        "implied_total_netting_usd_bn": (round(implied_netting, 1)
                                         if implied_netting is not None else None),
        "netting_gap_vs_sourced_proxies_usd_bn": (round(gap, 1) if gap is not None else None),
        "order_consistent_range_usd_bn": [350, 640],
        "status": ("UNRESOLVED-INPUTS" if residual_as_built is None else
                   "ORDER-CONSISTENT (range ~350-640) — point estimate NOT robust; "
                   "see caveats (V4 red-team, DECISIONS.md D12)"),
        "caveats": ("Bases are mixed: FR2004/N-MFP are stocks; GCF (2018 ADV 134.1) and FICC "
                    "DVP (700) are flow/activity proxies. The DVP proxy is contaminated: per "
                    "MH-REPO, sponsored repo is a SUB-CHANNEL of DVP, and line_matrix splits "
                    "the 1,293 MMF supply into triparty 1,088.2 + sponsored 204.8 — so the "
                    "204.8 sponsored MMF leg is subtracted twice (once inside DVP-700, once "
                    "inside MMF-1,293) from a 2,636.37 minuend that holds it only once. "
                    "Correcting this either way (interdealer = 134.1 + (700-204.8) = 629.3, or "
                    "add back only triparty 1,088.2) raises the residual to 640.1, OUTSIDE the "
                    "[200,500] bracket; the as-built 435.3 holds only under the netting "
                    "convention that leaves sponsored in both terms. Two smaller items push the "
                    "same direction: the MMF stock includes ~8-12 of month-end Fed ON RRP "
                    "(8/30 takeup 12.089, not dealer-facing) and GCF's stale 2018 ADV "
                    "overstates 2019 interdealer by ~25-65. Pulling the other way, "
                    "STUB-AMBIENT's independent Z.1 decomposition (346.7) is 88.6 BELOW the "
                    "as-built residual, implying the interdealer proxy (834) is simultaneously "
                    "undersized versus true FICC DVP outstanding. Treat the residual as "
                    "order-consistent across ~350-640 depending on sponsored-netting / "
                    "GCF-vintage / Fed-RRP treatment — NOT a pinned point. The weakest link is "
                    "the DVP-vs-sponsored volume split, unresolvable pre-2022 (FR2004 segment "
                    "split starts Jan 2022; OFR confirms no Sept-2019 uncleared-bilateral "
                    "data). Fed-funds and reserves closures are unaffected."),
    }

    # --- fed funds ---
    ff_vol = None
    rt = jload(os.path.join(PRIMARY, "rate_tables.json"))
    for r in rt["effr_daily"]:
        if r["date"] == T0:
            ff_vol = r.get("volume_usd_bn")
    fhlb_share, _ = find_field(nodes, "N15", r"fed_funds_market_share_pct")
    fhlb_stock, _ = find_field(nodes, "N15", r"fed_funds_sold_q2_2019")
    fbo_borrow, _ = find_field(nodes, "N12", r"implied_fbo_fed_funds_borrowing_volume")
    implied_fhlb = round(ff_vol * (fhlb_share or 90) / 100.0, 1) if ff_vol else None
    res["fed_funds"] = {
        "formula": ("EFFR-eligible volume (NY Fed, t0 = 53bn/day, flow) vs implied FHLB lending "
                    "(share x volume) vs FHLB balance-sheet fed-funds-sold stock (Q2, includes "
                    "term - must be >= overnight flow) vs N12's implied FBO borrowing."),
        "effr_volume_t0_usd_bn": ff_vol,
        "fhlb_share_pct": fhlb_share,
        "implied_fhlb_lending_usd_bn": implied_fhlb,
        "fhlb_fed_funds_sold_stock_q2_usd_bn": fhlb_stock,
        "fbo_implied_borrowing_usd_bn": fbo_borrow,
        "consistency": {
            "fhlb_stock_covers_implied_flow": (None if (fhlb_stock is None or implied_fhlb is None)
                                               else bool(fhlb_stock >= implied_fhlb)),
            "fbo_share_of_volume": (round(fbo_borrow / ff_vol, 3)
                                    if (fbo_borrow and ff_vol) else None),
        },
        "input_selection_caveat": (
            "t0 volume (53) is the pre-crisis local minimum; Sept-2019 mean is ~66 (range "
            "46-89). The stock>=flow coverage check passes with the Q2 FHLB stock (74.8) and "
            "t0 volume, but with Sept-mean volume (implied FHLB ~59.5) against the Q3 stock "
            "(55.9) it would marginally fail — the FHLB fed-funds book was shrinking through "
            "Q3 while term/overnight composition is unobserved. The FHLB->FBO arbitrage story "
            "itself is robust (V4 red-team)."),
        "status": ("OK" if (ff_vol and fhlb_stock and implied_fhlb
                            and fhlb_stock >= implied_fhlb
                            and fbo_borrow and 0.5 <= fbo_borrow / ff_vol <= 1.0)
                   else "REVIEW"),
    }

    # --- reserves (H.4.1 identity, Wed 9/11) ---
    f = fred
    def gv(sid):
        return fred_val(f, sid, "2019-09-11")
    walcl = gv("WALCL")               # USD_mn
    resv = gv("WRBWFRBL")             # USD_mn
    cur = gv("WCURCIR")               # USD_mn
    tga = gv("WTREGEN")               # USD_mn
    frp = gv("WLRRAFOIAL")            # USD_mn
    other = None
    if None not in (walcl, resv, cur, tga, frp):
        other = (walcl - resv - cur - tga - frp) / 1000.0
    cur = round(cur / 1000.0, 1) if cur is not None else None
    tga = round(tga / 1000.0, 1) if tga is not None else None
    res["reserves"] = {
        "formula": ("H.4.1 Wed 2019-09-11: total assets = reserves + currency + TGA + "
                    "foreign repo pool + OTHER (ON RRP w/ others, other deposits, capital, misc). "
                    "OTHER is the computed residual — sanity band [50, 250] USD_bn."),
        "fed_total_assets_usd_bn": round(walcl / 1000.0, 1) if walcl else None,
        "reserves_usd_bn": round(resv / 1000.0, 1) if resv else None,
        "currency_usd_bn": cur, "tga_usd_bn": tga,
        "foreign_repo_pool_usd_bn": round(frp / 1000.0, 1) if frp else None,
        "other_residual_usd_bn": round(other, 1) if other is not None else None,
        "definition_note": ("WCURCIR is currency in circulation (includes ~$40bn Treasury coin "
                            "that is not a Fed liability); using Federal Reserve notes "
                            "outstanding instead yields other ~109, closer to the true "
                            "composition (capital ~39 + other deposits incl. GSE/DFMU/foreign "
                            "~40-60 + ON-RRP-others + deferred items). Both variants sit "
                            "inside [50,250] (V4 red-team)."),
        "status": ("OK" if other is not None and 50 <= other <= 250 else "REVIEW"),
    }
    return res


# --------------------------------------------------------------------------- line matrix

def line_matrix(nodes):
    n17 = nodes.get("N17", {})
    aug31, sep30 = [], []
    for e in n17.get("edges", []):
        if e.get("edge_family") != "E06":
            continue
        cell = {"from": e.get("from_class"), "to_dealer": e.get("to_class"),
                "segment": e.get("segment"), "stock_usd_bn": fnum(e.get("stock_value")),
                "tier": e.get("tier"), "sources": e.get("sources", []), "notes": e.get("notes", "")}
        asof = e.get("asof") or ""
        if asof.startswith("2019-08"):
            aug31.append(cell)
        elif asof.startswith("2019-09-3") or asof.startswith("2019-10"):
            sep30.append(cell)
    return {
        "aug31_realized": aug31,
        "headroom_note": ("Line caps for simulation = Aug-31 realized exposure x headroom_mult "
                          "(dial: default 1.5, bounds [1.1, 2.5], per handoff §6.5). Realized "
                          "month-end usage is tier-1 from N-MFP; the headroom above it is tier-3 "
                          "judgment — 2a-7 counterparty diversification and board-approved line "
                          "policies imply caps somewhat above normal usage."),
        "sep30_realized_for_validation": sep30,
        "sep30_warning": ("Sep-30 matrix is POST-EVENT data retained for validation only; the "
                          "handoff's hindsight firewall requires keeping it out of anything "
                          "agents can see before 2019-09-30."),
    }


# --------------------------------------------------------------------------- assemble

def build(run_dir=None):
    problems, conflicts, open_qs = [], [], []
    run_dir = run_dir or latest_run_dir()
    nodes, missing = load_nodes(run_dir, problems)
    print(f"run dir: {run_dir}\nnodes loaded: {len(nodes)}/18; missing: {missing or 'none'}")

    normalize_entries(nodes, problems, open_qs)
    repair_citations(nodes, conflicts)
    apply_v2_reconciliations(nodes, conflicts)
    apply_vintage_redactions(nodes, conflicts)
    inject_central(nodes, conflicts)
    fred = jload(os.path.join(PRIMARY, "fred_series.json"))
    rates = jload(os.path.join(PRIMARY, "rate_tables.json"))

    edges = dedupe_edges(nodes, conflicts)
    tape_index = [e for e in edges if e.get("edge_family") == "E38"]
    edges_fin = [e for e in edges if e.get("edge_family") != "E38"]
    cons = conservation(nodes, edges_fin, fred)
    lm = line_matrix(nodes)

    # node conflicts/open questions roll up
    for nid, st in nodes.items():
        for c in st.get("conflicts", []):
            conflicts.append({"where": f"{nid} (researcher-reported)", "detail": c,
                              "resolution": ("researcher-logged prose (values and sources "
                                             "inline in detail); carried unresolved unless a "
                                             "central pull or build adjudication supersedes it "
                                             "elsewhere in this list")})
        for q in st.get("open_questions", []):
            open_qs.append({"node": nid, "question": q})
    # build-mechanics notes (canonicalization etc.) are meta, not data holes
    note_counts = {}
    for p in problems:
        note_counts[p] = note_counts.get(p, 0) + 1
    build_notes = [f"{p}" + (f" (x{n})" if n > 1 else "") for p, n in sorted(note_counts.items())]

    # QA spot-check corpus (auto: central pulls vs brief anchors)
    def rate_of(tbl, date, key="rate_pct"):
        for r in rates[tbl]:
            if r["date"] == date:
                return r.get(key)
        return None
    spot = [
        {"check": "SOFR 2019-09-17 print", "claimed": 5.25, "verified": rate_of("sofr_daily", "2019-09-17"),
         "source": "NY Fed API", "pass": rate_of("sofr_daily", "2019-09-17") == 5.25},
        {"check": "SOFR p99 2019-09-17", "claimed": 9.0, "verified": rate_of("sofr_daily", "2019-09-17", "p99"),
         "source": "NY Fed API", "pass": rate_of("sofr_daily", "2019-09-17", "p99") == 9.0},
        {"check": "SOFR 2019-09-16", "claimed": 2.43, "verified": rate_of("sofr_daily", "2019-09-16"),
         "source": "NY Fed API", "pass": rate_of("sofr_daily", "2019-09-16") == 2.43},
        {"check": "EFFR 2019-09-17 breach", "claimed": 2.30, "verified": rate_of("effr_daily", "2019-09-17"),
         "source": "NY Fed API", "pass": abs((rate_of("effr_daily", "2019-09-17") or 0) - 2.30) < 1e-9},
        {"check": "Fed repo op 9/17 accepted USD_bn", "claimed": 53.15,
         "verified": None, "source": "NY Fed RP results API", "pass": None},
        {"check": "Reserves Wed 9/18 USD_bn", "claimed": "~1390 (brief: trough ~1.39T)",
         "verified": fred_val(fred, "WRBWFRBL", "2019-09-18"),
         "source": "FRED WRBWFRBL", "pass": None},
    ]
    ops = jload(os.path.join(PRIMARY, "nyfed_repo_ops.json"))["operations"]
    for o in ops:
        if o.get("operationDate") == "2019-09-17" and o.get("operationType") == "Repo":
            v = (fnum(o.get("totalAmtAccepted")) or 0) / 1e9
            spot[4]["verified"] = v
            spot[4]["pass"] = abs(v - 53.15) < 0.01
    rv = fred_val(fred, "WRBWFRBL", "2019-09-18")
    spot[5]["verified"] = round(rv / 1000.0, 3) if rv is not None else None  # USD_bn (V3 fix)
    spot[5]["pass"] = (rv is not None and abs(rv - 1_390_000) < 20_000)
    # The orchestrator spot-check table (qa_checks.py) SUPERSEDES the auto-anchors —
    # all six facts are covered there with proper node attribution and units (V3 audit).
    qa_path = os.path.join(PRIMARY, "qa_spot_checks.json")
    if os.path.exists(qa_path):
        spot = jload(qa_path)

    coverage = {}
    for nid, st in nodes.items():
        tiers = {}
        for section in ("ledger", "edges"):
            for e in st.get(section, []):
                t = f"tier{e.get('tier', '?')}"
                tiers[t] = tiers.get(t, 0) + 1
        coverage[nid] = {
            "ledger_fields": len(st.get("ledger", [])),
            "dist_blocks": len(st.get("dist", [])),
            "edges_reported": len(st.get("edges", [])),
            "charter_words": len(str(st.get("charter_md", "")).split()),
            "outlook_words": len(str(st.get("outlook_md", "")).split()),
            "open_questions": len(st.get("open_questions", [])),
            "tier_distribution": dict(sorted(tiers.items())),
        }

    readme = build_readme(coverage, cons, missing)

    pack = {
        "meta": {
            "schema_version": "sept2019-statepack-v1",
            "t0": T0, "window_end": WINDOW_END,
            "build_timestamp": now_utc(),
            "population_run_ids": [os.path.basename(run_dir)],
            "executor_note": ("Population executed in-session by Claude Code research subagents "
                              "(no ANTHROPIC_API_KEY in env — see DECISIONS.md D3); central "
                              "primary pulls by statepack/fetch_primary.py."),
            "readme_md": readme,
            "coverage": coverage,
            "build_notes": build_notes,
        },
        "nodes": {nid: {
            "node_name": st.get("node_name"),
            **({"vintage_redactions": st["vintage_redactions"]}
               if st.get("vintage_redactions") else {}),
            "ledger": st.get("ledger", []),
            "dist": st.get("dist", []),
            "charter_md": st.get("charter_md", ""),
            "outlook_md": st.get("outlook_md", ""),
            "relationship_memos": st.get("relationship_memos", []),
            "intraday_clock": st.get("intraday_clock", []),
            "validation_anchors": st.get("validation_anchors", []),
            "open_questions": st.get("open_questions", []),
        } for nid, st in nodes.items()},
        "edges": edges_fin,
        "line_matrix": lm,
        "rate_tables": {k: rates[k] for k in ("sofr_daily", "effr_daily", "bgcr_tgcr_daily", "obfr_daily")}
                        | {"meta": rates["meta"]},
        "tape_index": tape_index,
        "conflicts": conflicts,
        "open_questions_rollup": open_qs,
        "qa": {"spot_checks": spot, "conservation_residuals": cons},
    }

    os.makedirs(OUT_NODES, exist_ok=True)
    for nid, st in nodes.items():
        with open(os.path.join(OUT_NODES, f"{nid}.json"), "w", encoding="utf-8") as f:
            json.dump(st, f, indent=1, ensure_ascii=False)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(pack, f, indent=1, ensure_ascii=False)

    # conflicts.md mirror
    with open(os.path.join(HERE, "conflicts.md"), "w", encoding="utf-8") as f:
        f.write("# conflicts.md — full log (mirrored in t0_state_pack.json .conflicts)\n\n")
        for c in conflicts:
            f.write(f"- **{c.get('where', '?')}**: " + json.dumps(
                {k: v for k, v in c.items() if k != "where"}, default=str) + "\n")

    validate(pack)
    return pack


def build_readme(coverage, cons, missing):
    lines = [
        "# t0 State Pack — September 2019 Repo Crisis (t0 = 2019-09-13)",
        "",
        "Single-file deliverable per the 2026-07-13 scope amendments: the populated,",
        "reconciled, tiered, sourced node-and-edge state for the Sept-2019 repo-crisis",
        "module of the US financial-system simulation. Phases 3-7 (engine, agents,",
        "calibration, validation) were cancelled; this file is the terminal artifact.",
        "",
        "## Schema",
        "- `meta` — build metadata, this README, per-node coverage + tier distribution.",
        "- `nodes.<ID>` — per-node state: `ledger[]` (field/value/units/asof/tier/",
        "  retrospective/sources/notes; some entries carry `daily_series`), `dist[]`",
        "  (partition vectors), `charter_md`, `outlook_md` (vintage-disciplined: only",
        "  what was knowable 2019-09-13), `relationship_memos[]`, `intraday_clock[]`,",
        "  `validation_anchors[]`, `open_questions[]`.",
        "- `edges[]` — GLOBAL deduped edge cells: edge_family (E02 reserves, E04",
        "  facilities, E05 fed funds, E06 repo, E08 FHLB advances, E10 UST, E23 fund",
        "  shares, E26 futures, E33 margin), segment (triparty|GCF|FICC_DVP|sponsored|",
        "  sponsored_DVP|uncleared_bilateral|fed_funds), canonical from/to classes,",
        "  stock_value (USD_bn), terms, asof, tier, sources, reported_by;",
        "  resolution_note appears only on genuinely cross-endpoint-deduped cells.",
        "  Intentional additions beyond the amendment's shorthand: meta.executor_note,",
        "  meta.build_notes, rate_tables.obfr_daily, rate_tables.meta,",
        "  line_matrix.sep30_warning.",
        "- `line_matrix` — MMF-complex -> dealer repo exposures: `aug31_realized` (the",
        "  simulation's line-cap base), `sep30_realized_for_validation` (POST-EVENT —",
        "  keep behind the hindsight firewall).",
        "- `rate_tables` — NY Fed official daily series 2019-09-03..2019-10-11 with",
        "  volume-weighted percentiles and volumes: `sofr_daily`, `effr_daily`,",
        "  `bgcr_tgcr_daily`, `obfr_daily`. These are MH-REPO / MH-FF market state AND",
        "  the grading key. Rates publish next business day (~8am secured / ~9am",
        "  unsecured) — vintage matters.",
        "- `tape_index[]` — the E38 document catalog (dated stubs with citations; no",
        "  full text, per amendment).",
        "- `conflicts[]` — every dedupe/cross-check disagreement with both values, both",
        "  sources, and the resolution.",
        "- `open_questions_rollup[]` — every hole, with the node that reported it.",
        "- `qa` — spot-check table + conservation residuals (repo_cash, fed_funds,",
        "  reserves).",
        "",
        "## Consumption notes",
        "- Some nodes repeat a ledger `field` name at different `asof` dates (Q2/Q3",
        "  brackets, daily series) — always key on **(field, asof)**, never field alone.",
        "  A few aggregates use a labeled period instead of a date (e.g. N21's",
        "  `multi_year_avg`) — documented exception, not an error.",
        "- Post-t0 meta-references identified by the vintage audit are surgically",
        "  removed from `outlook_md`/`charter_md` at build time and recorded verbatim",
        "  per-node under `vintage_redactions`; a node without that key had no",
        "  redactions applied.",
        "- `conflicts[]` has two shapes: build-level adjudications carry structured",
        "  value/source/resolution fields; researcher-reported entries are prose",
        "  (`detail`) with values and sources inline — a limit of the upstream",
        "  population schema, by design.",
        "- Stock vs flow bases are labeled in notes wherever both exist (FR2004 stocks",
        "  vs GCF/DVP daily activity; tri-party collateral stock vs daily UST activity).",
        "",
        "## Tier legend",
        "1 = read directly off an authoritative primary source; 2 = triangulated to",
        "first digit; 3 = order-of-magnitude / residual inference (arithmetic shown in",
        "notes); 4 = judgment parameter (reasoning stated). `retrospective: true` means",
        "the SOURCE postdates the window — allowed for ledger reconstruction, forbidden",
        "inside outlook_md beliefs.",
        "",
        "## Provenance",
        "Population: 18 research jobs executed in-session by Claude Code subagents",
        "(same contract as population/populate_sept2019_nodes.py; no ANTHROPIC_API_KEY",
        "was available — DECISIONS.md D3). Central tier-1 pulls: statepack/",
        "fetch_primary.py (NY Fed markets API, FRED, Treasury FiscalData,",
        "TreasuryDirect). Reconciliation: statepack/build.py (edge dedupe rule and",
        "source hierarchy per handoff §6).",
        "",
    ]
    if missing:
        lines.append(f"## KNOWN GAPS: population missing for {missing}")
    lines.append("## Coverage snapshot")
    for nid, c in coverage.items():
        lines.append(f"- {nid}: {c['ledger_fields']} ledger / {c['edges_reported']} edges / "
                     f"charter {c['charter_words']}w / tiers {c['tier_distribution']}")
    lines.append("")
    lines.append("## Conservation status")
    for k, v in cons.items():
        lines.append(f"- {k}: {v.get('status')}")
    return "\n".join(lines)


def validate(pack=None):
    if pack is None:
        pack = jload(OUT_JSON)
    size = os.path.getsize(OUT_JSON)
    print(f"\n=== t0_state_pack.json: {size:,} bytes ===")
    print(f"nodes: {len(pack['nodes'])}")
    print(f"edges (global, deduped, ex-tape): {len(pack['edges'])}")
    print(f"tape_index entries: {len(pack['tape_index'])}")
    print(f"rate_tables: " + ", ".join(f"{k}={len(v)}" for k, v in pack["rate_tables"].items()
                                       if isinstance(v, list)))
    print(f"line_matrix: aug31={len(pack['line_matrix']['aug31_realized'])} cells, "
          f"sep30={len(pack['line_matrix']['sep30_realized_for_validation'])} cells")
    print(f"conflicts: {len(pack['conflicts'])}")
    print(f"open_questions_rollup: {len(pack['open_questions_rollup'])}")
    print(f"qa spot_checks: {len(pack['qa']['spot_checks'])}")
    for k, v in pack["qa"]["conservation_residuals"].items():
        print(f"conservation.{k}: {v.get('status')}")
    return True


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", default=None)
    ap.add_argument("--validate-only", action="store_true")
    a = ap.parse_args()
    if a.validate_only:
        validate()
    else:
        build(a.run_dir)
