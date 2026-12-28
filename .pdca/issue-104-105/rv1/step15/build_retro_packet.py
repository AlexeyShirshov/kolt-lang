#!/usr/bin/env python3
"""Assemble Step 15 retrospective packet (ready) from exact sources.
Contains ONLY complete ## Retrospective (mandatory, ACT) section of
pdca/references/act.md verbatim + exact scope inputs. No check.md, no
overlay, no verdict by this packet. Last line is the required end
marker <!-- end CHECK handoff -->."""
import hashlib, os, sys
ACT_MD="/home/alex/.agents/skills/pdca/references/act.md"
STEP15="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step15"
OUT=os.path.join(STEP15,"retrospective-step15-ready.md")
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
      "plan":sha(os.path.join(root,"plan-step15-boundary.md")),
      "do":sha(os.path.join(STEP15,"do-report-step15.md")),
      "host":sha(os.path.join(STEP15,"src/host.cpp")),
      "obj":sha(os.path.join(root,"step10/obj/suspend_read_104.o")),
      "obs":sha(os.path.join(STEP15,"observation-step15.md")),
      "verdict":sha(os.path.join(STEP15,"check-report-step15-accepted.md")),
      "indep":sha(os.path.join(STEP15,"check-independence-actual-runs-step15.md")),
      "ready":sha(os.path.join(STEP15,"check-receipt-step15-ready.md")),
      "packet":sha(os.path.join(STEP15,"check-packet-step15-pending-attestation.md")),
      "taskstart":sha(os.path.join(STEP15,"logs/task-start-compat-step15.log")),
      "verify":sha(os.path.join(STEP15,"logs/verify-step15.log")),
      "firstfailed":sha(os.path.join(STEP15,"logs/verify-step15-first-failed.log")),
    }
    parts=[]
    parts.append("# Retrospective packet (ready) — Step 15, N=15/r=1/n=1/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 15 only; cycle N=15, plan revision r=1, attempt n=1/3; overlay pdca-coder; criteria 104-H1..H3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step15-boundary.md` sha256={refs['plan']} (parent directory rv1/, not step15/; complete verbatim ref in check-receipt-step15-ready.md sha256={refs['ready']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status; ACT advance N=14→N=15 recorded by outgoing Step 14 writer ses_d486da10fffei97z2Ae5V4T5d1 before opening; historical STOP/campaign retrospective preserved).
- DO result (pinned): `do-report-step15.md` sha256={refs['do']} (candidate: src/host.cpp sha256={refs['host']} successor of accepted Step 14 host over real libuv plus native test hook publish_hook_outcome, linked per run with accepted Step 10 object sha256={refs['obj']} into identical 57240-byte executables; observation-step15.md sha256={refs['obs']}; runs 001–003 PASS 81/81 each in all six same-binary modes — hook-before `--hook-outcome-before-yield` seed=63 exit 0 (hook submit rc=0 SOURCE=HOOK without uv_fs_read, ramp returns done=0, hook outcome published after that return but before yield_confirmed with resume_count=0 at publish, host recheck found=1 in the confirmation point, exactly one resume of the same frame whose generated validate.success reads tag=1/count=15/first='h' and stores true), hook-after `--hook-outcome-after-yield` seed=63 exit 0 (yield_confirmed first, 0ms timer callback holds frame suspended then publishes with yield_confirmed_at_publish=1/resume=0, exactly one resume of the same frame, timer close once), success control exit 0 RESULT=OK real fixture read, cancel control exit 1 expected-negative UV_ECANCELED, injected-reject control exit 1 expected-negative with no callback/resume, and async-error control exit 1 expected-negative UV_EISDIR with one resume; hook payload `hook-step15-ok\\n` first byte 'h' deliberately differs from fixture 'l', READ_CALLBACK_COUNT=0 in both hook modes (never presented as real file-I/O completion); ASan probe all six modes 19/19, final verify 149/149, compat + task-start-compat PASS in the first packet; first verifier attempt 148/149 failed on one verifier source anchor (preserved logs/verify-step15-first-failed.log sha256={refs['firstfailed']}, candidate unchanged at the fix, final verifier rerun against frozen candidate and preserved raw traces without candidate rerun); Context7 (/libuv/libuv) for uv_timer_start/uv_close/uv_loop_close before first use of those APIs; no hand-written coroutine replacement, no CLR/Kolt integration, no edits to accepted Step 14/13/5 hosts/object/generator/production/normal-build, no new provisioning, no LLVM codegen in this step).
- CHECK report (as returned, pinned verbatim): `check-report-step15-accepted.md` sha256={refs['verdict']} (verdict `accepted` at N=15/r=1/n=1/3 — 104-H1..H3 met, controls/compatibility met; CHECK session ses_d48583935ffeNSzLx3QjZtwMZi; no confirmed candidate defects; first 148/149 confirmed verifier failure not a product failure; route CHECK→ACT; autocommit must include adapter source + reproducible recipe/evidence, not status alone; early publication verified after ramp return but before yield confirmation, inline completion before return NOT verified). Pending packet `check-packet-step15-pending-attestation.md` sha256={refs['packet']}; ready receipt {refs['ready']}.
- Independence (separate pinned record): `check-independence-actual-runs-step15.md` sha256={refs['indep']} (DO ses_d485fe828ffeRUGDlewkpEtd56 opencode-go/muse-ember-1.1#max 119 records vs CHECK ses_d48583935ffeNSzLx3QjZtwMZi openai/gpt-6.2-sol#high 7 records; 0 errors, no alternate model/variant or failover).
- Counters/defect history: N=15/r=1/n=1/3 throughout (single CHECK, no evidence rounds, no attempt spent); Step 15 defect history: none (no confirmed candidate defects; first verifier 148/149 was a verifier-anchor failure preserved as logs/verify-step15-first-failed.log, not a product defect); Steps 1-14 closed history preserved in status (N=1/r=1/n=3/3, N=2..N=14 r=1/n=1/3, not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 15 record, freeze sha256 626835e2884d4022831ea6321e47b504857eaba56dca0ec4b2a6b3be39573c3e); logs `logs/run-step15-run-00{{1,2,3}}.log`, `logs/probe-asan-step15.log`, `logs/verify-step15.log` sha256={refs['verify']}, `logs/verify-step15-first-failed.log`, `logs/compat-step15.log`, `logs/task-start-compat-step15.log` sha256={refs['taskstart']}; checkpoint logs `../logs/external-checkpoint-copy-boundary-step15.log`, `../logs/external-checkpoint-copy-freeze-step15.log`; receipt `check-receipt-step15-ready.md`.
- Acceptance scope/limits: accepted Step 15 covers only the two deterministic loop-thread handoff orderings on one fixture/target/toolchain through the generated coroutine (3 identical executables; hook submit returns SOURCE=HOOK without uv_fs_read and without any read callback; before ordering publishes after the actual ramp return done=0 but before the host yield_confirmed record, with no resume attempted in the gap and a found recheck in the confirmation serialization point; after ordering confirms yield first, holds the frame suspended across a 0ms timer loop iteration, then publishes and claims the single transition; in each ordering exactly one resume of the same frame whose generated validate.success consumes the published hook outcome, no re-entry into an unconfirmed/active frame, no lost wakeup, destroy/timer-close/close exactly once and clean loop close; same-binary real success, injected-reject, real async-error and real cancel controls confirmed; hook events explicitly distinguished from genuine file-I/O completion by SOURCE=HOOK, LIBUV_RC=NOT_CALLED, zero read callback and a payload distinct from the fixture). It does not establish inline completion before the ramp returns, cross-thread resume or races (#105 scope, not opened), static ownership guarantees, allocation elision, O0/O2 behavior, measurements, the synchronous #62 baseline, the full gate, or the remainder of #104; all remain open. The sanitizer probe does not instrument the accepted object as a whole and gives no static ownership guarantee (CHECK limits, preserved).

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    # self-check: end marker must be the last line, section verbatim present
    assert text.rstrip("\n").endswith("<!-- end CHECK handoff -->"), "end marker not last"
    assert section.rstrip() in text, "retrospective section not verbatim-complete"
    open(OUT,"w",encoding="utf-8").write(text)
    print(f"wrote {OUT} bytes={len(text.encode())} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0
if __name__=="__main__":
    sys.exit(main())
