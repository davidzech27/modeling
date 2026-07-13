# N21 - Relative-value / basis hedge funds

Ledger fields: 28 | Dist dimensions: 3 | Edges: 5 | Relationship memos: 3 | Intraday clock events: 6 | Validation anchors: 6 | Open questions: 6 | Conflicts: 4 | Sources: 15

Tier distribution -- Ledger: tier 1: 4, tier 2: 13, tier 3: 5, tier 4: 6 | Edges: tier 1: 2, tier 3: 2, tier 4: 1 | Dist: tier 1: 2, tier 3: 1

## Headline numbers (this node's own CFTC computation vs. task/literature anchors)

| Metric | This node's computation | Literature / task anchor |
|---|---|---|
| Leveraged-fund UST futures net short notional, 2019-09-10 (nearest TFF report <= t0; released exactly 2019-09-13) | **$525.7bn** (Futures-Only report); $525.15bn (Combined report, cross-check) | $600-800bn zone |
| Same, 2019-09-17 (mid-stress-week report, released 2019-09-20, after t0) | **$497.3bn** (Futures-Only); $507.93bn (Combined) | (same zone) |
| OFR-cited 2019 peak (OFR Brief 20-01, Fig. 7) | not independently recomputed for a later date | >$800bn, a peak reached sometime in 2019 (not necessarily Sept 13) |
| Fed FEDS-note mid-2019 peak hedge-fund net repo | -- | $598bn |
| FICC sponsored repo market total | $142.5bn (midpoint estimate, tier 3) | $100-185bn zone |
| Hedge-fund share of sponsored borrowing (derived) | $92.6bn (tier 4 judgment: 65% x $142.5bn) | -- |
| Uncleared bilateral residual (derived) | **$433.1bn** (using this node's own $525.7bn base) / $607.4bn (using literature $700bn midpoint) | -- |
| Typical UST GC haircut / implied max leverage | 2% haircut -> 50x max (2020-vintage OFR characterization); later (2022) OFR pilot: 74% zero-haircut on bilateral UST | realistic operating range 20-50x |
| CME aggregate initial margin posted (estimate) | ~$8.1bn (tier 4, LOW CONFIDENCE) | not given |

## Per-contract TFF conversion table (full arithmetic shown)

Source: CFTC historical compressed Traders in Financial Futures archive, Futures-Only report, 2019 (`fut_fin_txt_2019.zip` -> `FinFutYY.txt`), filtered to the six UST futures market lines and the two report dates. Net short contracts = `Lev_Money_Positions_Short_All` minus `Lev_Money_Positions_Long_All` (inter-month `Spread_All` positions excluded as directionally neutral). Notional = net short contracts x face value per contract ($200,000 for TU; $100,000 for FV/TY/US/UB/TN).

### 2019-09-10 (Tuesday) -- released 2019-09-13 (Friday) = t0. PRIMARY state for this node.

| Contract | Face/contract | Lev Long (ct) | Lev Short (ct) | Net Short (ct) | Notional ($bn) |
|---|---|---|---|---|---|
| TU (2y) | $200,000 | 795,425 | 2,032,810 | 1,237,385 | **247.477** |
| FV (5y) | $100,000 | 474,841 | 1,587,514 | 1,112,673 | **111.267** |
| TY (10y) | $100,000 | 327,109 | 1,220,712 | 893,603 | **89.360** |
| US (bond) | $100,000 | 69,089 | 196,353 | 127,264 | **12.726** |
| UB (ultra bond) | $100,000 | 28,270 | 647,623 | 619,353 | **61.935** |
| TN (ultra 10y) | $100,000 | 125,427 | 154,924 | 29,497 | **2.950** |
| **TOTAL** | | | | | **525.716** |

### 2019-09-17 (Tuesday, peak-stress day) -- released 2019-09-20. Secondary/comparison point (after t0).

| Contract | Face/contract | Lev Long (ct) | Lev Short (ct) | Net Short (ct) | Notional ($bn) |
|---|---|---|---|---|---|
| TU (2y) | $200,000 | 864,448 | 2,061,239 | 1,196,791 | **239.358** |
| FV (5y) | $100,000 | 442,736 | 1,597,747 | 1,155,011 | **115.501** |
| TY (10y) | $100,000 | 440,194 | 1,099,157 | 658,963 | **65.896** |
| US (bond) | $100,000 | 71,805 | 199,947 | 128,142 | **12.814** |
| UB (ultra bond) | $100,000 | 33,337 | 652,212 | 618,875 | **61.888** |
| TN (ultra 10y) | $100,000 | 131,608 | 150,409 | 18,801 | **1.880** |
| **TOTAL** | | | | | **497.337** |

Change 9/10 -> 9/17: **-5.4%**. Combined (futures+options) report cross-check: $525.15bn (9/10) and $507.93bn (9/17) -- within 0.1%/2.1% of the Futures-Only figures, confirming options positions are immaterial to the aggregate for these contracts.

## Financing decomposition (Tier 3 residual, arithmetic shown)

- Total cash-financing need (proxy = own computed net-short futures notional, 2019-09-10): **$525.7bn**
- FICC sponsored repo, total market (midpoint of task's $100-185bn anchor): **$142.5bn** (tier 3 -- OFR's centrally-cleared-repo microdata collection did not begin until Oct 2019, so no primary Sept-2019 point figure exists; triangulated against a JPMorgan-cited $138bn MMF-side sponsored-repo figure as of Dec 2018)
- Hedge-fund share of sponsored borrowing: **65%** (tier 4 judgment -- OFR Brief 20-01 states hedge funds are "the majority" of sponsored DVP borrowers, but gives no number; 65% is this node's point interpretation)
- Hedge-fund sponsored borrowing = $142.5bn x 0.65 = **$92.6bn**
- Uncleared bilateral residual = $525.7bn - $92.6bn = **$433.1bn** (sensitivity band ~$400-460bn across low/high sponsored-share assumptions)
- Same residual using the literature $600-800bn zone (midpoint $700bn) instead: $700bn - $92.6bn = **$607.4bn** (shown for comparison; this node's recommended figure is the $433.1bn computation, which uses directly observed Sept-2019 CFTC data)

## CME margin (tier 4, low confidence -- flagged explicitly)

No Sept-2019-dated CME margin dollar figure could be located despite multiple attempts (CME margin pages are current-only; a CME historical-margin-datafile PDF and an educational PDF were fetched but yielded no historical $ figures; direct downloads to cmegroup.com timed out). The only sourced figures found are from a 2024 Fed working paper ("Reaching for Duration and Leverage in the Treasury Market"), dated **April 1, 2024**: TU $1,150/contract, FV $1,400/contract, TY $2,125/contract. Applying these (wrong-vintage) figures to the 9/10/2019 contract counts, with US/UB/TN unsourced-extrapolated at ~2x/2x/1x the TY rate:

TU 1,237,385 x $1,150 = $1.423bn; FV 1,112,673 x $1,400 = $1.558bn; TY 893,603 x $2,125 = $1.899bn; US 127,264 x $4,250(extrap.) = $0.541bn; UB 619,353 x $4,250(extrap.) = $2.632bn; TN 29,497 x $2,125(extrap.) = $0.063bn. **Total ~ $8.12bn** (1.54% of total notional -- a plausible order of magnitude, but not a verified figure). A BIS working paper (Sept 2023 QR) separately confirms a "significant" CME initial-margin hike occurred "in early August 2019," ahead of the window, with no dollar amount given.

## Charter (excerpt -- full text in state.json)

Identity: aggregate class of leveraged relative-value / fixed-income arbitrage hedge funds running the Treasury cash-futures basis trade (long cash UST, short matching futures, financed in repo). Core behavioral logic: **roll the overnight repo financing at almost any one-day rate rather than unwind**, because a one-day funding spike costs only a fraction of a basis point of notional (e.g., a 300bp spike for one day ~ 0.83bp), trivial against both the trade's own annualized carry and the cost of unwinding (crossing the bid-ask and eating market impact on both the cash and futures legs simultaneously). Stop-out logic should only engage on (a) an outright inability to source financing at any price, (b) credible expectation that stress persists across multiple consecutive days, or (c) a futures-leg margin call that cannot be met from available liquidity -- not on a single extreme one-day print. This is consistent with the observed ~5% (not dramatically larger) change in aggregate TFF net-short positioning between the 9/10 and 9/17 reports. Hard constraints table covers daily repo rollover, futures variation margin, CME initial margin (explicitly sized to a one-day risk period per CME's own materials), repo haircuts (~2% typical per contemporaneous OFR characterization, implying ~50x max leverage), and sponsored-access limits. Calibration-notes subsection explicitly separates which figures are retrospective (OFR Brief 2020, Fed FEDS Note 2024, Barth-Kahn 2025, OFR NCCBR pilot 2022) from the tier-1 CFTC data that is contemporaneous regulatory data merely accessed via a present-day archive.

## Outlook (as of 2019-09-13 only -- excerpt, full text in state.json)

Basis trade viewed as attractive and still growing; funding assumed continuously available bilaterally and (increasingly, if still access-limited) via FICC sponsored channels. Known routine calendar risk: Sept 16 corporate tax date + coupon settlement (well-understood seasonal repo-firmness pattern); FOMC Sept 17-18 with a 25bp cut priced in; quarter-end Sept 30 as a standing, familiar source of dealer-driven repo firmness. No basis-trade-crowding alarm found in the pre-9/13/2019 record searched in this pass (all such commentary located postdates the window -- see open questions). No expectation of a funding dislocation of the 9/16-9/17 magnitude.

## Open questions

- Exact CME initial margin levels ($/contract) for Sept 2019 not located (see CME margin section above for what was attempted).
- Precise hedge-fund share of FICC sponsored DVP borrowing in Sept 2019 not known numerically (only qualitative "majority" language, from a Nov-2019-onward dataset).
- Precise FICC sponsored-repo total outstanding specifically dated Sept 2019 not found (OFR centrally-cleared-repo data collection begins Oct 2019).
- Whether the -5.4% change in TFF net-short positioning (9/10 -> 9/17) reflects real de-grossing, routine noise, or Sep19->Dec19 futures-contract roll timing was not disambiguated.
- No pre-9/13/2019-dated press specifically flagging basis-trade "crowdedness" was located; all such commentary found postdates the window.
- Bilateral UST GC haircuts specifically prevailing in Sept 2019 are not directly evidenced (interpolated between a 2020-vintage ~2% characterization and a 2022-vintage 74%-zero-haircut pilot finding).

## Conflicts

- This node's own CFTC computation ($497-526bn) sits below the task's own "$600-800bn zone" anchor. Reconciled via OFR Brief 20-01: the >$800bn figure is a peak reached SOMEWHERE in 2019 (not confirmed as the Sept-13 level), consistent with Barth-Kahn's finding that the position grew a further $960bn (Treasury exposure) / $553bn (repo borrowing) from end-2017 to end-2019 -- i.e., still climbing through 2019. Recommend the build step treat this node's $497-526bn Sept-2019-specific figures as authoritative for the t0 ledger, while retaining $600-800bn as characterizing the broader 2019 trajectory/peak.
- Minor (2.1%) Futures-Only vs. Combined-report divergence on the 2019-09-17 TY line -- immaterial, logged.
- FICC sponsored-repo Sept-2019 point figure not independently verified; carried the task's own anchor forward as a tier-3 estimate.
- CME margin figures are April-2024-vintage, not Sept-2019 -- flagged tier 4, not tier 3, despite the task's suggestion tier 3 might be achievable.

## Research method / audit note

This node was populated in-session (no Anthropic API call; see project DECISIONS.md D3) using direct web search/fetch plus two effective techniques: (1) direct `curl` download of CFTC's historical compressed TFF text archives (`fut_fin_txt_2019.zip` and `com_fin_txt_2019.zip`) rather than relying on rendered chart pages, giving exact contract-level primary data; (2) `pypdf` text extraction on PDF sources that the fetch tool's renderer returned as unparseable binary (NY Fed Staff Report 1140, OFR Brief 20-01, a Fed working paper on Treasury-market leverage), recovering usable text where the standard fetch summary failed. Budget used: 13 web searches, 9 web fetches (within the ~12-16/~8-12 budget), plus ad hoc `curl`/`pypdf` extractions that do not count against that budget. Sibling node `MH-FF`'s already-populated `state.json` was read to confirm the exact ledger-entry schema convention before writing this file, and `inputs/HANDOFF.md` / `inputs/SCOPE_AMENDMENTS.md` / `DECISIONS.md` were read for module-level context (this node's output is an intermediate that a later reconciliation build step will dedupe against other nodes, e.g. N31 dealers and MH-REPO for the E06 bilateral/sponsored cells).
