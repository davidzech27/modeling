# N31 -- Primary Dealers: State Pack Report

## Stats header

| | |
|---|---|
| Node | N31 -- Primary Dealers (~24-firm class agent) |
| As-of target | 2019-09-13 |
| Ledger entries | 41 (tier 1: 27, tier 2: 12, tier 4: ~2 text/roster judgment items) |
| DIST entries | 2 |
| Edges | 7 (E06 x4, E10 x1, E04 x1, E33 x1 [null]) |
| Relationship memos | 5 |
| Intraday clock events | 11 |
| Validation anchors | 4 |
| Open questions | 7 |
| Conflicts logged | 4 |
| Sources | 21 |

## Charter summary

N31 is the class of ~24 NY Fed-recognized primary dealers, split for order-schedule purposes into:

- **Bank-affiliated (6):** J.P. Morgan Securities, Goldman Sachs & Co., Citigroup Global Markets, BofA Securities, Morgan Stanley & Co., Wells Fargo Securities -- have a US-bank parent with (stigmatized) discount-window access and are subject to SLR/quarter-end balance-sheet discipline.
- **Independent / foreign-parent (18):** Amherst Pierpont, Bank of Nova Scotia NY Agency, Barclays Capital, BMO Capital Markets, BNP Paribas Securities, Cantor Fitzgerald, Credit Suisse Securities USA, Daiwa Capital Markets America, Deutsche Bank Securities, HSBC Securities USA, Jefferies, Mizuho Securities USA, NatWest Markets Securities, Nomura Securities International, RBC Capital Markets, Societe Generale NY Branch, TD Securities USA, UBS Securities -- no reliable US central-bank liquidity backstop of their own; empirically paid ~100bp more than tri-party-access dealers on Sept 16-17 (retrospective).

Hard constraints: mandatory auction takedown; SLR (full-value UST/repo in the denominator -- the 2020 pandemic-era Treasury/reserve exclusion did not yet exist); quarter-end balance-sheet discipline; internal desk risk limits; discount-window access asymmetry; FICC sponsorship capacity (only just opened to broker-dealers, April 2019); and the TMPG fails-charge "soft ceiling" (1.00% at the Sept 2019 fed-funds floor of 2.00%) that did not visibly bind on 9/17.

## Outlook summary (as of 2019-09-13, no hindsight)

Record UST inventory (~$200-220bn), a known Sept-16 confluence of corporate tax payments and $78bn gross coupon-auction settlement, declining aggregate reserves (~$1.4tn), and an imminent FOMC meeting (Sept 17-18, 25bp cut expected) are all knowable and already being watched. Base case: some ordinary, short-lived repo firmness around the settlement/tax date and again at quarter-end, consistent with prior 2019 and year-end-2018 experience -- no expectation of a disorderly, multi-hundred-bp dislocation, and no standing repo facility or pre-announced Fed operations exist yet to backstop one.

## Key open questions

1. No per-dealer breakdown of Fed repo-operation take-up is publicly available (confirmed via the 2021/2022 retrospective FEDS note using confidential FR2052a data).
2. FR2004's segment-level split (GCF/triparty/FICC DVP/sponsored) does not exist for 2019 -- confirmed empirically the schema only added this from Jan 2022 (some sub-segments not until July 2024).
3. E33 (FICC clearing-fund contribution) not found within budget -- left null, tier 4.
4. Finer UST tenor-bucket net-position data not obtained; a related metadata anomaly was found and is flagged (see Conflicts).
5. Per-dealer inventory concentration is not publicly disclosed at any vintage.
6. Exact Sept 13, 2019 roster is a tier-2 reconstruction (cross-referenced name changes/additions), not a single dated primary-source snapshot.
7. No stock-level (only a ~$8bn net change) figure exists for dealer-to-hedge-fund sponsored repo.

## Conflicts

1. **Gross dealer repo magnitude:** orchestrator anchor ~$2.2-2.4tn vs. this node's FR2004-summed figure of $2.54-2.64tn (all collateral, all segments) for the four required weeks -- kept the sourced number per instructions; likely explained by the anchor referring to a narrower (e.g. triparty-only, market-wide) measure.
2. NY Fed metadata mislabels `PDSIRRA-CDTOT` with an unrelated series' label text (key ID trusted over label).
3. NY Fed metadata labels `PDPOSGST-TOTC` as a Treasury-bills position series; empirically (18/18 weeks checked) it exactly equals the week-over-week change in the total net position series instead -- excluded from the ledger as a probable mislabeling rather than risk reporting a wrong "bills position" number.
4. Fed 9/17 op take-up cited as both $53.15bn (contemporary reporting) and "$53 billion" (FEDS note rounding) -- not a substantive conflict.

## Sources (see `sources_master` in state.json for full list with `used_for`)

Primary: NY Fed Markets Data API (`markets.newyorkfed.org/api/pd/...`), TreasuryDirect Auction Query API (`TA_WS/securities/search`), NY Fed primary dealer roster page, TMPG Fails Charges FAQ, NY Fed Sept 17 2019 repo-operation statement.

Secondary/retrospective: Anbil-Anderson-Senyuz FEDS note (Feb 2020), Afonso et al. NY Fed Economic Policy Review (Aug 2021) and its 2020 Staff Report precursor, OFR Working Paper 23-04 (Paddrik et al.), BIS Quarterly Review Dec 2019 (Avalos-Ehlers-Eren), Wikipedia aggregation page, NY Fed "Open Market Operations During 2019" annual report, NY Fed "Use of the Federal Reserve's repo operations and changes in dealer balance sheets" (2021 FEDS note), NY Fed GCF Repo primer, DTCC GCF Repo Index fact sheet.
