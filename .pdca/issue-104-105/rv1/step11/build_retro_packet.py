#!/usr/bin/env python3
"""Assemble Step 11 retrospective packet (ready) from exact sources.
Contains ONLY complete ## Retrospective (mandatory, ACT) section of
pdca/references/act.md verbatim + exact scope inputs. No check.md, no
overlay, no verdict by this packet."""
import hashlib, os, sys
ACT_MD="/home/alex/.agents/skills/pdca/references/act.md"
STEP11="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step11"
OUT=os.path.join(STEP11,"retrospective-step11-ready.md")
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
      "plan":sha(os.path.join(root,"plan-step11-boundary.md")),
      "do":sha(os.path.join(STEP11,"do-report-step11.md")),
      "host":sha(os.path.join(STEP11,"src/host.cpp")),
      "obj":sha(os.path.join(root,"step10/obj/suspend_read_104.o")),
      "obs":sha(os.path.join(STEP11,"observation-step11.md")),
      "verdict":sha(os.path.join(STEP11,"check-report-step11-accepted.md")),
      "indep":sha(os.path.join(STEP11,"check-independence-actual-runs-step11.md")),
      "ready":sha(os.path.join(STEP11,"check-receipt-step11-ready.md")),
      "packet":sha(os.path.join(STEP11,"check-packet-step11-pending-attestation.md")),
      "taskstart":sha(os.path.join(STEP11,"logs/task-start-compat-step11.log")),
      "verify":sha(os.path.join(STEP11,"logs/verify-step11.log")),
    }
    parts=[]
    parts.append("# Retrospective packet (ready) — Step 11, N=11/r=1/n=1/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 11 only; cycle N=11, plan revision r=1, attempt n=1/3; overlay pdca-coder; criteria 104-NATIVE-RUN-1..4 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step11-boundary.md` sha256={refs['plan']} (parent directory rv1/, not step11/; complete verbatim ref in check-receipt-step11-ready.md sha256={refs['ready']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status; ACT advance N=10→N=11 recorded by outgoing Step 10 writer before opening; historical STOP/campaign retrospective preserved).
- DO result (pinned): `do-report-step11.md` sha256={refs['do']} (candidate: src/host.cpp sha256={refs['host']} adapter/host over real libuv linked per run with accepted Step 10 object sha256={refs['obj']} into identical 30600-byte executables; observation-step11.md sha256={refs['obs']}; runs 001–003 PASS 34/34 each with the sequenced submit→return→callback→single-resume trace; wrong-seed probe 8/8 expected-negative (first 7/8 probe-parser run preserved), ASan probe 5/5, verify 55/55, compat + task-start-compat PASS in the first packet; no fake callback, no CLR/Kolt integration, no failure/cancel deliverables, no edits to accepted object/generator/production/normal-build, no new provisioning).
- CHECK report (as returned, pinned verbatim): `check-report-step11-accepted.md` sha256={refs['verdict']} (verdict `accepted` at N=11/r=1/n=1/3 — 104-NATIVE-RUN-1..4 met, isolation/compatibility/Git/checkpoint met; CHECK session ses_d489224bcffecEE1n9y0th2LbN; no confirmed candidate defects, no exceptions required; route CHECK→ACT; autocommit must include adapter source + reproducible recipe/evidence, not status alone). Pending packet `check-packet-step11-pending-attestation.md` sha256={refs['packet']}; ready receipt {refs['ready']}.
- Independence (separate pinned record): `check-independence-actual-runs-step11.md` sha256={refs['indep']} (DO ses_d489742c3ffe3sm0TCGgbPhO8W opencode-go/muse-ember-1.1#max 52 records vs CHECK ses_d489224bcffecEE1n9y0th2LbN openai/gpt-6.2-sol#high 7 records; 0 errors, no alternate model/variant or failover).
- Counters/defect history: N=11/r=1/n=1/3 throughout (single CHECK, no evidence rounds, no attempt spent); Step 11 defect history: none (no confirmed candidate defects; the run-000 runner log-directory crash and the wrong-seed probe's first 7/8 parser failure were tooling-only failures, both preserved without candidate change); Steps 1-10 closed history preserved in status (N=1/r=1/n=3/3, N=2..N=10 r=1/n=1/3, not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 11 record, freeze sha256 77a41878aed60ca637295ce5d3da3d0c13a1601e56225a4ebb9e44f596de8c32); logs `logs/run-step11-run-00{{1,2,3}}.log`, `logs/run-step11-run-000-runner-crash.log`, `logs/probe-wrong-seed.log`, `logs/probe-wrong-seed-first-failed.log`, `logs/probe-asan-step11.log`, `logs/verify-step11.log` sha256={refs['verify']}, `logs/compat-step11.log`, `logs/task-start-compat-step11.log` sha256={refs['taskstart']}; checkpoint logs `../logs/external-checkpoint-copy-boundary-step11.log`, `../logs/external-checkpoint-copy-freeze-step11.log`; receipt `check-receipt-step11-ready.md`.
- Acceptance scope/limits: accepted Step 11 covers only the single successful generated-coroutine run path (3 identical executables; submit inside the generated ramp, return to host before callback, exactly one resume of the same frame on the loop-owner thread, in-continuation byte check against the pre-suspend saved local with seed=67 pass / seed=68 expected probe fail, exactly-once cleanup/destroy/close on the success path). It does not establish submit-rejected/async-error/cancel outcomes of the generated coroutine, either controlled handoff ordering or inline outcome-before-yield delivery, cross-thread resume, allocation elision, O0/O2 or direct/indirect behavior, measurements, the synchronous #62 baseline, the full gate, the remainder of #104, or any of #105; all remain open.

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
""")
    text="".join(parts)
    open(OUT,"w",encoding="utf-8").write(text)
    print(f"wrote {OUT} bytes={len(text.encode())} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0
if __name__=="__main__": sys.exit(main())
