#!/usr/bin/env python3
"""Assemble Step 13 retrospective packet (ready) from exact sources.
Contains ONLY complete ## Retrospective (mandatory, ACT) section of
pdca/references/act.md verbatim + exact scope inputs. No check.md, no
overlay, no verdict by this packet."""
import hashlib, os, sys
ACT_MD="/home/alex/.agents/skills/pdca/references/act.md"
STEP13="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step13"
OUT=os.path.join(STEP13,"retrospective-step13-ready.md")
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
    root="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1"
    refs={
      "plan":sha(os.path.join(root,"plan-step13-boundary.md")),
      "do":sha(os.path.join(STEP13,"do-report-step13.md")),
      "host":sha(os.path.join(STEP13,"src/host.cpp")),
      "obj":sha(os.path.join(root,"step10/obj/suspend_read_104.o")),
      "obs":sha(os.path.join(STEP13,"observation-step13.md")),
      "verdict":sha(os.path.join(STEP13,"check-report-step13-accepted.md")),
      "indep":sha(os.path.join(STEP13,"check-independence-actual-runs-step13.md")),
      "ready":sha(os.path.join(STEP13,"check-receipt-step13-ready.md")),
      "packet":sha(os.path.join(STEP13,"check-packet-step13-pending-attestation.md")),
      "taskstart":sha(os.path.join(STEP13,"logs/task-start-compat-step13.log")),
      "verify":sha(os.path.join(STEP13,"logs/verify-step13.log")),
    }
    parts=[]
    parts.append("# Retrospective packet (ready) — Step 13, N=13/r=1/n=1/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 13 only; cycle N=13, plan revision r=1, attempt n=1/3; overlay pdca-coder; criteria 104-NATIVE-ASYNC-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step13-boundary.md` sha256={refs['plan']} (parent directory rv1/, not step13/; complete verbatim ref in check-receipt-step13-ready.md sha256={refs['ready']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status; ACT advance N=12→N=13 recorded by outgoing Step 12 writer before opening; historical STOP/campaign retrospective preserved).
- DO result (pinned): `do-report-step13.md` sha256={refs['do']} (candidate: src/host.cpp sha256={refs['host']} successor of accepted Step 12 host over real libuv, linked per run with accepted Step 10 object sha256={refs['obj']} into identical 34840-byte executables; observation-step13.md sha256={refs['obs']}; runs 001–003 PASS 42/42 each in all three same-binary modes — async `--async-read-error` on a directory exit 1 expected-negative with the real libuv callback trace (accepted submit rc=0 LIBUV, return-before-callback done=0, callback result=-21 UV_EISDIR of the same request, exactly-once cleanup, publish tag=2/error_rc=-21, exactly one resume of the same frame whose generated validate.failure reads tag=2 and stores false), success control exit 0 RESULT=OK, and injected-reject control exit 1 expected-negative with no callback/resume; ASan probe all three modes 10/10, verify 87/87, compat + task-start-compat PASS in the first packet; all three formal runs passed first time, no first-failed logs for this step; no cancellation/handoff deliverables, no CLR/Kolt integration, no edits to accepted Step 12 host/object/generator/production/normal-build, no new provisioning, no LLVM use in this step).
- CHECK report (as returned, pinned verbatim): `check-report-step13-accepted.md` sha256={refs['verdict']} (verdict `accepted` at N=13/r=1/n=1/3 — 104-NATIVE-ASYNC-1..3 met, isolation/compatibility/Git/checkpoint met; CHECK session ses_d4876781effev9sv9zcmmwhkZU; no confirmed candidate defects; route CHECK→ACT; autocommit must include adapter source + reproducible recipe/evidence, not status alone). Pending packet `check-packet-step13-pending-attestation.md` sha256={refs['packet']}; ready receipt {refs['ready']}.
- Independence (separate pinned record): `check-independence-actual-runs-step13.md` sha256={refs['indep']} (DO ses_d487bb17fffeQ94hmZwQWM1D4J opencode-go/muse-ember-1.1#max 76 records vs CHECK ses_d4876781effev9sv9zcmmwhkZU openai/gpt-6.2-sol#high 6 records; 0 errors, no alternate model/variant or failover).
- Counters/defect history: N=13/r=1/n=1/3 throughout (single CHECK, no evidence rounds, no attempt spent); Step 13 defect history: none (no confirmed candidate defects; no first-failed runner/verifier executions in this step); Steps 1-12 closed history preserved in status (N=1/r=1/n=3/3, N=2..N=12 r=1/n=1/3, not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 13 record, freeze sha256 3b1c00622484e95c26ee35405822aeaa9438a6d6fcebe569e8c6ca609147a486); logs `logs/run-step13-run-00{{1,2,3}}.log`, `logs/probe-asan-step13.log`, `logs/verify-step13.log` sha256={refs['verify']}, `logs/compat-step13.log`, `logs/task-start-compat-step13.log` sha256={refs['taskstart']}; checkpoint logs `../logs/external-checkpoint-copy-boundary-step13.log`, `../logs/external-checkpoint-copy-freeze-step13.log`; receipt `check-receipt-step13-ready.md`.
- Acceptance scope/limits: accepted Step 13 covers only the single real-libuv async read-error scenario through the generated coroutine (3 identical executables; real uv_fs_read accepted rc=0 inside the ramp, coroutine returns/yields before the callback, one callback of the same request on the loop-owner thread delivers UV_EISDIR -21 — not cancellation, not injection; exactly-once cleanup, publication of tag=2/error_rc=-21 through the existing outcome channel, exactly one resume of the same frame whose generated validate.failure branch reads tag=2 and stores false; exactly one terminal failure with no successful bytes; exactly-once destroy/close and clean loop close; same-binary success and injected-reject controls confirmed). It does not establish other libuv error codes, cancellation through the generated coroutine, races or either controlled handoff ordering, cross-thread resume, allocation elision, O0/O2 or direct/indirect behavior, measurements, the synchronous #62 baseline, the full gate, the remainder of #104, or any of #105; all remain open. The sanitizer probe does not instrument the accepted object as a whole and gives no static ownership guarantee (CHECK limits, preserved).

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
""")
    text="".join(parts)
    open(OUT,"w",encoding="utf-8").write(text)
    print(f"wrote {OUT} bytes={len(text.encode())} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0
if __name__=="__main__": sys.exit(main())
