# MH-REPO — Repo Market Hub — Segment Structure, Rate Distributions & Line Matrix

Ledger fields: 36 | Dist: 5 | Edges: 6 | Open questions: 6 | Conflicts: 5

## Charter

# MH-REPO — Repo Market Hub: Segment Protocols & Publication Mechanics (as of 2019-09-13)

This node is not a believing agent. It is the matching-book state of the U.S. repo market: the protocol
parameters, clearing/settlement mechanics, and publication schedule that governed how cash and collateral
actually moved across four structurally distinct segments in September 2019. Charter content below describes
**how each segment operated**, not what any participant believed would happen.

## 1. The four segments (per NY Fed / OFR analytical convention)

The U.S. Treasury repo market in 2019 is best described as four segments, split along two axes: whether a
transaction is centrally cleared by the Fixed Income Clearing Corporation (FICC), and whether it settles on the
books of a tri-party custodian bank.

| | Central clearing (FICC): No | Central clearing (FICC): Yes |
|---|---|---|
| **Custodian bank: Yes** | Tri-party | GCF Repo |
| **Custodian bank: No** | Non-centrally-cleared bilateral (NCCBR) | FICC DVP |

Source: OFR Working Paper 23-04 (Kahn, McCormick, Nguyen, Paddrik, Young), Figure 2, cross-validated against
Afonso/Cipriani/Copeland/Kovner/La Spada/Martin, NY Fed EPR 27(2), Aug 2021.

**Important convention note:** because GCF Repo settles on Bank of New York Mellon's (BNYM) books, it is
*sometimes* informally folded into "tri-party" by market commentary. This node follows the NY Fed's own
analytical papers, which explicitly EXCLUDE GCF from "tri-party" and treat it as a distinct interdealer segment
(see conflicts log) — because GCF's blind-brokered, FICC-novated mechanics and participant base (dealers,
banks, GSEs) differ fundamentally from tri-party's relationship-based, bilaterally-negotiated structure.

### 1.1 Tri-party repo
- **Mechanics:** Dealers/large banks (borrowers) and MMFs, asset managers, smaller dealers, and GSEs (lenders)
  transact bilaterally-negotiated general-collateral repo, with BNYM acting as custodian: valuing collateral,
  managing margin, and (post-2011/2012 reform) allocating/settling collateral at end of day rather than via an
  early-morning unwind (see §3).
- **Sole clearing bank:** J.P. Morgan exited the tri-party clearing-bank business in 2017; BNYM was the only
  tri-party custodian by 2019 — a single point of operational concentration for the whole segment's intraday
  credit extension.
- **Protocol parameters:** access is governed by bilateral master agreements and standing "lines" — relationship-
  based allocation, with MMF-side lending limits (issuer/counterparty caps under Rule 2a-7 diversification
  rules) that make a fund family's aggregate cash position (not just the marginal repo rate) the binding
  constraint on how much it can lend to any one dealer on a given day. Haircuts (posted median margins, 2018):
  2.0% for UST/agency MBS/agency debentures, rising through 4-8% for CMOs/corporates/munis/ABS(IG), to 10% for
  non-investment-grade ABS.
- **Fed's channel of intervention:** the Federal Reserve's emergency repo operations (from 9/17) settle as
  tri-party transactions with primary dealers as direct counterparty.

### 1.2 GCF Repo (General Collateral Finance)
- **Mechanics:** blind-brokered — participants submit orders through interdealer brokers without seeing the
  counterparty; FICC novates every matched trade, becoming buyer to every seller and seller to every buyer, and
  multilaterally nets participants' positions.
- **Distinctive feature — no haircut:** unlike every other segment, GCF trades are not over-collateralized;
  securities posted equal cash lent exactly (FICC's CCP guaranty substitutes for counterparty-level margin).
- **Settlement clock (post-reform):** the morning unwind — previously as early as 6:30am, creating a large
  intraday credit exposure for clearing banks — was delayed to 3:30pm, mirroring the August 2011 tri-party
  reform. Net dealer positions in GCF typically settle 3:30-5:30pm ET, after FICC's netting run. Intrabank
  collateral-substitution mechanisms let dealers access/swap pledged securities intraday despite the absence of
  a morning unwind.
- **Collateral eligibility:** Fedwire-eligible securities only — Treasuries and Agency/GSE debt and MBS. Non-MBS
  agency debt appears to have been phased out of practical GCF use by ~2016-2017 (2018 mix: 76% agency MBS /
  24% UST).
- **Participants:** FICC netting members only (dealers, banks, GSEs) — no direct MMF or hedge-fund access
  (that access route is DVP sponsored repo, §1.3).
- **Publication:** the DTCC GCF Repo Index — a volume-weighted GCF rate/volume benchmark — publishes daily at
  approximately 3:30pm ET to DTCC's site, Bloomberg (GCFR page), and SIFMA's site, coinciding with the
  settlement window above.

### 1.3 FICC DVP (Delivery-versus-Payment) bilateral
- **Mechanics:** centrally cleared, but — unlike GCF — allows trading of *specific* securities rather than pure
  general collateral, and is not blind-brokered in the same anonymous fashion.
- **Sponsored repo (a sub-channel of DVP):** launched 2005 as a lend-only facility for non-FICC-members;
  expanded in 2017 to permit sponsored borrowing; expanded again in April 2019 (directly preceding t0) to add
  broker-dealers as a second tier of eligible sponsors alongside the pre-existing $5bn-equity-capital custodial-
  bank sponsors. A sponsored institution (an MMF or hedge fund meeting the Qualified Institutional Buyer
  standard) accesses the cleared market through an FICC-member sponsor, who guarantees the sponsored member's
  FICC obligations. Chief benefit: balance-sheet netting eligibility for the sponsor (a matched dealer book that
  cannot otherwise net for regulatory-capital purposes can net once both legs novate through FICC).
- **Where hedge-fund basis-trade financing partly lives:** only ~10% of total hedge-fund repo borrowing runs
  through sponsored DVP; the bulk of hedge-fund repo leverage sits in uncleared bilateral (§1.4).
- **Segmentation cost:** smaller dealers, without tri-party access, are confined to FICC-cleared venues (DVP/
  GCF) and — per Anbil/Anderson/Senyuz — faced funding costs roughly 1 percentage point higher than other FICC
  participants on Sept 16-17, 2019, precisely because they could not reach tri-party cash directly.

### 1.4 Non-centrally-cleared bilateral repo (NCCBR / "uncleared bilateral")
- **Mechanics:** pure OTC search market — cash investors and collateral providers deal directly, no custodian,
  no CCP. Widest dispersion of terms; least transparent segment by construction.
- **Role:** the primary venue for hedge-fund leverage (including Treasury cash-futures basis-trade financing)
  and the primary venue through which primary dealers extend repo lending to non-dealer clients.
  **No transaction-level data existed for this segment as of September 2019** — OFR's own working paper
  states this explicitly. Any 2019 sizing is necessarily a residual estimate (see ledger/dist arithmetic).
  Later retrospective evidence (OFR's NCCBR data-collection pilot, launched 2022 — well after this window) has
  characterized much dealer-to-hedge-fund UST financing in this segment as zero/very-low haircut; that
  characterization is flagged here as **retrospective judgment**, not a dated 2019 observation.

## 2. Rate mechanics and publication (SOFR/BGCR/TGCR — mapping onto the segments above)

- **TGCR** (Tri-Party General Collateral Rate) = tri-party (ex-GCF) general-collateral trades only.
- **BGCR** (Broad General Collateral Rate) = TGCR **plus** GCF Repo blind-brokered GC trades.
- **SOFR** = BGCR **plus** FICC DVP-cleared bilateral Treasury repo, with the lower quartile of DVP trades
  trimmed to exclude "specials" (security-specific low rates that do not reflect general funding conditions).
- **Publication timing — the stale-anchor mechanism:** all three rates for trade-date T publish the following
  business day (T+1) at approximately 8:00am ET. Because the bulk of each day's new repo is negotiated in the
  first one-to-two hours of the morning (see §3), dealers and MMFs price a new overnight trade each morning
  against a reference rate that is, by construction, one full business day stale — a structural reason price
  discovery lagged reality during the Sept 16-17 spike.
- **This node does NOT restate the daily SOFR/BGCR/TGCR/EFFR rate tables** — those arrive via the orchestrator's
  central pull from the NY Fed reference-rates API. This node's value-add is the segment structure and
  mechanics *underlying* those published numbers.

## 3. Why activity clusters in the morning (intraday clearing-cycle rationale)

Across all three data-visible segments (tri-party, GCF, DVP), the overwhelming majority of a day's volume is
negotiated within the first one-to-two hours of trading — commonly cited at 70-80% of a day's volume already
negotiated by late morning. Two explanations recur in the literature: (i) DVP and GCF settle slightly earlier
than tri-party because of settlement-timing differences between centrally-cleared and custodian-settled flows,
and (ii) market participants have historically pointed to clearing banks' 8:30am overdraft-fee assessment as an
incentive to square positions early. This morning-heavy concentration is precisely why the Fed's 9:00-9:11am
announcement (and even more so its delayed 9:55-10:10am execution — see conflicts) landed after most of the
day's cash had already changed hands on 9/17, muting the operation's immediate take-up (~$53bn awarded against
a $75bn offering).

## 4. GSE cash-placement rhythm

GSEs (Fannie Mae, Freddie Mac, FHLBs) are active cash providers in both GCF and tri-party. Fannie/Freddie build
up cash reserves in the ~5 days before their MBS principal-and-interest payment dates (pre-Uniform-MBS: the
15th for Freddie, 25th for Fannie) and invest that cash in repo in the interim. September 16, 2019 fell in the
narrow window just after Freddie's payment (float ending) and before Fannie's float-building began — a
plausible net cash-outflow window from repo markets layered directly onto the tax/settlement shock. FHLBs,
separately, are the dominant lender in the fed funds market and have, since April 2019 (when repo rates rose
consistently above IOER), increasingly also lent directly in repo — giving them a channel to arbitrage between
the two markets when rates diverge.


## Outlook (as of t0)

# MH-REPO — Outlook as of 2019-09-13 (contemporaneous framing only)

**Vintage discipline note:** this section describes what was anticipated *before* the event, reconstructed from
post-mortems' explicit characterization of contemporaneous market awareness. No dated (pre-9/17) primary-source
commentary snippet was independently retrieved this session (see open_questions) — the framing below rests on
the post-mortems' own repeated statements that the triggering events were "well anticipated."

## What was known and expected as of 9/13

Two calendar events converging on Monday, September 16, 2019 were **known well in advance and not considered
unusual in isolation**:

1. **Quarterly corporate tax payments** were due Sept 16 — a recurring date on which corporations habitually
   draw down money-market-fund balances to fund payments to the Treasury General Account, transiently reducing
   MMF assets (and hence repo-lending capacity) by an amount "in line with decreases observed on previous tax
   dates" (per the OFR and NY Fed post-mortems' framing of what was anticipated).
2. **Mid-month Treasury coupon settlement** — $78bn gross (about $19bn net of same-day CMB/coupon maturities)
   of new Treasury debt was scheduled to settle the same day, a routine mid-month auction-settlement event that
   both drains reserves (buyers fund the purchase from bank/MMF balances into the TGA) and adds to dealer
   Treasury inventories awaiting distribution.

Money-market desks and Fed watchers were explicitly described (in the post-mortems reconstructing this period)
as being "well aware that the occurrence of both events on the same day would lead to a drop in the level of
reserves, a reduction in cash available to be lent in the repo market, and an increase in the demand for cash in
that market." The expectation, in other words, was for a **routine, transient firming of repo rates around the
tax/settlement date** — consistent with prior tax-date patterns — not a multi-point spike or federal-funds-rate
breach.

## What was NOT anticipated

The post-mortems are unanimous that the **combination of (a) both shocks landing on the same calendar day,
(b) reserves already having fallen to their lowest level since 2011, and (c) segmented market structure
preventing price signals from reaching cash-rich lenders (MMFs) quickly enough** — was not something market
participants or the Fed had specifically flagged as an acute risk for this particular date. Reserve scarcity
itself had been a slow-building, widely-discussed condition through 2019 (the FOMC's own January 2019 statement
had already committed to maintaining an "ample" reserve regime), but the September 16-17 rate response was, in
the words of one post-mortem, unexpected precisely *because* similar shocks of comparable magnitude had
occurred on prior dates without triggering comparable rate pressure.

## Sponsored-repo and MMF backdrop entering the date

MMF assets under management had grown $251bn from April-August 2019 (pushing $235bn of incremental repo
lending, much of it through the FICC sponsored-repo channel) — but that trend had already reversed in early
August as funds rotated into term T-bills ahead of an expected FOMC rate cut at the September 17-18 meeting.
Entering September 13, the sponsored-repo/MMF funding cushion that had been building all summer was already
receding, a fact visible in contemporaneous fund-flow data but not obviously connected, ex ante, to tax-date
funding risk.

**Gap flagged:** a specific dated pre-event source (e.g., a Wrightson ICAP Money Market Observer note or dealer
research piece published before 9/17) was not independently retrieved this session to corroborate the "well
anticipated, not to this scale" framing with a true ex-ante primary document; the framing above is reconstructed
entirely from post-mortems' retrospective characterization of contemporaneous awareness.


## Open questions

- Exact NY Fed monthly tri-party/GCF statistics snapshot (one business day per month, ~7th business day, published ~11th business day) for August 2019 and September 2019 was NOT retrieved — the interactive data-visualization portal (newyorkfed.org/data-and-statistics/data-visualization/tri-party-repo) requires an interactive file download not accessible to this session's tools. General market commentary suggests total tri-party (all collateral, all tenors) in the >$2T/day zone circa 2019, but this was not confirmed to a specific reporting month. A direct data pull (CSV/XLS download from that portal) would resolve validation_anchors item 'Tri-party UST collateral ~$1.4-1.6T zone Aug 2019'.
- A GCF-SPECIFIC (as opposed to tri-party-specific) intraday rate print for September 17, 2019 was not independently isolated. Sources retrieved this session distinguish 'tri-party' (avg ~6%) and 'DVP interdealer' (max ~8%) series explicitly but do not present a GCF-only rate series for that date. The task's supplied validation anchor of 'GCF Treasury prints ~5-6% intraday average' may reference a data cut (e.g., the DTCC GCF Index itself, which was not directly queried for its 9/17 print) not covered by the documents retrieved here.
- Precise non-centrally-cleared bilateral repo (NCCBR / 'uncleared bilateral') size for September 2019 does not exist as directly observed data — OFR's own working paper states this explicitly. The $1.87T figure in this node's ledger/dist is a residual, order-of-magnitude estimate (plausible range $1.5-2.2T); a more authoritative circa-2019 estimate, if one exists in a source not retrieved this session (e.g., a contemporaneous Fed Board or IMF financial-stability estimate), would improve on this.
- Precise afternoon MMF NAV-strike / same-day-flow cutoff times, and precise per-fund-family sponsored-repo allocation cutoffs, were not sourced this session (would likely require ICI operational guidance or individual fund prospectus operational sections, not fetched).
- A dated, pre-event (before 2019-09-17) primary market-commentary source — e.g., a Wrightson ICAP Money Market Observer note, dealer research piece, or similar — to directly corroborate the outlook_md's 'well anticipated, not to this scale' framing was not independently retrieved; the framing rests on post-mortems' retrospective characterization of contemporaneous awareness.
- The exact per-collateral-class haircut schedule for the FICC DVP segment (analogous to the tri-party median-margin table sourced from SIFMA) was not located; DVP haircuts are described qualitatively as varying by specific security/counterparty rather than following a single published schedule.

## Conflicts

- Fed 9/17 operation ANNOUNCEMENT time: described as 'shortly after 9 a.m.' (NY Fed EPR paper; Wikipedia) versus a more precise '9:11am' figure surfaced in general web-search synthesis (not independently pinned to a primary-source quote this session). The NY Fed's own operating-policy statement gives the operation WINDOW but not an exact announcement minute. Logged as an unresolved minute-level discrepancy; the operation's SIZE ($75bn), collateral, and minimum bid rate (2.10%) are consistent across all sources.
- Fed 9/17 operation EXECUTION window: the OFR anatomy working paper's Figure 10 narrative places the liquidity-injection 'implementation' at 9:30am (matching the Desk's ORIGINALLY SCHEDULED window), while the NY Fed's own operating-policy statement for that day states the operation was RESCHEDULED to run 9:55-10:10am ET due to technical difficulties. This is a genuine conflict between an academic post-mortem's stated intervention time and the NY Fed's own operational record; this node's intraday_clock carries both, labeled as 'originally scheduled' vs. 'actual.'
- Segment taxonomy: whether GCF Repo counts as part of 'tri-party' (because it settles on BNYM's books) or as a distinct interdealer segment. NY Fed analytical papers (Afonso et al. EPR footnote 14; OFR anatomy paper Figure 2) explicitly adopt the latter (4 distinct segments) and this node follows that convention throughout — but market commentary and some data providers may bundle GCF into a broader 'tri-party' figure, which would explain part of the unresolved gap in validation_anchors around the tri-party UST collateral 'zone.'
- NY Fed 2019 annual open-market-operations report contains an internal tension: term repo operations are described narratively as 'mostly oversubscribed, with aggregate bids greater than or very close to the offering amount,' yet the same passage reports an average bid-to-cover ratio of 0.89 (which is, by the conventional bids/offered definition, UNDER-subscribed). Quoted as-is from the primary source in the ledger; not resolved this session — may reflect a non-standard bid-to-cover convention in the source or a mix effect across operations of differing offer sizes.
- Validation anchor 'tri-party UST collateral ~$1.4-1.6T zone Aug 2019' (task-supplied) could not be reconciled against this session's best directly-sourced tri-party figure ($300bn/day overnight UST ACTIVITY, a flow/turnover measure). These may describe different bases (outstanding stock across all tenors vs. new overnight origination flow) rather than being contradictory, but the reconciliation was not achieved with available tools this session.

## Sources

- [Anatomy of the Repo Rate Spikes in September 2019 (Working Paper 23-04)](https://www.financialresearch.gov/working-papers/files/OFRwp-23-04_anatomy-of-the-repo-rate-spikes-in-september-2019.pdf) — Office of Financial Research (Kahn, McCormick, Nguyen, Paddrik, Young) (Segment definitions/taxonomy (4-segment framework), intraday rate anecdotes (tri-party 6% avg, DVP 8% max on 9/16-17), Treasury settlement residual arithmetic ($78bn gross/$19bn net), MMF asset decline, NCCBR data-unavailability confirmation, GSE float-period detail, Fed-intervention pass-through regression, 'first operation since 2008' framing cross-context)
- [The Market Events of Mid-September 2019 (NY Fed Economic Policy Review 27:2, Aug 2021)](https://www.newyorkfed.org/research/epr/2021/epr_2021_market-events_afonso) — Federal Reserve Bank of New York (Afonso, Cipriani, Copeland, Kovner, La Spada, Martin) (Segment structure exhibits, sponsored-repo program history (2005/2017/April-2019 expansions), MMF AUM/repo-lending time series (Apr-Aug growth $251bn, Sept contraction), reserve decline ($65bn on 9/16), Fed response timeline (9/17 9am / 9/18 8:15am / 9/20 quarter-end series), JPMorgan 2017 tri-party exit, fed funds volume ($70-80bn/day))
- [The Market Events of Mid-September 2019 (NY Fed Staff Report No. 918, March 2020 — working-paper precursor to the EPR article above)](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr918.pdf) — Federal Reserve Bank of New York (Cross-validation of the EPR article's content (near-identical text/figures in working-paper form))
- [What Happened in Money Markets in September 2019? (FEDS Notes, Feb 27 2020)](https://www.federalreserve.gov/econres/notes/feds-notes/what-Happened-in-Money-Markets-in-September-2019-20200227.htm) — Federal Reserve Board of Governors (Anbil, Anderson, Senyuz) (Tri-party and FICC-cleared-bilateral overnight UST volume figures ($300bn/$700bn 'since 2017' averages), SOFR volume on 9/17 ($1.18T), segment definitions (triparty vs. FICC-cleared bilateral))
- [Are Repo Markets Fragile? Evidence from September 2019 (FEDS Working Paper 2021-028)](https://www.federalreserve.gov/econres/feds/files/2021028pap.pdf) — Federal Reserve Board of Governors (Anbil, Anderson, Senyuz) (Segmentation-cost finding (smaller dealers ~1pp higher funding cost 9/16-17 from lack of tri-party access))
- [September stress in dollar repo markets: passing or structural? (BIS Quarterly Review, Dec 2019)](https://www.bis.org/publ/qtrpdf/r_qt1912v.htm) — Bank for International Settlements (Avalos, Ehlers, Eren) (Intraday rate range (~700bp), FICC-cleared repo share of MMF lending (~20% by Sept 2019), large-bank reverse-repo asset concentration (~$300bn, 4 largest banks, end-June 2019), dealer balance-sheet constraint framing)
- [Statement Regarding Repurchase Operation (Sept 17, 2019)](https://www.newyorkfed.org/markets/opolicy/operating_policy_190917) — Federal Reserve Bank of New York (Open Market Trading Desk) (Authoritative operational record of the 9/17 operation: size ($75bn), original vs. rescheduled window (9:30-9:45 -> 9:55-10:10am ET), collateral eligibility, minimum bid rate (2.10%), per-dealer bid limits)
- [Statement Regarding Repurchase Operations (Sept 20, 2019)](https://www.newyorkfed.org/markets/opolicy/operating_policy_190920) — Federal Reserve Bank of New York (Open Market Trading Desk) (Quarter-end operations series announcement (term + overnight through 10/10/2019))
- [A Primer on the GCF Repo Service (NY Fed Staff Report No. 671)](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr671.pdf) — Federal Reserve Bank of New York (Copeland, Davis, Martin) (GCF blind-brokered/novation mechanics, no-haircut feature, post-reform unwind timing (6:30am -> 3:30pm), 3:30-5:30pm net settlement window, participant base (FICC netting members only))
- [DTCC GCF Repo Index Fact Sheet](https://www.dtcc.com/-/media/Files/Downloads/Clearing-Services/FICC/GCF-Repo-Index-Fact-Sheet.pdf) — DTCC / FICC (GCF Repo Index publication mechanics and timing (~3:30pm ET daily to DTCC/Bloomberg/SIFMA))
- [2019 US Repo Market Fact Sheet (published 2019-09-18)](https://www.sifma.org/wp-content/uploads/2019/09/US-Repo-Factsheet-2019-09-18.pdf) — SIFMA Research (Primary dealer gross repo/reverse-repo outstanding (2018 annual avg: $2.2T/$1.7T), GCF ADV and total par ($134.1bn/$33.3T, 2018), tri-party collateral composition and haircut-by-collateral schedule (2018), primary dealer list as of Sept 2019)
- [Tri-Party Repo Infrastructure Reform White Paper (May 2010)](https://www.newyorkfed.org/medialibrary/microsites/tpr/white_paper.pdf) — Federal Reserve Bank of New York / Payments Risk Committee Task Force (Pre-reform unwind/rewind mechanics baseline (8:30am unwind, intraday overdraft problem the reform later fixed); historical tri-party scale references (largest dealer positions >$400bn peak, >$100bn+ for largest individual cash investors))
- [Open Market Operations During 2019 (Annual report to the FOMC, published May 2020)](https://www.newyorkfed.org/medialibrary/media/markets/omo/omo2019-pdf.pdf) — Federal Reserve Bank of New York Markets Group (Fed repo-operation collateral composition (Q4 2019: 76% Treasury/23% agency MBS), bid-to-cover statistics, 'first operation since 2008' framing, FOMC target-range history table (2.00-2.25% through 9/18, cut to 1.75-2.00% effective 9/19))
- [Historical Proxies for the Secured Overnight Financing Rate (FEDS Notes, July 15 2019)](https://www.federalreserve.gov/econres/notes/feds-notes/historical-proxies-for-the-secured-overnight-financing-rate-20190715.html) — Federal Reserve Board of Governors (SOFR composition methodology (tri-party ex-GCF + GCF + FICC DVP, lower-quartile trim), publication-timing mechanism (T+1, ~8am ET))
- [The Dynamics of the U.S. Overnight Triparty Repo Market (FEDS Notes, Aug 2 2021)](https://www.federalreserve.gov/econres/notes/feds-notes/the-dynamics-of-the-us-overnight-triparty-repo-market-20210802.html) — Federal Reserve Board of Governors (Tri-party settlement timing (8-9am negotiation with a modest ~1pm secondary spike), relationship-based haircut/rate variation, custodial collateral-allocation-at-close description)
- [September 2019 events in the U.S. repo market](https://en.wikipedia.org/wiki/September_2019_events_in_the_U.S._repo_market) — Wikipedia (Cross-check timeline and take-up figure ($53bn awarded 9/17); secondary source only, press citations noted but not independently followed up (paywalled))
- [Fedwire Securities Service operating hours](https://www.frbservices.org/resources/financial-services/securities/operating-hours) — Federal Reserve Financial Services (Fedwire Securities Service standing cutoff schedule (interbank origination 15:15, reversal 15:30, FoP repositioning 19:00 ET))
- [Wholesale Services Operating Hours (Fedwire Funds Service)](https://www.frbservices.org/resources/financial-services/wires/operating-hours.html) — Federal Reserve Financial Services (Fedwire Funds Service standing close (18:30 ET, 2019 vintage))
- [Recent Developments in Hedge Funds' Treasury Futures and Repo Positions: is the Basis Trade 'Back'? (FEDS Notes, Aug 30 2023)](https://www.federalreserve.gov/econres/notes/feds-notes/recent-developments-in-hedge-funds-treasury-futures-and-repo-positions-20230830.html) — Federal Reserve Board of Governors (Retrospective chart description giving hedge-fund DVP sponsored-repo borrowing ~$150bn as of Oct 2019 (nearest available data point to t0))
- [Tri-Party/GCF Repo Statistics (data portal)](https://www.newyorkfed.org/data-and-statistics/data-visualization/tri-party-repo) — Federal Reserve Bank of New York (Identified as the authoritative source for monthly tri-party/GCF collateral-value snapshots; underlying Aug/Sep 2019 data table could NOT be retrieved this session (interactive download required) — see open_questions)
- [Reference Guide to U.S. Repo and Securities Lending Markets (NY Fed Staff Report No. 740, 2015)](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr740.pdf) — Federal Reserve Bank of New York (Baklanova, Copeland, McCaughrin) (Background/general structural reference only — explicitly 2015-vintage, pre-dates the FICC sponsored-repo program's prominence and 2017-2019 market evolution; not used for any 2019-dated quantitative figure)
