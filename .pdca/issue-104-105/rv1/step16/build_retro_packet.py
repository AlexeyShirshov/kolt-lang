#!/usr/bin/env python3
"""Assemble Step 16 retrospective packet (ready) from exact sources.
Contains ONLY the complete ## Retrospective (mandatory, ACT) section of
pdca/references/act.md verbatim + exact scope inputs. No candidate-check
contract text, no overlay, no verdict by this packet. Last line is the
required end marker <!-- end CHECK handoff -->."""
import hashlib, os, sys
ACT_MD="/home/alex/.agents/skills/pdca/references/act.md"
STEP="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step16"
ROOT="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1"
OUT=os.path.join(STEP,"retrospective-step16-ready.md")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def extract(text):
    lines=text.splitlines(keepends=True)
    start=next(i for i,l in enumerate(lines) if l.startswith("## Retrospective (mandatory, ACT)"))
    end=len(lines)
    for j in range(start+1,len(lines)):
        if lines[j].startswith("## "): end=j; break
    return "".join(lines[start:end]).rstrip()+"\n"
def main():
    section=extract(open(ACT_MD,encoding="utf-8").read())
    refs={
      "plan":sha(os.path.join(ROOT,"plan-step16-boundary.md")),
      "do":sha(os.path.join(STEP,"do-report-step16.md")),
      "obs":sha(os.path.join(STEP,"observation-step16.md")),
      "obs_n1":sha(os.path.join(STEP,"observation-step16-n1-superseded.md")),
      "host":sha(os.path.join(STEP,"src/host.cpp")),
      "o0o":sha(os.path.join(STEP,"build/run-001/o0.o")),
      "o2o":sha(os.path.join(STEP,"build/run-001/o2.o")),
      "verdict":sha(os.path.join(STEP,"check-report-step16-accepted.md")),
      "verdict_r1":sha(os.path.join(STEP,"check-report-step16-r1.md")),
      "clarif":sha(os.path.join(STEP,"check-clarification-step16-r1.md")),
      "indep":sha(os.path.join(STEP,"check-independence-actual-runs-step16.md")),
      "ready":sha(os.path.join(STEP,"check-receipt-step16-recheck-ready.md")),
      "ready1":sha(os.path.join(STEP,"check-receipt-step16-ready.md")),
      "packet":sha(os.path.join(STEP,"check-packet-step16-pending-attestation.md")),
      "taskstart":sha(os.path.join(STEP,"logs/task-start-compat-step16.log")),
      "verify":sha(os.path.join(STEP,"logs/verify-step16.log")),
      "run001":sha(os.path.join(STEP,"logs/run-step16-run-001.log")),
    }
    parts=[]
    parts.append("# Retrospective packet (ready) — Step 16, N=16/r=1/n=2/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 16 only; cycle N=16, plan revision r=1, CORRECTIVE attempt n=2/3 (first attempt n=1/3 produced the original candidate); overlay pdca-coder; criteria 104-DIRECT-OPT-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step16-boundary.md` sha256={refs['plan']} (complete verbatim ref in check-receipt-step16-recheck-ready.md sha256={refs['ready']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status; ACT advance N=15→N=16 recorded by outgoing Step 15 writer ses_d485fe828ffeRUGDlewkpEtd56 before opening; historical STOP/campaign retrospective preserved). PLAN caution preserved: prior LLVM -O0 object + host g++ -O2 build are separate observations, not a coroutine optimization comparison.
- DO result incl. corrective attempt (pinned): `do-report-step16.md` sha256={refs['do']} (candidate host src/host.cpp sha256={refs['host']}; common accepted Step 9 post-lowering input; O0 = opt default<O0> + llc -O0 into build/run-001/o0.o sha256={refs['o0o']}, O2 = opt default<O2> + llc -O2 into o2.o sha256={refs['o2o']}; identical host build/run both variants (fixture 20 bytes seed=67 offset 0, warmup 20 + measured 100 direct reads); runs 001–003 118/118 PASS each; verify 45/45; wrong-seed probe 20/20; compat + task-start-compat PASS; first-freeze evidence-tooling failures preserved as *-first-failed.log (runner 116/118 ×3, verifier 44/45, probe 18/20 — candidate unchanged at each fix). CORRECTIVE attempt n=2 (first fix for 104-DIRECT-OPT-2/free-path-attribution): ONLY the mandatory comparative report attribution corrected in observation-step16.md sha256={refs['obs']} (measured .resume bypasses the free in both variants; frame freed by subsequent .destroy of the same handle) + do-report binding; previous n=1 observation preserved byte-identical as observation-step16-n1-superseded.md sha256={refs['obs_n1']}; sources/IR/objects/binaries/fixture/raw logs hash-unchanged; NO new runs; attempt advanced 1/3 → 2/3 at correction start per clarification).
- CHECK reports (as returned, pinned verbatim): first `check-report-step16-r1.md` sha256={refs['verdict_r1']} (verdict `not accepted` at n=1/3 — 104-DIRECT-OPT-1 met, 104-DIRECT-OPT-2 unmet with confirmed finding 104-DIRECT-OPT-2/free-path-attribution in the comparative report, 104-DIRECT-OPT-3 met, isolation/compatibility/Git/checkpoint met; initial route said counters unchanged); clarification `check-clarification-step16-r1.md` sha256={refs['clarif']} (same checker ses_d48479016ffendUnZECTlefGF6: Q1 no / Q2 yes — substantive corrective DO for the required comparative result, previous counters-unchanged statement withdrawn, route CHECK → corrective DO → new CHECK, no new runs required, Q4 rest unchanged met); accepted recheck `check-report-step16-accepted.md` sha256={refs['verdict']} (verdict `accepted` at n=2/3 — 104-DIRECT-OPT-1..3 met; finding confirmed at n=1, corrected at n=2, recurrence refuted on the corrected candidate; executable-input and raw-log hashes match the first freeze so prior runs apply; no new runs and no exceptions; route CHECK→ACT). Pending packet sha256={refs['packet']}; first ready receipt sha256={refs['ready1']}; recheck ready receipt sha256={refs['ready']}.
- Independence (separate pinned record): `check-independence-actual-runs-step16.md` sha256={refs['indep']} (DO ses_d484ed11affeCbGBy5MbeHk0pF opencode-go/muse-ember-1.1#max 136 records incl. corrective attempt vs CHECK ses_d48479016ffendUnZECTlefGF6 openai/gpt-6.2-sol#high 18 records incl. clarification+recheck; 0 errors, no alternate model/variant or failover).
- Counters/defect history: N=16/r=1, attempt n=1/3 → n=2/3 (corrective DO consumed attempt 2 per clarification Q2/Q3; cycle/revision unchanged); defect key 104-DIRECT-OPT-2/free-path-attribution: observed n=1 (confirmed, first occurrence — absent from status history before correction), fixes applied 1 at n=2 (observation attribution + do-report binding only), recurrence refuted at recheck n=2; evidence-tooling first failures (runner/verifier/probe) are preserved history, not recurrences of this key; Steps 1–15 closed history preserved in status (not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 16 record; corrective freeze sha256 f99be59125cb042ead1000c16bc0418e7b716ae55223a2d48baa085cefa8183a, cmp exit 0, 604734/604734 — superseding original freeze 7d06bb25… pair, itself superseding boundary dcf4d2a8… pair); logs `logs/run-step16-run-00{{1,2,3}}.log` (run-001 sha256={refs['run001']}), `logs/verify-step16.log` sha256={refs['verify']} (its observation-hash bindings refer to the superseded n=1 snapshot), `logs/probe-wrongseed-step16.log`, `logs/probe-opt-llc-step16.log`, `logs/probe-smoke-step16.log`, `logs/compat-step16.log`, `logs/task-start-compat-step16.log` sha256={refs['taskstart']}; checkpoint logs `../logs/external-checkpoint-copy-boundary-step16.log`, `../logs/external-checkpoint-copy-freeze-step16.log`, `../logs/external-checkpoint-copy-corrective-step16.log`.
- Acceptance scope/limits: accepted Step 16 (incl. corrective attempt) covers only the one comparable O0/O2 direct-call pair on one generated target/workload/seed/toolchain: identical real direct read with explicit real lowering in both (common accepted post-lowering IR), coroutine machine code 935→236 bytes (coroutine symbol sum; .text 1031→293 B, IR 17924→5784 B), retained spills, allocation not elided (malloc(40) in both), measured in both variants 1 frame allocation and 40 requested bytes per successful measured read (100/100 and 4000 B per run, zero variance), persistent layout 40 B / alignment 8 reported separately, frame released at .destroy not .resume on the measured path per preserved traces+disassembly. It does not establish indirect call, native stack, timing isolated from I/O, the full #104 matrix (two ABI-compatible targets with different live state, sync baseline #62, ABI conclusions for an unknown target), the full gate, or any of #105; all remain open. No commit for Step 16 exists yet (autocommit only after this retrospective closes ACT).

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.rstrip("\n").endswith("<!-- end CHECK handoff -->"), "end marker not last"
    assert section.rstrip() in text, "retrospective section not verbatim-complete"
    assert "# CHECK: evidence, criteria and verdict" not in text, "candidate-check contract must not be in retrospective packet"
    open(OUT,"w",encoding="utf-8").write(text)
    print(f"wrote {OUT} bytes={len(text.encode())} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0
if __name__=="__main__":
    sys.exit(main())
