# HANDOFF — Build, Populate, Calibrate, and Validate the September 2019 Repo-Crisis Simulation
**Audience:** Claude Code, max effort, operating autonomously to completion.
**Companion files (same directory):**
1. `us_economy_finsys_model_spec.md` — the master architecture spec. Read it once for the design language (§0 method, §4.4–4.5 agent layer, §0.6 judgment-vs-settlement). Where it and this brief conflict, **this brief wins** — the master spec covers a much larger system; you are building only the Sept-2019 module.
2. `populate_sept2019_nodes.py` — the state-population script (Claude API + web search/fetch, one research call per node, model `claude-sonnet-5`). You will run it, then build everything downstream of its outputs.
**Environment prerequisites (ask the user if missing):** `ANTHROPIC_API_KEY` in env; `pip install anthropic`; internet access; spend authority per the Budget section.

> **NOTE (2026-07-13): Phases 3–7 were cancelled by mid-run scope amendment; the
> deliverable is the Phase 0–2 state pack consolidated into a single
> `statepack/t0_state_pack.json`. See `inputs/SCOPE_AMENDMENTS.md`. The full text below
> is retained as the governing reference for the rules that survive (tier discipline,
> vintage discipline, dedupe rule, conservation closure, QA gates, stop-and-ask).**

---
## 1. Mission
Produce a working, validated, agent-based simulation of the September 2019 US repo market crisis:
- **Window:** t₀ = Friday **2019-09-13** → **2019-10-11** (the Fed's bill-purchase announcement). Stress days 9/16–9/20 (peak 9/17); quarter-end echo 9/30.
- **Mechanism to reproduce:** Sept-16 corporate-tax drain (~$70–100B deposits/MMF balances → TGA) + ~$54B net Treasury coupon settlement hit a system with reserves ~$1.4T concentrated at a few banks behind internal liquidity floors, record dealer UST inventories, rate-inelastic hedge-fund basis rolls, no standing repo facility, and next-morning rate publication → SOFR 2.43% → **5.25%** (vol-weighted 99th pctile ~9%, bilateral prints ~10%) while EFFR breaches the ceiling at 2.30% during the FOMC itself; ad-hoc Fed repo ops from 9/17 normalize it; reserves trough ~$1.39T; Oct 11: bill purchases announced.
- **Architecture:** LLM agents (one per node, `claude-sonnet-5`) deliberating over a deterministic ledger — *LLM proposes, ledger disposes* — with matching-book market mechanics capable of producing **within-segment price dispersion** (the crisis's signature), an intraday clock, and a vintage-stamped document tape.
### Definition of Done (all boxes checked)
- [ ] All 18 population jobs ran; every node has a parsed `state.json`; conflicts/open-questions triaged.
- [ ] Reconciled `t0_state_pack/` passes conservation asserts; `grading_key.csv` rebuilt from primary sources; `tape/` populated for every date in window.
- [ ] Deterministic engine passes its unit-test suite (conservation every slot, matching invariants, line-limit exhaustion, facility mechanics incl. the 9/17+ ops).
- [ ] Agent layer runs end-to-end with cached transcripts (exact replay), prompt/seed logging, and the hindsight firewall enforced.
- [ ] Tier-4 dials calibrated on 9/16–9/17 ONLY; frozen; documented with bounds.
- [ ] Validation report: full-window agent-mode replay graded against the acceptance bands (§8), ≥3 seeds, Sept-30 echo run, no-Fed-ops counterfactual + hindsight-leakage audit, dial sensitivity sweep.
- [ ] `RESULTS.md` + plots + `README.md` runbook; one-command reproduction (`make all` or equivalent).
- [ ] Open-issues list for anything unresolved (honesty over completeness).
---
## 2. Non-negotiable principles
1. **Judgment vs settlement.** Agents read everything, compute anything, and emit *intents with rationales*. Only the engine writes ledger state, matches, settles, and runs asserts. Agent memo numbers are never authoritative; briefings re-render from the ledger every deliberation.
2. **One agent per node. No sub-agents, ever.** Within-class heterogeneity is DIST *data* (partition vectors, order schedules, line matrices) that the single class agent reasons over.
3. **Vintage discipline / hindsight firewall.** An agent's briefing at tick t contains only documents timestamped ≤ t (rates publish next-morning 8am — model that lag). Charters may be *calibrated* with retrospective sources but must not *contain* post-t₀ facts as beliefs. The base model knows how September 2019 went; the counterfactual audit (§7, P6) exists to catch it cheating.
4. **Tier honesty end-to-end.** Every populated value carries `tier` (1=read off primary source, 2=triangulated, 3=order-of-magnitude/residual, 4=judgment/fitted) and sources. Tiers survive reconciliation into the state pack. Never invent a number: null + open question beats a guess. Fitted (tier-4) parameters are declared as fitted.
5. **Dispersion is the target, not noise.** Markets are matching books over heterogeneous order schedules with line limits and information friction — not single-price auctioneers. If your market module outputs one price per segment per day, it is wrong.
6. **Determinism & audit.** Seeded RNG everywhere; every agent prompt/response cached by content hash; replay must be bit-exact from caches; counterfactuals are config/charter swaps, not code edits.
7. **Not everything converges.** Iteration loops have caps; residuals (unfilled demand, dealer inventory absorption) are carried, logged, and economically meaningful. 9/17 was a partially-unconverged day in reality.
---
## 3. Module architecture recap
### 3.1 Roster (17 objects + tape job; IDs match the population script)
| ID | Object | One-line role |
|---|---|---|
| N10 | Federal Reserve | SOMA/admin rates + Desk ops capacity + FOMC reaction function keyed to EFFR-in-band, on lagged info |
| N06 | Treasury | The drain: TGA rebuild, tax receipts, 9/16 coupon settlement |
| N11 | Banks (DIST: Tier A reserve-rich G-SIBs / Tier B rest) | Inelastic marginal reserve supplier behind internal floors (LCLoR) |
| N12 | FBO branches | IOER-arbitrage borrower of FHLB fed funds; quarter-end contraction |
| N15 | FHLBs | ~90% of fed-funds lending; advances-first charter; stress-day holdback |
| N16 | GSE cash pools | Early-morning cash, timing-critical |
| N17 | MMFs (DIST: govt/prime) | Tri-party cash supply; tax-date redemptions; stale-rate anchoring; **owns the fund→dealer line matrix** |
| N31 | Primary dealers (DIST: bank-affiliated/independent) | Epicenter: record inventory to finance, matched book, only pipe for Fed ops, upper-tail payers |
| N21 | Basis/RV hedge funds | Rate-inelastic overnight rolls; futures short ~$600–800B vs financed cash longs |
| N02 | Corporate treasurers | One decision: fund taxes from MMF shares vs deposits |
| N14 | BNY (tri-party agent) | Unwind/rewind clock, allocation, where Fed ops settle; 9/17 op stumble |
| N46 | FICC | GCF + nascent sponsored; clearing fund |
| MH-REPO | Repo hub | Segment matching books (tri-party / GCF / FICC-DVP / sponsored / uncleared-bilateral), SOFR computation, intraday grid |
| MH-FF | Fed funds hub | FHLB→FBO matching, EFFR computation, the breach |
| MH-UST | UST hub (lite) | Settlement flows, bill supply, marks context |
| STUB-ROW | RoW stub | Foreign repo pool fn, parent reporting dates, tape noise (ECB 9/12, Aramco 9/14) |
| STUB-AMBIENT | Ambient cash stub | Sec-lending reinvestment + other cash (~$300–400B), constant-elasticity; **closes cash conservation** |
| TAPE | E38 index | Dated catalog of every official document in window |
### 3.2 Tick pipeline (daily tick with intraday slots)
Slots (ET, era-correct — refine from N14/MH-REPO population output):
`S1 ~07:00` GSE money + early tri-party → `S2 08:00` prior-day rate publication (stale info arrives) → `S3` morning allocation/matching (main repo/FF session; Fed op window when active — 9/17 announced 9:11, executed ~9:30) → `S4` early-afternoon MMF cutoffs, second matching pass → `S5 ~15:30` late/desperation session (fails avoidance; upper-tail prints) → `S6` Fedwire close, settlement, tax/TGA sweeps, conservation asserts → `S7` EOD: mark, margin, journal messages queued.
Per slot: agents' standing intents (order schedules submitted at their deliberation) are matched; feasibility clipping re-checks cash/collateral after each fill batch; rejections/fills return as messages.
Deliberation cadence: **all 12 agent nodes deliberate every morning** (small roster, short window — no tiering needed). Stress trigger (any segment clears >100bp above IOER, or unfilled demand > threshold at S3 close) → mid-day re-brief + re-deliberation before S4, cap 2 extra rounds/day. N10's reaction function must be evaluable mid-tick (the 9/17 announcement is a within-day response to the morning).
### 3.3 Matching-book requirements (the dispersion machinery)
Per segment: protocol differs — tri-party = relationship allocation under the fund×dealer **line matrix** (from N17 output; headroom = realized Aug-31 exposure × `headroom_mult` dial); GCF = blind brokered, near-uniform pricing at a point in time; FICC-DVP = cleared bilateral; uncleared-bilateral = OTC search (each unmatched borrower samples k lenders/slot; widest tail). Intents are **order schedules** (price-quantity slices drawn from the node's DIST — e.g., dealers pre-funded vs caught-short; MMFs with per-cell caps), matched pairwise → a distribution of prints per segment per slot. Information friction: participants see own trades + broker color (intraday sub-tape); official rates only next morning. Outside options in charters create the tail asymmetry: bank-affiliated dealers → parent/window (2.75% + `stigma_prem`); independents → fails charge (TMPG 3% − FF) or pay up. SOFR/EFFR computed from the print tape per official methodology (volume-weighted median + percentiles; DVP specials trim) and published into the *next* day's tape.
### 3.4 Iteration loops (engine)
L3: joint repo+FF clearing per slot (damped rounds over segments; cap ~20; residual → unfilled/inventory). L4: feasibility/line-limit re-check inside every L3 round (line exhaustion cascades borrowers down their residual supply curves — this IS the upper tail). L5: post-settlement closure — fails daisy-chain resolution, facility draws, trigger checks (monotone; iterate to fixed point). Mid-tick policy loop: N10 observes S3 outcome (via its information set: Desk calls = summary stats of prints, NOT full tape) → may announce op → op executes next slot → redistribution friction (dealer on-lend spread + downstream line limits) governs pass-through.
---
## 4. Phase 0 — Scaffold (½ day-equivalent)
Repo layout (create; adjust names freely, keep the separation):
```
sept2019-repo-sim/
  inputs/                      # the two companion files + this brief
  population/                  # populate_sept2019_nodes.py + runs/<stamp>/...
  statepack/                   # reconciled t0_state_pack/ + grading_key.csv + tape/
  engine/                      # ledger.py clock.py matching.py facilities.py asserts.py engine.py
  agents/                      # runner.py briefing.py sandbox.py intents_schema.json charters/ cache/
  calib/                       # dials.yaml fit_mechanical.py results/
  runs/                        # simulation outputs: runs/<name>/<seed>/...
  tests/                       # pytest suite
  RESULTS.md  README.md  Makefile
```
Gate P0: `pytest` runs (empty ok); `make help` lists targets; both companion files read; a `DECISIONS.md` started (log every judgment call you make — this is your §11 honesty ledger).
---
## 5. Phase 1 — Populate (run the script)
1. Sanity: `python populate_sept2019_nodes.py --list`, then `--node N17 --dry-run`.
2. Pilot order (highest value first, verify each before proceeding): `N17` (line matrix) → `N31` → `N10` → `MH-REPO` → then `--all` for the rest. Model is already `claude-sonnet-5`. Note Sonnet 5: adaptive thinking is always on; the script omits `temperature` by default — if you get HTTP 400s on request shape, consult the Sonnet 5 migration notes in the platform docs and adjust (do not silently downgrade models without logging it in DECISIONS.md).
3. For each completed node: confirm `state.json` parsed; **spot-check ≥3 tier-1 values against their cited sources yourself** (fetch the URL); if parse failed or coverage is thin, re-run that node with `--max-searches 20 --max-fetches 14` and, if needed, append a sharper hint to that node's `notes` in the registry (log the edit).
4. Known landmines: EDGAR requires a declared User-Agent (the researcher may hit throttles — N-MFP fallback is the OFR MMF Monitor, already in the instructions); paywalled press → keep citation, skip text; `pause_turn` is handled by the script.
Gate P1: 18/18 nodes with parsed `state.json`; a `population/QA.md` table (node → fields, edges, open-questions count, 3 spot-checks with pass/fail).
---
## 6. Phase 2 — Reconcile into the t₀ state pack
Write `statepack/build.py` that consumes all `state.json` files and emits:
1. **`t0_state_pack/nodes/*.json`** — canonical per-node ledgers. Edge-cell dedupe rule: same (family, segment, from, to) reported by both endpoints → keep the lower tier number; both tier-1 and >10% apart → log to `conflicts.md`, prefer the source hierarchy (Fed/NY Fed/Treasury > SEC/FFIEC/DTCC/CFTC > OFR/ICI > post-mortems > press) and record the loser.
2. **Conservation closure:** Σ repo cash lent (N17 + N16 + N10-foreign-pool + STUB-AMBIENT) ≈ Σ borrowed (N31 gross + N21 net via dealers); solve STUB-AMBIENT as the residual within its bracket — if the residual falls outside $200–500B, something upstream is wrong: investigate, don't force. Same closure for fed funds and for reserves (H.4.1 identity).
3. **`grading_key.csv`** — **rebuild from primary sources yourself** (NY Fed SOFR/EFFR/BGCR/TGCR historical files: daily rate, p1/p25/p75/p99, volume, 9/03→10/11; H.4.1 weekly reserves; op results). The anchor numbers in this brief (5.25, 2.30, ~1.39T, 53.15/75, etc.) are *checks on your fetch*, not the key itself. Any disagreement between the fetched series and this brief → the fetched primary source wins; note it.
4. **`tape/YYYY-MM-DD/*.md`** — one file per document from the TAPE node's index: fetch full text where public (Fed statements, op announcements/results, speeches); where paywalled/unfetchable, write a dated stub with headline + citation. Every file carries a `published:` timestamp (date + time where known — the 8am rate publications, the 9:11am 9/17 announcement).
5. **`line_matrix.json`** — fund-class × dealer-class tri-party caps: Aug-31 realized × `headroom_mult` (dial, default 1.5, bounds [1.1, 2.5]); keep the Sept-30 realized matrix aside as post-event validation.
Gate P2: `build.py` runs clean; conservation asserts green at t₀; grading key spot-checked against ≥5 independent fetches; `conflicts.md` fully triaged.
---
## 7. Phases 3–6 — Engine, agents, calibration, validation
*(Cancelled by scope amendment — text retained in the session record; not reproduced here.)*
### 8. Acceptance bands
*(Cancelled with Phases 3–6.)*
---
## 9. Phase 7 — Deliverables
*(Superseded: see `inputs/SCOPE_AMENDMENTS.md` — single consolidated `statepack/t0_state_pack.json`.)*
---
## 10. Budget, authority, and stop-conditions
- **Spend estimate:** population ≈ 200–260 searches (~$2–3) + Sonnet-5 tokens (~$5–15 at intro pricing); agent-mode runs ≈ 330 calls × (cached charter + ~2–5K in / 3–4K out) × (3 seeds + counterfactual + probes) ≈ $20–60; calibration ≈ $0 (mechanical). **Stop and ask the user before exceeding $100 cumulative API spend** *(amended: $30)*, and immediately if the key is missing/invalid.
- **You may autonomously:** restructure code, add tests, refine node `notes` in the population registry (logged), pick libraries, re-run failed jobs, adjust engine internals, add dials *with prior+bounds+justification* (logged).
- **You may not:** widen acceptance bands; fabricate or un-tier data; relax the vintage filter or hindsight instructions; substitute models silently; skip the counterfactual audit; touch frozen dials after P5.
- **Stop and ask** on: credential needs, spend threshold, any source contradiction that flips a tier-1 anchor (e.g., grading-key values disagreeing with this brief by a lot), or P6 band failures that survive two diagnosis-fix cycles.
## 11. Known landmines
Sonnet 5 request shape (adaptive thinking always on; omit legacy sampling params; new tokenizer runs ~30% more tokens — budget accordingly; consult platform-docs migration notes on any 400). EDGAR: declared User-Agent + rate limits; N-MFP fallback = OFR MMF Monitor. `pause_turn` handled in the population script — mirror the pattern in `agents/runner.py` if agents use server tools (they shouldn't; sandbox is local). NY Fed historical files sometimes move — search rather than hardcode URLs. Paywalled press: cite, don't fetch. The 9/17 op's operational stumble is an *event parameter* (delay + partial size), not emergent — inject it. Keep the Sept-30 N-MFP matrix out of anything the agents can see before 9/30.
— End of handoff (as amended) —
