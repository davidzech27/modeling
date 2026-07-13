#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
populate_sept2019_nodes.py
==========================
Populate node state + edges for the September 2019 repo-crisis module by running
Claude (Anthropic API, server-side web_search + web_fetch tools) once per node,
with custom research instructions per node.

Usage
-----
  export ANTHROPIC_API_KEY=sk-ant-...
  pip install anthropic

  python populate_sept2019_nodes.py --list
  python populate_sept2019_nodes.py --node N17
  python populate_sept2019_nodes.py --node N10 --node N31
  python populate_sept2019_nodes.py --all
  python populate_sept2019_nodes.py --node N11 --dry-run     # print prompt, no API call

Outputs (per run, per node)
---------------------------
  runs/<UTC-stamp>/<NODE>/state.json   <- parsed structured state pack (the thing to feed back)
  runs/<UTC-stamp>/<NODE>/report.md    <- human-readable report incl. charter/outlook markdown
  runs/<UTC-stamp>/<NODE>/raw.json     <- full raw API response(s) incl. citations
  runs/<UTC-stamp>/manifest.json       <- run metadata + per-node status

Workflow: run all nodes, then hand back the state.json files (and reports) for the
cleanup/reconciliation pass (dedupe edge cells reported from both endpoints, resolve
conflicts, enforce conservation, assemble the t0 state pack).

Notes
-----
- Web search is billed per search (see Anthropic pricing) in addition to tokens;
  defaults below run ~10-16 searches per node.
- Tool types verified against Claude Platform docs:
  web_search_20250305 (params: max_uses, allowed_domains, blocked_domains),
  web_fetch_20250910 (params: max_uses, citations). Long tool-using turns may return
  stop_reason == "pause_turn"; the loop below continues them.
"""

import argparse
import datetime as dt
import json
import os
import re
import sys
import time

# ----------------------------------------------------------------------------
# Module constants
# ----------------------------------------------------------------------------

T0 = "1919-09-13"  # overwritten below; kept as a tripwire against accidental edits
T0 = "2019-09-13"          # Friday. Ledger "as of" target (or nearest reporting date).
WINDOW_END = "2019-10-11"  # Fed bill-purchase announcement = module endpoint.
STRESS_DAYS = "2019-09-16 .. 2019-09-20 (peak 09-17), quarter-end echo 2019-09-30"

DEFAULT_MODEL = "claude-sonnet-5"
DEFAULT_MAX_TOKENS = 16000
DEFAULT_MAX_SEARCHES = 14
DEFAULT_MAX_FETCHES = 10
PAUSE_TURN_CAP = 8
RETRIES = 3

# Domains we expect most primary sources to live on (advisory, not enforced,
# unless --restrict-domains is passed).
PRIMARY_DOMAINS = [
    "federalreserve.gov", "newyorkfed.org", "fred.stlouisfed.org", "alfred.stlouisfed.org",
    "fiscaldata.treasury.gov", "treasurydirect.gov", "home.treasury.gov",
    "sec.gov", "ffiec.gov", "cftc.gov", "dtcc.com", "fhlb-of.com", "ofr.treasury.gov",
    "financialresearch.gov", "ici.org", "bis.org", "imf.org", "stlouisfed.org",
]

# ----------------------------------------------------------------------------
# Shared output contract (embedded in the system prompt verbatim)
# ----------------------------------------------------------------------------

OUTPUT_CONTRACT = """
Return your final answer as ONE fenced ```json code block (the LAST thing in your
message), containing a single object with EXACTLY these top-level keys:

{
  "schema_version": "sept2019-v1",
  "node_id": "...",
  "node_name": "...",
  "asof_target": "2019-09-13",
  "ledger": [
    {"field": "snake_case_name", "value": <number or string or null>, "units": "USD_bn|percent|count|date|text",
     "asof": "YYYY-MM-DD", "tier": 1|2|3|4, "retrospective": true|false,
     "sources": ["url", ...], "notes": "how obtained / interpolation / caveats"}
  ],
  "dist": [
    {"dimension": "e.g. bank_tier | fund_type | dealer_type",
     "partitions": [{"name": "...", "value": <number|null>, "units": "...", "notes": "..."}],
     "tier": 1|2|3|4, "sources": ["url", ...]}
  ],
  "edges": [
    {"edge_family": "E02|E04|E05|E06|E08|E10|E26|E33|E38|OTHER",
     "segment": "e.g. triparty|GCF|FICC_DVP|sponsored|uncleared_bilateral|fed_funds|null",
     "from_class": "...", "to_class": "...",
     "stock_value": <number|null>, "units": "USD_bn",
     "terms": {"rate_pct": <number|null>, "haircut_pct": <number|null>, "tenor": "ON|term|null"},
     "asof": "YYYY-MM-DD", "tier": 1|2|3|4, "sources": ["url", ...], "notes": "..."}
  ],
  "charter_md": "markdown: identity, mandate, hard constraints (as a table), behavioral priors, scar tissue, decision style. Beliefs stated here must have been knowable by 2019-09-13; if a retrospective source informed a parameter, say so in a 'calibration notes' subsection.",
  "outlook_md": "markdown: this node's outlook AS OF 2019-09-13 ONLY - what it expected for rates, funding, the Sept 16 tax/settlement day, quarter-end. Cite contemporaneous evidence (pre-9/13 commentary, surveys, futures pricing). NO hindsight.",
  "relationship_memos": [
    {"counterparty": "node or class id", "memo_md": "terms history / line posture / trust, as knowable at t0"}
  ],
  "intraday_clock": [
    {"time_et": "HH:MM", "event": "recurring daily event relevant to this node (funding windows, cutoffs, publication times)"}
  ],
  "validation_anchors": [
    {"metric": "...", "expected": "...", "date": "YYYY-MM-DD", "sources": ["url"]}
  ],
  "open_questions": ["things you could not pin down, with what you tried"],
  "conflicts": ["places where sources disagreed, with both values and both sources"],
  "sources_master": [{"title": "...", "url": "...", "publisher": "...", "used_for": "..."}]
}

Rules for the JSON:
- Every ledger/edge entry needs >=1 source URL. If you cannot source a value, set value null,
  tier 4, and add an open_questions entry. NEVER invent a number.
- USD in billions (USD_bn). Rates in percent (2.43 not 0.0243).
- "retrospective": true when the SOURCE postdates the window (post-mortems, released FOMC
  transcripts, later Fed studies). Retrospective sources are ALLOWED for ledger values and
  charter calibration, FORBIDDEN as content of outlook_md beliefs.
- tier: 1 = read directly off an authoritative primary source; 2 = triangulated to first digit;
  3 = order-of-magnitude / residual inference; 4 = judgment parameter (state your reasoning).
- Edges: report every cell where THIS node is an endpoint, even if another node's run will
  report the same cell from the other side (we reconcile downstream).
"""

SYSTEM_PROMPT = (
    "You are a financial-history research agent populating the initial state pack for an "
    "agent-based simulation of the September 2019 US repo market crisis.\n\n"
    "CONTEXT. t0 = " + T0 + " (Friday). The simulation window runs through " + WINDOW_END + ". "
    "Stress days: " + STRESS_DAYS + ". The model is class-granular: one node per firm class "
    "(e.g., 'primary dealers', 'government MMFs'), with within-class heterogeneity carried as "
    "distribution data (DIST), never as sub-agents. Mechanism being modeled: the Sept 16 "
    "corporate-tax drain (~deposits/MMF balances -> TGA) plus ~$54B net Treasury coupon "
    "settlement hitting a system with reserves ~$1.4T concentrated at a few banks with internal "
    "liquidity floors, record dealer UST inventories, rate-inelastic hedge-fund basis rolls, "
    "no standing repo facility, and next-day-8am rate publication -> SOFR 2.43% -> 5.25% "
    "(P99 ~9%, bilateral prints ~10%), EFFR ceiling breach at 2.30%, Fed ad-hoc repo ops from "
    "Sept 17, bill purchases announced Oct 11.\n\n"
    "YOUR JOB (this call): research and populate ONE node's state pack from public internet "
    "sources, per the node instructions in the user message.\n\n"
    "METHOD.\n"
    "- Use web_search to locate sources and web_fetch to read primary pages/documents. Prefer "
    "primary/official sources: Federal Reserve H.4.1 and statistical releases, NY Fed (reference "
    "rates incl. percentiles, primary dealer statistics FR 2004, tri-party repo statistics, "
    "operation results, Desk reports), FRED/ALFRED (use vintage data where revisions matter), "
    "Treasury FiscalData (Daily Treasury Statement) and TreasuryDirect (auction results, MSPD), "
    "SEC EDGAR (N-MFP, 10-Q, FOCUS), OFR (incl. the MMF Monitor for fund->dealer repo exposure), "
    "FFIEC CDR (Call Reports), CFTC Traders in Financial Futures, DTCC (GCF/sponsored volumes, "
    "CPMI-IOSCO disclosures), FHLB Office of Finance, ICI weekly flows, and the now-public 2019 "
    "FOMC transcripts and Dodd-Frank transaction-level disclosures for this period. Academic/"
    "official post-mortems (Fed notes, BIS, OFR papers on Sept 2019) are good for triangulation - "
    "mark them retrospective.\n"
    "- Values should be as of " + T0 + " or the nearest reporting date (state which, in 'asof'); "
    "weekly series: use the Wed 2019-09-11 or 2019-09-18 observation and say so; quarterly "
    "(Call Reports): use 2019-06-30 and 2019-09-30 to bracket, note the interpolation.\n"
    "- VINTAGE DISCIPLINE: outlook_md and any 'beliefs' content must be limited to what was "
    "knowable by " + T0 + ". Ledger reconstruction MAY use later sources (flag retrospective).\n"
    "- Budget searches: you have a limited number of searches and fetches; plan them. Start from "
    "the highest-value primary source for each field group.\n"
    "- If sources conflict, record both in 'conflicts'. If something is unobtainable, say so in "
    "'open_questions' - a well-documented hole beats a guess.\n\n"
    "OUTPUT CONTRACT.\n" + OUTPUT_CONTRACT
)

# ----------------------------------------------------------------------------
# Node registry: id -> {name, mission, fields, edges, sources, anchors, notes}
# Each string is injected into the user prompt for that node's run.
# ----------------------------------------------------------------------------

NODES = {

"N10": dict(
  name="Federal Reserve (SOMA + Desk + FOMC reaction function)",
  mission="The central bank as one agent with three faces: balance sheet/rate administration, the open-market Desk (operational capacity), and the FOMC reaction function keyed to EFFR-in-band.",
  fields="""
- Ledger: SOMA total, UST holdings (note ~zero bills), MBS holdings; reserve balances; currency in
  circulation; ON RRP outstanding; foreign repo pool balance; TGA (cross-check vs N06). Admin rates at t0:
  target range 2.00-2.25, IOER 2.10, ON RRP offering 2.00, primary credit 2.75.
- Desk state: last repo operation date pre-2019 (2008-era), primary-dealer-only counterparty pipe,
  operational capacity/latency notes; foreign repo pool mechanics.
- Charter: ample-reserves framework (Jan 2019 statement), balance-sheet runoff ended Aug 1 2019,
  the June 2019 FOMC discussion of a standing repo facility (considered, deferred), reaction function =
  keep EFFR within band via IOER tweaks + ops; information set = rates published NEXT morning ~8am,
  Desk market intelligence; SFOS survey priors on banks' 'lowest comfortable level of reserves'.
- Scar tissue: Dec 31 2018 repo spike (attributed then to dealer year-end reporting), 2018-19 EFFR-IOER creep
  and the sequence of IOER 'technical adjustments'.
- Outlook (as of 9/13): 25bp cut expected at the Sept 17-18 FOMC; 'organic' balance-sheet growth 'at some point'.""",
  edges="E02 reserves->banks/FBOs (aggregate + note concentration); E04 facilities: discount window (rate, stigma note, usage ~nil pre-crisis), foreign repo pool (RoW), ON RRP; post-9/17 repo ops as E04 flow tape entries.",
  sources="H.4.1 releases (Sept 5/12/19/26 2019); NY Fed SOMA holdings; FRED/ALFRED: WRESBAL, WALCL, TREAST, WSHOMCB, IOER, RRPONTSYD; Jan 2019 + Mar 2019 FOMC implementation notes; June + Sept 2019 FOMC minutes; the RELEASED 2019 FOMC transcripts (Sept 17-18) - mine them for the Desk briefings and the internal reserve-demand debate (retrospective, gold for charter calibration); SFOS Sept 2019; Dodd-Frank transaction disclosures for the Sept 2019 repo ops (per-dealer takeup).",
  anchors="Reserves ~1.39-1.45T at trough; op results 9/17: $53.15B accepted of $75B offered (with the morning technical difficulty); 9/18: $75B fully subscribed, ~$80B+ bids; IOER cut to 1.80 on 9/18 (30bp 'technical' component); Oct 11 statement: bill purchases $60B/mo + term/overnight ops into 2020.",
  notes="Tier 1 nearly everywhere. Separate clearly: what the Fed KNEW on 9/13 (charter/outlook) vs what transcripts later revealed (calibration notes)."
),

"N06": dict(
  name="US Treasury (cash & debt management)",
  mission="The fiscal drain: TGA rebuild, tax receipts, coupon settlement calendar.",
  fields="""
- TGA balance at t0 and daily path Sept 3 - Oct 11; target/rebuild policy from the Aug 2019 refunding docs
  (post debt-ceiling deal of Aug 2 2019); Sept 16 receipts (corporate + individual estimated taxes, daily
  deposits detail); Sept 16 coupon auction settlement: gross issuance settling, maturing amount, NET new cash
  (~$54B is the commonly cited net) and WHICH auctions (3y/10y/30y from early Sept); bill issuance ramp
  Aug-Oct (net bill supply); upcoming settlement dates in window (Sept 30 quarter-end settlement).""",
  edges="E10 settlement flows Treasury->dealers (auction takedown by bidder class for the settling auctions); E39-lite: tax inflows classes->TGA (daily).",
  sources="Treasury FiscalData API / Daily Treasury Statement (operating cash balance, tax deposit lines, daily); MSPD Sept 2019; TreasuryDirect auction results (early-Sept 3y/10y/30y: sizes, settlement 9/16, bidder allocation); Aug 2019 Quarterly Refunding statement + TBAC materials.",
  anchors="TGA ~$184B around t0 rising toward ~$350B target; 9/16 net coupon settlement ~$54B; 9/16 tax receipts spike visible in DTS deposits.",
  notes="Everything Tier 1 from DTS/TreasuryDirect. Give the daily TGA series 9/3-10/11 as a ledger field (array in notes or one entry per key date: 9/13, 9/16, 9/17, 9/18, 9/30)."
),

"N11": dict(
  name="US commercial banks, DIST 2 tiers (reserve-rich G-SIBs vs the rest)",
  mission="The inelastic marginal reserve supplier. Tier A = the 4-5 reserve-rich G-SIBs (JPM, BAC, WFC, C, +/- GS/BK/STT nuance) holding the marginal reserves behind internal floors; Tier B = everyone else.",
  fields="""
- DIST: per-Tier-A-bank cash-at-Fed / reserve proxies at 2019-06-30 and 2019-09-30 (Call Report / Y-9C
  'balances due from Federal Reserve Banks' or 10-Q interest-earning deposits with banks), to bracket 9/13;
  system total ex-Tier-A for Tier B. JPM specifically: the 2019 decline in its Fed balances (~$150B shed
  earlier in 2019; ~$120B level around the event) and its 10-Q/earnings-call framing.
- Constraint stack per Tier A: LCR levels (~110-120), internal LCLoR concept, intraday liquidity buffers,
  resolution (RLAP) prepositioning, G-SIB surcharge/score management incl. year-end effects, SLR headroom.
- System aggregates: total loans, deposits, HQLA composition split (reserves vs USTs) for the largest banks.
- Charter beliefs: 'reserves are not substitutable intraday'; refusal to arb 5-10% repo below internal floors;
  discount-window stigma ~prohibitive. Scar: post-crisis liquidity supervision, 2018 year-end.
- Outlook 9/13: money-market tightness on tax date expected but 'manageable' (find contemporaneous bank
  commentary if any).""",
  edges="E02 reserves held (per tier); E06 repo lending capacity notes (banks as marginal repo lenders through affiliated dealers); E08 FHLB advances borrowed (Tier B, system total); E04 discount-window capacity (collateral pledged aggregate if findable).",
  sources="FFIEC CDR Call Reports + FR Y-9C (2019-06-30, 2019-09-30) for per-bank cash items; big-4 10-Qs (Q2/Q3 2019); JPM Q3 2019 earnings call transcript (Dimon on reserves - retrospective by ~4 weeks, use for charter); Fed SFOS Sept 2019 aggregates; FR Y-15 2019; post-mortems: Fed FEDS notes / Copeland-Duffie-Yang on reserve concentration (retrospective triangulation for LCLoR ~$700-900B system).",
  anchors="Tier-A combined reserves order ~$400-600B; JPM plateau ~$120B; system LCLoR estimates $700-900B (retrospective).",
  notes="This is the Tier-2 inference centerpiece: triangulate each Tier-A LCLoR (shedding-plateau + SFOS + statements) and DOCUMENT the triangulation per bank in notes. Expect tier=2 with explicit reasoning."
),

"N12": dict(
  name="Foreign banking organizations (US branches/agencies)",
  mission="The IOER-arbitrage machine: borrow FHLB fed funds, park at the Fed; elastic until parent reporting dates.",
  fields="""
- Branch reserve balances (aggregate); fed funds purchased volume attributable to FBO arb (~share of the
  ~$70B/day market); no-US-LCR-on-branches status; parent leverage-ratio reporting-date behavior
  (quarter-end 9/30 balance-sheet compression - Japanese/European month-end vs quarter-end distinction);
  charter: pure spread player, exit threshold when FF rate > IOER-spread economics.""",
  edges="E05 fed funds borrowed FHLB->FBO (volume, rate); E02 reserves held at Fed.",
  sources="H.8 foreign-related institutions series (cash assets); FFIEC 002 aggregates; NY Fed / Fed notes on fed funds market composition (Afonso et al - who borrows/lends, FBO share); BIS commentary on window dressing.",
  anchors="FBO cash assets several hundred $B; fed funds daily volume ~$60-80B with FBOs the dominant borrowers.",
  notes="Tier 1-2. The quarter-end contraction propensity is the key behavioral parameter - source it to the literature."
),

"N15": dict(
  name="Federal Home Loan Banks",
  mission="~90% of fed funds LENDING; advances-first liquidity charter; the swing supplier whose pullback makes the EFFR breach.",
  fields="""
- Total advances outstanding (Q3 2019); fed funds sold / overnight investments daily scale; liquidity policy
  (hold liquidity for member advance demand); membership/collateral basics; charter: on stress days shorten
  tenor and hold cash back for advances (this behavior on 9/16-17 is the parameter to document from
  post-mortems).""",
  edges="E05 fed funds sold ->FBOs/banks (volume, share of market); E08 advances ->member banks (stock, and any Sept 2019 uptick).",
  sources="FHLB Office of Finance combined financial reports (Q2/Q3 2019); FHFA reports; Fed/academic notes on FHLBs in the fed funds market (share ~90% of lending).",
  anchors="Advances ~$680-730B; FF lending share ~90%; documented pullback/shortening around 9/16-17 (retrospective).",
  notes="Tier 1 stocks; the stress-day hold-back intensity is Tier 4 (identified by the EFFR breach) - state it as a fitted parameter with bounds."
),

"N16": dict(
  name="GSE morning cash pools (Fannie/Freddie P&I float)",
  mission="Small but timing-critical early-morning cash supplier to the repo/FF market before MMF windows.",
  fields="""
- Cash and cash-equivalents / short-term investment balances (Q2/Q3 2019 10-Qs); the P&I remittance calendar
  (when float peaks: around the 25th remittance cycle vs mid-month); morning placement window (~7-8am) and
  counterparty style (dealers, banks); size of daily placements (bracket from balance-sheet cash + literature).""",
  edges="E06/E05 morning cash placed ->dealers/banks (order-of-magnitude, timing emphasized).",
  sources="FNMA/FMCC Q2+Q3 2019 10-Qs (cash + ST investments); market-structure literature/post-mortems mentioning GSE cash timing in Sept 2019 (Fed notes, BIS Quarterly Review Dec 2019).",
  anchors="Combined cash/ST investments tens of $B; BIS Dec-2019 QR discusses GSE lending behavior on the event days.",
  notes="Tier 2-3. Timing (intraday_clock) matters more than the exact stock - populate the clock carefully."
),

"N17": dict(
  name="Money market funds, DIST: government / prime / Treasury-only",
  mission="The tri-party cash supply and the tax-date redemption shock absorber; stale-rate anchoring lender.",
  fields="""
- AUM by type at t0 (govt ~2.3-2.4T, prime ~0.8T, tax-exempt); portfolio composition: repo total (by
  collateral), Treasury bills, agency, time deposits/CP (prime); WAM/WAL; 2a-7 daily/weekly liquid floors;
  Sept 13-18 flow data (institutional govt fund outflows on tax date); sponsored-repo participation (~$100-150B
  via FICC sponsored, funds as cash lenders).
- THE LINE MATRIX: fund-complex -> dealer repo exposures. Use the OFR MMF Monitor (visualizes N-MFP
  counterparty data) and/or N-MFP-derived aggregates for Aug 31 2019: top ~15 dealer counterparties by repo
  borrowed from MMFs, with amounts; also Fed's foreign repo pool competition note.
- Charter: allocation cutoff times (early afternoon), counterparty concentration limits (5% issuer rule
  nuances for repo), NAV stability priority, stale-rate anchoring (morning lending near yesterday's print).""",
  edges="E06 triparty cash ->each dealer class cell (from the Aug-31 matrix; also give the Sept-30 matrix as post-event validation); E10 bill holdings; E04 competition with Fed foreign repo pool (note).",
  sources="SEC N-MFP filings Aug 2019 + Sept 2019 (via EDGAR full-text or the OFR U.S. Money Market Fund Monitor which charts fund->counterparty repo); ICI weekly money-fund flows Sept 2019; Crane/iMoneyNet secondary if needed; 2a-7 rule text for constraints.",
  anchors="Govt MMF AUM ~$2.35T; MMF repo ~$1.1-1.2T; visible institutional-govt outflow around 9/16; Sept-30 snapshot shows post-crisis reallocation.",
  notes="The dealer-counterparty matrix at Aug-31 is Tier 1 (month-end exact); headroom above realized usage is Tier 3 - propose a multiplier with reasoning. This node's output is the single most important input to dispersion modeling; spend your search budget here."
),

"N31": dict(
  name="Primary dealers",
  mission="The epicenter: record UST inventory to finance, matched-book intermediation MMF->HF, the only pipe for the Fed's ops, and the class whose order schedules generate the upper price tail.",
  fields="""
- FR 2004 weekly (as of 9/11 and 9/18 2019): net UST positions total + by tenor bucket; gross repo (financing)
  and reverse repo (lending) totals; securities in vs out. The record-inventory story (~$200-220B net) with the
  2019 build path (post debt-ceiling bill deluge).
- Sept 16 settlement obligation: dealer takedown share of the settling auctions (cross-ref N06).
- DIST for order schedules: bank-affiliated (list: the big-bank dealer arms; outside options = parent liquidity
  + discount window at 2.75 + stigma) vs independent/foreign-parent (no window; the candidates who paid ~10%).
- Constraints: SLR/leverage exposure of parent, quarter-end (9/30) balance-sheet discipline, internal repo desk
  limits; sponsored-repo sponsorship capacity.
- Charter: matched-book spread business, redistribution friction after Fed ops (spread demanded to on-lend,
  line limits downstream), fails-charge floor (TMPG 3% minus fed funds) as the soft ceiling logic that broke.""",
  edges="E06: repo borrowed from MMFs/GSE/ambient by segment (triparty/GCF/DVP); reverse repo lent ->HFs (bilateral+sponsored); E10: inventory + 9/16 takedown; E04: per-dealer takeup of the 9/17-9/20 Fed ops (Dodd-Frank transaction disclosures - now public, list top takers); E33: FICC clearing-fund contributions (if findable).",
  sources="NY Fed Primary Dealer Statistics (FR 2004) weekly files; primary dealer list Sept 2019; TreasuryDirect auction allotments (dealer share); Dodd-Frank Act transaction-level disclosures for Sept 2019 repo ops; TMPG fails-charge documentation; post-mortems (Fed notes, BIS QR Dec 2019) for the intermediation-friction narrative.",
  anchors="Net UST positions ~$200-220B (record) around Sept 2019; gross dealer repo ~$2.2-2.4T; 9/17 op takeup $53.15B; fails-charge ~3% - FF.",
  notes="FR 2004 is Tier 1 - pull the actual weekly numbers for 9/4, 9/11, 9/18, 9/25. The affiliated/independent split with named examples is Tier 2 and essential."
),

"N21": dict(
  name="Relative-value / basis hedge funds",
  mission="Rate-inelastic overnight roll demand: long cash UST vs short futures at 20-50x, financed bilateral/sponsored.",
  fields="""
- CFTC Traders in Financial Futures (9/10 and 9/17 2019 reports): leveraged-funds net SHORT in UST futures by
  contract (TU/FV/TY/US/UB), aggregate notional estimate of the short leg (~$600-800B is the literature range -
  compute from TFF and document the conversion).
- Cash-leg financing: bilateral (uncleared) + FICC sponsored borrowing estimate; typical haircuts (0-2% GC on
  bilateral per later OFR pilot evidence - retrospective, flag), leverage 20-50x; CME margin state for UST
  futures Sept 2019 (any margin changes around the window?).
- Charter: roll every day at almost any one-day rate rather than unwind (unwind cost >> one-day funding);
  sponsored access growing but limited; stop-out logic only at extreme sustained funding.
- Outlook 9/13: basis attractive, funding assumed available; note contemporaneous press if any on crowdedness.""",
  edges="E06 repo borrowed ->from dealers (bilateral + sponsored split, Tier 3 residual - show the arithmetic: financing need = cash longs ~ futures shorts; minus sponsored estimate = bilateral residual); E26 futures short leg (Tier 1 from TFF); E33 CME margin posted (estimate).",
  sources="CFTC TFF reports Sept 2019; OFR hedge fund monitor / later OFR-Fed papers on the basis trade circa 2019 (retrospective); FICC sponsored volumes (DTCC) for the sponsored share; CME UST futures margin archives.",
  anchors="Leveraged-fund UST futures net short in the ~$600-800B notional zone; sponsored repo ~$100-185B total market.",
  notes="Show the notional conversion from contracts explicitly in notes. This node is Tier 2 on the futures leg, Tier 3 on the cash-financing decomposition - keep the residual arithmetic visible."
),

"N02": dict(
  name="Corporate treasurers (tax-payer cash pools)",
  mission="Thin node with one decisive choice: fund ~$70-100B of Sept-16 taxes from MMF redemptions vs bank deposits.",
  fields="""
- Sept 16 2019 corporate + individual estimated tax receipts (DTS daily deposit lines - exact); the funding-mix
  evidence: ICI institutional govt MMF outflows Sept 13-18 vs H.8 large-time/transaction deposit changes that
  week; corporate cash allocation norms 2019 (AFP liquidity survey: deposits vs MMFs vs direct bills).""",
  edges="Tax flow ->TGA (Tier 1, exact by day); MMF redemptions (E23-lite) and deposit drawdowns (E03-lite) split: Tier 2-3 with the two series shown.",
  sources="FiscalData DTS (Sept 16-17 2019 deposits); ICI weekly flows; H.8 (week of 9/18); AFP 2019 Liquidity Survey.",
  anchors="~$70-100B combined mid-Sept tax take over 9/16-9/17 in DTS.",
  notes="Small scope; ~6-8 searches suffice. The split is the whole point - document both observable series."
),

"N14": dict(
  name="BNY Mellon (tri-party agent)",
  mission="The settlement utility: unwind/rewind clock, collateral allocation, capped intraday credit, and where the Fed's ops physically settle.",
  fields="""
- Tri-party platform size (BNY ~sole GC agent by 2019 after JPM exit); post-reform intraday credit cap
  (the 10% cap from tri-party reform); daily unwind/rewind + allocation timing (intraday_clock: maturity ~8:30am,
  allocation windows, 3:30pm new-trade cutoff era-appropriate - source the 2019-era schedule); the Sept 17
  operational stumble on the Fed's first op (what happened, from op-result footnotes/press).""",
  edges="Operational edge over E06 triparty (not a principal position): platform volumes by collateral class (NY Fed tri-party statistics Aug/Sept 2019).",
  sources="NY Fed Tri-party/GCF monthly statistics (Aug + Sept 2019, volumes by asset class); tri-party reform documentation (intraday credit cap); press/NY Fed statements on the 9/17 op difficulty; BNY 10-Q for scale context.",
  anchors="Tri-party UST/agency collateral ~$1.4-1.6T zone Aug 2019; 9/17 op delayed/partially troubled per contemporaneous reports.",
  notes="Tier 1 volumes; the clock is the deliverable - be precise and cite the era-correct schedule."
),

"N46": dict(
  name="FICC (GCF + sponsored repo CCP)",
  mission="Cleared-segment infrastructure: GCF blind-brokered market, nascent sponsored program, clearing-fund margin.",
  fields="""
- GCF repo average daily volume (Treasury class) Aug/Sept 2019 and the GCF rate spike on 9/17 (DTCC publishes
  the GCF index); sponsored repo outstanding/volumes Aug-Sept 2019 (growth path ~$100-185B) + sponsor list
  size; clearing-fund/margin model basics and Sept-2019 clearing fund size (CPMI-IOSCO Q3-2019 disclosure);
  any Sept 2019 margin-call/assessment notes.""",
  edges="E06 GCF cell (dealer<->dealer via CCP): volume + rate path 9/13-9/20; E06 sponsored cell (MMF cash ->HF collateral via sponsors): outstanding; E33 clearing fund (IM) size.",
  sources="DTCC GCF Repo Index data (daily, Sept 2019); DTCC/FICC sponsored-service stats + press releases 2019; FICC CPMI-IOSCO quantitative disclosure Q3 2019.",
  anchors="GCF Treasury rate prints ~5-6% intraday-average on 9/17; sponsored ~$100-185B zone.",
  notes="Tier 1 throughout if the DTCC pages are found; the GCF daily rate series 9/13-9/30 is a validation dataset - include it in validation_anchors."
),

"MH-REPO": dict(
  name="Repo market hub (segment structure + rate distributions + line matrix container)",
  mission="Not an agent - the matching-book state: per-segment protocol parameters, volumes, the published rate DISTRIBUTIONS, and the intraday grid.",
  fields="""
- Segment volumes at t0: tri-party (ex-GCF) by collateral, GCF, FICC DVP, sponsored, uncleared-bilateral
  (RESIDUAL - show arithmetic: dealer gross repo financing minus observed cleared/tri-party segments).
- Rate state: SOFR + BGCR + TGCR daily WITH percentiles (1st/25th/75th/99th) and volumes, 2019-09-03 ..
  2019-10-11 (the NY Fed publishes these); the 9/17 print set (SOFR 5.25, P99 ~9, max prints ~10 per press);
  pre-crisis creep evidence (month-end spikes 2019, Dec-31-2018 SOFR 3.00).
- Protocol parameters per segment (charter-like): tri-party relationship allocation + MMF line limits;
  GCF blind brokered; DVP cleared bilateral; uncleared = OTC search widest tail. Publication lag: rates out
  next business day ~8am (stale-anchor mechanism).
- Intraday grid (era-correct): GSE money ~7-8am; 8am prior-day rate publication; morning allocation; Fed op
  window (9/17: announced 9:11am, op ~9:30-9:45); afternoon cutoffs; Fedwire securities/funds close.""",
  edges="This node OWNS the segment-level E06 cells' market state (volumes/rates); counterparty stocks come from N17/N31/N21/N46 runs - do not duplicate, just reference.",
  sources="NY Fed Reference Rates pages (SOFR/BGCR/TGCR historical with percentiles); NY Fed tri-party statistics; DTCC GCF; OFR/Fed post-mortems for the residual-segment sizing and the 9/17 print anecdotes (press: WSJ/FT Sept 17-18 2019, cite specific articles).",
  anchors="SOFR: 2.43 (9/16) -> 5.25 (9/17) -> 2.55 (9/18) -> ~1.95 (9/19-20); vol-weighted 99th pct ~9.0 on 9/17; EFFR cross-check 2.25->2.30->2.25.",
  notes="Deliver the DAILY table (date, SOFR, p1, p25, p75, p99, volume) 9/3-10/11 in validation_anchors or ledger notes - this IS the module's grading key. Tier 1."
),

"MH-FF": dict(
  name="Fed funds market hub",
  mission="Tiny volume, policy-critical: FHLB->FBO flow, EFFR computation, the 9/17 ceiling breach.",
  fields="""
- Daily EFFR + percentiles + volume 2019-09-03 .. 2019-10-11 (NY Fed publishes distribution); IOER on each
  date (2.10 -> 1.80 on 9/19 effective); target range dates; the breach print (2.30 on 9/17); market size
  ~$60-80B/day; lender/borrower composition (FHLBs ~90% of lending; FBO+bank borrowers).""",
  edges="E05 cell FHLB->FBO/banks: daily volume + rate distribution (this hub owns the market state).",
  sources="NY Fed EFFR historical (with percentiles/volumes); Fed implementation notes (IOER change 9/18 FOMC, effective 9/19); fed-funds-composition literature (Afonso et al).",
  anchors="EFFR 2.25 (9/13,9/16) -> 2.30 (9/17, above 2.25 IOER-ceiling... note: 2.30 vs top of range 2.25 = breach) -> back in new band post-cut.",
  notes="Tier 1. Include the EFFR daily table like MH-REPO's."
),

"MH-UST": dict(
  name="UST market hub (settlement-lite)",
  mission="No curve dynamics needed - settlement amounts, bill supply pressure, inventory marks context.",
  fields="""
- Bill yields (4w/3m/6m) and 2y/10y around 9/13 (level context); net bill issuance Aug-Oct 2019 (the supply
  deluge after the Aug 2 debt-ceiling deal); the settling-auction detail (mirror N06); repo-specials note
  (any issues special around the window? brief).""",
  edges="E10 market state: bill yields, issuance calendar, dealer takedown context (reference N06/N31 for stocks).",
  sources="FRED (DTB3/DTB4WK, DGS2/DGS10); TreasuryDirect auction schedule/results Aug-Oct 2019; SIFMA/Treasury net-issuance data.",
  anchors="~$250-300B net bill issuance Aug-Oct 2019; 3m bill ~1.90-1.95 around t0.",
  notes="Light job: ~6-8 searches."
),

"STUB-ROW": dict(
  name="Rest-of-World stub (lite)",
  mission="Three thin functions: FBO parent constraints calendar, the Fed's foreign repo pool behavior, foreign official flows; plus tape noise (ECB 9/12, Aramco 9/14).",
  fields="""
- Foreign repo pool balance and its behavior in Sept 2019 (did it grow, competing for collateral/cash?);
  foreign official UST custody holdings (FRED: WMTSECL / H.4.1 memo items) around the window; parent-bank
  reporting-date calendar (Japanese fiscal half-year 9/30; European quarter-end); event stream entries:
  ECB 9/12/2019 package (deposit rate -0.5%, QE restart) and Saudi Aramco attack 9/14 (weekend before the
  crisis - note oil/UST flight impact assessment from contemporaneous coverage: minimal for repo).""",
  edges="E04 foreign repo pool (RoW->Fed); custody-holdings context for E10.",
  sources="H.4.1 memo items (foreign repo pool, custody holdings) Sept 2019; ECB 9/12 press release; contemporaneous coverage of Aramco market impact.",
  anchors="Foreign repo pool ~$300B zone; custody holdings ~$3.4T zone.",
  notes="~6 searches. Output response-function sketches (pool growth vs SOFR spread) as charter_md content."
),

"STUB-AMBIENT": dict(
  name="Ambient cash stub (sec-lending reinvestment + corporate/muni direct repo + other)",
  mission="Constant-elasticity background lender closing cash conservation: everything lending in repo that isn't MMFs, GSEs, or the Fed.",
  fields="""
- Sizing: securities-lending cash-collateral reinvestment in repo (OFR/ Fed data circa 2019); non-MMF, non-GSE
  repo cash lenders (corporates direct, munis/LGIPs, asset managers) - bracket total ~$300-400B with a
  decomposition table; elasticity prior (how responsive to a 100bp SOFR move? - Tier 4, propose with reasoning
  from post-crisis inflow evidence: did outside cash arrive at 5%? BIS Dec-2019 QR discusses why not fast).""",
  edges="E06 ambient-cash ->dealers cell (aggregate, Tier 3).",
  sources="OFR securities-lending data / annual report 2019; Fed financial accounts (Z.1) repo lines for households/nonfinancial/rest categories 2019Q3 (retrospective, fine); BIS Quarterly Review Dec 2019 (why arbitrage capital didn't flood in).",
  anchors="Residual repo cash supply ~$300-400B order.",
  notes="~6-8 searches. The elasticity prior + the BIS 'why no fast inflow' reasoning are the charter deliverables."
),

"TAPE": dict(
  name="E38 daily tape index (Sept 13 - Oct 11, 2019)",
  mission="Not a balance sheet: an INDEX of the dated documents the replay tape needs, with URLs, so the tape composer can fetch them.",
  fields="""
Build a dated catalog (one edges[] entry per document with edge_family='E38', notes=summary, sources=[url]) of:
- Every NY Fed Desk announcement + operation result 9/17-10/11 (incl. term ops from 9/24, the 10/4 schedule,
  and the 10/11 bill-purchase statement + FOMC directive);
- FOMC 9/18: statement, implementation note (IOER 1.80), SEP, press conference transcript; minutes (10/9);
  Powell 10/8 NABE speech ('not QE');
- Daily rate publications concept (one entry noting the 8am next-day schedule + the URL of the historical file);
- Weekly: H.4.1 dates in window; FR 2004 release dates; ICI flow release dates; CFTC TFF dates;
- Contemporaneous press: 3-6 landmark articles (WSJ/FT/Bloomberg 9/17-9/18, quarter-end 9/30 coverage) with
  dates + URLs (paywalled OK - we need the citation, not the text);
- DTS daily availability note.""",
  edges="All entries are E38 documents (see fields).",
  sources="newyorkfed.org markets announcements/operation results archive; federalreserve.gov FOMC calendar 2019; press archives.",
  anchors="9/17 announcement 9:11am ET; 10/11 statement announcing ~$60B/mo bill purchases + ops at least through Jan 2020.",
  notes="Prioritize completeness of the OFFICIAL announcements list with exact dates; ledger/dist may be empty arrays."
),
}

# ----------------------------------------------------------------------------
# Prompt assembly
# ----------------------------------------------------------------------------

def build_user_prompt(node_id: str, spec: dict, max_searches: int, max_fetches: int) -> str:
    parts = [
        "NODE TO POPULATE: " + node_id + " - " + spec["name"],
        "",
        "MISSION / ROLE IN THE MECHANISM:",
        spec["mission"].strip(),
        "",
        "LEDGER / DIST / CHARTER FIELDS TO POPULATE:",
        spec["fields"].strip(),
        "",
        "EDGE CELLS THIS NODE OWNS OR TOUCHES (report from this node's side):",
        spec["edges"].strip(),
        "",
        "PRIORITY SOURCES (search for and fetch these first):",
        spec["sources"].strip(),
        "",
        "VALIDATION ANCHORS (sanity-check your findings against these; if your research",
        "contradicts an anchor, keep YOUR sourced number and record the disagreement in 'conflicts'):",
        spec["anchors"].strip(),
        "",
        "NODE-SPECIFIC NOTES:",
        spec["notes"].strip(),
        "",
        "BUDGET: up to " + str(max_searches) + " web searches and " + str(max_fetches) +
        " page fetches. Plan before searching; batch related lookups.",
        "",
        "Remember the output contract: finish with exactly one fenced ```json block ",
        "containing the full state-pack object (node_id='" + node_id + "'). Populate ",
        "charter_md and outlook_md as substantial markdown (charter >= 300 words for agent ",
        "nodes; hubs/stubs/TAPE may be shorter). Honesty over completeness: nulls + ",
        "open_questions beat invented numbers.",
    ]
    return "\n".join(parts)


# ----------------------------------------------------------------------------
# API call with pause_turn handling
# ----------------------------------------------------------------------------

def run_node(client, node_id, spec, args):
    tools = [{
        "type": "web_search_20250305",
        "name": "web_search",
        "max_uses": args.max_searches,
    }]
    if args.restrict_domains:
        tools[0]["allowed_domains"] = PRIMARY_DOMAINS
    if not args.no_fetch:
        tools.append({
            "type": "web_fetch_20250910",
            "name": "web_fetch",
            "max_uses": args.max_fetches,
            "citations": {"enabled": True},
        })

    messages = [{"role": "user", "content": build_user_prompt(
        node_id, spec, args.max_searches, args.max_fetches)}]

    raw_responses = []
    response = None
    for hop in range(PAUSE_TURN_CAP):
        for attempt in range(RETRIES):
            try:
                kwargs = dict(
                    model=args.model,
                    max_tokens=args.max_tokens,
                    system=SYSTEM_PROMPT,
                    messages=messages,
                    tools=tools,
                )
                if args.temperature is not None:
                    kwargs["temperature"] = args.temperature
                response = client.messages.create(**kwargs)
                break
            except Exception as e:  # overloaded / transient
                wait = 10 * (attempt + 1)
                print(f"    [{node_id}] API error ({e.__class__.__name__}: {e}); "
                      f"retry {attempt+1}/{RETRIES} in {wait}s", file=sys.stderr)
                time.sleep(wait)
        else:
            raise RuntimeError(f"{node_id}: API failed after {RETRIES} retries")

        raw_responses.append(json.loads(response.model_dump_json()))
        if response.stop_reason == "pause_turn":
            # Continue the paused server-tool turn: pass content back verbatim.
            messages = messages + [{"role": "assistant", "content": response.content}]
            print(f"    [{node_id}] pause_turn -> continuing (hop {hop+1})")
            continue
        break

    return response, raw_responses


def extract_text(response) -> str:
    out = []
    for block in response.content:
        if getattr(block, "type", None) == "text":
            out.append(block.text)
    return "\n".join(out)


def extract_json(text: str):
    """Parse the LAST fenced ```json block; fall back to widest {...} span."""
    fences = re.findall(r"```json\s*(.*?)```", text, flags=re.DOTALL)
    candidates = fences[::-1] if fences else []
    if not candidates:
        i, j = text.find("{"), text.rfind("}")
        if i != -1 and j > i:
            candidates = [text[i:j+1]]
    for cand in candidates:
        try:
            return json.loads(cand), None
        except json.JSONDecodeError as e:
            err = str(e)
            # one cheap repair: strip trailing commas
            repaired = re.sub(r",\s*([}\]])", r"\1", cand)
            try:
                return json.loads(repaired), "repaired: trailing commas removed"
            except json.JSONDecodeError:
                continue
    return None, "no parseable JSON block found" if candidates else "no JSON in response"


def write_report(path, node_id, spec, state, text):
    lines = [f"# {node_id} - {spec['name']}", ""]
    if state:
        lines += [f"Ledger fields: {len(state.get('ledger', []))} | "
                  f"Edges: {len(state.get('edges', []))} | "
                  f"Open questions: {len(state.get('open_questions', []))} | "
                  f"Conflicts: {len(state.get('conflicts', []))}", ""]
        for key, title in [("charter_md", "Charter"), ("outlook_md", "Outlook (as of t0)")]:
            if state.get(key):
                lines += [f"## {title}", "", state[key], ""]
        if state.get("open_questions"):
            lines += ["## Open questions", ""] + [f"- {q}" for q in state["open_questions"]] + [""]
        if state.get("conflicts"):
            lines += ["## Conflicts", ""] + [f"- {c}" for c in state["conflicts"]] + [""]
    lines += ["## Full model text (for audit)", "", text]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description="Populate Sept-2019 repo-crisis node state via Claude + web search")
    ap.add_argument("--node", action="append", help="Node ID (repeatable). See --list.")
    ap.add_argument("--all", action="store_true", help="Run every node in the registry")
    ap.add_argument("--list", action="store_true", help="List node IDs and exit")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--max-tokens", type=int, default=DEFAULT_MAX_TOKENS)
    ap.add_argument("--max-searches", type=int, default=DEFAULT_MAX_SEARCHES)
    ap.add_argument("--max-fetches", type=int, default=DEFAULT_MAX_FETCHES)
    ap.add_argument("--temperature", type=float, default=None,
                    help="Optional; omit for Sonnet 5 (adaptive thinking is always on and sampling params may be restricted)")
    ap.add_argument("--no-fetch", action="store_true", help="Disable the web_fetch tool")
    ap.add_argument("--restrict-domains", action="store_true",
                    help="Restrict web_search to the primary-source domain allowlist")
    ap.add_argument("--out", default="runs", help="Output root directory")
    ap.add_argument("--dry-run", action="store_true", help="Print prompts; no API calls")
    args = ap.parse_args()

    if args.list:
        for nid, spec in NODES.items():
            print(f"{nid:12s} {spec['name']}")
        return

    node_ids = list(NODES) if args.all else (args.node or [])
    if not node_ids:
        ap.error("choose --node ID (repeatable), --all, or --list")
    unknown = [n for n in node_ids if n not in NODES]
    if unknown:
        ap.error(f"unknown node ids: {unknown} (see --list)")

    if args.dry_run:
        for nid in node_ids:
            print("=" * 78, f"\nSYSTEM (shared, {len(SYSTEM_PROMPT)} chars) + USER PROMPT for {nid}:\n")
            print(build_user_prompt(nid, NODES[nid], args.max_searches, args.max_fetches))
        return

    try:
        import anthropic
    except ImportError:
        sys.exit("pip install anthropic")
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Set ANTHROPIC_API_KEY")
    client = anthropic.Anthropic()

    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = os.path.join(args.out, stamp)
    os.makedirs(run_dir, exist_ok=True)
    manifest = {"run": stamp, "model": args.model, "t0": T0, "window_end": WINDOW_END,
                "nodes": {}, "args": {k: v for k, v in vars(args).items() if k != "node"}}

    for nid in node_ids:
        spec = NODES[nid]
        node_dir = os.path.join(run_dir, nid)
        os.makedirs(node_dir, exist_ok=True)
        print(f"[{nid}] {spec['name']} ...")
        status = {"ok": False}
        try:
            response, raws = run_node(client, nid, spec, args)
            text = extract_text(response)
            state, parse_note = extract_json(text)
            with open(os.path.join(node_dir, "raw.json"), "w", encoding="utf-8") as f:
                json.dump(raws, f, indent=1)
            if state is not None:
                state.setdefault("node_id", nid)
                with open(os.path.join(node_dir, "state.json"), "w", encoding="utf-8") as f:
                    json.dump(state, f, indent=1, ensure_ascii=False)
            write_report(os.path.join(node_dir, "report.md"), nid, spec, state, text)
            usage = getattr(response, "usage", None)
            status.update(ok=state is not None, parse_note=parse_note,
                          stop_reason=response.stop_reason,
                          ledger_fields=len(state.get("ledger", [])) if state else 0,
                          edges=len(state.get("edges", [])) if state else 0,
                          usage=json.loads(usage.model_dump_json()) if usage else None)
            print(f"    -> state.json {'OK' if state else 'FAILED (' + str(parse_note) + ')'}"
                  f" | ledger={status['ledger_fields']} edges={status['edges']}")
        except Exception as e:
            status["error"] = f"{e.__class__.__name__}: {e}"
            print(f"    -> ERROR {status['error']}", file=sys.stderr)
        manifest["nodes"][nid] = status
        with open(os.path.join(run_dir, "manifest.json"), "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=1)
        time.sleep(2)  # gentle pacing between nodes

    print(f"\nDone. Outputs in {run_dir}/  - feed the state.json files (and reports) back for cleanup.")


if __name__ == "__main__":
    main()
