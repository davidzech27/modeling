# N16 — GSE morning cash pools (Fannie Mae / Freddie Mac P&I float)

Ledger fields: 24 | Dist: 4 | Edges: 3 | Open questions: 8 | Conflicts: 4

## Charter

# N16 -- GSE Morning Cash Pools (Fannie Mae / Freddie Mac): Charter

## Identity
This node represents the combined short-term cash-management operations of the two large
mortgage government-sponsored enterprises, Fannie Mae (Federal National Mortgage
Association) and Freddie Mac (Federal Home Loan Mortgage Corporation), both federally
chartered corporations operating under FHFA conservatorship since September 6, 2008.
Unlike the Federal Home Loan Banks (node N15), which remain large, active fed-funds-market
lenders, Fannie Mae and Freddie Mac exited direct fed-funds lending by roughly 2011-2012
(Liberty Street Economics, 2013); their money-market footprint today runs almost entirely
through secured repo placement (securities purchased under agreements to resell), reported
combined at roughly $72-74bn as of the Q2/Q3 2019 10-Qs.

## Mandate and mechanism
The GSEs' core statutory business -- guaranteeing and securitizing single-family and
multifamily mortgages into MBS -- generates a mechanical by-product: mortgage servicers
remit collected principal-and-interest (P&I) payments to the GSEs on a monthly cycle,
ahead of the GSEs' own scheduled remittance to MBS certificateholders (the 25th of the
month under the post-June-2019 Uniform MBS/Single Security convention, 55-day delay;
a residual book of legacy, non-exchanged Freddie Mac Participation Certificates continued
on an older ~15th-of-month, 45-day-delay schedule into Sept 2019). For roughly five days
before each payment date, collected P&I cash builds up ("float") and must be invested
overnight, at very short tenor, pending remittance -- this is the float the node's mission
refers to. Some restricted cash on Fannie's balance sheet is explicitly trust-related P&I
awaiting remittance (not free corporate cash); Freddie's balance-sheet structure does not
disclose this split as cleanly.

## Hard constraints (conservatorship)
As conservatorship entities, both GSEs operate under FHFA direction and Treasury Senior
Preferred Stock Purchase Agreement (PSPA) restrictions: a retained mortgage-asset
portfolio cap (reached its scheduled $250bn floor per GSE as of Dec 31, 2018) and,
from a Sept 27, 2019 letter agreement, permission to retain capital reserves up to
$25bn (Fannie) / $20bn (Freddie). These restrictions exist precisely to prevent the GSEs
from running large proprietary investment books or reaching for yield; cash management
is a liquidity-support function for the guaranty/securitization business, not a profit
center. The FHFA conservatorship mandate is safety and soundness first.

## Behavioral priors
1. Capital preservation over yield: same-day principal safety and operational certainty
   dominate any incremental basis points of return -- consistent with "no yield-chasing."
2. Same-day liquidity priority: cash must be available/recoverable same-day, favoring
   short-tenor secured placements (overnight repo) over term investments.
3. Timing-criticality: because the GSEs must invest transient P&I float before their own
   remittance obligations fall due, and because their treasury operations are mechanical
   and highly time-sensitive relative to the broader market's own price-discovery process,
   GSE cash management desks are structurally early movers each morning -- placing cash
   before money market funds strike their own overnight allocations. This makes the GSEs
   price-takers on the morning's opening rate rather than price-setters, a structurally
   important feature for any model of morning repo-rate formation.
4. Low elasticity to episodic stress: the float's size and timing is calendar-driven, not
   discretionary, so it does not flexibly withdraw from the market the way a risk-averse
   discretionary lender might -- but it can be a source of unlucky timing (a float trough
   coinciding with a broader cash drain, as arguably occurred around Sept 16, 2019).


## Outlook (as of t0)

# N16 Outlook -- as of Friday, September 13, 2019

As of this date, Fannie Mae's and Freddie Mac's most recently published financial
statements are their Q2 2019 10-Qs (period ended June 30, 2019), showing combined cash
and cash equivalents of roughly $34bn and a combined "federal funds sold / securities
purchased under agreements to resell" money-market placement book of roughly $72bn.
No new public financial disclosure is due before the stress week begins; the GSEs'
treasury desks are operating on internal, real-time knowledge of their own cash
positions, which this outlook cannot access -- only the last published quarter-end
snapshot is a matter of public record as of t0.

What GSE treasury/cash-management desks would reasonably know or expect heading into
the week of September 16, 2019, based only on information available by September 13:

1. Their own remittance calendar is entirely mechanical and known in advance: P&I cash
   collected from servicers has been building for the past several days ahead of
   mid-month obligations (a legacy Freddie Mac Participation Certificate cohort remits
   around the 15th-16th; the main Uniform MBS cohort remits around the 25th). This is
   routine and recurs every month -- nothing about it, by itself, signals anything
   unusual for September.
2. Monday, September 16 is a widely known, calendar-fixed confluence of two events that
   money-market desks across the system track every quarter: the deadline for quarterly
   corporate estimated tax payments, and a mid-month Treasury note/bond settlement date.
   Both events are known to draw down bank deposits/money-fund balances into the Treasury
   General Account and to increase dealer financing needs, respectively, and both have
   historically produced a mild, temporary firming in repo rates around mid-month. A
   desk operating on September 13 would reasonably expect *some* rate firming around
   September 16, consistent with prior years' patterns -- not the specific magnitude of
   what followed.
3. Background conditions are somewhat tighter than in prior years: bank reserves have
   been declining through 2019 as the Federal Reserve's balance-sheet runoff continued
   (ending only in August 2019) and as the Treasury rebuilt its cash balance following
   the resolution of the debt-ceiling episode in early August 2019. Repo rates had
   already been trading persistently firmer relative to IOER for several months. This
   was visible, discussable market context as of September 13 -- but the Federal Reserve
   itself, and market commentary generally, characterized the scale of what followed as
   unanticipated; there is no basis in information available on this date to expect an
   emergency Federal Reserve intervention, a doubling of SOFR, or the effective federal
   funds rate breaching its target ceiling.
4. The FOMC is scheduled to meet September 17-18, 2019, with market participants broadly
   expecting a further 25bp reduction in the federal funds target range (from 2.00-2.25%)
   following the July 2019 cut -- a scheduled, anticipated event, not a stress response.

Net: a GSE cash-management desk on September 13, 2019 would plan for routine mid-month
placement of P&I float, a plausible modest firming in repo rates around September 16
consistent with historical tax-date/settlement patterns, and no reason to deviate from
its standard practice of placing cash early each morning at whatever rate the market is
then offering.


## Open questions

- No source found gives an exact clock time (e.g., to the minute) for GSE treasury-desk cash placement; the ~7-8am ET window is inferred from (a) the master architecture spec's own S1 ~07:00 tick-slot design for this node (inputs/HANDOFF.md), and (b) OFR WP 23-04's general finding that GCF/DVP repo segments trade slightly earlier than tri-party -- but no primary source documents a GSE-specific clock time.
- No source directly confirms or refutes the node brief's implied narrative that GSEs specifically (as distinct from FHLBs, for which this narrative IS documented in the fed-funds market) 'lent early at low rates then the market repriced' on 9/16-9/17, 2019. OFR WP 23-04 documents this general dynamic for dealers broadly, not for GSE cash placement specifically.
- Fannie Mae's 'federal funds sold and securities purchased under agreements to resell or similar arrangements' balance-sheet line commingles two economically distinct instruments; the 10-Q does not disclose the split between them, so any fed-funds-specific (E05) sub-estimate is unsupported by the primary source -- left null in edges rather than invented.
- Only quarter-end (6/30, 9/30/2019) snapshots are available from 10-Qs; no public daily or intra-month time series of GSE cash or repo placement was located to directly verify the P&I-float build-and-drawdown cycle claimed by OFR WP 23-04 and the node brief. The interpolated 9/13 estimate in the ledger is a linear approximation, explicitly flagged as likely wrong in shape (the true path is probably a sawtooth tied to the remittance calendar, not a straight line).
- Whether the specific Fannie Mae 'restricted cash ... related to consolidated trusts' figures ($24.765bn at 6/30/2019; $35.496bn at 9/30/2019) correspond precisely to 'P&I float awaiting remittance' (as opposed to other trust-related restricted-cash purposes disclosed elsewhere in the 10-Q notes) was not independently verified against the detailed footnotes in the time available.
- Precise counterparty identities (which dealers, which banks) and the tri-party vs. GCF vs. bilateral channel split for GSE repo placement in Sept 2019 were not found at the transaction level in any source reviewed; OFR WP 23-04's naming of GSEs as GCF participants is the only segment-level clue available.
- The exact effective date of the FHFA-directed further reduction of the PSPA mortgage-asset-portfolio cap to $225bn (referenced in 2021-vintage Treasury materials) relative to the Sept 2019 window was not conclusively pinned down; charter_md/ledger treat the $250bn (reached 12/31/2018) figure as the operative Sept 2019 cap and flag the $225bn figure as unconfirmed for this vintage.
- Whether/how much Freddie Mac's P&I trust float shows up outside its headline 'cash and cash equivalents' line (e.g., within 'other assets' or a trust-specific caption) was not resolved -- Freddie's balance sheet does not mirror Fannie's explicit trust-related restricted-cash disclosure, so a like-for-like Freddie P&I-float figure could not be isolated the way it could for Fannie.

## Conflicts

- Task brief states 'BIS Quarterly Review Dec 2019 discusses GSE lending behavior' on the Sept 2019 event days. Full-text extraction of the specific cited piece (Avalos, Ehlers, Eren, 'September stress in dollar repo markets: passing or structural?', BIS QR Dec 2019) shows ZERO mentions of GSEs, Fannie Mae, or Freddie Mac. The GSE/P&I-float mechanism this node relies on instead comes from a 2023 OFR/Fed/Treasury working paper (Kahn, McCormick, Nguyen, Paddrik & Young, OFR WP 23-04), citing a 2016 Fed working paper (Anderson & Huther). Recommend the reconciliation step correct the source attribution.
- The Federal Reserve Bank of New York's own published post-mortem ('The Market Events of Mid-September 2019,' Afonso/Cipriani/Copeland/Kovner/La Spada/Martin, FRBNY Economic Policy Review, Aug 2021 -- the citable version of Staff Report 918) likewise contains no mention of Fannie Mae, Freddie Mac, or GSE cash-timing mechanics anywhere in its full 26-page text (confirmed via full-text search of the downloaded PDF). Other widely-cited Fed pieces that DO discuss 'GSEs' prominently in the Sept 2019 context (FEDS Notes 'What Happened in Money Markets in September 2019?'; the FEDS working paper 'Are Repo Markets Fragile? Evidence from September 2019') are, on inspection, actually about Federal Home Loan Banks (a different class of GSE, node N15 in this simulation), not Fannie Mae/Freddie Mac. This node's specific mechanism is comparatively thinly documented in the public post-mortem literature relative to the FHLB fed-funds narrative.
- OFR WP 23-04 characterizes September 16, 2019 as 'the Freddie Mac payment date' using a pre-UMBS 15th/25th (Freddie/Fannie) remittance convention, even though the Single Security Initiative (UMBS) had already unified new MBS issuance onto a 25th-of-month, 55-day-delay schedule as of June 3, 2019 -- three months before the stress event. Not fully reconciled with a primary Freddie servicing-guide source giving an exact 2019 remittance-date table; most likely explanation is a residual stock of legacy (non-exchanged) Freddie Mac PCs still remitting on the old schedule, but this was not independently confirmed.
- Freddie Mac's balance sheet reports 'cash and cash equivalents' inclusive of restricted cash (parenthetical disclosure only), while Fannie Mae reports these as two separate line items, with Fannie's restricted cash overwhelmingly (82-85%) attributable to consolidated MBS trusts (i.e., P&I collected for certificateholders, not free corporate cash). The 'combined_cash_and_cash_equivalents_fannie_plus_freddie' ledger figures sum these without adjustment and should not be read as a clean like-for-like comparison across the two GSEs.

## Sources

- [Fannie Mae Form 10-Q, quarter ended June 30, 2019](https://www.sec.gov/Archives/edgar/data/310522/000031052219000254/fanniemaeq20630201910q.htm) — SEC EDGAR / Fannie Mae (Q2 2019 Condensed Consolidated Balance Sheet: cash and cash equivalents, restricted cash, federal funds sold and securities purchased under agreements to resell.)
- [Fannie Mae Form 10-Q, quarter ended September 30, 2019](https://www.sec.gov/Archives/edgar/data/310522/000031052219000385/fanniemaeq30930201910q.htm) — SEC EDGAR / Fannie Mae (Q3 2019 Condensed Consolidated Balance Sheet: same line items as of 9/30/2019.)
- [Freddie Mac Form 10-Q, quarter ended June 30, 2019](https://www.sec.gov/Archives/edgar/data/1026214/000102621419000054/a20192q10q.htm) — SEC EDGAR / Freddie Mac (Q2 2019 Condensed Consolidated Balance Sheet: cash and cash equivalents, securities purchased under agreements to resell.)
- [Freddie Mac Form 10-Q, quarter ended September 30, 2019](https://www.sec.gov/Archives/edgar/data/1026214/000102621419000078/a20193q10q.htm) — SEC EDGAR / Freddie Mac (Q3 2019 Condensed Consolidated Balance Sheet: same line items as of 9/30/2019.)
- [Anatomy of the Repo Rate Spikes in September 2019 (OFR Working Paper 23-04)](https://www.financialresearch.gov/working-papers/files/OFRwp-23-04_anatomy-of-the-repo-rate-spikes-in-september-2019.pdf) — Office of Financial Research / Federal Reserve Board / Federal Reserve Bank of Dallas / U.S. Treasury (Kahn, McCormick, Nguyen, Paddrik, Young; April 25, 2023) (GSE 'float period' P&I remittance mechanism (15th/25th, 45-day/55-day delay pre-UMBS), GCF-segment GSE participation, intraday clock (9/16-9/18 rate paths, Fed announcement/implementation timestamps 9/17).)
- [September stress in dollar repo markets: passing or structural?](https://www.bis.org/publ/qtrpdf/r_qt1912v.htm) — Bank for International Settlements, BIS Quarterly Review, December 2019 (Avalos, Ehlers, Eren) (Checked per task's priority-source list; full text contains no GSE-specific content -- logged as a conflict/validation-anchor non-confirmation.)
- [The Market Events of Mid-September 2019](https://www.newyorkfed.org/medialibrary/media/research/epr/2021/epr_2021_market-events_afonso.pdf) — Federal Reserve Bank of New York, Economic Policy Review v27 n2, Aug 2021 (Afonso, Cipriani, Copeland, Kovner, La Spada, Martin) (Checked for GSE-specific content per task's 'Fed post-mortems' priority source; full 26-page text contains no mention of Fannie Mae, Freddie Mac, or GSE cash timing -- logged in conflicts.)
- [What Happened in Money Markets in September 2019?](https://www.federalreserve.gov/econres/notes/feds-notes/what-Happened-in-Money-Markets-in-September-2019-20200227.htm) — Board of Governors of the Federal Reserve System, FEDS Notes (Anbil, Anderson, Senyuz) (Checked for GSE-specific content; found to focus on Federal Home Loan Banks (a different GSE class, node N15) as the dominant fed-funds lender, not Fannie Mae/Freddie Mac.)
- [Are Repo Markets Fragile? Evidence from September 2019](https://www.federalreserve.gov/econres/feds/files/2021028pap.pdf) — Board of Governors of the Federal Reserve System, FEDS Working Paper (Anbil, Anderson, Senyuz) (Checked (full-text, 58 pages) for Fannie/Freddie/GSE content -- none found.)
- [Who's Lending in the Fed Funds Market?](https://libertystreeteconomics.newyorkfed.org/2013/12/whos-lending-in-the-fed-funds-market/) — Liberty Street Economics (Federal Reserve Bank of New York), Dec 2013 (Fannie Mae / Freddie Mac exit from direct fed-funds-market lending by ~2011-2012, cross-checked against sibling node (N15/MH-FF) population output in this same run.)
- [Single Security Initiative Market Adoption Playbook](https://www.fhfa.gov/sites/default/files/documents/Single-Security-Initiative-Market-Adoption-Playbook.pdf) — Federal Housing Finance Agency (UMBS 25th-of-month / 55-day payment-delay remittance convention, effective June 3, 2019.)
- [Treasury Department and Federal Housing Finance Agency Amend Preferred Stock Purchase Agreements for Fannie Mae and Freddie Mac](https://home.treasury.gov/news/press-releases/sm1236) — U.S. Department of the Treasury (PSPA mortgage-asset-portfolio cap ($250bn floor reached 12/31/2018) and capital-reserve cap increase ($25bn Fannie / $20bn Freddie, letter agreement dated Sept 27, 2019).)
- [HANDOFF.md -- module architecture spec (this simulation's own governing document)](file:///home/user/modeling/inputs/HANDOFF.md) — Internal (this simulation build) (N16 roster definition ('GSE cash pools -- Early-morning cash, timing-critical'), S1 ~07:00 tick-slot design ('GSE money + early tri-party'), edge-family conventions (E05 fed_funds via MH-FF, E06 triparty via MH-REPO) cross-checked against sibling node N15's usage.)
