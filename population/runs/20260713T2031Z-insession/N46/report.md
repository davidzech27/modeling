# N46 — FICC — GCF Repo & Sponsored Repo (Fixed Income Clearing Corporation / Government Securities Division)

Ledger fields: 30 | Dist: 0 | Edges: 3 | Open questions: 6 | Conflicts: 2

## Charter

# N46 -- FICC (GCF + Sponsored Repo CCP): Charter

## What FICC/GSD is
The **Government Securities Division (GSD) of the Fixed Income Clearing Corporation (FICC)**, a wholly-owned
DTCC subsidiary, is the sole U.S. central counterparty (CCP) for cleared Treasury and agency-MBS repo. It
novates trades -- becoming buyer to every seller and seller to every buyer -- across three related but
operationally distinct services as of September 2019: **GCF Repo**, the **DVP (Delivery-versus-Payment)
service**, and, as a sub-segment of DVP, the **Sponsored Repo Service**. (A fourth service, "Sponsored
General Collateral," did not yet exist in Sept 2019 -- it launched September 2021 and is out of scope here.)

## 1. GCF Repo -- blind-brokered interdealer protocol
- GCF Repo lets FICC/GSD dealer members trade **general-collateral** repo (any security within a broad class,
  not a specific CUSIP) anonymously through inter-dealer broker (IDB) screens throughout the day, without
  requiring intraday trade-for-trade DVP settlement. Trades are executed blind (counterparty-anonymous) on
  IDB platforms; FICC novates each executed trade so that both original counterparties end up facing FICC,
  not each other.
- Settlement occurs on Bank of New York Mellon's tri-party platform at end of day (members settle a single
  net position), even though GCF is centrally cleared (this is why GCF is sometimes miscategorized as
  "tri-party" -- functionally it belongs with the **interdealer** market, alongside DVP, because it is
  centrally cleared and blind-brokered, unlike the genuinely bilateral, relationship-based, non-centrally-
  cleared tri-party segment where dealers borrow from MMFs/asset managers).
- Only two CUSIPs qualify for the published **DTCC GCF Repo Index**: U.S. Treasury <30yr (371487AE9) and
  FNMA/FHLMC fixed-rate MBS (371487AL3); the Index is the par-weighted average of that day's overnight rate
  on each CUSIP, published on DTCC's site and Bloomberg (GCFR) ~3:30pm ET daily, and to SIFMA monthly. GCF
  Repo transaction data also feeds directly into the Fed's SOFR and BGCR benchmarks (BGCR = tri-party-ex-GCF
  + GCF; SOFR = BGCR + cleared bilateral DVP), so a GCF dislocation propagates mechanically into SOFR same-day.
- GCF activity (par amount submitted for clearing) has been in decade-long secular decline: from an average
  daily par of ~$160bn (Treasury class, 2010) to ~$32bn (2018), as balance-sheet-constrained dealers shifted
  volume toward bilateral and sponsored channels post-Basel III.

## 2. FICC DVP service and the Sponsored Repo Service
- **DVP** is FICC's other core repo service: members must specify the exact securities delivered/received
  (not general collateral), and each member settles its own net DVP position via its own arrangements (not
  BNYM tri-party). DVP is open only to **direct clearing members**.
- **Sponsored Repo** (the "Sponsored DVP Service") extends indirect access to FICC's DVP CCP to
  non-dealer institutions that meet the SEC's **Qualified Institutional Buyer (QIB)** standard -- chiefly
  **money market funds** (as cash lenders / sponsored lending) and **hedge funds** (as cash borrowers /
  collateral providers / sponsored borrowing). A direct clearing member sponsoring such an entity becomes a
  "Sponsoring Member" and must **guarantee to FICC all obligations of its sponsored members**.
- Program history: launched 2005 (lending-only, small); **expanded 2017** to allow sponsored entities to also
  *borrow* cash; **expanded again in ~March/April 2019** (SEC order, Federal Register publication 2019-04-04,
  "Order Approving a Proposed Rule Change To Expand Sponsoring Member Eligibility in the GSD Rulebook")
  creating a **second tier of eligible Sponsoring Members including broker-dealers** -- previously only
  custodial banks with >=$5bn of equity capital could sponsor. This is the rule change specifically
  referenced in this node's mission brief; it had been in effect only ~5 months by the Sept-13-2019 target date.
- **Netting benefit (the core economic rationale for dealers):** because FICC novation makes every sponsored
  trade face FICC as counterparty, a dealer that both borrows from Sponsored Entity A and lends to Sponsored
  Entity B can **net those two exposures on its balance sheet** (same counterparty = FICC), reducing
  regulatory-capital/leverage-ratio cost versus the equivalent pair of uncleared bilateral trades (which
  cannot net because the true counterparties, A and B, differ). This netting benefit is what makes sponsored
  repo attractive precisely when dealer balance-sheet space is scarce (e.g., month-end, or when accommodating
  a surge in customer funding demand) -- and, symmetrically, its withdrawal (an MMF pulling sponsored cash
  back) directly *raises* a dealer's marginal intermediation cost.

## 3. Clearing Fund / margin model
- Each GSD member posts a risk-based **"Required Fund Deposit"**; the aggregate of all members' deposits is,
  collectively, the **Clearing Fund** (FICC's mutualized default-fund/initial-margin resource). GSD margin
  model type = **Historical Simulation + Haircut** (a VaR-style approach): 99% confidence interval, 3-business-day
  assumed holding/liquidation period, 10-year-plus historical look-back (from Jan-1-2008 forward, including the
  2008 crisis and, from late 2019 onward, the Sept-2019 spike itself).
- FICC additionally maintains **Kccp** (a qualifying-CCP own-capital contribution, ~$0.59bn for GSD as of
  Q4-2019) and a **Capped Contingency Liquidity Facility (CCLF)** -- a separate, rules-based *liquidity*
  backstop (~$108bn for GSD, Q4-2019) that sits alongside, not inside, the margin/default-fund regime.
- FICC/GSD **does make intraday margin calls** as routine practice (confirmed by its own CPMI-IOSCO
  disclosure language: "call amount would be inclusive of any intraday calls made"); the largest single-day
  aggregate GSD initial-margin call disclosed for the Q4-2019 reporting window was **$3.53bn** (not
  specifically dated to a September event in the sources reviewed for this node).
- DvP settlement discipline: **100% of GSD settlement value and volume** (across both GCF and non-GCF/DVP
  services) uses a delivery-versus-payment mechanism.

## 4. Procyclicality note
Historical-simulation VaR margin is mechanically procyclical: a look-back-window model that has just lived
through a multi-sigma one-day rate spike (like 9/17/2019's ~6% GCF Treasury print, ~30x the prior week's
spread over fed funds) will, on subsequent recalculation, raise its margin/haircut requirement precisely when
liquidity is already scarce -- the classic margin-spiral risk flagged generically for VaR-based CCP models.
FICC's disclosure shows some mitigating design features specific to its MBS book (e.g., a "Blackout Period
Exposure Adjustment" that recalibrates GCF Clearing Fund requirements around MBS factor/paydown dates), and a
NSCC-only "Margin Requirement Differential" component aimed at intraday-versus-next-day VaR gaps -- but no
disclosed GSD-specific anti-procyclicality buffer (e.g., no "Coverage Component" reported for GSD, unlike
NSCC). A 6% single-day GCF print of the kind observed 9/17/2019, if it entered a VaR model's look-back window,
would mechanically push up subsequent Required Fund Deposits for GCF-heavy members -- a channel to model
explicitly if simulating margin-call dynamics into the 9/30 quarter-end echo.

## 5. Relationship to the broader Sept-2019 mechanism
FICC/GSD is not merely a passive pipe: the **withdrawal of MMF cash from the Sponsored Repo channel** on
9/16-9/17/2019 (part of a broader ~$60bn cumulative MMF repo-lending pullback, Aug 20-Sept 17) is one of the
two mechanisms the NY Fed's own post-mortem (Afonso et al. 2021) identifies as central to the spike -- the
other being aggregate reserve scarcity. As sponsored MMF lending fell, U.S. GSIBs stepped in to fill the gap
(notably 9/16-9/17), but at a higher marginal intermediation cost because they lost the sponsored-program's
netting benefit on the incremental dollar -- a cost that shows up as a widening GSIB tri-party-borrow /
FICC-DVP-lend spread that "ticked up... before skyrocketing on September 17 itself." Hedge-fund sponsored
*borrowing* (the basis-trade narrative) is explicitly found by OFR's own transaction-level analysis to have
played only a minor role (~$8bn net increase 9/17-18).


## Outlook (as of t0)

# N46 -- Outlook as of 2019-09-13 (t0)

*(Infrastructure node -- kept brief per mission brief; strictly what would have been knowable/expected looking
forward from Friday 9/13/2019, before the stress materialized.)*

- **Calendar-known events already on the map:** market participants and the Fed knew, well before 9/13, that
  Monday 9/16 would combine the quarterly corporate-tax date with settlement of a recent Treasury coupon
  auction -- a combination that reliably produces *some* seasonal repo-rate firming and has done so at prior
  tax/settlement dates without prior incident. Quarter-end (9/30) was likewise a known, recurring source of
  dealer balance-sheet-driven repo tightness. Nothing about the calendar itself flagged an unusual event.
- **Background reserve-scarcity commentary already circulating:** the FOMC's Jan-2019 statement committed to
  an "ample reserves" implementation regime, and commentary earlier in 2019 (e.g., the March-2019
  "why the Fed should create a standing repo facility" St. Louis Fed blog) had already flagged that the Fed's
  ongoing balance-sheet runoff was pushing aggregate reserves toward levels where money-market friction could
  reappear -- but this was a slow-moving, widely-discussed structural concern, not a specific forecast of a
  September event, and reserves (~$1.4tn) were still well above pre-2008 norms in absolute terms.
- **FICC/Sponsored-Repo specifically:** the April-2019 expansion of Sponsoring Member eligibility (adding a
  broker-dealer sponsor tier) was recent news as of 9/13 -- the expectation among market participants would
  have been for continued, gradual growth in sponsored-program participation and volume, not for the program
  to become a *stress-transmission* channel. There is no evidence in sources reviewed that FICC, DTCC, or the
  Fed anticipated the sponsored-repo/MMF-withdrawal dynamic that materialized 9/16-9/17.
- **GCF Repo Index** was trading in its normal recent range (Treasury class ~2.2-2.3% through the first half
  of September) with no indication in the published series of unusual stress heading into the weekend of
  9/13-9/15.
- Net expectation as of 9/13: a routine, closely-watched but not alarming run-up to a known tax/settlement
  date and quarter-end, against a backdrop of gradually tightening (but not yet obviously "scarce") reserves.


## Open questions

- Precise GCF Repo average daily par volume (Treasury class) specifically for Aug/Sept 2019 -- only a CY2018 annual average ($32.4bn/day, DTCC via SIFMA fact sheet published 2019-09-18) was located; no monthly/quarterly 2019 figure found within budget.
- Precise FICC Sponsored Repo program outstanding balance / peak specifically as of Sept 2019 -- only bracketing endpoints (Mar-2017, Mar-2021) and a qualitatively-read chart (Afonso et al. 2021 Chart 5) were located; consistent with but not a precise confirmation of the brief's $100-185bn validation-anchor zone.
- Precise number of FICC Sponsoring Members and Sponsored Members specifically as of Sept 2019 -- only Mar-2017 (~1 sponsor / ~1,422 sponsored) and end-2020 (~27 sponsors / ~1,894 sponsored) endpoints were located.
- FICC/GSD Clearing Fund size specifically as of Q3-2019 (9/30/2019) -- the officially published CPMI-IOSCO quantitative disclosure located and used here is dated Q4-2019 (12/31/2019); a Q3-2019-labeled workbook was found at a plausible DTCC URL but appeared to be an internal DTCC working file (contained an internal 'Contacts' tab with named staff and approval routing, unlike DTCC's normal clean public disclosure PDFs) and was deliberately not used or retained -- see conflicts.
- No FICC-specific dollar figure was found, within this session's sources, for an intraday margin call made specifically on 9/16 or 9/17/2019 (the post-mortems reviewed discuss the MMF sponsored-repo pullback and GSIB step-in mechanism in detail, and FICC's own Q4-2019 disclosure confirms intraday calls are routine practice and discloses a $3.53bn single-day peak call somewhere within Q4-2019, but nothing ties a figure to a specific September date).
- FICC DVP (non-GCF bilateral cleared repo) average daily volume specifically for 2019 -- only a stale ~2016-vintage figure (~$400bn/day, from a 2017 Fed note covering Aug-2014-Oct-2016 data) and a much later 2020-2024 average (~$1,086bn/day interdealer DVP, from Copeland & Kahn 2024) were located; neither is a valid 2019 point and neither is used as a 2019 ledger value.

## Conflicts

- A search-engine-synthesized claim stated FICC sponsored repo 'climbed from approximately $30 billion in daily volume in early 2017 to peak at over $525 billion in March 2019.' This conflicts with Copeland & Kahn (NY Fed Staff Report 1140, 2024), which reports the 'aggregate price of Sponsored Member Trades' at only $32.2bn (Mar-2017) rising to $286bn (Mar-2021) -- a $525bn peak in March 2019 would imply an implausible subsequent multi-year decline back to $286bn by 2021 that is not described or charted anywhere in that paper (whose own Figure 4 shows combined sponsored lending+borrowing still under ~$350bn even in 2020-2022, only exceeding $500bn around 2023). Treated as an unreliable/garbled claim (likely conflating a much later daily-volume figure with the March-2019 date) and NOT used in the ledger.
- A search-engine synthesis separately asserted 'money market funds reported holding $138 billion of sponsored repos as of December 2018,' without a traceable specific primary source URL. Retained only as an unverified secondary data point in ledger notes (not as a sourced ledger value) because it could not be independently confirmed to a specific citable document within this session's budget.

## Sources

- [DTCC GCF Repo Index -- historical data workbook (Data 2005-2020 sheet)](https://www.dtcc.com/data/GCF_Index_Graph.xlsx) — DTCC (Primary daily GCF Repo Index rate series (Treasury & MBS classes), 2005-2020, including the full 9/13-10/11/2019 window.)
- [DTCC GCF Repo Index Fact Sheet (Jan 2022 pub. date, describes stable/unchanged methodology)](https://www.dtcc.com/-/media/Files/Downloads/Clearing-Services/FICC/GCF-Repo-Index-Fact-Sheet.pdf) — DTCC (GCF Repo Index methodology, publication mechanics, CUSIP composition, calculation formula.)
- [CPMI-IOSCO Quantitative Disclosures for Central Counterparties -- FICC and NSCC, as of December 31, 2019](https://www.dtcc.com/-/media/Files/Downloads/legal/policy-and-compliance/CPMI-IOSCO-Quantitative-Disclosure-Results-2019-Q4-1.pdf) — DTCC/FICC (Clearing Fund / Required Fund Deposit size, Kccp, margin model type, backtest coverage, max IM call, VM flows, CCLF, DvP %, clearing-member counts (Q4-2019 vintage, nearest clean public disclosure to the Sept-2019 target date).)
- [Anatomy of the Repo Rate Spikes in September 2019 (OFR Working Paper 23-04)](https://www.financialresearch.gov/working-papers/files/OFRwp-23-04_anatomy-of-the-repo-rate-spikes-in-september-2019.pdf) — Office of Financial Research / Federal Reserve Board / Federal Reserve Bank of Dallas / U.S. Treasury (Intraday GCF/DVP/tri-party rate and volume dynamics 9/16-9/18, market-segment structure, hedge-fund sponsored-borrowing role (found minor), MMF asset/repo-lending data, Fed intervention timing detail.)
- [Repo Intermediation and Central Clearing: An Analysis of Sponsored Repo (NY Fed Staff Report 1140)](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr1140.pdf) — Federal Reserve Bank of New York (Sponsored repo economics, netting mechanism, margining methodology, sponsor/sponsored-member counts (2017-2024 data, used only as bracketing context for 2019), March/April-2019 rule-change reference.)
- [The Market Events of Mid-September 2019 (NY Fed Economic Policy Review 27-2)](https://www.newyorkfed.org/medialibrary/media/research/epr/2021/epr_2021_market-events_afonso.pdf) — Federal Reserve Bank of New York (Core FICC-specific stress mechanism (MMF sponsored-repo withdrawal -> GSIB step-in -> intermediation-cost spike), GCF/DVP/tri-party market-structure definitions, April-2019 sponsoring-member expansion detail, Fed operation timeline, reserve-level chart.)
- [2019 US Repo Market Fact Sheet (published 2019-09-18)](https://www.sifma.org/wp-content/uploads/2019/09/US-Repo-Factsheet-2019-09-18.pdf) — SIFMA Research (data sourced from DTCC / NY Fed) (CY2018 GCF Repo average daily par volume by collateral class (Treasury/MBS/Agency), CY2018 total par amount, bilateral/tri-party repo market sizing context.)
- [SOFR reference-rate page](https://www.newyorkfed.org/markets/reference-rates/sofr) — Federal Reserve Bank of New York (Confirming GCF Repo's inclusion in SOFR and BGCR construction.)
- [Self-Regulatory Organizations; Fixed Income Clearing Corporation; Order Approving a Proposed Rule Change To Expand Sponsoring Member Eligibility in the Government Securities Division Rulebook and Make Other Changes (Federal Register 2019-06527)](https://www.federalregister.gov/documents/2019/04/04/2019-06527/self-regulatory-organizations-fixed-income-clearing-corporation-order-approving-a-proposed-rule) — U.S. Securities and Exchange Commission / Federal Register (Confirming existence, title, and publication date (2019-04-04) of the March/April-2019 sponsoring-member-eligibility rule change (full text could not be fetched directly -- site blocks automated access -- so detail is corroborated via the NY Fed staff report instead).)
- [Fixing FICC: Agency Proposes Rule Changes to Encourage More Repo Clearing](https://natlawreview.com/article/fixing-ficc-agency-proposes-rule-changes-to-encourage-more-repo-clearing) — National Law Review (March-2017 baseline sponsoring/sponsored-member counts and aggregate Sponsored Member Trade value ($32.2bn); background on later (post-2019) FICC rule proposals.)
- [DTCC reports 31% growth in FICC clearing volumes](https://www.securitiesfinancetimes.com/securitieslendingnews/industryarticle.php?article_id=226912) — Securities Finance Times (Checked for 2019 data; found to contain only 2024-dated figures (not used as 2019 evidence).)
