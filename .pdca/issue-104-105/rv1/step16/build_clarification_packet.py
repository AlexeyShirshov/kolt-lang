#!/usr/bin/env python3
"""Assemble Step 16 clarification handoff (packaging only, no runs):
complete check.md + selected pdca-coder sections verbatim inline,
same frozen PLAN/candidate identity, exact pinned CHECK report inline,
ambiguity question requiring explicit next route from the same checker.
HOLD (exit 1, no write) if freeze pair or frozen candidate hashes drift.
Candidate/status/counters untouched; no tests executed."""
import hashlib, os, subprocess, sys
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step16"
OUT=os.path.join(STEP,"check-clarification-step16-ready.md")
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
ATTESTED_SHA="7d06bb25b918aba95de1898bcc9b27c12aaa402564d3fa5788765c1402a4ffe4"
EXPECTED={
 "src/host.cpp":"f545ec6473bbc397fa2909042d99c837a621cbfbf30143e5dbbbfdcf0bec781f",
 "observation-step16.md":"0420a4fa4c76b8c5b6cef291985c822ae5631d62a9b5e52ccdcf038c678d3cdf",
 "do-report-step16.md":"e4bd292bed2672dd942c282595cbd94659502c25e280c6139c4f870bbba451b1",
 "build/run-001/o0.ll":"95624b05664a7ef95c92db004e8b2c03b4168cfbbfc3ca3369e24b9e062b3827",
 "build/run-001/o2.ll":"b1e887f9c0777a9ea166d703d4861881ef13b620a72b9471fdee1a74e23fa125",
 "build/run-001/o0.o":"ea72e7f681bb77f4d827dabde4b16a14270cffc4a1c96f82f990c64af258fd05",
 "build/run-001/o2.o":"b711a61c655b1b2fe92036e0d38356441a85caa699fed7072cc642de793aa401",
}
HEADINGS=["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase","### Security boundaries"]
def extract(text):
    lines=text.splitlines(keepends=True); starts=[]
    for i,l in enumerate(lines):
        for h in HEADINGS:
            if l.startswith(h): starts.append(i)
    out=[]
    for s in starts:
        e=len(lines)
        for j in range(s+1,len(lines)):
            if lines[j].startswith("## ") or lines[j].startswith("### "): e=j; break
        out.append("".join(lines[s:e]).rstrip()+"\n")
    return out
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def main():
    h1,h2=sha(STATUS),sha(EXTERNAL)
    cmp_rc=subprocess.run(["cmp","--",STATUS,EXTERNAL],capture_output=True).returncode
    sizes=(os.path.getsize(STATUS),os.path.getsize(EXTERNAL))
    drifts=[n for n,exp in EXPECTED.items() if sha(os.path.join(STEP,n))!=exp]
    if not (h1==h2==ATTESTED_SHA and cmp_rc==0 and sizes==(594844,594844) and not drifts):
        print(f"HOLD mismatch: source_sha={h1} external_sha={h2} cmp_exit={cmp_rc} sizes={sizes} candidate_drifts={drifts}",file=sys.stderr)
        return 1
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    sections=extract(open(CODER).read())
    if len(sections)!=len(HEADINGS):
        print(f"ERROR extracted {len(sections)}/{len(HEADINGS)}",file=sys.stderr); return 1
    check_report=open(os.path.join(STEP,"check-report-step16-r1.md")).read()
    check_report_sha=sha(os.path.join(STEP,"check-report-step16-r1.md"))
    rel=["src/host.cpp","build/run-001/o0.ll","build/run-001/o2.ll","build/run-001/o0.o","build/run-001/o2.o","build/run-001/host-o0","build/run-001/host-o2","build/run-001/input.txt","observation-step16.md","do-report-step16.md","check-packet-step16-pending-attestation.md","check-receipt-step16-ready.md","check-report-step16-r1.md","run_compare.py","verify_step16.py","probe_wrongseed.py","logs/run-step16-run-001.log","logs/run-step16-run-002.log","logs/run-step16-run-003.log","logs/verify-step16.log","logs/probe-wrongseed-step16.log","logs/compat-step16.log","logs/task-start-compat-step16.log"]
    files={n:sha(os.path.join(STEP,n)) for n in rel}
    if any(v=="MISSING" for v in files.values()):
        print("HOLD missing candidate file",file=sys.stderr); return 1
    parts=[]
    parts.append("# CHECK clarification handoff — Step 16 READY (same checker; packaging only, no new runs)\n")
    parts.append("Status of this handoff: clarification requested BEFORE any correction. The frozen candidate, the comparative report (`observation-step16.md`/`do-report-step16.md`), status, snapshot and attempts are preserved unchanged by this packaging; the original CHECK report is pinned verbatim and is NOT edited here. No tests/runs were executed for this packaging (hash/readback verification only). No external refresh, no commit, no publication.\n")
    parts.append("## Contract: pdca/references/check.md (complete, verbatim)\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay: pdca-coder sections selected for Step 16 (verbatim)\n")
    for s in sections: parts.append("\n"+s)
    parts.append("## Cycle brief\n")
    parts.append("""mode: clarification (same checker session that issued the pinned CHECK report; no recheck evidence round is executed by this dispatch)

- Handoff kind: Step 16 clarification packet (READY for the same checker; candidate unchanged).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks (exact refs, not retyped): TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198); pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 7d06bb25b918aba95de1898bcc9b27c12aaa402564d3fa5788765c1402a4ffe4; external copy identical, cmp exit 0, 594844/594844; freeze log `../logs/external-checkpoint-copy-freeze-step16.log`; boundary pair dcf4d2a8… superseded — see ready receipt `.pdca/issue-104-105/rv1/step16/check-receipt-step16-ready.md` sha256 79c12e62689b9b23503f124bf1ad4627801e3ca20a1711c3d0d88651f6dce247 for the literal primary attestation, incorporated by exact reference).
- Evidence root (Step 16): .pdca/issue-104-105/rv1/step16/
- Counters (unchanged by this packaging; from status): Cycle N=16, Plan revision r=1, Attempt n=1/3, contract rv1. Step 15 closed N=15/r=1/n=1/3 (accepted @978340b2195bb5cee1ff4d907aa5d6066cce2027).
- Frozen ORIGINAL PLAN (exact ref, unchanged): `.pdca/issue-104-105/rv1/plan-step16-boundary.md` sha256 f9d2baf6d29059b210422f465d708511068cacea6f29d8ab590e14e095a02d39 — criteria 104-DIRECT-OPT-1..3 at lines 9–19 (read the pinned file; not retyped or reinterpreted here). Global criteria unchanged in PLAN r1 (ref in status).
- Frozen candidate (unchanged; identical hashes re-verified by this packaging before assembly — HOLD on drift):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append(f"""- Pinned CHECK report (exact source ses_d48479016ffendUnZECTlefGF6; pinned verbatim to `check-report-step16-r1.md` sha256 {check_report_sha}; reproduced inline below byte-for-byte from that pinned file):

""")
    parts.append(check_report.rstrip()+"\n\n")
    parts.append("""## Clarification requested — ambiguity in the pinned CHECK exit (answer required BEFORE any correction)

The pinned CHECK report contains an internal tension that DO must not resolve unilaterally:

1. Criterion `104-DIRECT-OPT-2` is recorded as `unmet`, and the stable finding `104-DIRECT-OPT-2/free-path-attribution` is recorded as `confirmed` and described as a defect **in the comparative report that PLAN requires** (`observation-step16.md:220–222` attributions of where O0 frees the frame on the measured path, against `run-step16-run-001.log:595–615`, `:670–695`, `:1155–1160`).
2. The same report's exit route specifies **no counter change** and prescribes only «только сверка и перепривязка отчёта на неизменном кандидате» (verify and re-bind the report on the unchanged candidate), with no new runs.

Under the base contract these two readings lead to different remedies and counter effects, and the report does not say which governs. The checker is therefore asked to disambiguate explicitly, on the preserved evidence only:

- **Q1 (classification).** Is the remedy strictly an **evidence-only explanatory addendum/clarification leaving the accepted-candidate report unchanged** (i.e. the comparative report in the frozen candidate stands as-is, and a separate addendum re-binds the free-path attribution to the preserved traces/disassembly without altering any candidate file), so that — per the base evidence-only rules — counters/revision/attempt stay unchanged and no corrective DO attempt is consumed?
- **Q2 (substantive correction).** Or is it a **substantive correction of a required result/report** — because the comparative report itself is a required result under `104-DIRECT-OPT-2` (PLAN requires the IR/machine-code/frame-cost comparison with retained-spill/elision notes where proved), so correcting its free-path attribution changes a required report and, per the base rules ("corrective DO changes required reports too"), consumes the normal corrective-DO route with its counter/revision/attempt effects, after which a fresh CHECK judges the corrected candidate?
- **Q3 (explicit next route).** State the single explicit next route that follows from your Q1/Q2 answer (e.g. evidence-only addendum + recheck on unchanged candidate with counters unchanged, vs corrective DO amending the named report lines + recheck with the base counter effects stated), naming: (a) the exact report lines/statements to be corrected or covered by addendum (`observation-step16.md:220–222` and any dependent statement in `do-report-step16.md`), (b) whether any candidate file may change, (c) the counter/revision/attempt consequence, and (d) confirmation that **no new proof runs are required** — the preserved run logs (118/118 ×3), disassembly inspections and verifier evidence already contain the distinguishing observations, and this clarification introduces no new execution.
- **Q4 (scope guard).** Confirm that the disambiguation does not alter the met findings (`104-DIRECT-OPT-1`, `104-DIRECT-OPT-3`, isolation/compatibility/Git/checkpoint), the confirmed sizes (IR 17924→5784 B, `.text` 1031→293 B, coroutine symbols 935→236 B), or the measured frame metric (1 allocation / 40 requested bytes per successful measured read in both variants; layout 40 B / alignment 8), and that indirect call and native-stack measurement remain out of scope and unmeasured either way.

DO will not edit the comparative report, add an addendum, rerun anything, or change counters until the checker answers Q1–Q4 explicitly. This handoff itself changes nothing: candidate, pinned CHECK report, status, snapshot and attempts are preserved; no external refresh, commit or publication accompanies it.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert check_md.rstrip() in text, "check.md not verbatim-complete"
    assert all(s.strip() in text for s in sections), "a coder section missing verbatim"
    assert check_report.rstrip() in text, "pinned CHECK report not verbatim inline"
    assert "104-DIRECT-OPT-2/free-path-attribution" in text and "<!-- end CHECK handoff -->" in text
    assert text.rstrip().endswith("<!-- end CHECK handoff -->"), "end marker not last"
    open(OUT,"w").write(text)
    print(f"wrote {OUT} bytes={len(text)} sha256={hashlib.sha256(text.encode()).hexdigest()} sections={len(sections)} check_report_sha256={check_report_sha} status_sha256={h1}")
    return 0
if __name__=="__main__": sys.exit(main())
