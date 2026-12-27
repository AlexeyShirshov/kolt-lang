#!/usr/bin/env python3
"""Assemble Step 23 retrospective packet (ready) from exact sources.
Contains ONLY complete ## Retrospective section of act.md verbatim +
exact scope inputs. No check.md, no overlay, no verdict by this packet.
Last line: <!-- end CHECK handoff -->"""
import hashlib, os, sys
ACT_MD="/home/alex/.agents/skills/pdca/references/act.md"
STEP="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step23"
ROOT="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1"
OUT=os.path.join(STEP,"retrospective-step23-ready.md")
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
    R=lambda *a: sha(os.path.join(*a))
    refs={
      "plan":R(ROOT,"plan-step23-boundary.md"),
      "final":R(STEP,"final-report-104.md"),
      "final_n1":R(STEP,"final-report-104-n1-superseded.md"),
      "do":R(STEP,"do-report-step23.md"),
      "do_n1":R(STEP,"do-report-step23-n1-superseded.md"),
      "r1":R(STEP,"check-report-step23-r1.md"),
      "verdict":R(STEP,"check-report-step23-accepted.md"),
      "indep":R(STEP,"check-independence-actual-runs-step23.md"),
      "ready_n1":R(STEP,"check-receipt-step23-ready.md"),
      "ready_recheck":R(STEP,"check-receipt-step23-recheck-ready.md"),
      "packet_n1":R(STEP,"check-packet-step23-pending-attestation.md"),
      "packet_corr":R(STEP,"check-packet-step23-corrective-pending-attestation.md"),
      "verify":R(STEP,"logs/verify-step23.log"),
      "verify_n1":R(STEP,"logs/verify-step23-n1.log"),
      "compat":R(STEP,"logs/compat-step23.log"),
      "taskstart":R(STEP,"logs/task-start-compat-step23.log"),
      "freeze_corr_log":sha(ROOT+"/logs/external-checkpoint-copy-corrective-step23.log"),
      "freeze_log":sha(ROOT+"/logs/external-checkpoint-copy-freeze-step23.log"),
    }
    parts=[]
    parts.append("# Retrospective packet (ready) — Step 23, N=23/r=1/n=2/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 23 only; cycle N=23, plan revision r=1, attempt n=2/3 (first CHECK not accepted at n=1, corrective fix 1+1 at n=2 confirmed at recheck); overlay none (documentary); criteria 104-O4, 104-E5 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step23-boundary.md` sha256={refs['plan']} (complete verbatim in check-receipt-step23-recheck-ready.md sha256={refs['ready_recheck']}), PLUS the separate full-#104 gate required by that PLAN (all original #104 requirements; not a campaign whole-goal CHECK).
- PLAN report (as returned, pinned): boundary PLAN above (planner per status progress; ACT advance N=22→N=23 recorded by outgoing Step 22 writer ses_d47cd6d4bffeOHvZNz1oTGDRJ9 before opening; Step 22 closed accepted @fa6f3bc5081a648d5a9d67354935e2670a499ba0 preserved; historical STOP/campaign retrospective preserved).
- DO result n=1 (pinned snapshot): `final-report-104-n1-superseded.md` sha256={refs['final_n1']}, `do-report-step23-n1-superseded.md` sha256={refs['do_n1']} — final #104 report (callee-allocated frame 40/72B align8, indirect no extra alloc/ABI in tested config matched within-target, sync C ABI separated/native-only, scoped GO prototype / NO-GO production, blockers vs risks, estimate 39-76 person-days with assumptions/exclusions, observed lifetimes vs static checker, full original-#104 coverage matrix with residuals marked without pre-judging CHECK); verifier n=1 `logs/verify-step23-n1.log` sha256={refs['verify_n1']} 108/108 PASS.
- CHECK r1 (pinned verbatim): `check-report-step23-r1.md` sha256={refs['r1']} (ses_d47b962c1ffesih9R5a2mPF7sb; dual not accepted at n=1/3 — report 104-O4/104-E5 unmet on confirmed keys `104-O4/outlined-cleanup-attribution` and `104-E5/terminal-destroy-guard` (also 104-ST4), full gate not accepted with 104-ST4/104-E5/104-O4 unmet and all other original IDs met; route CHECK -> DO report-only correction, saved evidence sufficient, no reruns).
- DO corrective result n=2 (pinned): corrected `final-report-104.md` sha256={refs['final']}, `do-report-step23.md` sha256={refs['do']} — fixes applied report-only from accepted saved facts, no code/IR/objects/raw-log changes and no new runs: (1) cleanup attribution corrected to destroy-path `dyn.free` -> `@free(block)` (step9 post:212,302) vs separate `.cleanup` `@free(null)` (post:398); O2 separate-body absence stated without merger/elision mechanism; (2) terminal destroy guard corrected to pending-vs-completed distinction (pending frame: no entry before yield confirmation; completed done=1 frame after final suspend destroyed exactly once without yield confirmation, step12 seq 12-15; step6 `completed → destroyed`); sweep across repeated claims, coverage matrix and bindings. Verifier n=2 `logs/verify-step23.log` sha256={refs['verify']} 117/117 PASS (108 prior + 9 corrective checks); compat + task-start-compat PASS preserved (`logs/compat-step23.log` sha256={refs['compat']}, `logs/task-start-compat-step23.log` sha256={refs['taskstart']}`).
- CHECK recheck report (as returned, pinned verbatim): `check-report-step23-accepted.md` sha256={refs['verdict']} (verdict `accepted` at N=23/r=1/n=2/3, ses_d47b962c1ffesih9R5a2mPF7sb — TWO scopes: (A) step report 104-O4 met, 104-E5 met, both first-CHECK findings `refuted` with fix 1 confirmed, no new blocking defects; (B) full gate #104 accepted with every original ID 104-ST1..104-N2 met on accepted evidence; route CHECK -> ACT. Limits recorded by CHECK: high confidence only for verified paths on LLVM 14/libuv 1.43.0/x86-64; acceptance establishes no production ABI, static ownership safety, stack upper bound, causal indirect cost, or CLR behavior; real immediate libuv submit failure and cancel/completion race through the generated coroutine remain outside the verified scenarios).
- Independence (separate pinned record): `check-independence-actual-runs-step23.md` sha256={refs['indep']} (literal primary attestation, live host DB re-read: DO ses_d47be6d36ffepTo1w0gEMG56tR pdca-executor opencode-go/muse-ember-1.1#max 94 assistant records vs CHECK ses_d47b962c1ffesih9R5a2mPF7sb pdca-check openai/gpt-6.2-sol#high 18 assistant records (initial dual check + recheck); 0 errors in either session; no alternate model/variant or failover — independence satisfied on actuals including the corrective attempt).
- Counters/defect history: N=23/r=1/n=2/3 (outgoing n=1 preserved; advance to n=2 recorded at corrective start; fixes applied count 1 per Step23 key, recurrence refuted at recheck, no escalation); Step 17 key `104-INDIRECT-MATRIX-3/retained-state-attribution` distinct and closed (fix 1 there, recurrence refuted) — preserved, not re-judged; Steps 1-22 closed history preserved in status.
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 23 record; corrective freeze sha256 618ad3493e247a19afd2e20f825b7a47f31a525052a9a8d620cf53c8e661fdf4, cmp exit 0, 900966/900966 — superseding n=1 freeze pair 4b662c7c…); packets/receipts `check-packet-step23-pending-attestation.md` sha256={refs['packet_n1']}, `check-receipt-step23-ready.md` sha256={refs['ready_n1']}, `check-packet-step23-corrective-pending-attestation.md` sha256={refs['packet_corr']}, `check-receipt-step23-recheck-ready.md` sha256={refs['ready_recheck']}; logs `logs/verify-step23.log` sha256={refs['verify']}`, `logs/compat-step23.log` sha256={refs['compat']}`, `logs/task-start-compat-step23.log` sha256={refs['taskstart']}`; checkpoint logs `../logs/external-checkpoint-copy-freeze-step23.log` sha256={refs['freeze_log']}, `../logs/external-checkpoint-copy-corrective-step23.log` sha256={refs['freeze_corr_log']}`.
- Acceptance scope/limits: accepted Step 23 covers (A) the corrected final #104 report (ABI/storage for unknown target, matched direct/indirect observations, sync-vs-coroutine separation, scoped GO for isolated prototype / NO-GO for production, blockers vs risks, 39-76 person-days integration estimate not a deadline, observed lifetimes separated from future static guarantees with pending/completed distinction) AND (B) full coverage of all original #104 requirements as judged in gate (B) above. It does NOT open #105 (separate PLAN decision after ACT required), does NOT mark the campaign done (#105 and whole-goal CHECK remain), and does not establish production ABI, a static ownership checker, stack upper bounds, causal indirect/O2 timing effects, caller-allocated/descriptor storage, allocation-failure or >8B alignment behavior, or any CLR/Kolt-integration behavior. No step-23 commit exists yet (local autocommit only after this retrospective closes ACT; push/PR require fresh user show+approve).

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->", "end marker not last"
    assert section.rstrip() in text, "retrospective section not verbatim-complete"
    assert "# CHECK: evidence, criteria and verdict" not in text, "candidate-check contract must not be in retrospective packet"
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(text.encode())} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0
if __name__=="__main__": sys.exit(main())
