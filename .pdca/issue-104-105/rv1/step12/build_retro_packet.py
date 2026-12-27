#!/usr/bin/env python3
"""Assemble Step 12 retrospective packet (ready) from exact sources.
Contains ONLY complete ## Retrospective (mandatory, ACT) section of
pdca/references/act.md verbatim + exact scope inputs. No check.md, no
overlay, no verdict by this packet."""
import hashlib, os, sys
ACT_MD="/home/alex/.agents/skills/pdca/references/act.md"
STEP12="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step12"
OUT=os.path.join(STEP12,"retrospective-step12-ready.md")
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
      "plan":sha(os.path.join(root,"plan-step12-boundary.md")),
      "do":sha(os.path.join(STEP12,"do-report-step12.md")),
      "host":sha(os.path.join(STEP12,"src/host.cpp")),
      "obj":sha(os.path.join(root,"step10/obj/suspend_read_104.o")),
      "obs":sha(os.path.join(STEP12,"observation-step12.md")),
      "verdict":sha(os.path.join(STEP12,"check-report-step12-accepted.md")),
      "indep":sha(os.path.join(STEP12,"check-independence-actual-runs-step12.md")),
      "ready":sha(os.path.join(STEP12,"check-receipt-step12-ready.md")),
      "packet":sha(os.path.join(STEP12,"check-packet-step12-pending-attestation.md")),
      "taskstart":sha(os.path.join(STEP12,"logs/task-start-compat-step12.log")),
      "verify":sha(os.path.join(STEP12,"logs/verify-step12.log")),
    }
    parts=[]
    parts.append("# Retrospective packet (ready) — Step 12, N=12/r=1/n=1/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 12 only; cycle N=12, plan revision r=1, attempt n=1/3; overlay pdca-coder; criteria 104-NATIVE-REJECT-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step12-boundary.md` sha256={refs['plan']} (parent directory rv1/, not step12/; complete verbatim ref in check-receipt-step12-ready.md sha256={refs['ready']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status; ACT advance N=11→N=12 recorded by outgoing Step 11 writer before opening; historical STOP/campaign retrospective preserved).
- DO result (pinned): `do-report-step12.md` sha256={refs['do']} (candidate: src/host.cpp sha256={refs['host']} successor of accepted Step 11 host over real libuv, linked per run with accepted Step 10 object sha256={refs['obj']} into identical 34800-byte executables; observation-step12.md sha256={refs['obs']}; runs 001–003 in both modes PASS 38/38 each — reject invocation `--inject-read-submit-failure` exit 1 expected-negative with the generated-coroutine reject trace (injected rc=-22, libuv not called, inside-ramp cleanup/publish/store, final-suspend done=1, no read callback, no resume) and same-binary success control exit 0 RESULT=OK; ASan probe both modes 7/7, verify 77/77, compat + task-start-compat PASS in the first packet; first runner executions 37/38 and first verifier run 75/76 were tooling parser/anchor failures preserved separately with the candidate unchanged; no async-error/cancel/handoff deliverables, no CLR/Kolt integration, no edits to accepted Step 11 host/object/generator/production/normal-build, no new provisioning, no LLVM use in this step).
- CHECK report (as returned, pinned verbatim): `check-report-step12-accepted.md` sha256={refs['verdict']} (verdict `accepted` at N=12/r=1/n=1/3 — 104-NATIVE-REJECT-1..3 met, isolation/compatibility/Git/checkpoint met; CHECK session ses_d488441beffeLIbt4em23LS9AE; no confirmed candidate defects; first 37/38 and 75/76 results confirmed as checker failures, not product failures; route CHECK→ACT; autocommit must include adapter source + reproducible recipe/evidence, not status alone). Pending packet `check-packet-step12-pending-attestation.md` sha256={refs['packet']}; ready receipt {refs['ready']}.
- Independence (separate pinned record): `check-independence-actual-runs-step12.md` sha256={refs['indep']} (DO ses_d488a04f1ffezWpcbB9vfUwBCN opencode-go/muse-ember-1.1#max 87 records vs CHECK ses_d488441beffeLIbt4em23LS9AE openai/gpt-6.2-sol#high 7 records; 0 errors, no alternate model/variant or failover).
- Counters/defect history: N=12/r=1/n=1/3 throughout (single CHECK, no evidence rounds, no attempt spent); Step 12 defect history: none (no confirmed candidate defects; the first formal runner executions 37/38 and the first verifier run 75/76 were runner/verifier tooling failures, both preserved without candidate change); Steps 1-11 closed history preserved in status (N=1/r=1/n=3/3, N=2..N=11 r=1/n=1/3, not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 12 record, freeze sha256 05b6ed49ece468417311ebbd704a7ac19613b3fcf8a8ae4e3992be8d3d978455); logs `logs/run-step12-run-00{{1,2,3}}.log`, `logs/run-step12-run-00{{1,2,3}}-first-failed.log`, `logs/probe-asan-step12.log`, `logs/verify-step12.log` sha256={refs['verify']}, `logs/verify-step12-first-failed.log`, `logs/compat-step12.log`, `logs/task-start-compat-step12.log` sha256={refs['taskstart']}; checkpoint logs `../logs/external-checkpoint-copy-boundary-step12.log`, `../logs/external-checkpoint-copy-freeze-step12.log`; receipt `check-receipt-step12-ready.md`.
- Acceptance scope/limits: accepted Step 12 covers only the single injected immediate submission-rejection scenario through the generated coroutine (3 identical executables; injected UV_EINVAL at adapter_submit_read WITHOUT calling uv_fs_read — never presented as a libuv-returned error; generated submit.rejected branch inside the ramp performs exactly-once cleanup, publishes the rejection and stores false before ramp return; final_suspend done=true distinguished from pending yield; exactly one terminal failure with no read callback and no resume; exactly-once destroy/close and clean loop close; same-binary success path confirmed). It does not establish a real libuv-returned submission rejection, async-error or cancellation outcomes of the generated coroutine, either controlled handoff ordering or inline outcome-before-yield delivery, cross-thread resume, allocation elision, O0/O2 or direct/indirect behavior, measurements, the synchronous #62 baseline, the full gate, the remainder of #104, or any of #105; all remain open. The sanitizer probe does not instrument the accepted object as a whole and gives no static ownership guarantee (CHECK limits, preserved).

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
""")
    text="".join(parts)
    open(OUT,"w",encoding="utf-8").write(text)
    print(f"wrote {OUT} bytes={len(text.encode())} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0
if __name__=="__main__": sys.exit(main())
