# STUB-ROW — Rest-of-World stub (lite)

Ledger fields: 10 | Dist: 0 | Edges: 4 | Open questions: 5 | Conflicts: 1

## Charter

# STUB-ROW -- Rest-of-World Stub (lite): Charter

## Role in the mechanism
STUB-ROW is not a deliberating counterparty; it is the thinnest possible representation of
"everything outside the US-dollar money-market core" that still touches the September 2019
mechanism, through three channels: (1) the Fed's **foreign repo pool** -- a standing, passive
overnight outlet for foreign official USD cash that competes at the margin with the private
repo market for the same liquidity; (2) **foreign official custody holdings** of USTs -- a
slow-moving demand backdrop, not a stress source; and (3) the **parent-bank reporting-date
calendar** that drives the quarter-end balance-sheet contraction modeled explicitly inside N12
(FBO branches). It also injects two dated, largely-irrelevant "tape noise" events: the ECB's
2019-09-12 easing package and the 2019-09-14 Saudi Aramco attack.

## Hard constraints (table)
| Item | Value | As-of | Tier |
|---|---|---|---|
| Foreign repo pool (WLRRAFOIAL, Wed level), nearest t0 | $290.6bn | 2019-09-11 | 1 |
| Foreign repo pool, acute-stress-week reading | $306.2bn | 2019-09-18 | 1 |
| Foreign repo pool, post-quarter-end reading | $285.6bn | 2019-10-02 | 1 |
| Foreign official custody holdings, total | $3,453.1bn | 2019-09-11 | 1 |
| ...of which marketable UST | $3,011.7bn | 2019-09-11 | 1 |
| ECB deposit facility rate (post-package) | -0.50% | 2019-09-12 | 1 |
| Japan fiscal half-year close | Sept 30 (recurring) | -- | 2 |
| EU calendar-quarter close (CRR leverage ratio) | Sept 30 (recurring) | -- | 1 |

## Response-function sketch 1 -- Foreign repo pool balance vs. US funding-rate spreads
Directional hypothesis only (tier 4 judgment; only 4-6 weekly points fall in/near the window --
not enough to fit a real elasticity):

- `Pool_t = f(private_repo_rate_t - pool_administered_rate, USD-funding-stress dummy, quarter-end dummy)`
- Mechanism: the pool is a standing, credit-risk-free overnight outlet for foreign central banks'
  USD cash management (distinct from, and pre-dating by decades, the 2020-vintage FIMA Repo
  *Facility* -- see calibration notes). In normal times foreign officials use the private market
  or short bills when the spread is attractive, and let balances build in the pool when it isn't,
  or simply for zero-search-cost cash management. Growth in the pool is cash that does NOT reach
  the private market -- a passive, marginal drain, analogous in spirit to the domestic ON RRP.
- Observed: the pool rose from $290.6bn (Wed 9/11, nearest reading to t0) to $306.2bn (Wed 9/18,
  the one weekly reading falling inside the acute stress week 9/16-9/20), a **+$15.6bn** move,
  then fell to $285.6bn by the first post-quarter-end reading (Wed 10/2) -- a **-$20.6bn** round
  trip. Directionally consistent with "foreign official cash sought the standing, simple outlet
  during the acute private-market turmoil, then unwound" -- but weekly granularity cannot
  separate this from routine noise or unrelated reserve-management decisions. Do not calibrate a
  tight elasticity from four points.
- Net effect on the crisis mechanism: second-order. The pool is ~$300bn against a ~$1.4tn
  reserves-constrained system and a >$1tn/day gross repo market; even a $15-20bn swing is small
  next to the ~$120bn Treasury-driven reserve drain (Aug 14-Sept 17) the BIS post-mortem
  identifies as structurally central. Model as a small, slow, mostly-exogenous stock, not a
  stress amplifier.

## Response-function sketch 2 -- Foreign official UST demand vs. hedged yields
- `Demand_t = f(FX-hedged USD-UST yield pickup over domestic safe assets [JGB, Bund], reserve-
  accumulation policy, valuation effects)`
- Mechanism: reserve managers reallocate slowly (monthly-to-quarterly cadence), driven by hedged
  relative yield and reserve-adequacy targets -- not by a 3-5 day domestic repo-rate spike. The
  ECB's 9/12 package (deposit rate to -0.50%, APP restart, open-ended easing guidance) pushes
  euro short rates further negative, which mechanically widens the FX-hedged pickup of USTs over
  Bunds for euro-based reserve managers -- a mild, slow-acting tailwind for accumulation, not a
  Sept-16-repo-relevant flow.
- Observed: custody holdings were materially flat across the only two in/near-window H.4.1
  readings found ($3,453.1bn on 9/11 -> $3,458.6bn on 9/25, +$5.5bn, +0.16%) -- consistent with
  "official reserve managers did not react to the repo spike," the expected null result for this
  channel over a 5-day funding event.
- Net effect: essentially none at this frequency during the simulation window. This channel
  matters for the multi-year accumulation trend, not for the Sept-2019 stress episode. Model as
  a near-constant/frozen stock across 9/13-10/11.

## Response-function sketch 3 -- Quarter-end contraction intensity (feeds N12)
- `Contraction_t = g(days_to_nearest_parent_reporting_date, home_regime in {US, EU, Japan},
  leverage-ratio/G-SIB-score headroom)`
- Mechanism (general banking-structure literature; retrospective calibration only -- see below):
  banks facing PERIOD-END (point-in-time, not daily-average) regulatory ratio calculations have a
  one-shot incentive to shrink low-margin, balance-sheet-heavy businesses (repo, especially
  matched-book/reverse-repo) right at the snapshot date, then rebuild the next day. Literature
  order-of-magnitude: system-wide repo-book contraction ~12.5% into quarter-ends, up to ~25% into
  year-ends (general finding, NOT Sept-2019-specific -- treat as a tier-3 prior, not a
  measurement).
- 2019-09-30 is a **confluence date**: simultaneously (a) Japan's fiscal half-year close (FY runs
  April-March; MUFG/SMBC/Mizuho and their US branches/agencies report here), (b) the EU's Q3
  calendar-quarter close (CRR leverage-ratio point-in-time reporting -- the pre-2021 quarterly-
  averaging reform had not yet happened, so the snapshot-shrinking incentive was fully live in
  2019), and (c) the ordinary US calendar-quarter close. This is why N12's charter should treat
  9/30 as materially different from an ordinary month-end (e.g., 8/31): three separate
  regulatory regimes' snapshot dates stack on the same day, compounding rather than merely adding
  to the contraction incentive.
- Parametrize N12's 9/30 pullback intensity off the literature's ~12.5-25% prior, scaled up for
  the confluence (tier 4 judgment -- no Sept-2019-specific quantification of FBO repo-book
  contraction was found within budget; flagged as an open question).

## Parent-bank reporting-date calendar (for N12)
| Date | Regime | Event | Balance-sheet implication |
|---|---|---|---|
| Ordinary month-ends (e.g. 8/31) | All | Routine month-end | Mild/routine; no public point-in-time ratio snapshot for EU/Japan |
| 2019-09-30 | Japan | Fiscal half-year close (FY = Apr-Mar) | Megabank + US branch/agency balance-sheet compression |
| 2019-09-30 | EU (CRR) | Calendar Q3 close | Leverage-ratio point-in-time disclosure (pre-2021 averaging reform) |
| 2019-09-30 | US | Calendar Q3 close | Routine US disclosure cadence (Call Report / FR Y-9C); US regime less window-dressing-prone per the literature's US-vs-EU/Japan asymmetry finding |
| 2020-03-31 (outside window) | Japan | Fiscal year-end | Context only |

## Calibration notes (retrospective sources -- used only to set parameter priors, never injected as t0 beliefs)
- BCBS Working Paper 42 ("Banks' window-dressing"), BIS Working Paper 960 ("Is window dressing by
  banks systemically important?"), an ECB working paper on window dressing of regulatory metrics
  in repo, and Kikuchi/Wong/Zhang (Journal of Regulatory Economics, 2019) on quarter-end spikes in
  the Japanese-yen Libor-OIS spread -- all used only to set the ~12.5%/~25% order-of-magnitude
  prior and the "EU/Japan quarter-end-only reporting vs. US" asymmetry. Publication dates for
  several of these were not confirmed as pre-2019-09-13, so all are marked retrospective; the
  underlying institutional facts they describe (Basel III point-in-time quarterly leverage-ratio
  disclosure since ~2015; Japan's April-March fiscal year) predate and were knowable at t0, and
  non-retrospective sources (Bank of Japan, Japan FSA) corroborate the calendar facts
  independently of the academic literature.
- The BIS Quarterly Review (Dec 2019) article dedicated to the Sept-2019 stress ("September
  stress in dollar repo markets: passing or structural?") was fetched directly and does **not**
  mention foreign banks, Japanese banks, or quarter-end dynamics at all -- its causal account is
  entirely US-domestic (Treasury cash-management drain of >$120bn reserves Aug14-Sept17, UST/
  reserves concentration at the four largest banks, hedge-fund repo demand growth, market
  "hysteresis"/thinned market-making). This is an important negative finding: the RoW/window-
  dressing channel is not part of the mainstream Sept-2019 causal narrative for the 9/16-9/17
  spike; it is carried here as a slower-moving structural backdrop feeding N12's 9/30 behavior,
  not as a driver of the spike itself.

## Not modeled as an agent
STUB-ROW has no deliberation loop, "scar tissue," or decision style -- it is a data/context node.
`relationship_memos` and `intraday_clock` are intentionally empty per this node's output schema.


## Outlook (as of t0)

# STUB-ROW outlook, as of 2019-09-13 (Friday, t0)

As of t0, the single piece of RoW-relevant news in scope is the European Central Bank Governing
Council's policy package announced the previous day, Thursday 2019-09-12: the deposit facility
rate was cut 10bp to **-0.50%**; a two-tier system was introduced exempting part of banks'
excess-liquidity holdings from the negative rate; net purchases under the asset purchase
programme (APP) restart at **EUR20bn/month from 2019-11-01** with open-ended forward guidance
("as long as necessary to reinforce the accommodative impact of its policy rates, and to end
shortly before it starts raising the key ECB interest rates"); and TLTRO-III terms were
sweetened (maturity extended to three years; rate tied to the deposit facility rate for banks
that exceed lending benchmarks). Main refinancing (0.00%) and marginal lending (0.25%) rates were
unchanged. Source: ECB press release, 2019-09-12.

## Implications knowable at t0 for the three RoW channels this node carries

**Foreign repo pool.** No reason, as of 9/13, to expect unusual behavior around the 9/16 US tax
date or the 9/30 quarter-end. The most recently published (Wednesday 9/11) level, $290.6bn, sits
in its ordinary multi-month range. The ECB package is a euro-rates event, not a USD-funding
event; nothing in it signals an imminent change in foreign officials' USD cash-management
pattern.

**Foreign official UST demand.** The ECB package pushes euro short rates further negative and
extends easing into 2020, which -- if anything -- modestly widens the FX-hedged pickup of USTs
over Bunds for euro-based reserve managers going forward. This is a slow, structural tailwind,
not something that would manifest over a single week; no near-term change in demand behavior is
expected as of t0.

**Parent-bank reporting calendar.** FBO parents (Japanese and European) are heading into their
routine, long-anticipated September 30 balance-sheet snapshot date -- Japan's fiscal half-year
close and the EU calendar-quarter close are recurring features of the regulatory calendar that
treasury desks plan around every quarter. Nothing about the ECB package changes that calendar or
its incentives.

No other RoW-relevant news is in scope as of 2019-09-13. (The Saudi Aramco drone/missile attack
on the Abqaiq and Khurais facilities does not occur until the following day, Saturday 2019-09-14
-- by construction it is outside this t0 outlook and appears only in the dated event stream /
validation anchors below, not here.)

## Summary
This node's t0 outlook is deliberately thin: none of the three RoW channels it carries were, as
of 9/13, expected to be active drivers of the 9/16-9/17 stress -- that mechanism runs through the
domestic tax-and-settlement channel modeled elsewhere (N02, N06, N10, N11, N31). STUB-ROW's role
in the t0 outlook is to confirm ordinary, unremarkable conditions in its three channels, not to
forecast any foreign contribution to the crisis.


## Open questions

- Exact administered rate paid on the pre-existing (pre-2020) foreign repo pool overnight investment in Sept 2019 was not found in primary sources within budget -- left null in the E04 edges rather than invented. This is distinct from, and predates, the FIMA Repo Facility (created 2020-03-31, standing 2021-07-28), which did not exist at t0; care was taken not to conflate the two in this write-up, but downstream consumers should re-verify the distinction if the rate becomes load-bearing for the simulation.
- No in-window foreign-official UST FLOW data exists: TIC data publish ~6-7 weeks lagged (the Sept-2019 TIC report was released mid-November 2019, after window end 10/11). Only the custody-holdings STOCK (weekly, H.4.1) was available as a proxy, and it is flat -- genuine flow dynamics (if any) are unobserved within this module's window.
- Whether the foreign repo pool's rise across the 9/16-9/20 stress week (evidenced only by the single 9/18 Wednesday print, +$15.6bn vs 9/11) is causally linked to the crisis, vs. routine week-to-week noise, cannot be established -- no daily series is published for this memo item. Treat charter_md sketch 1 as a hypothesis, not a fitted relationship.
- The Fortune (2019-10-14) Aramco/petrodollar-outflow theory is speculative, sourced to unnamed 'senior repo bankers,' and not corroborated by the structural post-mortems reviewed (BIS QR Dec 2019, OFR 2023). Carried in the ledger as a flagged minority view only, per the mission's request to note contemporaneous coverage -- not adopted as fact.
- No source was found that quantifies Japanese (or other FBO parent) US-branch repo-book contraction specifically at 2019-09-30 -- the one Sept-2019-stress-specific BIS article fetched (Dec 2019 QR) does not discuss foreign banks or quarter-end effects at all. The ~12.5%/~25% contraction magnitudes used in charter_md sketch 3 are general, retrospective, non-2019-specific literature values (tier 3 prior for N12 calibration), not a measurement of the actual Sept-2019 event.

## Conflicts

- Foreign repo pool level, week ended 2019-09-11: FRED WLRRAFOIAL (centrally pulled by the orchestrator) reports $290,638mn; a direct WebFetch read of the Fed H.4.1 release text for the same week (federalreserve.gov/releases/h41/20190912/) reported $290,014mn -- a ~$624mn (~0.2%) difference. Both are nominally tier-1 reads of the same underlying published figure; the gap is most plausibly a WebFetch summarization/transcription artifact rather than a genuine data discrepancy (WebFetch passes page content through an auxiliary model rather than returning raw table cells verbatim). Resolution: the FRED series value ($290.638bn) is retained as authoritative per the run's central-pull convention; the H.4.1-read value is kept in ledger notes for transparency.

## Sources

- [Reverse Repurchase Agreements: Foreign Official and International Accounts: Wednesday Level (WLRRAFOIAL)](https://fred.stlouisfed.org/series/WLRRAFOIAL) — FRED / Federal Reserve Bank of St. Louis (series sourced from Fed H.4.1) (Foreign repo pool balance, weekly Wednesday levels Sept-Oct 2019 (centrally pulled by orchestrator; cited per instruction, not re-fetched))
- [H.4.1 Release--Factors Affecting Reserve Balances-- September 12, 2019 (week ended 2019-09-11)](https://www.federalreserve.gov/releases/h41/20190912/) — Board of Governors of the Federal Reserve System (Foreign repo pool cross-check; foreign official custody holdings total and breakdown at t0)
- [H.4.1 Release--Factors Affecting Reserve Balances-- September 26, 2019 (week ended 2019-09-25)](https://www.federalreserve.gov/releases/h41/20190926/) — Board of Governors of the Federal Reserve System (Foreign official custody holdings one-week-later comparison (stability check))
- [Monetary policy decisions (Governing Council), 12 September 2019](https://www.ecb.europa.eu/press/pr/date/2019/html/ecb.mp190912~08de50b4d2.en.html) — European Central Bank (ECB 9/12 easing package: deposit rate, tiering, APP restart, TLTRO-III, forward guidance)
- [US crude oil jumps 15% after drone strikes disrupt Saudi crude production](https://www.cnbc.com/2019/09/15/us-crude-oil-jumps-15percent-after-drone-strikes-disrupt-saudi-crude-production.html) — CNBC (Aramco attack market impact, WTI move)
- [Oil Prices Jump Following Drone Attack On Saudi Oil Facility](https://www.npr.org/2019/09/16/761118726/oil-prices-jump-following-drone-attack-on-saudi-oil-facility) — NPR (Aramco attack market impact, corroboration)
- [Aramco attack: Worst disruption ever sends oil prices soaring](https://www.aljazeera.com/economy/2019/9/16/aramco-attack-worst-disruption-ever-sends-oil-prices-soaring) — Al Jazeera (Aramco attack scale (5.7 Mb/d outage) and Brent price move)
- [Traders Are Beginning to Suspect a Saudi Connection to the Repo Market Meltdown](https://fortune.com/2019/10/14/fed-repo-market-crisis-saudi-arabia/) — Fortune (Minority/speculative contemporaneous press theory on Aramco-repo linkage (flagged as unconfirmed))
- [September stress in dollar repo markets: passing or structural?](https://www.bis.org/publ/qtrpdf/r_qt1912v.htm) — Bank for International Settlements, BIS Quarterly Review December 2019 (Primary post-mortem causal account of the Sept-2019 spike; confirms absence of Aramco/foreign-bank/quarter-end discussion)
- [OFR Identifies Factors That May Have Contributed to the 2019 Spike in Repo Rates](https://www.financialresearch.gov/the-ofr-blog/2023/04/25/ofr-identifies-factors-that-may-have-contributed-to-the-2019-spike-in-repo-rates/) — US Office of Financial Research (Retrospective corroboration of tax/settlement/reserve-scarcity causal narrative (no Aramco mention))
- [September 2019 events in the U.S. repo market](https://en.wikipedia.org/wiki/September_2019_events_in_the_U.S._repo_market) — Wikipedia (Secondary synthesis/cross-check of causal narrative and event timeline)
- [Basel Committee on Banking Supervision Working Paper 42: Banks' window-dressing](https://www.bis.org/bcbs/publ/wp42.pdf) — Bank for International Settlements / Basel Committee on Banking Supervision (Quarter-end/year-end repo contraction magnitude prior; EU point-in-time leverage-ratio reporting context)
- [BIS Working Papers No 960: Is window dressing by banks systemically important?](https://www.bis.org/publ/work960.pdf) — Bank for International Settlements (Quarter-end/year-end repo contraction magnitude prior)
- [Window dressing of regulatory metrics: evidence from repo markets](https://www.ecb.europa.eu/pub/pdf/scpwps/ecb.wp2771~fc55bab0d6.en.pdf) — European Central Bank (Working Paper Series) (EU bank window-dressing evidence/context)
- [Risk of window dressing: quarter-end spikes in the Japanese yen Libor-OIS spread](https://link.springer.com/article/10.1007/s11149-019-09393-w) — Journal of Regulatory Economics (Springer) (Japanese-bank quarter-end window-dressing evidence)
- [Accounting Rules of the Bank of Japan / BOJ half-year account practice](https://www.boj.or.jp/en/about/account/kkaikei.htm) — Bank of Japan (Confirming Japan's April-March fiscal year and September 30 half-year close convention)
- [Overview of major banks' financial results](https://www.fsa.go.jp/en/regulated/bank/index.html) — Japan Financial Services Agency (Confirming Japanese megabank half-year (Sept 30) reporting convention)
- [MUFG Consolidated Summary Report (six-month period ended September 30) -- illustrative filing](https://www.mufg.jp/dam/ir/fs/2025/pdf/summary2509_en.pdf) — Mitsubishi UFJ Financial Group (Illustrating the recurring Sept-30 half-year reporting format (not a 2019-dated document; convention itself predates 2019))
- [Repo and Reverse Repo Agreements](https://www.newyorkfed.org/markets/domestic-market-operations/monetary-policy-implementation/repo-reverse-repo-agreements) — Federal Reserve Bank of New York (Foreign repo pool / pooled overnight investment mechanics; distinguishing from ON RRP)
- [Central Bank & International Account Services](https://www.newyorkfed.org/markets/central-bank-and-international-account-services) — Federal Reserve Bank of New York (Foreign repo pool / FIMA account-holder services description)
- [Foreign and International Monetary Authorities (FIMA) Repo Facility](https://www.federalreserve.gov/monetarypolicy/fima-repo-facility.htm) — Board of Governors of the Federal Reserve System (Confirming the FIMA Repo Facility is a distinct, 2020-vintage facility not present at t0 (anachronism check))
