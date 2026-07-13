# N10 — Federal Reserve (SOMA + Desk + FOMC reaction function)

Node state pack for the September 2019 US repo market crisis simulation. `asof_target`: 2019-09-13 (t0).

## Admin rate table (verified)

| Rate | Value at t0 (2019-09-13) | Effective | Value post-crisis-meeting | Effective |
|---|---|---|---|---|
| Target range | 2.00-2.25% | 2019-08-01 | 1.75-2.00% | 2019-09-19 |
| IOER | 2.10% | 2019-08-01 | 1.80% (-30bp; 5bp technical) | 2019-09-19 |
| ON RRP offering rate | 2.00% ($30bn/counterparty/day) | 2019-08-01 | 1.70% (5bp below new floor) | 2019-09-19 |
| Primary credit rate | 2.75% | 2019-08-01 | 2.50% | 2019-09-19 |

All four t0 values verified directly against the Board's July 31, 2019 implementation note (https://www.federalreserve.gov/newsevents/pressreleases/monetary20190731a1.htm), matching every figure named in the task brief exactly.

## Section / tier counts

- ledger: 38 entries (32 tier1, 3 tier2, 2 tier3, 1 tier4)
- dist: 4 dimensions (2 tier1, 1 tier2, 1 tier3)
- edges: 10 entries (7 E04, 2 E02, 1 OTHER) (6 tier1, 4 tier2)
- relationship_memos: 4; intraday_clock: 8; validation_anchors: 5
- open_questions: 6; conflicts: 2; sources_master: 33

## Key structural/charter findings

- Ample-reserves framework adopted Jan 30, 2019; runoff ended Aug 1, 2019 (moved forward two months from planned ~Sept 30, 2019).
- Standing Repo Facility briefed at June 18-19, 2019 FOMC; considered and deferred ("additional work would be necessary"); not created until July 2021.
- Five IOER technical adjustments 2018-2019 (all primary-sourced): 2018-06-14 (+20bp to 1.95%), 2018-12-20 (+20bp to 2.40%), 2019-05-02 (-5bp to 2.35%, range unchanged), 2019-08-01 (-25bp to 2.10%), 2019-09-19 (-30bp to 1.80%).
- Desk had run no routine System repo operation since December 2008; the Sept 17 operation was delayed by technical difficulties from a scheduled 9:30-9:45am ET window to 9:55-10:10am ET.
- SFOS Aug 2019 (most recent pre-crisis): ~$650bn "lowest comfortable reserve level" vs ~$1.15T actually held.
- Reserve concentration (retrospective): ~4 large US G-SIBs held ~25% of aggregate reserves (~$377bn, Q2 2019) while holding >50% of bank-sector UST holdings.

## Conflicts logged

1. A secondary summarization of the Fed's FEDS note initially rendered the reserve trough as "$1.34 trillion, lowest since 2012" -- conflicts with the task's validation-anchor range (1.39-1.45T) and this node's direct H.4.1 read (1,394.1bn for week ended 9/18). H.4.1 treated as authoritative.
2. Minor arithmetic gap in the H.4.1 UST breakdown for 9/11/2019 (~$24bn residual, likely TIPS/FRN not separately captured).

## Blockers / limitations

- NY Fed's repo-operation results archive is JS-rendered, not fetchable as static text; accepted-amount figures for 9/17 and 9/18 rely on secondary corroboration matching task validation anchors (tier 2), not independently re-verified tier-1 reads.
- NY Fed's 2019 annual OMO report PDF could not be extracted as readable text; not incorporated (did not block completion).
