# N02 — Corporate treasurers (tax-payer cash pools)

Ledger fields: 17 | Dist: 0 | Edges: 3 | Open questions: 6 | Conflicts: 4

## Charter

## Identity & role in the mechanism

Corporate treasurers — together with the broader population of individual and
non-corporate quarterly estimated-tax payers — are the **source node** for the
cash that drains into the Treasury General Account (TGA) on September 16, 2019.
This is not a sophisticated liquidity-supplying or repo-market agent; it is the
plumbing's origin point. A large, diffuse population of corporate cash desks has
a fixed statutory obligation to remit estimated federal income tax on a
calendar-certain date, forcing a predictable, lumpy withdrawal from whichever
pool of same-day/T+1 liquidity the firm keeps its tax reserve in: bank operating
deposits or government/prime money market fund (MMF) shares.

## Mandate

Preserve principal and near-immediate liquidity for operating cash; meet the
IRS's quarterly estimated-tax deadline exactly (IRC §6655 for corporations),
with essentially no benefit to paying early (forgone yield/float) and a
meaningful penalty for paying late. The treasurer's task on this date is
calendar compliance and mechanical cash-position management, not a view on
funding-market conditions.

## Hard constraints (charter table)

| Constraint | Detail |
|---|---|
| Payment date | Fixed by IRS calendar: 15th of the month for Apr/Jun/Sep/Dec (calendar-year corporations), shifted to the next business day on a weekend/holiday — Sept 15, 2019 was a Sunday, so the due date was Monday, Sept 16, 2019. No discretion to shift for funding-market reasons. |
| Payment channel | EFTPS (Electronic Federal Tax Payment System) ACH debit (scheduled ahead of due date) or same-day Fedwire for large/late-scheduled payments. |
| Funding pecking order | Draw same-day/near-same-day liquid assets first: bank demand/operating deposits and government or prime MMF shares (T+0 to T+1 redemption). No economic logic to liquidate term investments, CP, or bank CDs early to fund a known, calendar-certain payment — the tax reserve is pre-positioned in the most liquid bucket well before the date. |
| Repo sophistication | None at the margin. This node does not lend or borrow in repo directly; it IS the ultimate cash base that MMFs and banks re-lend into repo. Its "decision" (deposit vs MMF draw) is a balance-sheet composition choice made for cash-management reasons, not a funding-market judgment. |
| Scale sensitivity | Individual firm payments are small; in aggregate (with individuals) they produced combined receipts on the order of $70–100bn over Sept 16–17, 2019 (DTS; central-pull, see N06) — large enough, concentrated on one or two days, to matter systemically even though no single treasurer perceives systemic consequence. |

## Behavioral priors

Treasury departments size a "tax reserve" bucket in the weeks ahead of each
quarterly date based on the firm's own estimated 2019 liability (safe-harbor or
annualized-income method) and typically decide the funding source (deposit vs
MMF) as routine cash-management policy, not a same-day tactical call. Larger,
more sophisticated corporates (the AFP survey population) hold a diversified
short-term portfolio across bank deposits (~46% per the 2019 survey,
triangulated — see ledger), government/Treasury MMFs, prime MMFs, and direct
T-bills/CP; smaller/private firms skew more toward plain operating deposits
(Z.1 data implies roughly 70/30 deposits-to-MMF-shares in the aggregate
nonfinancial corporate liquid-asset mix — see ledger and conflicts).

## Scar tissue

Post-2008 and post-October-2016 money-fund reform (floating NAV for
institutional prime funds) pushed large institutional cash managers toward
government/Treasury MMFs and bank deposits and away from prime funds for
"safe" tax-reserve cash specifically — this is why the redemption pressure
this node generates on the tax date lands disproportionately on
**government/institutional** MMFs and banks rather than prime funds. There is
no scar tissue specific to repo-market functioning; this node has never had
reason to think about repo before, during, or after this episode.

## Decision style

Mechanical, calendar-driven, policy-based — not discretionary and not
forward-looking about market conditions. The node would not have anticipated,
and had no channel by which to anticipate, that its routine, individually
immaterial action would combine across thousands of taxpayers to produce a
system-wide reserve/deposit drain large enough to move overnight repo rates.

## Calibration notes

The quantified funding-mix split (deposits vs MMF) discussed in this node's
ledger/edges is a retrospective, triangulated inference built from Z.1 (Fed
flow-of-funds) balance-sheet composition, the AFP 2019 Liquidity Survey's
allocation shares, and the observed ICI/H.6 weekly MMF asset series — none of
which any individual treasurer would have "known" contemporaneously; they
inform the AGGREGATE population parameter this node represents, not any single
agent's real-time belief.

## Outlook (as of t0)

**As of Friday, September 13, 2019 — no hindsight beyond this date.**

The September 16 due date carried zero informational surprise. The third 2019
quarterly estimated-tax installment for calendar-year corporations and
individuals is fixed by the IRS calendar months in advance (15th of
Apr/Jun/Sep/Dec, shifted to the next business day off a weekend — Sept 15,
2019 fell on a Sunday, pushing the due date to Monday, Sept 16). The IRS
itself publishes routine reminders of this date well ahead of time (e.g., IRS
Newsroom pieces on the "third quarter estimated tax payment due Sept. 16").
Every corporate treasury department, bank, and dealer funding desk carries
this date on its calendar as a matter of course, alongside the (separately
known-in-advance) September 16 Treasury coupon settlement of roughly $54bn
net.

From a treasurer's chair, the funding decision (draw bank deposits vs redeem
MMF shares) is a pre-set cash-management policy choice, not a same-day
tactical read of money-market conditions — there is no evidence, and no
reason to expect, that treasurers were pricing in a repo-market outcome when
they built their tax reserve in the weeks before Sept 13.

From the vantage of the wider money market, the mid-month tax date was a
known, recurring seasonal factor. What could reasonably have been expected
by market participants going into Sept 16, based on 2019's own two prior
quarterly tax dates (April 15 and June 17, 2019), was **mild** upward rate
pressure at most: those two 2019 tax dates, and prior years' September dates,
had produced only modest, transient upticks in repo/fed-funds rates — not
dislocation. (This is a pre-9/13 base rate available to any market
participant who lived through the year's earlier tax dates; it is NOT the
same as saying anyone forecast the magnitude that actually occurred on
9/17.) A narrower, specialist-level signal was also technically observable
on September 13 itself: the spread between SOFR and IOER on that date was,
per later Fed Bank of Chicago analysis of the contemporaneous data, "the
highest yet on the business day before a tax date" for 2019 — a fact ABOUT
9/13, not a retrospective judgment, though this is a dealer/money-desk-level
technical indicator, not something an individual corporate treasurer would
typically track or act on.

No pre-September-13 dealer or bank research note explicitly forecasting
outsized repo-market impact from the Sept 16 date was located in this
research pass (flagged as an open question); the working assumption, and the
one consistent with contemporaneous evidence, is that market participants
expected "routine" mild seasonal pressure, not the scale of what followed.
Corporate treasurers themselves had no view on repo markets at all — they
simply executed a pre-positioned, calendar-certain cash movement.

## Open questions

- ICI's own native weekly MMF release (ici.org) for the week ended 2019-09-18, broken out by government/prime/tax-exempt AND institutional/retail, could not be retrieved directly this session — repeated URL-pattern guesses (e.g. ici.org/research/stats/mmf/mm_09_19_19) returned 404, and web search returned no indexed 2019 archive pages, only 2024-2026 vintage releases. Substituted the FRED-hosted, ICI-sourced Federal Reserve H.6-collection institutional/retail total series (Monday-dated, does not separate government from prime within 'institutional'). A follow-up should try ICI's paid/member archive, Crane Data's paid historical archive, or SEC N-MFP aggregation (already tasked to N17) for the exact 9/18/2019 government-only print.
- The AFP 2019 Liquidity Survey's exact allocation percentages for government/Treasury MMFs and direct Treasury securities could not be confirmed for the 2019 vintage specifically — only the bank-deposit figure (~46%) was well triangulated across 2+ independent later-year retrospective citations. The primary 2019 AFP survey report/press release itself was not retrievable via search or direct URL attempts this session (afponline.org/financialprofessionals.org survey archive pages either 404'd, redirected to the current-year survey, or returned only metadata).
- The OFR working paper 'Anatomy of the Repo Rate Spikes in September 2019' (financialresearch.gov, OFRwp-23-04) could not be parsed by the fetch tool this session (it returned corrupted/binary-looking text instead of readable content); it may contain a more precise MMF-vs-deposit funding split than the Fed's FEDS Notes companion piece, which explicitly does not quantify the split. Worth a re-fetch attempt with a different method/tool.
- No corporate-specific (as opposed to system-wide) weekly bank deposit series was found; the H.8 total-deposit aggregate ($12.9 trillion) is too broad and in fact ROSE across both weeks bracketing the tax date, making it impossible to directly observe a corporate operating-deposit drawdown at weekly frequency from published aggregates alone. The deposit-funded share reported in this node's edges/ledger is a residual/plug, not a direct measurement.
- intraday_clock timings (EFTPS scheduling cutoff, MMF redemption NAV-strike windows, cash-concentration sweep timing) reflect generic, well-established treasury/fund-industry operational conventions rather than a 2019-dated primary source verified in this session — flagged tier 4 throughout.
- Could not locate a genuinely pre-2019-09-13 dealer or bank research note explicitly previewing the Sept 16 tax date's expected repo-market impact; only retrospective Fed/BIS/regional-Fed pieces describing what was 'expected' in hindsight framing were found. outlook_md therefore relies on the undisputed calendar fact, the observed mild impact of 2019's own two earlier tax dates (April, June), and one contemporaneously-dated technical data point (the 9/13 SOFR-IOER spread), rather than a dated contemporaneous forecast quote.

## Conflicts

- A web-search-engine-generated summary (not a direct quote) attributed to the Fed's FEDS Notes ('What Happened in Money Markets in September 2019?') the claim that 'taxpayers withdrew more than $100 billion out of the banking system and money market funds to pay their taxes.' A subsequent, careful full-text re-extraction of the same article (explicitly requesting every number mentioned anywhere in the piece) did NOT surface this figure — the article's only explicit combined aggregate was 'reserves in the banking system declined by about $120 billion over two business days' (a bank-reserves concept, not a deposits+MMF-withdrawal concept). Treat the '>$100bn withdrawal' figure as UNCONFIRMED against primary text; this node relies instead on the task's own DTS-based $70-100bn validation-anchor range.
- Seasonally-adjusted vs not-seasonally-adjusted institutional MMF series disagree in SIGN for the week spanning the stress days: SA (WIMFSL) shows +$15.4bn; NSA (WIMFNS) shows -$3.7bn for the identical week. Likely explanation (judgment, not confirmed): X-12-ARIMA seasonal-adjustment factors partially net out a recurring quarterly (mid-tax-quarter) pattern that recurs every Apr/Jun/Sep/Dec, which would tend to launder away exactly the effect this node is trying to observe. NSA is treated as the more informative series for this node's purposes, but this is a judgment call.
- Two different priors on the 'corporate cash mix' disagree: Z.1 B.103 (nonfinancial corporate business balance sheet, Q2 2019) implies ~71.5% bank deposits / ~28.5% MMF shares of the combined liquid-asset bucket; the AFP 2019 survey (as triangulated) implies a less deposit-heavy split of ~46% deposits, with MMF share unconfirmed (order ~18-20% based on adjacent-year data). These measure different populations — Z.1 covers the FULL nonfinancial corporate sector's balance sheet cash (including small/private firms' working-capital deposits), while AFP surveys treasury/finance professionals specifically about their 'short-term investment portfolio' (arguably excluding pure working-capital deposits, and skewing toward larger, more sophisticated cash managers) — and are not fully reconcilable with the data gathered this session.
- Two Fed-family sources give apparently inconsistent time windows for a similarly-sized '~$120bn reserve decline' figure: the Fed's own FEDS Notes states reserves declined 'about $120 billion over two business days' (implying a sharp, tax/settlement-day-specific drop around 9/16-9/17), while the BIS Quarterly Review (Dec 2019) states 'more than $120 billion of reserves in the 30 days between 14 August and 17 September' (implying a gradual, month-long decline). Both cannot describe the identical dynamic with an identical magnitude over such different windows without ambiguity — possibly the BIS figure is the cumulative decline over the full run-up (bill issuance drain + both tax dates) while the Fed figure isolates just the final tax-date shock within that longer decline. Not reconciled this session; flagged for the central pass (also relevant to N10's reserve-path ledger).

## Sources

- [What Happened in Money Markets in September 2019? (FEDS Notes, Anbil/Anderson/Senyuz, 2020-02-27)](https://www.federalreserve.gov/econres/notes/feds-notes/what-Happened-in-Money-Markets-in-September-2019-20200227.htm) — Federal Reserve Board (FEDS Notes) (system reserve-decline context; tax-payment mechanism narrative; cross-check on the $120bn figure; verified this article does NOT quantify an MMF-vs-deposit split)
- [What Happened in Money Markets in September 2019? (SSRN listing)](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3672609) — SSRN (attempted for additional detail; fetch returned HTTP 403, not used)
- [September stress in dollar repo markets: passing or structural? (BIS Quarterly Review, Dec 2019)](https://www.bis.org/publ/qtrpdf/r_qt1912v.htm) — Bank for International Settlements (corroboration that the MMF/deposit split is not quantified in this literature either; alternate reserve-decline time-window (logged as a conflict))
- [Anatomy of the Repo Rate Spikes in September 2019 (OFR Working Paper 23-04)](https://www.financialresearch.gov/working-papers/files/OFRwp-23-04_anatomy-of-the-repo-rate-spikes-in-september-2019.pdf) — Office of Financial Research (attempted; PDF returned corrupted/unparseable text this session, not used (open question))
- [Institutional Money Funds; Total Financial Assets, Level (WIMFSL, seasonally adjusted)](https://fred.stlouisfed.org/series/WIMFSL) — FRED / Federal Reserve Bank of St. Louis (Fed H.6 collection, ICI-sourced) (SA institutional MMF weekly series (contrast with NSA))
- [Institutional Money Funds; Total Financial Assets, Level (WIMFNS, not seasonally adjusted)](https://fred.stlouisfed.org/series/WIMFNS) — FRED / Federal Reserve Bank of St. Louis (Fed H.6 collection, ICI-sourced) (NSA institutional MMF weekly series — primary evidence for the stress-week net-redemption estimate)
- [Retail Money Funds; Total Financial Assets, Level (WRMFSL, seasonally adjusted)](https://fred.stlouisfed.org/series/WRMFSL) — FRED / Federal Reserve Bank of St. Louis (Fed H.6 collection, ICI-sourced) (SA retail MMF weekly series (control))
- [Retail Money Funds; Total Financial Assets, Level (WRMFNS, not seasonally adjusted)](https://fred.stlouisfed.org/series/WRMFNS) — FRED / Federal Reserve Bank of St. Louis (Fed H.6 collection, ICI-sourced) (NSA retail MMF weekly series (control) — shows no dip around the tax date)
- [Deposits, All Commercial Banks (DPSACBW027SBOG)](https://fred.stlouisfed.org/series/DPSACBW027SBOG) — FRED / Federal Reserve Board (H.8 release) (system-wide weekly deposit aggregate)
- [B.103 Balance Sheet of Nonfinancial Corporate Business (Z.1, release dated 2019-09-20)](https://www.federalreserve.gov/releases/z1/20190920/html/b103.htm) — Federal Reserve Board (Financial Accounts of the United States, Z.1) (nonfinancial corporate cash composition (checkable deposits, time/savings deposits, MMF shares), Q1-Q2 2019)
- [AFP Liquidity Survey coverage citing the 2019 bank-deposit allocation (46%)](https://cranedata.com/archives/all-articles/10886/) — Crane Data (triangulating the AFP 2019 bank-deposit allocation figure (this specific article covers the 2025 survey but states the 2019 comparison figure in its text))
- [AFP Liquidity Survey coverage with government/Treasury MMF and direct-securities allocations (adjacent years)](https://cranedata.com/archives/all-articles/10373/) — Crane Data (adjacent-year (2024) AFP allocation figures used only as a trend prior; 2019-specific figures for these two categories remain unconfirmed)
- [2025 AFP Liquidity Survey (survey research & economic data hub)](https://www.financialprofessionals.org/training-resources/resources/survey-research-economic-data/Details/liquidity-survey) — Association for Financial Professionals / Financial Professionals (adjacent-year trend prior for government/Treasury MMF allocation share)
- [2018 AFP Liquidity Survey Report (landing page)](https://dynamic.afponline.org/liquidity) — Association for Financial Professionals (attempted; page did not yield extractable percentages this session (likely JS-rendered/gated))
- [Third quarter estimated tax payment due Sept. 16 (IRS Newsroom)](https://www.irs.gov/newsroom/third-quarter-estimated-tax-payment-due-sept-16) — Internal Revenue Service (confirms the Sept 16, 2019 due date is a fixed, publicly known IRS calendar date — basis for the vintage-safe outlook_md framing)
- [Understanding Recent Fluctuations in Short-Term Interest Rates (Chicago Fed Letter No. 423, 2019)](https://www.chicagofed.org/publications/chicago-fed-letter/2019/423) — Federal Reserve Bank of Chicago (confirms 2019's own April/June tax dates produced only mild rate pressure (legitimate pre-9/13 base rate), and that the SOFR-IOER spread on 9/13 itself was already the highest yet on a pre-tax-date business day; article itself is post-dated (published after 9/17-19) so used only for these two carefully-scoped, dated facts, not for its retrospective 'surprise' characterization)
