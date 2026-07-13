#!/usr/bin/env python3
"""Generate per-node report.md files + run manifest.json from state.json outputs.

The in-session research subagents cannot write report files directly (harness
restriction), so reports are rendered here from each node's state.json — same
content the population script would have produced.
"""
import datetime as dt
import json
import os
import sys

RUN = sys.argv[1] if len(sys.argv) > 1 else None
HERE = os.path.dirname(os.path.abspath(__file__))
runs = sorted(os.listdir(os.path.join(HERE, "runs")))
run_dir = os.path.join(HERE, "runs", RUN or runs[-1])

NODE_IDS = ["N10", "N06", "N11", "N12", "N15", "N16", "N17", "N31", "N21", "N02",
            "N14", "N46", "MH-REPO", "MH-FF", "MH-UST", "STUB-ROW", "STUB-AMBIENT", "TAPE"]

manifest = {
    "run": os.path.basename(run_dir),
    "executor": ("in-session Claude Code research subagents (model: sonnet), same research "
                 "contract + output schema as populate_sept2019_nodes.py; ANTHROPIC_API_KEY "
                 "unavailable in environment — see DECISIONS.md D3"),
    "t0": "2019-09-13", "window_end": "2019-10-11",
    "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
    "nodes": {},
}

for nid in NODE_IDS:
    sp = os.path.join(run_dir, nid, "state.json")
    status = {"ok": False}
    if os.path.exists(sp):
        try:
            st = json.load(open(sp, encoding="utf-8"))
            status = {"ok": True,
                      "ledger_fields": len(st.get("ledger", [])),
                      "dist_blocks": len(st.get("dist", [])),
                      "edges": len(st.get("edges", [])),
                      "open_questions": len(st.get("open_questions", [])),
                      "conflicts": len(st.get("conflicts", []))}
            lines = [f"# {nid} — {st.get('node_name', '')}", "",
                     f"Ledger fields: {status['ledger_fields']} | Dist: {status['dist_blocks']} | "
                     f"Edges: {status['edges']} | Open questions: {status['open_questions']} | "
                     f"Conflicts: {status['conflicts']}", ""]
            for key, title in [("charter_md", "Charter"), ("outlook_md", "Outlook (as of t0)")]:
                if st.get(key):
                    lines += [f"## {title}", "", str(st[key]), ""]
            if st.get("open_questions"):
                lines += ["## Open questions", ""] + [f"- {q}" for q in st["open_questions"]] + [""]
            if st.get("conflicts"):
                lines += ["## Conflicts", ""] + [f"- {json.dumps(c) if isinstance(c, dict) else c}"
                                                 for c in st["conflicts"]] + [""]
            if st.get("sources_master"):
                lines += ["## Sources", ""]
                for s in st["sources_master"]:
                    lines.append(f"- [{s.get('title', '?')}]({s.get('url', '')}) — "
                                 f"{s.get('publisher', '')} ({s.get('used_for', '')})")
            rp = os.path.join(run_dir, nid, "report.md")
            if not os.path.exists(rp):  # don't clobber agent-authored reports
                with open(rp, "w", encoding="utf-8") as f:
                    f.write("\n".join(lines) + "\n")
        except json.JSONDecodeError as e:
            status = {"ok": False, "error": f"parse: {e}"}
    manifest["nodes"][nid] = status

with open(os.path.join(run_dir, "manifest.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=1)

done = sum(1 for v in manifest["nodes"].values() if v.get("ok"))
print(f"{run_dir}: {done}/18 nodes ok")
for nid, v in manifest["nodes"].items():
    print(f"  {nid:14s} {'OK ' if v.get('ok') else 'MISSING/FAIL'} "
          + (f"ledger={v.get('ledger_fields')} edges={v.get('edges')} oq={v.get('open_questions')}"
             if v.get("ok") else str(v.get("error", ""))))
