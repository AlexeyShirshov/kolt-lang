#!/usr/bin/env python3
"""Assemble Step 14 retrospective packet (ready) from exact sources.
Contains ONLY complete ## Retrospective (mandatory, ACT) section of
pdca/references/act.md verbatim + exact scope inputs. No check.md, no
overlay, no verdict by this packet. Last line is the required end
marker <!-- end CHECK handoff -->."""
import hashlib, os, sys
ACT_MD="/home/alex/.agents/skills/pdca/references/act.md"
STEP14="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step14"
OUT=os.path.join(STEP14,"retrospective-step14-ready.md")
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
      "plan":sha(os.path.join(root,"plan-step14-boundary.md")),
      "do":sha(os.path.join(STEP14,"do-report-step14.md")),
      "host":sha(os.path.join(STEP14,"src/host.cpp")),
      "obj":sha(os.path.join(root,"step10/obj/suspend_read_104.o")),
      "obs":sha(os.path.join(STEP14,"observation-step14.md")),
      "verdict":sha(os.path.join(STEP14,"check-report-step14-accepted.md")),
      "indep":sha(os.path.join(STEP14,"check-independence-actual-runs-step14.md")),
      "ready":sha(os.path.join(STEP14,"check-receipt-step14-ready.md")),
      "packet":sha(os.path.join(STEP14,"check-packet-step14-pending-attestation.md")),
      "taskstart":sha(os.path.join(STEP14,"logs/task-start-compat-step14.log")),
      "verify":sha(os.path.join(STEP14,"logs/verify-step14.log")),
    }
    parts=[]
    parts.append("# Retrospective packet (ready) — Step 14, N=14/r=1/n=1/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 14 only; cycle N=14, plan revision r=1, attempt n=1/3; overlay pdca-coder; criteria 104-NATIVE-CANCEL-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step14-boundary.md` sha256={refs['plan']} (parent directory rv1/, not step14/; complete verbatim ref in check-receipt-step14-ready.md sha256={refs['ready']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status; ACT advance N=13→N=14 recorded by outgoing Step 13 writer before opening; historical STOP/campaign retrospective preserved).
- DO result (pinned): `do-report-step14.md` sha256={refs['do']} (candidate: src/host.cpp sha256={refs['host']} successor of accepted Step 13 host over real libuv, linked per run with accepted Step 10 object sha256={refs['obj']} into identical 47912-byte executables; observation-step14.md sha256={refs['obs']}; runs 001–003 PASS 54/54 each in all four same-binary modes — cancel `--cancel-accepted-read` with UV_THREADPOOL_SIZE=1 exit 1 expected-negative with the real cancellation trace (blocker occupying the sole pool thread before submit, accepted uv_fs_read rc=0 LIBUV queued-not-started, return-before-callback done=0, uv_cancel accepted rc=0 only after yield with no cleanup/reuse at acceptance, one UV_ECANCELED (-125) callback of the same request, exactly-once cleanup only after the callback, publish tag=2/error_rc=-125, exactly one resume of the same frame whose generated validate.failure reads tag=2 and stores false, buffer reuse only after callback+cleanup+resume), success control exit 0 RESULT=OK, injected-reject control exit 1 expected-negative with no callback/resume, and async-error control exit 1 expected-negative (UV_EISDIR callback, one resume, no cancel); ASan probe all four modes 13/13, verify 103/103, compat + task-start-compat PASS in the first packet; all three formal runs passed first time; the first verifier attempt 102/103 failed on one verifier source anchor (preserved logs/verify-step14-first-failed.log, candidate unchanged at the fix); no late-refusal/race/handoff deliverables, no CLR/Kolt integration, no edits to accepted Step 13/Step 5 hosts/object/generator/production/normal-build, no new provisioning, no LLVM use in this step).
- CHECK report (as returned, pinned verbatim): `check-report-step14-accepted.md` sha256={refs['verdict']} (verdict `accepted` at N=14/r=1/n=1/3 — 104-NATIVE-CANCEL-1..3 met, controls/compatibility met; CHECK session ses_d4867ed66ffeYJEjKFq9tcOeDj; no confirmed candidate defects; first 102/103 confirmed verifier failure not a product failure; route CHECK→ACT; autocommit must include adapter source + reproducible recipe/evidence, not status alone). Pending packet `check-packet-step14-pending-attestation.md` sha256={refs['packet']}; ready receipt {refs['ready']}.
- Independence (separate pinned record): `check-independence-actual-runs-step14.md` sha256={refs['indep']} (DO ses_d486da10fffei97z2Ae5V4T5d1 opencode-go/muse-ember-1.1#max 89 records vs CHECK ses_d4867ed66ffeYJEjKFq9tcOeDj openai/gpt-6.2-sol#high 7 records; 0 errors, no alternate model/variant or failover).
- Counters/defect history: N=14/r=1/n=1/3 throughout (single CHECK, no evidence rounds, no attempt spent); Step 14 defect history: none (no confirmed candidate defects; first verifier 102/103 was a verifier-anchor failure preserved as logs/verify-step14-first-failed.log, not a product defect); Steps 1-13 closed history preserved in status (N=1/r=1/n=3/3, N=2..N=13 r=1/n=1/3, not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 14 record, freeze sha256 a700e5c41e9b86e0f66e52b7f22cf0413e40be8bfeae008de09740bdd0a6d5f4); logs `logs/run-step14-run-00{{1,2,3}}.log`, `logs/probe-asan-step14.log`, `logs/verify-step14.log` sha256={refs['verify']}, `logs/verify-step14-first-failed.log`, `logs/compat-step14.log`, `logs/task-start-compat-step14.log` sha256={refs['taskstart']}; checkpoint logs `../logs/external-checkpoint-copy-boundary-step14.log`, `../logs/external-checkpoint-copy-freeze-step14.log`; receipt `check-receipt-step14-ready.md`.
- Acceptance scope/limits: accepted Step 14 covers only the single controlled real-cancellation scenario through the generated coroutine (3 identical executables; blocker occupies the sole pool thread before submit, real uv_fs_read accepted rc=0 inside the ramp, coroutine returns/yields before the callback, uv_cancel accepted rc=0 only after that return — acceptance is not completion, with no cleanup/buffer-reuse/close at acceptance; one UV_ECANCELED (-125) callback of the same request on the loop-owner thread; exactly-once cleanup only after the callback, publication of tag=2/error_rc=-125 through the existing outcome channel, exactly one resume of the same frame whose generated validate.failure branch reads tag=2 and stores false; frame/request/buffer retained until actual completion, safe-reuse point only after callback+cleanup+resume; exactly-once destroy/close and clean loop close; same-binary success, injected-reject and async-error controls confirmed). It does not establish late cancel refusal through the generated coroutine, races or either controlled handoff ordering, cross-thread resume, other libuv error codes, allocation elision, O0/O2 or direct/indirect behavior, measurements, the synchronous #62 baseline, the full gate, the remainder of #104, or any of #105; all remain open. The sanitizer probe does not instrument the accepted object as a whole and gives no static ownership guarantee (CHECK limits, preserved).

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    open(OUT,"w",encoding="utf-8").write(text)
    # self-check: end marker must be the last line, section verbatim present
    assert text.rstrip("\n").endswith("<!-- end CHECK handoff -->"), "end marker not last"
    assert section.rstrip() in text, "retrospective section not verbatim-complete"
    print(f"wrote {OUT} bytes={len(text.encode())} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0
if __name__=="__main__":
    sys.exit(main())
