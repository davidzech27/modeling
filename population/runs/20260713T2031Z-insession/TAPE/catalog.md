# TAPE — E38 Tape Index (Sept 13 - Oct 11, 2019)

Dated catalog of documents with URLs for the replay tape. `asof_target`: 2019-09-13 (t0). 38 entries in `edges[]`, all `edge_family = E38`. Dates/times are publication vintage (when a document became public), not the date of the event it describes.

## Section counts

- edges: 38 (ny_fed_desk 9, statistical 10, fomc 7, press 7, treasury 4, ecb 1)
- ledger: 0; dist: 0 (this node is explicitly not a balance sheet)
- intraday_clock: 12; validation_anchors: 2; open_questions: 8; conflicts: 1 (none material); sources_master: 10

## 1. NY Fed Desk — repo operation announcements

| Date | Time ET | Title | URL |
|---|---|---|---|
| 2019-09-17 | 09:11 (approx) | Statement Regarding Repurchase Operation (initial $75B emergency op; reschedule to 9:55-10:10am noted same page) | [link](https://www.newyorkfed.org/markets/opolicy/operating_policy_190917) |
| 2019-09-17 | date-only | Statement Regarding Repurchase Operation (2nd of day; announces 9/18 op) | [link](https://www.newyorkfed.org/markets/opolicy/operating_policy_190917a) |
| 2019-09-18 | date-only | Statement Regarding Repurchase Operation (announces 9/19 op) | [link](https://www.newyorkfed.org/markets/opolicy/operating_policy_190918) |
| 2019-09-19 | date-only | Statement Regarding Repurchase Operation (archive-index confirmed only) | [link](https://www.newyorkfed.org/markets/opolicy/operating_policy_190919) |
| 2019-09-20 | date-only | Statement Regarding Repurchase Operations — schedule through 10/10 + 3 term ops (9/24, 9/26, 9/27) | [link](https://www.newyorkfed.org/markets/opolicy/operating_policy_190920) |
| 2019-09-23 | date-only | Statement Regarding Repurchase Operations — first term op begins 9/24, window 8:00-8:45am | [link](https://www.newyorkfed.org/markets/opolicy/operating_policy_190923) |
| 2019-10-04 | date-only | Statement Regarding Repurchase Operations — schedule extended through 11/4 | [link](https://www.newyorkfed.org/markets/opolicy/operating_policy_191004) |
| 2019-10-11 | date-only | Statement Regarding Treasury Bill Purchases and Repurchase Operations — ~$60B/mo bills + repos through Jan 2020 | [link](https://www.newyorkfed.org/markets/opolicy/operating_policy_191011) |
| 2019-09-17 (standing) | approx | Central results pointer — operation results publish within minutes via Markets Data API | [link](https://www.newyorkfed.org/markets/domestic-market-operations/monetary-policy-implementation/repo-reverse-repo-agreements/repurchase-agreement-operational-details) |

The Desk issued statements when the schedule was SET or CHANGED, not one per calendar day. No standalone "technical difficulty" page exists separate from the 9/17 statement.

## 2. FOMC

| Date | Time ET | Document | URL |
|---|---|---|---|
| 2019-09-18 | 14:00 | FOMC Statement — 25bp cut to 1.75-2.00% | [link](https://www.federalreserve.gov/newsevents/pressreleases/monetary20190918a.htm) |
| 2019-09-18 | 14:00 (approx) | Implementation Note — IOER to 1.80%, primary credit to 2.50% | [link](https://www.federalreserve.gov/newsevents/pressreleases/monetary20190918a1.htm) |
| 2019-09-18 | 14:00 (approx) | Summary of Economic Projections | [link](https://www.federalreserve.gov/monetarypolicy/files/FOMC20190918SEPcompilation.pdf) |
| 2019-09-18 | ~14:30 | Press Conference Transcript (Powell) | [link](https://www.federalreserve.gov/monetarypolicy/fomcpresconf20190918.htm) |
| 2019-10-09 | 14:00 (approx) | FOMC Minutes (Sept 17-18 meeting; published on 3-week lag) | [link](https://www.federalreserve.gov/monetarypolicy/fomcminutes20190918.htm) |
| 2019-10-11 | date-only | Board Statement Regarding Monetary Policy Implementation (companion to Desk statement) | [link](https://www.federalreserve.gov/newsevents/pressreleases/monetary20191011a.htm) |
| 2019-10-08 | date-only | Powell, "Data-Dependent Monetary Policy in an Evolving Economy" (NABE, Denver) — "not QE" | [link](https://www.federalreserve.gov/newsevents/speech/powell20191008a.htm) |

Minutes filename encodes the meeting date (20190918); the tape stamps them at true publication date 2019-10-09.

## 3. Powell Zurich (background, pre-t0)

| Date | Time ET | Event | URL |
|---|---|---|---|
| 2019-09-06 | ~12:30 | Q&A with SNB Chairman Thomas Jordan, Zurich | [link](https://www.cnbc.com/2019/09/06/watch-fed-chairman-jerome-powells-qa-in-zurich-live.html) |

No official Fed transcript located (moderated conversation, not a formal speech); CNBC used as citation.

## 4. Daily rate publications (one recurring entry)

| Anchor | Time ET | Series | URL |
|---|---|---|---|
| 2019-09-13 (standing) | 08:00 / 09:00 | SOFR (secured, 08:00) + EFFR (unsecured, 09:00), both for prior business day | [SOFR](https://www.newyorkfed.org/markets/reference-rates/sofr) / [EFFR](https://www.newyorkfed.org/markets/reference-rates/effr) |

## 5. Weekly/recurring statistical releases

| Series | Catalog date(s) | Cadence | URL |
|---|---|---|---|
| H.4.1 Factors Affecting Reserve Balances | 2019-09-19, 09-26, 10-03, 10-10 (4 entries) | Thu 16:30 | [link](https://www.federalreserve.gov/releases/h41/) |
| H.8 Assets & Liabilities of Commercial Banks | 2019-09-20 (1 entry; notes cover 9/27, 10/4, 10/11) | Fri 16:15 | [link](https://www.federalreserve.gov/releases/h8/) |
| FR 2004 Primary Dealer Statistics | 2019-09-19 (1 entry; notes cover 9/26, 10/3, 10/10) | Thu weekly | [link](https://www.newyorkfed.org/markets/counterparties/primary-dealers-statistics) |
| ICI Weekly Money Market Fund Assets | 2019-09-19 (1 entry; notes cover 9/26, 10/3, 10/10) | Wed data / Thu release | [link](https://www.ici.org/research/stats/mmf) |
| CFTC Traders in Financial Futures (TFF) | 2019-09-20 (1 entry; notes cover 9/27, 10/4, 10/11) | Fri 15:30, Tue data | [link](https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm) |
| Daily Treasury Statement (DTS) | 2019-09-13 (1 entry, whole window) | Daily, T+1 16:00 | [link](https://fiscal.treasury.gov/reports-statements/dts/index.html) |

Only H.4.1 got 4 separate dated entries (explicit dates named in task; verified URL pattern `/Releases/H41/YYYYMMDD/`, one instance fetched, three pattern-constructed and marked `url_unverified`). Other five series get one recurring-mechanism entry each.

## 6. Press landmarks + world context

| Date | Outlet | Title | URL |
|---|---|---|---|
| 2019-09-06 | CNBC | Watch Fed Chairman Jerome Powell's Q&A in Zurich live | [link](https://www.cnbc.com/2019/09/06/watch-fed-chairman-jerome-powells-qa-in-zurich-live.html) |
| 2019-09-12 | ECB | Monetary policy decisions — deposit rate -10bp to -0.50%; APP restart €20B/mo from Nov 1 | [link](https://www.ecb.europa.eu/press/pr/date/2019/html/ecb.mp190912~08de50b4d2.en.html) |
| 2019-09-14 | Al Jazeera | Houthi drone attacks on 2 Saudi Aramco oil facilities spark fires | [link](https://www.aljazeera.com/economy/2019/9/14/houthi-drone-attacks-on-2-saudi-aramco-oil-facilities-spark-fires) |
| 2019-09-17 | CNBC | Fed to conduct technical 'repo operation' Tuesday... | [link](https://www.cnbc.com/2019/09/17/fed-to-conduct-technical-repo-operation-tuesday-to-keep-its-benchmark-rate-where-it-wants-it.html) |
| 2019-09-18 | CNBC | Fed loses control of its own interest rate as it cut rates... | [link](https://www.cnbc.com/2019/09/18/fed-loses-control-of-its-own-interest-rate-on-day-of-big-decision-this-just-doesnt-look-good.html) |
| 2019-09-19 | Bloomberg | What Is the Repo Market? Explaining The Rate Spike and Fed Moves (QuickTake) | [link](https://www.bloomberg.com/news/articles/2019-09-19/the-repo-market-s-a-mess-what-s-the-repo-market-quicktake) |
| 2019-09-27 | CNBC | Fed fix of repo market to be put to test Monday, as third quarter ends | [link](https://www.cnbc.com/2019/09/27/fed-fix-of-repo-market-to-be-put-to-test-monday-as-third-quarter-ends.html) |
| 2019-10-08 | CNBC | Powell says the Fed will start expanding its balance sheet 'soon'... | [link](https://www.cnbc.com/2019/10/08/powell-says-the-fed-will-start-expanding-its-balance-sheet-soon.html) |

## 7. Treasury

| Date | Event | URL |
|---|---|---|
| 2019-09-16 | Treasury securities settlement (~$54B) + corporate tax date — causal trigger event | [link](https://www.treasurydirect.gov/auctions/announcements-data-results/) |
| 2019-09-24 | 2-Year Note auction result (settles 9/30) | [link](https://www.treasurydirect.gov/auctions/announcements-data-results/announcement-results-press-releases/auction-results/) |
| 2019-09-25 | 5-Year Note auction result (settles 9/30) | [link](https://www.treasurydirect.gov/auctions/announcements-data-results/announcement-results-press-releases/auction-results/) |
| 2019-09-26 | 7-Year Note auction result (settles 9/30) | [link](https://www.treasurydirect.gov/auctions/announcements-data-results/announcement-results-press-releases/auction-results/) |

Specific per-auction press-release PDF filenames were not located; general TreasuryDirect results hub cited, flagged `url_unverified` on these three entries.

## Known gaps (full detail in state.json open_questions)

No standalone 9/17 technical-difficulty page; 9/19 NY Fed statement confirmed via archive index only; per-auction Treasury PDF URLs not found for late-Sept notes; specific 9/16-settling auction(s) not individually identified; H.8/FR2004 lack a confirmed per-date URL slug; Powell NABE/Zurich exact delivery times not pinned to the minute; BIS Zurich PDF relevance unconfirmed (CNBC used instead). No material conflicts found between NY Fed, Federal Reserve Board, and press accounts.
