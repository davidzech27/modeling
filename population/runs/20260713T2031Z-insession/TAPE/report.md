# TAPE — E38 daily tape index (Sept 13 - Oct 11, 2019)

Ledger fields: 0 | Dist: 0 | Edges: 38 | Open questions: 8 | Conflicts: 1

## Charter

# E38 Tape Index -- Charter

## What this node is
TAPE is a **dated catalog of documents**, not a balance sheet. Every entry in `edges[]` represents one publicly-available document (an announcement, statement, transcript, statistical release, or press article) plus its URL. There are no dollar flows here (`stock_value` is always null; `units` is always `"document"`).

## Vintage stamping (the core discipline)
Each entry's `asof` date (and `time_et` embedded in its `notes` field) is the moment the document became **PUBLIC** -- not the date of the underlying economic event it describes. Concretely:

- The FOMC met 9/17-18/2019, but the **minutes** of that meeting are stamped 2019-10-09 (their true publication date), not 9/18. The minutes' own filename (`fomcminutes20190918.htm`) encodes the MEETING date per Fed convention; the tape entry's `asof` deliberately overrides that with the PUBLICATION date.
- H.4.1 for the week ended Wednesday 9/18/2019 is stamped 2019-09-19 (Thursday release), not 9/18.
- A NY Fed statement issued the afternoon/evening of day T describing the operation to be conducted on day T+1 is stamped day T (when it became public), and its notes describe the T+1 operation window as content, not as the stamp date.

A replay engine must gate every agent's visibility of a document strictly by this `asof`/`time_et` stamp. An agent simulating 9/17/2019 at 09:00am ET should NOT see the 09:11am announcement yet; an agent simulating 9/17 at 09:30am ET should.

## The next-morning rate lag
SOFR (secured, ~08:00 ET) and EFFR (unsecured, ~09:00 ET) for a given business day T are only known publicly on the morning of T+1. This is deliberately modeled as ONE recurring-mechanism entry (asof 2019-09-13, the window start) rather than ~20 daily entries, because the rule itself (not each day's printed value) is the thing the tape needs to encode -- the actual numeric rate values are expected to be supplied by other nodes/ledgers, not by TAPE.

## Recurring-release calendar logic
Several statistical series publish on a fixed weekly cadence. Two treatments are used:
1. **High-narrative-relevance series with an explicit per-date URL pattern** (H.4.1) get one entry PER in-window release date (9/19, 9/26, 10/3, 10/10), since the reserve-balance print is directly load-bearing for the simulation.
2. **Lower-narrative-relevance or no-clean-per-date-URL series** (H.8, FR 2004, ICI weekly MMF assets, CFTC TFF, DTS) get ONE recurring-mechanism entry each, with the in-window release dates listed in its `notes` field rather than duplicated as separate edges. This mirrors the treatment given to the daily SOFR/EFFR entry.

Treasury auction RESULTS are handled per-auction (not recursively) because each auction is a discrete, non-recurring event within the window with direct causal relevance (the 9/16 settlement and the late-Sept 2/5/7-year notes settling 9/30 quarter-end).

## NY Fed Desk operation announcements vs. results
The Desk did not issue a brand-new web statement every single calendar day. Statements were issued when the OPERATION SCHEDULE was set or changed (9/17 x2, 9/18, 9/19, 9/20, 9/23, 10/4, 10/11 inside this window); on days without a new schedule-setting statement, the previously-announced schedule simply continued. Individual operation RESULTS (amount offered/submitted/awarded, stop-out rate), by contrast, genuinely do publish fresh every single operation day, within minutes of each operation's close -- these are catalogued as ONE pointer entry to the central Markets Data API/results archive, per the orchestrator's instruction, rather than as one tape entry per operation-day.

## Honesty over completeness
Where a URL could not be independently verified by fetch (only by search-engine indexing, or not at all), the entry says so explicitly in its `notes` field (`url_unverified: true` or an explicit caveat). No URL in this catalog was invented; several plausible-but-unconfirmed per-date pages (Treasury auction press-release PDFs; H.8/FR2004 per-date archives) were deliberately left as hub-level citations rather than guessed filenames.

## Outlook (as of t0)

n/a -- this node is a document index, not a forecast; entries end at the window boundary (2019-10-11) with the NY Fed's 10/23 follow-on statement and continuing daily rate/statistical releases known to exist but out of scope.

## Open questions

- Exact publication minute (9:11am ET) for the first 9/17 NY Fed announcement is taken from the task brief / widely-cited secondary press accounts; the NY Fed statement page itself, as fetched, did not textually timestamp the announcement to the minute -- tagged approximate rather than exact.
- No standalone 'technical difficulty' notice page was found separate from operating_policy_190917; the schedule reschedule (9:30-9:45am to 9:55-10:10am ET) appears to live within that same statement page. Flagging in case a distinct contemporaneous notice exists that this search pass did not surface.
- operating_policy_190919 was confirmed only via the rrp_op_policies archive-index listing (a live page that enumerates it), not by individually opening/fetching that specific URL -- content described is inferred from the surrounding daily pattern.
- Specific per-auction TreasuryDirect result press-release URLs (PDF filenames, e.g. the R_YYYYMMDD_n.pdf pattern observed for other dates) for the late-September 2019 2-year/5-year/7-year note auctions could not be located via search in this pass; general auction-results hub URLs were cited instead, marked url_unverified.
- The specific auction(s) that settled on 2019-09-16 (driving the reserve/TGA drain) were not individually identified by CUSIP/announcement date in this pass; only the ~$54B settlement total (from secondary Fed-research accounts) and the general Treasury auction hub are cited.
- H.8 and FR 2004 were not confirmed to follow a clean per-date URL slug (unlike H.4.1's verified /Releases/H41/YYYYMMDD/ pattern); recurring hub URLs were used instead of per-date pages for those two series, and for ICI/CFTC-TFF/DTS.
- Exact clock time of Powell's Oct 8, 2019 NABE speech delivery (vs. the general 61st NABE Annual Meeting conference schedule) was not confirmed to the minute.
- The BIS review PDF at bis.org/review/r190906a.pdf, found associated with the Sept 5-6 2019 Zurich window, could not have its text extracted in this pass (binary/PDF-object content); it may or may not be the Powell-Jordan Zurich transcript and was NOT used as a primary source for that entry -- the CNBC citation was used instead.

## Conflicts

- None material identified in this pass: the NY Fed Desk statement sequence (9/17, 9/17a, 9/18, 9/20, 9/23, 10/4, 10/11), the FOMC document set, and press accounts of the 9/17-18 spike and Fed response are mutually consistent across all sources checked (NY Fed, federalreserve.gov, CNBC, Bloomberg).

## Sources

- [Repo and Reverse Repo Operations: Statements and Operating Policies](https://www.newyorkfed.org/markets/rrp_op_policies) — Federal Reserve Bank of New York (Master archive index confirming the dated sequence of NY Fed Desk operation statements 9/17-10/23/2019.)
- [Historical Repurchase Agreement Operational Details](https://www.newyorkfed.org/markets/domestic-market-operations/monetary-policy-implementation/repo-reverse-repo-agreements/repurchase-agreement-operational-details) — Federal Reserve Bank of New York (Central pointer for operation-by-operation results, cited once per orchestrator instructions.)
- [Markets Data APIs](https://markets.newyorkfed.org/static/docs/markets-api.html) — Federal Reserve Bank of New York (API endpoint pattern for programmatic repo-operation results retrieval.)
- [The Fed - 2019 (FOMC historical materials)](https://www.federalreserve.gov/monetarypolicy/fomchistorical2019.htm) — Board of Governors of the Federal Reserve System (Confirming the full set of 9/17-18/2019 FOMC document links (statement, SEP, presser, minutes) and their dates.)
- [Federal Reserve Board - Meeting calendars and information](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) — Board of Governors of the Federal Reserve System (Cross-checking the FOMC 2019 meeting calendar.)
- [September 2019 events in the U.S. repo market](https://en.wikipedia.org/wiki/September_2019_events_in_the_U.S._repo_market) — Wikipedia (Background cross-verification of the crisis timeline and causal narrative only; NOT used as a primary/dated source for any edge entry since it is continuously edited and has no fixed 2019 vintage.)
- [What Happened in Money Markets in September 2019?](https://www.federalreserve.gov/econres/notes/feds-notes/what-Happened-in-Money-Markets-in-September-2019-20200227.htm) — Board of Governors of the Federal Reserve System (FEDS Notes) (Retrospective (published 2020-02-27, outside window) background on causal mechanics; not catalogued as an edge since it postdates the window and is analytical rather than a tape document.)
- [September stress in dollar repo markets: passing or structural?](https://www.bis.org/publ/qtrpdf/r_qt1912v.htm) — Bank for International Settlements (BIS Quarterly Review) (Background cross-verification only; published December 2019, outside window.)
- [TreasuryDirect Auctions - Announcements, Data & Results](https://www.treasurydirect.gov/auctions/announcements-data-results/) — U.S. Treasury / Bureau of the Fiscal Service (Hub citation for late-September 2019 2/5/7-year note auction results and the 9/16 settlement event.)
- [Treasury Securities Auctions Data](https://fiscaldata.treasury.gov/datasets/treasury-securities-auctions-data/) — U.S. Treasury Fiscal Data (Secondary hub citation/queryable dataset for auction results.)
