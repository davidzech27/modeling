# Scope amendments (received mid-run, 2026-07-13)

## Amendment 1 — Phases 0–2 only
> SCOPE CHANGE — the deliverable is now ONLY the populated state and edges per node.
> Execute Phases 0–2 of the handoff, then stop.
>
> - Phase 1 in full: all 18 population jobs (including TAPE — that index IS the E38 edge
>   state), spot-checks, population/QA.md.
> - Phase 2 in full: reconciliation into statepack/t0_state_pack/ (edge dedupe rule,
>   conservation closure, line_matrix.json, conflicts.md). Keep the NY Fed daily
>   rate/percentile pulls — those tables are MH-REPO/MH-FF node state, not just grading
>   material. Skip full-text tape fetching; dated stubs with citations suffice.
> - Phases 3–7 are cancelled. If you have started engine/agent code, halt it now; leave
>   whatever exists but do not continue.
> - Final deliverables: statepack/t0_state_pack/ (canonical per-node JSON — ledger, DIST,
>   deduped tiered sourced edges, charter_md, outlook_md), conflicts.md, an
>   open-questions rollup, QA.md, and a STATEPACK_README.md (schema, coverage table,
>   tier distribution per node).
> - Budget cap drops to $30. Stop-and-ask rules unchanged.

## Amendment 2 — single-file deliverable
> AMENDMENT — single-file deliverable.
> Consolidate everything into ONE file: statepack/t0_state_pack.json, structured as:
>
> ```
> {
>   "meta": {schema_version, t0, window_end, build_timestamp, population_run_ids,
>            readme_md: <the STATEPACK_README content as a string>,
>            coverage: {per-node field/edge counts, tier distribution}},
>   "nodes": {node_id: {node_name, ledger[], dist[], charter_md, outlook_md,
>                       relationship_memos[], intraday_clock[], validation_anchors[],
>                       open_questions[]}},
>   "edges": [ ...single GLOBAL deduped edge list (post-reconciliation, each cell with
>              segment/from/to/stock/terms/asof/tier/sources/resolution_note)... ],
>   "line_matrix": {aug31_realized, headroom_note, sep30_realized_for_validation},
>   "rate_tables": {sofr_daily[], effr_daily[], bgcr_tgcr_daily[]}  // 9/03–10/11 w/ percentiles+volumes,
>   "tape_index": [ ...the TAPE node's dated document catalog... ],
>   "conflicts": [ ...full log with both values, both sources, and the resolution... ],
>   "open_questions_rollup": [],
>   "qa": {spot_checks[], conservation_residuals: {repo_cash, fed_funds, reserves}}
> }
> ```
>
> Per-node files may exist as intermediates, but the deliverable is this one JSON.
> Do not truncate charter/outlook markdown when embedding. Validate the final file
> parses and report its size and per-section counts.
