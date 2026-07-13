# N17 -- Money Market Funds (Government / Prime / Treasury-only)

State pack for the September 2019 US repo market crisis simulation. `asof_target`: 2019-09-13.

## Header Stats

| Metric | Value |
|---|---|
| Ledger fields | 74 (tier 1: 39, tier 2: 30, tier 3: 5, tier 4: 0) |
| Ledger retrospective flag | False: 48 / True: 26 |
| DIST blocks | 9 |
| Edges | 24 (tier 1: 20, tier 3: 3, tier 4: 1) |
| Relationship memos | 5 |
| Intraday clock entries | 13 |
| Validation anchors | 4 |
| Open questions | 5 |
| Conflicts logged | 6 |
| Sources (master list) | 13 |

## Header Numbers (quick reference)

- **AUM, Aug 31 2019 (tier 1)**: Government (ex-Treasury) $1.753T (48.7%) - Treasury-only $809bn (22.5%) - Prime $1.035T (28.8%) - Total taxable $3.597T
- **AUM, Sept 30 2019 -- post-event validation (tier 1, retrospective)**: Government $1.798T - Treasury-only $842bn - Prime $1.050T - Total $3.690T
- **Total MMF repo, Aug 31 2019**: $1.293T (35.9% of AUM) -- Treasury collateral $777.1bn, Agency $467.9bn, Other $48.1bn
- **Total MMF repo, Sept 30 2019**: $1.216T (33.0% of AUM) -- Treasury $749.4bn (-3.6%), Agency $415.5bn (-11.2%), Other $51.4bn (+6.9%)
- **FICC sponsored repo**: $204.8bn (15.8% of total repo, Aug 31) -> $201.5bn (16.6%, Sept 30) -- share rose even as total repo fell
- **Sept 16 tax-date AUM decline**: $34bn (NY Fed, govt+prime) / $35bn (OFR, all MMF) / $38.0bn (Crane/ICI weekly) -- triangulated, mutually corroborating
- **Repo lending contraction**: -$43bn week of Sept 16, -$31bn following week, -$60bn cumulative Aug 20-Sept 17 (largest since early 2018)

## The Line Matrix -- Aug 31, 2019 (PRIMARY, tier 1)

Source: Crane Data "Sept. Money Fund Portfolio Holdings" (published 2019-09-12, one day before t0 -- contemporaneously public because funds must post monthly holdings to their own websites by the 5th business day of the following month under Rule 2a-7(c)(12)).

| Rank | Counterparty | USD_bn | % of total repo |
|---|---|---|---|
| 1 | Fixed Income Clearing Co (FICC, sponsored) | 204.8 | 15.8% |
| 2 | BNP Paribas | 124.1 | 9.6% |
| 3 | RBC | 93.6 | 7.2% |
| 4 | JPMorgan | 79.3 | 6.1% |
| 5 | Barclays PLC | 71.7 | 5.5% |
| 6 | Wells Fargo | 66.4 | 5.1% |
| 7 | Credit Agricole | 52.8 | 4.1% |
| 8 | Societe Generale | 47.6 | 3.7% |
| 9 | Mitsubishi UFJ Financial Group | 45.3 | 3.5% |
| 10 | HSBC | 38.6 | 3.0% |
| -- | **Top-10 total** | **824.2** | **63.6%** |
| -- | Residual (~35-45 smaller dealers) | 468.8 | 36.4% |
| -- | **Total MMF repo** | **1293** | **100%** |

## The Line Matrix -- Sept 30, 2019 (POST-EVENT VALIDATION, retrospective)

Source: Crane Data "Oct. Money Fund Portfolio Holdings" (published 2019-10-10).

| Rank | Counterparty | USD_bn | % of total repo | vs. Aug-31 |
|---|---|---|---|---|
| 1 | FICC (sponsored) | 201.5 | 16.6% | ~flat, share up |
| 2 | BNP Paribas | 125.0 | 10.3% | flat |
| 3 | RBC | 106.3 | 8.7% | grew |
| 4 | JPMorgan | 91.6 | 7.5% | grew |
| 5 | Wells Fargo | 68.2 | 5.6% | grew, overtook Barclays |
| 6 | Barclays PLC | 44.8 | 3.7% | fell sharply from #5 |
| 7 | Mitsubishi UFJ | 44.0 | 3.6% | flat |
| 8 | Bank of America | 40.9 | 3.4% | **NEW entrant** |
| 9 | HSBC | 37.9 | 3.1% | flat |
| 10 | Nomura | 36.2 | 3.0% | **NEW entrant** |
| -- | **Top-10 total** | **796.4** | **65.5%** | |
| -- | Residual | 419.6 | 34.5% | |

**Reallocation signal**: Credit Agricole and Societe Generale (Aug-31 ranks #7/#8) both dropped out of the top-10 by Sept-30, replaced by Bank of America and Nomura -- the clearest single post-crisis reallocation signature in the dataset, directly confirming the "Sept-30 snapshot shows post-crisis reallocation" validation anchor.

## Open Questions

1. Task requested ~15 named dealer counterparties; only a published top-10 could be located within budget (Crane Data's secondary reporting of N-MFP-derived data). Ranks 11-15 not itemized -- would require direct EDGAR N-MFP XML parsing across ~300+ fund filings.
2. Exact "as of" date underlying Crane's "SEC Stats" column ($3.85T total, $139.1bn tax-exempt) is ambiguous -- could be July-31 (official 60-day-lagged N-MFP), Aug-31 (fund-website-posted), or a blended current estimate.
3. No primary source quantifying direct competition between MMF repo lending and the Fed's foreign/official-institution repo pool (FIMA) for scarce dealer balance sheet -- E04 edge is qualitative/tier-4 only.
4. Precise intraday cutoff time for MMF tri-party allocation instructions ("early afternoon" in charter) rests on structural/indirect evidence, not a primary source pinned to Sept 2019 specifically.
5. The commonly-cited "$54 billion" Treasury settlement figure could not be reconciled against OFR Working Paper 23-04's more granular $78bn gross / $19bn net reconstruction.

## Conflicts Logged

1. **Government MMF AUM**: task anchor ~$2.35T vs. sourced $1.753T (govt alone) / $2.562T (govt+Treasury-only combined), Aug 31 2019. Kept sourced numbers.
2. **Total MMF repo**: task anchor ~$1.1-1.2T vs. sourced $1.293T (Aug 31, above anchor) / $1.216T (Sept 30, within anchor). Kept sourced numbers.
3. **FICC sponsored repo**: task anchor ~$100-150bn vs. sourced $204.8bn (Aug 31) / $201.5bn (Sept 30). Kept sourced numbers.
4. **Sept 16 Treasury settlement size**: commonly-cited "$54bn" vs. OFR WP23-04's precise "$78bn gross / $19bn net." Both recorded; unresolved.
5. **Government-fund WAM, Aug 2019**: ICI blended (30 days) vs. SSGA institutional-only index (25 days) -- different populations, not a true contradiction, but flagged.
6. **Sept 16 AUM decline**: $34bn (NY Fed, govt+prime) vs. $35bn (OFR, all MMF) vs. $38.0bn (Crane/ICI, all industry, week ended ~Sept 18) -- mutually corroborating, spread noted.

## Sources Table

| Title | Publisher | Used For |
|---|---|---|
| Sept. Money Fund Portfolio Holdings (article 7869) | Crane Data | PRIMARY Aug-31 matrix |
| Oct. Money Fund Portfolio Holdings (article 7911) | Crane Data | VALIDATION Sept-30 matrix |
| ICI MMF Holdings / Weekly Portfolio Holdings (article 7877) | Crane Data | DLA/WLA, WAM/WAL, Sept 13-18 flows |
| SEC Stats: MF Assets Hit $3.85T (article 7929) | Crane Data | Tax-exempt AUM, inst/retail WAM split |
| JPM and Citi on Portfolio Holdings (article 7400) | Crane Data | 2018Q3 dealer count (49 active) |
| The Market Events of Mid-September 2019 (Staff Report 918) | FRBNY Staff Reports | Reserve scarcity, MMF flows, FICC sponsored mechanics, Fed ops |
| Anatomy of the Repo Rate Spikes in Sept 2019 (Working Paper 23-04) | Office of Financial Research | Treasury settlement reconstruction, AUM-repo elasticity, intraday segment analysis |
| September stress in dollar repo markets | BIS Quarterly Review | FICC-cleared repo share triangulation |
| What Happened in Money Markets in Sept 2019 | Federal Reserve (FEDS Notes) | General framing (no MMF-specific data found) |
| Rule 2a-7 (2010, redlined through 2014 reform) | SEC | All hard regulatory constraints |
| Why Were Money Funds So Short? | SSGA | Alternate WAM cut, $54bn settlement figure (conflict) |
| Money Market Fund Monitor | OFR | Methodology background |
| OFR STFM chart-28 | OFR | Counterparty-type taxonomy confirmation |

Full URLs, full charter_md and outlook_md narrative text, and all 74 ledger fields / 9 DIST blocks / 24 edges / 5 relationship memos / 13 intraday-clock entries are in the companion `state.json` file in this directory.
