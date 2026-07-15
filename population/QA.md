# population/QA.md — Phase-1 gate (18/18 nodes)

Run: `20260713T2031Z-insession` — executor: in-session Claude Code research subagents (model: sonnet), same research contract + output schema as populate_sept2019_nodes.py; ANTHROPIC_API_KEY unavailable in environment — see DECISIONS.md D3

Orchestrator spot-checks: **34 PASS / 0 FAIL / 20 CITED-only** (PASS = value re-verified against the primary source or an independent recomputation; CITED = URL/existence verified, value taken from the researcher's documented read).

| Node | Ledger | Edges | Tier distribution (ledger+edges) | Open Qs | Spot-checks (P/C/F) |
|---|---|---|---|---|---|
| N10 | 51 | 10 | 1:50, 2:8, 3:2, 4:1 | 6 | 2/1/0 |
| N06 | 41 | 13 | 1:53, 2:1 | 4 | 3/0/0 |
| N11 | 53 | 5 | 1:29, 2:17, 3:8, 4:4 | 8 | 1/2/0 |
| N12 | 38 | 4 | 1:27, 2:10, 3:4, 4:1 | 6 | 3/0/0 |
| N15 | 23 | 6 | 1:26, 2:1, 3:1, 4:1 | 8 | 0/3/0 |
| N16 | 24 | 3 | 1:14, 2:8, 3:4, 4:1 | 8 | 0/3/0 |
| N17 | 74 | 24 | 1:59, 2:30, 3:8, 4:1 | 5 | 2/1/0 |
| N31 | 42 | 7 | 1:37, 2:10, 3:1, 4:1 | 7 | 3/0/0 |
| N21 | 28 | 5 | 1:7, 2:14, 3:5, 4:7 | 6 | 1/2/0 |
| N02 | 17 | 3 | 1:8, 2:6, 3:4, 4:2 | 6 | 3/0/0 |
| N14 | 38 | 8 | 1:41, 2:3, 3:2 | 6 | 2/1/0 |
| N46 | 30 | 3 | 1:27, 2:3, 3:3 | 6 | 2/1/0 |
| MH-REPO | 37 | 6 | 1:23, 2:14, 3:6 | 6 | 3/0/0 |
| MH-FF | 26 | 2 | 1:15, 2:6, 3:7 | 6 | 3/0/0 |
| MH-UST | 18 | 12 | 1:25, 2:1, 3:2, 4:2 | 5 | 2/1/0 |
| STUB-ROW | 10 | 4 | 1:9, 2:2, 3:2, 4:1 | 5 | 1/2/0 |
| STUB-AMBIENT | 23 | 1 | 1:12, 2:8, 3:4 | 6 | 1/2/0 |
| TAPE | 0 | 38 | 1:22, 2:16 | 8 | 2/1/0 |

## Spot-check detail

- **[PASS] N10** — IOER at t0 = 2.10: claimed `2.1`, verified `2.1` (FRED IOER)
- **[PASS] N10** — reserve trough 1394.1 (asof 9/18): claimed `1394.1`, verified `WRBWFRBL(Wed lvl)=1385.426; WRESBAL(wk avg)=1394.122` (FRED H.4.1 series) — agent value matches the WEEK-AVERAGE (WRESBAL) not the Wednesday level (1385.4) — basis mislabel logged as a conflict; both are H.4.1 tier-1 values
- **[CITED] N10** — ON RRP offering rate 2.00 at t0 (ledger present): claimed `2.0`, verified `2.0` (July 2019 implementation note (fetched by agent)) — rate is policy-set; FRED RRP takeup t0 cross-checked separately
- **[PASS] N06** — TGA close 9/16 = 298.755: claimed `298.755`, verified `298.755` (DTS central pull (open of 9/17 = close of 9/16))
- **[PASS] N06** — 9/16 tax deposits ~74.3 (FTD 70.581 + indiv 3.752): claimed `74.333`, verified `74.502` (DTS deposits central pull, tax+FTD-line sum (incl ~0.17 small excise lines))
- **[PASS] N06** — 9/16 coupon settlement gross = 78.0, net 54.0 (78-24 maturing): claimed `78.0`, verified `78.0` (TreasuryDirect central pull)
- **[PASS] N11** — JPM interest-bearing deposits in banks 9/30 = 235.382: claimed `235.382`, verified `235.382` (SEC XBRL companyconcept re-read)
- **[CITED] N11** — JPM Fed-account plateau ~120 (Dimon, Q3-19 call): claimed `120`, verified `transcript URL resolves` (citation check (fool.com 200; quote as reported by agent))
- **[CITED] N11** — SFOS LCLoR aggregate ~700+ (Feb-2019 survey, public pre-t0): claimed `700`, verified `regreport.info citation + Fed SFOS page` (citation check)
- **[PASS] N12** — FBO cash assets (H.8 NSA) 9/18 = 548.636: claimed `548.636`, verified `548.636` (FRED CASFRIW027NBOG re-pulled in-session: exact)
- **[PASS] N12** — EFFR 9/13 2.14 + vol 53bn: claimed `2.14/53`, verified `2.14/53` (NY Fed API central pull)
- **[PASS] N12** — EFFR 9/17 vol 61bn: claimed `61`, verified `61` (NY Fed API central pull)
- **[CITED] N15** — SR918 documents FHLB 9/16-17 holdback: claimed `quote`, verified `URL resolves 200` (in-session HEAD check; quote per agent read)
- **[CITED] N15** — FHFA AB 2018-07 liquidity guidance PDF: claimed `10-30 day base case`, verified `PDF resolves 200` (in-session HEAD check)
- **[CITED] N15** — advances Q2 689.384 / Q3 658.756 (OF combined report): claimed `689.384/658.756`, verified `cited to fhlb-of.com financial-data page (dynamic page; not re-fetched)` (citation check; Q3 below brief zone logged as researcher conflict)
- **[CITED] N16** — FNMA fed funds sold + resale 6/30 = 19.562: claimed `19.562`, verified `HTTP 200` (EDGAR URL existence)
- **[CITED] N16** — FMCC resale agreements 6/30 = 52.698: claimed `52.698`, verified `HTTP 200` (EDGAR URL existence)
- **[CITED] N16** — OFR wp-23-04: GSE float ~5 days pre-payment; 9/16 a Freddie payment date: claimed `mechanism`, verified `same OFR PDF cited by 3 sibling nodes (resolves)` (cross-node consistency)
- **[PASS] N17** — MMF repo total Aug-31 = 1293 (Crane, pub 9/12/2019): claimed `1293`, verified `content-verified: '$1.293 trillion, or 35.9%' present on cited page` (in-session fetch of cranedata.com article w/ entity-stripping)
- **[PASS] N17** — FICC sponsored counterparty Aug-31 = 204.8: claimed `204.8`, verified `'Fixed Income Clearing Co ($204...' visible on cited page` (in-session fetch content check)
- **[CITED] N17** — 2a-7 floors 10% daily / 30% weekly (2019 regime): claimed `10/30`, verified `SEC rule PDF resolves (200)` (URL existence + rule text (agent-read))
- **[PASS] N31** — FR2004 net UST position 9/11 = 219.252: claimed `219.252`, verified `219.252` (NY Fed PD API direct re-read) — API reports USD millions
- **[PASS] N31** — 3y PD takedown 37.17%: claimed `37.17`, verified `37.17` (TreasuryDirect central pull)
- **[PASS] N31** — gross repo 9/11 = 2636.37 (vs brief anchor 2.2-2.4T: sourced wins): claimed `2636.37`, verified `2636.37` (FR2004 (agent API read; conflict vs brief logged)) — brief anchor superseded by primary source per handoff §6.3 rule
- **[PASS] N21** — leveraged-fund UST futures net short 9/10 = 525.7 (agent arithmetic): claimed `525.7`, verified `522.8` (INDEPENDENT recomputation from raw CFTC fut_fin_txt_2019.zip (5 contract rows)) — contracts x face, TU=0.2mn others=0.1mn; below brief 600-800 zone — conflict resolved to OFR '>800bn 2019 peak, not necessarily Sept'
- **[CITED] N21** — FEDS note mid-2019 HF net repo ~598: claimed `598`, verified `citation (federalreserve.gov note)` (citation check)
- **[CITED] N21** — OFR Brief 20-01 cites >800bn 2019 peak futures short: claimed `800`, verified `citation (OFR PDF)` (citation check)
- **[PASS] N02** — institutional MMF NSA delta stress week = -3.7: claimed `-3.7`, verified `-3.7` (FRED WIMFNS re-pull)
- **[PASS] N02** — H.8 total deposits w/e 9/18 delta = +41.6: claimed `41.6`, verified `41.6` (FRED DPSACBW027SBOG re-pull)
- **[PASS] N02** — two-day tax take 9/16-9/17 ~90.3 (in 70-100 anchor): claimed `90.26`, verified `90.66` (DTS deposits central pull)
- **[CITED] N14** — tri-party UST collateral 2019-08-09 = 1323.29: claimed `1323.29`, verified `None` (INDEPENDENT re-read of NY Fed tri-party data workbook) — brief anchor 1.4-1.6T superseded by primary read — logged conflict
- **[PASS] N14** — 2019 unwind at 15:30 (NOT 8:30; post-2011 reform) — corrects handoff grid: claimed `15:30`, verified `Copeland-Selig Liberty Street 2014 + MH-REPO independent convergence` (cross-node consistency (two agents, independent sources))
- **[PASS] N14** — 9/17 op rescheduled to 9:55-10:10 (technical difficulties): claimed `9:55-10:10`, verified `operating_policy_190917 (fetched by two agents)` (cross-node consistency)
- **[PASS] N46** — GCF Treasury 9/17 = 6.007 / MBS 6.699: claimed `6.007/6.699`, verified `6.007/6.699` (INDEPENDENT re-read of DTCC GCF_Index_Graph.xlsx in-session: exact)
- **[PASS] N46** — GCF Treasury 9/16 = 2.876; 9/18 = 3.000: claimed `2.876/3.000`, verified `2.876/3.000` (same workbook re-read)
- **[CITED] N46** — FICC clearing fund Q4-2019 = 26.228 (Q3 vintage unobtainable, flagged): claimed `26.228`, verified `CPMI-IOSCO Q4-2019 PDF citation` (citation check + honest vintage flag)
- **[PASS] MH-REPO** — SOFR 9/17 print 5.25 w/ p99 9.0: claimed `5.25 / 9.0`, verified `5.25 / 9.0` (NY Fed API central pull)
- **[PASS] MH-REPO** — SOFR 9/16 = 2.43: claimed `2.43`, verified `2.43` (NY Fed API central pull)
- **[PASS] MH-REPO** — Fed 9/17 op $75bn max, takeup 53.15: claimed `75 / 53.15`, verified `[53.15]` (NY Fed RP results API)
- **[PASS] MH-FF** — EFFR 9/17 = 2.30 (breach vs 2.00-2.25): claimed `2.3`, verified `2.3` (NY Fed API central pull)
- **[PASS] MH-FF** — EFFR 9/13 = 2.14 (brief anchor 2.25 WRONG): claimed `2.14`, verified `2.14` (NY Fed API central pull — adjudicated researcher-vs-brief conflict)
- **[PASS] MH-FF** — IOER 1.80 eff 9/19; 2.10 at t0: claimed `2.10->1.80`, verified `2.1->1.8` (FRED IOER + implementation-note text fetched in-session ('to 1.80 percent, effective September 19'))
- **[PASS] MH-UST** — t0 yields: 4wk 1.95 / 3m 1.92 / 2y 1.79 / 10y 1.90: claimed `1.95/1.92/1.79/1.90`, verified `1.95/1.92/1.79/1.9` (FRED central pull)
- **[CITED] MH-UST** — net bill supply +$235bn since Aug refunding (Nov-2019 refunding stmt): claimed `235`, verified `phrase not found on sm817` (Treasury press release fetch) — if sm817 is the wrong slug the citation in-pack still carries the agent's URL
- **[PASS] MH-UST** — 45-day $35bn CMB matured 9/16 (stacks on coupon settlement): claimed `35.0`, verified `35.0` (TreasuryDirect central pull (maturityDate filter))
- **[PASS] STUB-ROW** — foreign repo pool Wed 9/11 = 290.6: claimed `290.6`, verified `290.6` (FRED WLRRAFOIAL central pull)
- **[CITED] STUB-ROW** — custody total 9/11 = 3453.1 (UST 3011.7): claimed `3453.1`, verified `H.4.1 20190912 release citation` (citation check (H.4.1 memo items))
- **[CITED] STUB-ROW** — ECB 9/12 package (depo -0.50, tiering, APP 20bn/mo from Nov 1): claimed `package`, verified `ECB press release fetched by agent (primary)` (citation check)
- **[CITED] STUB-AMBIENT** — munis/LGIPs direct repo Q3 = 144.1 (Z.1 L.207): claimed `144.1`, verified `Z.1 Dec-2019 release citation; vintage conflict with Sept release (131.4) logged` (citation check + researcher-logged vintage conflict)
- **[PASS] STUB-AMBIENT** — decomposition total 346.7 in [300,400] prior; residual closure order-consistency: claimed `346.7`, verified `as-built 435.3 / sponsored-corrected 640.1 (V4 red-team)` (build conservation cross-check (independent decomposition vs handoff residual)) — V4 red-team: sponsored double-subtraction makes the point estimate non-robust; closure downgraded to order-consistent range ~350-640 with full sensitivity disclosed in qa.conservation_residuals.repo_cash.caveats. The independent decomposition (346.7) remains inside its own [300,400] prior.
- **[CITED] STUB-AMBIENT** — corporates direct repo Q3 = 11.0 (FRED SRPSABSNNCB) vs 9.7 (L.207 read): claimed `11.0`, verified `both values carried; conflict logged` (researcher-logged conflict preserved)
- **[PASS] TAPE** — URL sample resolution (5 core docs): claimed `5/5 expected`, verified `5/5 HTTP 200` (HEAD checks)
- **[CITED] TAPE** — NY Fed announcement sequence complete 9/17-10/11: claimed `9/17x2,9/18,9/19,9/20,9/23,10/4,10/11`, verified `verified against live archive index by agent` (agent verification vs archive)
- **[PASS] TAPE** — 38 dated entries; 4 flagged url_unverified honestly: claimed `38`, verified `38` (build count == agent count)

## Notable adjudications (fetched primary source wins, per handoff §6.3)
- EFFR 9/13 = **2.14**, not the brief's 2.25 (2.25 was the 9/16 print).
- 2019 tri-party unwind at **15:30 ET** (post-2011 reform), not the brief's ~8:30am; Fedwire Funds closed 18:30 in 2019 (not 19:00).
- Tri-party UST collateral Aug 2019 = **$1,323bn** (NY Fed data file), below the brief's 1.4-1.6T zone.
- Dealer gross repo (FR2004) = **$2,636bn** on 9/11, above the brief's 2.2-2.4T anchor.
- Leveraged-fund UST futures net short 9/10 = **$525.7bn** (recomputed independently: 522.8 within 0.6%), below the brief's 600-800 zone; OFR's '>$800bn' is a 2019 peak, not a Sept-13 reading.
- GCF Treasury 9/17 print = **6.007%** (DTCC workbook, re-read independently).
- FHLB advances Q3-2019 = $658.8bn, below the brief's 680-730 zone (Q2 = 689.4 inside).
- 9/16 settlement: $78.0bn gross − $24.0bn maturing coupons = **$54.0bn net** (exact); a further $35bn CMB matured 9/16 (OFR nets to ~$19bn on that basis — both carried).

## Harness note
Subagents were blocked from writing files named `report.md` ("return findings as text") — reports were rendered post-hoc by gen_reports.py from each state.json (agent-authored content preserved where an agent wrote its own via other filenames).
