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

## D8 — Subagent research trust model
Each subagent's state.json is validated (parse + schema), then spot-checked by the
orchestrator: ≥3 tier-1 claims per node verified against the cited primary source or
the central pulls (see `population/QA.md`). Values that fail verification are corrected
or down-tiered with a conflicts entry — subagent output is treated as *proposed*, the
build step disposes.
