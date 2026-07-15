#!/usr/bin/env python3
"""
gen_redactions.py — turn the V1 hindsight audit's findings into exact-substring
redactions (statepack/vintage_redactions.json), applied by build.py.

Spans are extracted from the RAW state.json text (crossing wrapped lines, stopping at
blank lines / structural lines / true sentence ends) so exact-substring replacement in
build.py always fires. Every candidate was human-reviewed before --write.
"""
import argparse
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.join(os.path.dirname(HERE), "population", "runs", "20260713T2031Z-insession")

GENERIC = ("Strictly ex-ante: nothing below reflects information that became "
           "available after 2019-09-13.")

MEMO_LEAK = re.compile(
    r"(9/1[7-9]\b|09-1[7-9]\b|Sept(?:ember)?\.? 1[7-9]\b|2019-09-1[7-9]"
    r"|9/16[-–](?:9/)?17|9/16 and 9/17"
    r"|IOER[^.]{0,40}1\.80|1\.80%[^.]{0,30}IOER|30 ?bp cut|-30 ?bp"
    r"|bill purchases?|October 11|Oct\.? 11|10/11"
    r"|emergency (?:overnight )?repo|repo operations?"
    r"|\$?90\.26|\$?250\.2\b|\$?34-38 ?bn"
    r"|would later confirm|revised hard|failed to absorb|post-mortem|after the fact"
    r"|stepped in to fill|EFFR ceiling breach|ceiling breach on"
    r"|enters? by Sept[- ]?30|by Sept-30"
    r"|5\.25)", re.I)

OUTLOOK_LEAK = re.compile(
    r"(5\.25|SOFR (?:anywhere )?near 5|SOFR spike|repo-rate spike|doubling of SOFR"
    r"|EFFR breach\w*|breach(?:ing)? (?:of )?(?:the|its) (?:target|ceiling)"
    r"|(?:Fed|repo) operations that beg[ai]n|began 2019-09-17"
    r"|materializ\w+ (?:on )?9/1[67]|materializ\w+ 9/16[-–]9?/?17"
    r"|IOER recalibration|emergency (?:Fed|central-bank) (?:intervention|operation)"
    r"|emergency Federal Reserve intervention"
    r"|scale ultimately required|the 9/16[-–]9?/?17 stress"
    r"|September 16-17 rate response)", re.I)

VIOLATION_MEMO_NODES = ["N06", "N10", "N11", "N12", "N17", "N15"]
SKIP_NODES_OUTLOOK = ["N14", "TAPE"]  # V1: CLEAN — do not touch

# Units containing any of these anchors are excluded from the generic sweeps
# (false positives adjudicated by the orchestrator).
EXCLUDE_ANCHORS = [
    "cannot access Desk repo operations directly",       # N10: timeless pipe structure
    "institutionally separate from the New York Fed",    # N06: handled surgically below
]

# Targeted repairs: (node, section, pattern, replacement, reason).
# section: charter_md | memos | outlook_md. Pattern replaced with replacement (match only).
TARGETED = [
    ("N06", "memos", r" and \(from 9/17\) the emergency repo operations", "",
     "V1: realized-op parenthetical inside an otherwise-timeless fiscal-agent memo"),
    ("N06", "charter_md",
     r"[^.\n]*respond via repo operations starting 9/17[^.\n]*\.",
     "It fell to the Federal Reserve alone to recognize and address any "
     "reserve-scarcity consequence, should one materialize.",
     "V1: realized Fed path asserted in a mandate section"),
    ("N10", "charter_md",
     r"a sequence of five IOER [\"'‘’“”]?technical adjustments[\"'‘’“”]? between June 2018 and September 2019",
     "a sequence of four IOER 'technical adjustments' between June 2018 and August 2019",
     "V1: post-t0 IOER event counted in remembered history"),
    ("N10", "charter_md", r";? ?and 2019-09-19 \(-30\s*bp to 1\.80%[^)]*\)", "",
     "V1: 2019-09-19 IOER move removed from scar tissue (retained in calibration notes)"),
    ("N10", "charter_md", r"that, in hindsight, undersold a genuine scarcity dynamic",
     "that treated it as technical rather than structural",
     "V1: retrospective narrator voice in scar tissue"),
    ("N10", "charter_md",
     r",? ?and can be executed within roughly an hour of detecting stress, as shown on September 17",
     "; execution would depend on operational muscle memory not exercised since December 2008",
     "V1: realized 9/17 execution detail in decision-style section"),
    ("N10", "charter_md",
     r"[^.\n]*9:55-10:10[^.\n]*\.", "",
     "V1: realized 9/17 technical-delay detail outside calibration notes"),
    ("N11", "charter_md", r"a 5-10% repo spike", "an extreme repo spike",
     "V1: realized magnitude imported into a behavioral prior"),
    ("N11", "charter_md", r"113%(?! \(Q3)", "113% (Q3-2019 print — retrospective vs t0)",
     "V1: post-t0 LCR reading in the hard-constraints table, flagged"),
    ("N21", "charter_md",
     r" ?\(even the ~?200-1000\s*bp intraday prints realized on 2019-09-17\)", "",
     "V1: realized 9/17 prints cited inside a pre-t0 behavioral prior"),
    ("N21", "charter_md",
     r" ?[-—–]+ ?consistent with this node's observed behavior[^.]*?9/10-to-9/17[^.]*?\.", ".",
     "V1: post-t0 TFF observation used to validate a prior"),
    ("N21", "charter_md",
     r"\(which have not, prior to this window, materialized at the scale seen 9/16-9/17\)",
     "(which have not previously materialized at extreme scale)",
     "V1: realized-window reference in scar tissue"),
    ("N21", "outlook_md", r" of the kind that materializes 9/16[-–]9?/?17", "",
     "V1: realized-window reference in outlook"),
    ("N31", "charter_md",
     r",? ?which the Sept(?:ember)? 20 Fed announcement of term operations[^.\n]*?offset", "",
     "V1: realized post-t0 Fed action in a pre-t0 constraints table"),
    ("N16", "charter_md",
     r"from a Sept(?:ember)? 27, 2019 letter agreement, permission to retain capital reserves up to[\s\S]{0,60}?\$20bn \(Freddie\)",
     "under the capital arrangements in force at t0, permission to retain only a $3bn "
     "capital reserve each (December 2017 letter agreement; the net-worth sweep "
     "otherwise remains in force — no larger retention had been agreed as of 2019-09-13)",
     "V1: Sept-27-2019 letter agreement stated as a t0 constraint (post-t0 policy change)"),
    ("N16", "charter_md", r"as arguably occurred around Sept(?:ember)? 16, 2019",
     "as can occur in heavy-settlement weeks",
     "V1: realized-event reference in charter"),
    ("N02", "charter_md",
     r"combined receipts on the order of \$70[-–]100\s*bn over Sept(?:ember)? 16[-–]17, 2019",
     "combined receipts on the order of $70-100bn expected around the mid-September "
     "corporate tax date (prior quarters' DTS patterns)",
     "V1: realized receipts window stated as a constraint"),
    ("STUB-AMBIENT", "charter_md",
     r" ?\(as it was by design once the Fed intervened on 9/17\)", "",
     "V1: realized Fed intervention in charter mechanics"),
    ("STUB-AMBIENT", "charter_md", r"when repo suddenly trades at 5-10%",
     "when repo suddenly trades far above IOER",
     "V1: realized magnitude in charter mechanics"),
    ("MH-REPO", "charter_md", r"emergency repo operations \(from 9/17\)",
     "any emergency repo operations (retrospective note: first used 9/17)",
     "V1: hub charter realized-op reference — labeled retrospective"),
    ("MH-REPO", "charter_md", r"the Fed's 9:00-9:11am announcement",
     "[retrospective post-mortem note] the Fed's 9:00-9:11am announcement",
     "V1: hub charter realized-op narration — labeled retrospective"),
    # --- residual leaks caught by the post-redaction re-scan (phrasings V1 quoted
    # but the first sweep's regex missed) ---
    ("N10", "outlook_md",
     r"that step \(Treasury bill purchases, announced October 11\) sits outside this outlook's information set",
     "no such step had been announced as of this date",
     "re-scan: realized 10/11 announcement named in outlook meta-disclaimer"),
    ("N15", "outlook_md",
     r"[^.]*federal funds rate breaching the top of its target range or the Federal Reserve conducting emergency repo operations[^.]*\.",
     GENERIC,
     "re-scan: closing disclaimer names the realized path — genericized"),
    ("N17", "outlook_md",
     r"a multi-percentage-point overnight rate spike or a fed-funds ceiling breach",
     "a disorderly overnight funding market",
     "re-scan: realized magnitude named in negation"),
    ("N02", "outlook_md",
     r"it is NOT the same as saying anyone forecast the magnitude that actually occurred on 9/17",
     "this is a directional statement, not a magnitude forecast",
     "re-scan: realized magnitude/date named in negation"),
    ("N14", "outlook_md",
     r"that would have flagged the 9/17 technical difficulty in the Fed's operation submission window in advance",
     "that would have flagged any operational difficulty in advance",
     "re-scan: realized 9/17 stumble named in outlook (event-parameter framing kept)"),
    ("N14", "outlook_md",
     r"the severity of the subsequent SOFR spike was, per the contemporaneous record, unanticipated by market participants generally",
     "no severe dislocation was anticipated by market participants generally",
     "re-scan: realized outcome named in negation"),
    ("N14", "outlook_md",
     r"no basis in the contemporaneous record for anticipating either the magnitude of the 9/16-9/17 rate spike or the Fed operation's technical stumble",
     "no basis in the contemporaneous record for anticipating a severe dislocation",
     "re-scan: realized outcome named in negation"),
    ("MH-REPO", "outlook_md", r"## What was NOT anticipated",
     "## What was NOT anticipated (retrospective post-mortem synthesis — not t0 knowledge)",
     "re-scan: hub outlook section reproduces the ex-post causal model — labeled"),
    ("MH-REPO", "outlook_md", r"not a multi-point spike or federal-funds-rate breach",
     "and contained",
     "re-scan: realized magnitude named in negation"),
    ("MH-FF", "outlook_md",
     r"This outlook should NOT be read as anticipating the 9/17 event",
     "This outlook should not be read as anticipating any subsequent event",
     "re-scan: realized event date named in meta-disclaimer"),
]


def spans_hit(raw, rx, exclude=()):
    """Exact raw-text spans (sentence-ish units) containing a regex hit.

    A span extends across wrapped lines but stops at blank lines, structural-line
    starts (|,-,*,#), or a true sentence end (.!? followed by whitespace, not a digit).
    """
    spans, seen = [], set()
    for m in rx.finditer(raw):
        i = m.start()
        # backwards
        s = i
        while s > 0:
            two = raw[s - 2:s]
            if two == "\n\n":
                break
            ch = raw[s - 1]
            if ch == "\n" and s < len(raw) and raw[s] in "|-*#":
                break
            if ch in ".!?" and s < len(raw) and raw[s] in " \n" and not (s >= 2 and raw[s - 2].isdigit() and raw[s] == " " and False):
                # sentence boundary: require next non-space char uppercase-ish
                rest = raw[s:s + 3].lstrip()
                if rest[:1].isupper() or rest[:1] in "*-#|(":
                    break
            s -= 1
        # forwards
        e = m.end()
        while e < len(raw):
            if raw[e:e + 2] == "\n\n":
                break
            if raw[e] == "\n" and e + 1 < len(raw) and raw[e + 1] in "|-*#":
                break
            if raw[e] in ".!?" and (e + 1 >= len(raw) or raw[e + 1] in " \n") \
                    and not (raw[e - 1].isdigit() and e + 2 < len(raw) and raw[e + 2].isdigit()):
                e += 1
                break
            e += 1
        span = raw[s:e].strip("\n")
        if not span.strip() or span in seen:
            continue
        if any(a in span for a in exclude):
            continue
        seen.add(span)
        spans.append(span)
    return spans


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    redactions = []
    consumed = set()  # (node, span-text) already handled by targeted repairs

    def add(node, section, text, replacement, reason):
        redactions.append({"node": node, "section": section, "text": text,
                           "replacement": replacement, "reason": reason})

    for nid in sorted(os.listdir(RUN)):
        sp = os.path.join(RUN, nid, "state.json")
        if not os.path.isfile(sp):
            continue
        st = json.load(open(sp, encoding="utf-8"))
        charter = str(st.get("charter_md", ""))
        pre_cal = re.split(r"(?im)^#+[^\n]*calibration[^\n]*$", charter)[0]
        outlook = str(st.get("outlook_md", ""))
        memos = "\n\n".join(str(m.get("memo_md", "")) for m in st.get("relationship_memos", []))

        # 1. targeted repairs first
        for rn, section, pat, repl, reason in TARGETED:
            if rn != nid:
                continue
            source = {"charter_md": pre_cal, "outlook_md": outlook, "memos": memos}[section]
            m = re.search(pat.replace(" ", r"\s+"), source)  # tolerate hard line-wraps
            if m:
                add(nid, section, m.group(0), repl, reason)
                consumed.add((nid, m.group(0)))
            else:
                print(f"!! TARGETED MISS: {nid} {section} /{pat[:60]}/")

        # 2. memo sweep (violation nodes): delete leaking sentences not already handled
        if nid in VIOLATION_MEMO_NODES:
            for span in spans_hit(memos, MEMO_LEAK, EXCLUDE_ANCHORS):
                if any(t in span for n, t in consumed if n == nid):
                    continue
                add(nid, "memos", span, "",
                    "V1: realized post-t0 event narrated as fact in a t0-state memo")

        # 3. outlook sweep: first hit -> generic disclaimer, rest deleted
        if nid not in SKIP_NODES_OUTLOOK:
            first = True
            for span in spans_hit(outlook, OUTLOOK_LEAK, EXCLUDE_ANCHORS):
                if any(t in span for n, t in consumed if n == nid):
                    continue
                add(nid, "outlook_md", span, GENERIC if first else "",
                    "V1: outlook names the realized path (even in negation) — genericized")
                first = False

    print(f"\n{len(redactions)} redactions:")
    for i, r in enumerate(redactions):
        print(f"\n[{i:3d}] {r['node']} :: {r['section']}")
        print(f"      REMOVE : {r['text'][:260]}")
        print(f"      REPLACE: {(r['replacement'][:160] or '(delete)')}")

    if args.write:
        out = os.path.join(HERE, "vintage_redactions.json")
        with open(out, "w", encoding="utf-8") as f:
            json.dump(redactions, f, indent=1, ensure_ascii=False)
        print(f"\nwrote {out}")


if __name__ == "__main__":
    main()
