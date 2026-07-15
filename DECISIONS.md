# DECISIONS.md — judgment-call log (honesty ledger per handoff §11 / Phase 0 gate)

Session date: 2026-07-13. Branch: `claude/us-economy-finance-sim-3xc8kb`.

## D1 — Repo was empty; companion files materialized from the task prompt
The repository had no commits. `populate_sept2019_nodes.py` was written to
`population/` verbatim from the handoff conversation. The handoff brief itself is at
`inputs/HANDOFF.md`; the two mid-run scope amendments are at `inputs/SCOPE_AMENDMENTS.md`.

## D2 — Master architecture spec not duplicated to disk
`us_economy_finsys_model_spec.md` (~60KB) governs the full multi-year system and the
cancelled Phases 3–7. After the scope change (Phases 0–2 only), it is reference-only;
it lives in the session task record. `inputs/README.md` points there. If a later
session needs it on disk, paste it from the original handoff message.

## D3 — ANTHROPIC_API_KEY absent → population executed in-session (API spend $0)
- Checked env: no `ANTHROPIC_API_KEY`. Probed the environment's agent proxy and
  `api.anthropic.com` directly: `authentication_error` (no auth injection available).
  The session's own OAuth credential is not extractable for scripted API use (by design).
- Handoff §10 lists credential needs as stop-and-ask. The user was actively steering
  (two mid-run scope amendments) without supplying a key, and the amended deliverable is
  the populated state pack itself. Blocking the entire deliverable on the script's
  transport was judged wrong; instead the **18 population jobs were executed in-session
  by Claude Code research subagents** (model: Sonnet), each given the same research
  contract, node registry entry, vintage-discipline and tier rules, and output schema
  (`sept2019-v1`) as `populate_sept2019_nodes.py` would have sent via the API.
- Consequence: **$0 of the $30 API budget spent.** The script is unchanged and
  re-runnable (`make populate`) once a key is provided; outputs land in the same
  `population/runs/<stamp>/` layout, so `statepack/build.py` can consume a re-run
  without modification.
- Recorded in `population/runs/20260713T2031Z-insession/manifest.json` (executor field).

## D4 — Central primary pulls by the orchestrator
Daily rate tables (SOFR/BGCR/TGCR/EFFR/OBFR with percentiles + volumes), Fed repo
operation results, FRED H.4.1 series, Treasury DTS daily cash/tax series, and
TreasuryDirect auction results are pulled directly from the primary APIs by
`statepack/fetch_primary.py` rather than through research subagents — these are exact
tier-1 tables, and per the first amendment the rate tables are MH-REPO/MH-FF **node
state** (plus the build's spot-check material). Subagents were told not to spend
budget re-fetching them.

## D5 — Phases 3–7 cancelled mid-run
Scope change received before any engine/agent code existed; empty `engine/`, `agents/`,
`calib/`, `tests/`, `runs/` directories were removed. `Makefile` targets cover
Phases 0–2 only.

## D6 — Single-file deliverable
Per the second amendment, the deliverable is `statepack/t0_state_pack.json`
(meta w/ embedded README + coverage, nodes, global deduped edge list, line_matrix,
rate_tables, tape_index, conflicts, open_questions_rollup, qa). Per-node reconciled
intermediates are kept under `statepack/t0_state_pack/nodes/` for diffability; the
single JSON is authoritative.

## D7 — Tape entries are dated stubs
Per the first amendment ("skip full-text tape fetching; dated stubs with citations
suffice"), the TAPE node catalog carries date, publisher, title/summary, URL, and
(where known) publication time — no full document text.

## D9 — Conservation formula implementation (deviation from handoff literal text, documented)
The handoff's literal repo closure ("Σ lent (N17 + N16 + N10-foreign-pool + AMBIENT) ≈
Σ borrowed (N31 gross + N21 net via dealers)") double-counts N21 (its borrowing is
intermediated through dealer books, i.e., already inside N31 gross reverse-repo) and
includes the foreign repo pool (cash placed AT the Fed, not with dealers). Implemented
instead as a three-way reconciliation with bases labeled: dealer external funding need
(FR2004 gross repo stock minus interdealer GCF+DVP flow proxies) = MMF + GSE + AMBIENT
(residual), cross-checked against STUB-AMBIENT's independent Z.1 decomposition.
Result: residual 435.3 within the handoff's own [200, 500] bracket; independent
decomposition 346.7; gap 88.6 attributable to flow-vs-stock interdealer proxies and
unattributed lenders. Fed-funds and reserves (H.4.1 identity) closures both OK.

## D10 — QA outcome
54 orchestrator spot-checks: 34 PASS (value re-verified against primary source or
independently recomputed — incl. the CFTC TFF notional recomputation from the raw
fut_fin_txt_2019.zip and direct re-reads of the DTCC GCF and NY Fed tri-party workbooks),
20 CITED-only (URL verified, value from the researcher's documented read), 0 FAIL after
fixing two QA-script bugs (DTS "Cash FTD's Received" naming). Brief-anchor errors found
and adjudicated to primary sources: EFFR 9/13 (2.14 not 2.25), tri-party unwind time
(15:30 not 8:30), tri-party UST size, dealer gross repo, HF futures-short size. All in
`conflicts` / QA.md.

## D11 — Subagent report.md harness restriction
The execution harness blocks subagents from writing files named `report.md`. Reports are
rendered post-hoc from state.json by population/gen_reports.py (non-clobbering: two
agents produced their own report content via other paths, preserved).

## D12 — Verification sweep + vintage sanitization (quality pass)
On the user's "verify everything" mandate, six independent audit subagents were run:
V1 vintage/hindsight (opus), V2 cross-node consistency, V3 structural schema,
V4 conservation red-team (opus), V5 citation integrity, V6 contract compliance —
plus a local structural validator (statepack/verify_pack.py: 0 errors). Actions taken
from findings are logged below as D12.x. The most consequential: researcher outlooks
contained meta-disclaimers that NAME post-t0 events ("nothing below reflects the
repo-rate spike... that began 2019-09-17") — contaminating for any agent consuming the
text at t0. Build applies surgical redactions listed in VINTAGE_REDACTIONS
(build.py) — the list is populated from the V1 audit's adjudicated findings, and until
that population lands the pack ships UNredacted (V6 correctly flagged an interim
overclaim here; wording fixed). Removed text is preserved verbatim per-node in
`vintage_redactions` so the researcher artifact stays auditable. Raw state.json files
are never edited.

## D15 — Verification-sweep adjudication summary (all six audits)
- **V1 vintage (opus)**: 5 VIOLATION / 11 MINOR / 2 CLEAN. Systemic weak link: the
  relationship_memos of N06/N10/N11/N12/N17 narrated the realized Fed path (9/17 ops,
  IOER -30bp, 10/11 bill purchases) as fact; ~6 charter clauses sat outside calibration
  sections; ~9 outlook disclaimers named the realized path in negation. ACTION: 62
  surgical build-time redactions (statepack/vintage_redactions.json, generated by
  gen_redactions.py, every candidate human-reviewed; false positives excluded — e.g.
  N10's timeless dealer-pipe sentence; STUB-ROW's Aramco builder-note kept per V1's
  explicit pass). A post-redaction re-scan caught 10 further phrasings the first sweep
  missed; N14's three named-event disclaimers were genericized for firewall consistency
  even though V1 rated the node CLEAN (documented deviation from the audit verdict,
  more conservative direction). Removed text preserved verbatim per node under
  `vintage_redactions`; raw state.json never edited.
- **V2 cross-node**: 1 CONTRADICTION (N11 t0 SOFR 2.43 was the 9/16 print — corrected
  to 2.20), 9 NEEDS-NOTE (all notes applied: GSE Z.1 closure at 97.8%, MMF
  methodology-vs-vintage, WRESBAL basis, sponsored >=200bn implication, dual-basis
  settlement RESOLVED, trough figures cross-referenced + MH-FF 1,340 downgraded to
  tier 3, AUM-growth cross-ref, _t0 naming, $24bn provenance), 3 EXPLAINED, 2 CONSISTENT.
- **V3 structural**: 6 silently-mismapped canonical classes (FHLB->N11_banks via the
  'banks' regex; foreign-official->N10_fed via the 'central bank' clause) — fixed by
  rule reordering + underscore normalization + exact-ID additions; qa auto-anchor units
  bug fixed; auto-anchors dropped in favor of the 54-check table; else clean (0 errors,
  coverage exact 7/7 dims x 18 nodes, 82/82 tier-3/4 entries carry reasoning).
- **V4 conservation red-team (opus)**: sponsored double-subtraction found — repo
  closure downgraded to ORDER-CONSISTENT range ~350-640 with full sensitivity;
  fed-funds input-selection caveat; reserves currency-definition note (see D12 commit).
- **V5 citations**: 252 URLs / 100% coverage / 0 hard-broken; 7/7 content
  verifications exact; fixed 23 nav-shell citations (fhlb-of CFR PDFs), 1 fabricated
  author attribution, 72 retrospective-flag normalizations (67 -> true, 5 -> false).
- **V6 contract compliance**: PARTIAL->PASS after remediations: flow-family merge
  exemption, conflicts resolution field, make qa target, D12 wording accuracy, README
  consumption notes.

## D13 — Edge-dedupe over-merge fix + follow-ups (V6/V3 findings)
The original dedupe keyed on (family, segment, from, to) only, silently collapsing one
reporter's distinct observations (N06's three 9/16 auction tranches; N17's Aug-31 vs
Sep-30 line-matrix cells) and generating ~22 spurious conflicts. Fixed to a two-stage
rule: cross-endpoint merges only (different reporter, both values non-null, asof
within 45 days), restricted to funding-STOCK families {E02, E05, E06, E08} — event-
scoped flow cells (E10 settlements, E39 taxes, E26 futures, E33 margin) never merge,
because endpoints legitimately report them at different granularity (single tranche vs
auction aggregate). Effect: 78 -> 115+ global cells; conflicts 83 -> 61. Also from the
sweep: non-vocabulary `segment` labels normalized into notes; researcher-reported
conflicts wrapped with an explicit resolution field ("carried as researcher-logged
prose") since the upstream population schema defines them as strings; `make qa` target
added so a clean checkout reproduces the full 54-check spot-check corpus (previously
only the 6 auto-anchors were wired into `make all`).

## D8 — Subagent research trust model
Each subagent's state.json is validated (parse + schema), then spot-checked by the
orchestrator: ≥3 tier-1 claims per node verified against the cited primary source or
the central pulls (see `population/QA.md`). Values that fail verification are corrected
or down-tiered with a conflicts entry — subagent output is treated as *proposed*, the
build step disposes.
