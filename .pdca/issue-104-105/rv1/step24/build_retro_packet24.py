#!/usr/bin/env python3
"""Assemble Step 24 retrospective packet (ready) from exact sources.
Contains ONLY complete ## Retrospective section of act.md verbatim +
exact scope inputs. No check.md, no overlay, no verdict by this packet.
Last line: <!-- end CHECK handoff -->"""
import hashlib, os, sys
ACT_MD="/home/alex/.agents/skills/pdca/references/act.md"
STEP="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step24"
ROOT="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1"
OUT=os.path.join(STEP,"retrospective-step24-ready.md")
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
      "plan":R(ROOT,"plan-step24-boundary.md"),
      "obs":R(STEP,"observation-step24.md"),
      "do":R(STEP,"do-report-step24.md"),
      "verdict":R(STEP,"check-report-step24-accepted.md"),
      "indep":R(STEP,"check-independence-actual-runs-step24.md"),
      "ready":R(STEP,"check-receipt-step24-ready.md"),
      "packet":R(STEP,"check-packet-step24-pending-attestation.md"),
      "verify":R(STEP,"logs/verify-step24.log"),
      "verify_ff":R(STEP,"logs/verify-step24-first-failed.log"),
      "compat":R(STEP,"logs/compat-step24.log"),
      "taskstart":R(STEP,"logs/task-start-compat-step24.log"),
      "metadata":R(STEP,"logs/metadata-inspector2.log"),
      "summary":R(STEP,"logs/frontend-summary.log"),
      "freeze_log":sha(ROOT+"/logs/external-checkpoint-copy-freeze-step24.log"),
    }
    parts=[]
    parts.append("# Retrospective packet (ready) — Step 24, N=24/r=1/n=1/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 24 only (first #105 step, opened by separate PLAN decision after accepted #104 gate); cycle N=24, plan revision r=1, attempt n=1/3 (first CHECK accepted, no corrective attempts); overlay pdca-dotnet (inherits pdca-coder); criteria 105-BASE-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step24-boundary.md` sha256={refs['plan']} (complete verbatim in check-receipt-step24-ready.md sha256={refs['ready']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status progress; ACT advance N=23→N=24 recorded by outgoing Step 23 writer ses_d47be6d36ffepTo1w0gEMG56tR before opening; Step 23 closed accepted @65a4c180e8251d6e7321ae925b1e27329a9c28de with separate full #104 gate accepted preserved; campaign not done; historical STOP/campaign retrospective preserved).
- DO result (pinned): `observation-step24.md` sha256={refs['obs']}, `do-report-step24.md` sha256={refs['do']} — one reproducible diagnostic report: actual CLR declaration InteropProbe.Reader.ReadAsync(): Task<System.Int32> confirmed by compiled fixture metadata (sig blob 00001512390108 = GENERICINST/CLASS/TypeRef-row14 Task`1/1xI4, logs/metadata-inspector2.log sha256={refs['metadata']}); 7 actual isolated .kolt samples through frontend CLI parse/parse --dump-ast/check (21 runs, logs/frontend-summary.log sha256={refs['summary']}): a-obtain exit0 accepted, b-await exit1 KFE0002(5,27), b2-member exit0 (syntactic admission only), c-direct exit1 same callee KFE0002, d-generic exit1 KFE0002(3,20), e-suspend exit1 KFE0002(3,1)+(5,27), p-proposed exit1 KFE0002(4,32)+(5,27); frontend check = parse+ownership only. Semantic binder NOT run (Kolt.Semantic.dll absent test-s exit1; stage-0 Java/koltc need_kotc; java -version exit127 observed relevant-only, no provisioning) — KSE0008/KSE0017 and suspension-inference absence labelled PREDICTED from exact sources. Managed dll2klib GetAwaiter + bir2cir AwaitPlan/CLR state machines described as managed support only. Verifier `logs/verify-step24.log` sha256={refs['verify']} 80/80 PASS (first pass 72/80 preserved `logs/verify-step24-first-failed.log` sha256={refs['verify_ff']}, wording only); compat + task-start PASS (`logs/compat-step24.log` sha256={refs['compat']}, `logs/task-start-compat-step24.log` sha256={refs['taskstart']}`).
- CHECK report (as returned, pinned verbatim): `check-report-step24-accepted.md` sha256={refs['verdict']} (ses_d4787e242ffeiQYy654bamxyFc; verdict `accepted` at N=24/r=1/n=1/3 — ONLY the diagnostic step 24, not #105 whole; 105-BASE-1 met, 105-BASE-2 met (21/21 runs: 6 exit0, 15 diagnostic exit1), 105-BASE-3 met; syntax refusal confirmed, its interpretation as CLR-binding error refuted; KSE0008/KSE0017, actual binding and suspension inference remain `unverified` (needs semantic binder run on same inputs+fixture) and are not a blocker for this diagnostic step; no confirmed candidate defects; native lowering/execution/cross-thread migration/races/mixed sync prototype not credited; route CHECK -> ACT).
- Independence (separate pinned record): `check-independence-actual-runs-step24.md` sha256={refs['indep']} (literal primary attestation, live host DB re-read: DO ses_d47a6a95fffeQ2LM7S8s5wV62S pdca-executor opencode-go/muse-ember-1.1#max 80 assistant records vs CHECK ses_d4787e242ffeiQYy654bamxyFc pdca-check openai/gpt-6.2-sol#high 7 assistant records; 0 errors in either session; no alternate model/variant or failover — independence satisfied on actuals).
- Counters/defect history: N=24/r=1/n=1/3 (opened at n=1 by fresh sole writer ses_d47a6a95fffeQ2LM7S8s5wV62S against primary-attested boundary pair sha256 9708bf5e804c70d81769783bab5cbec2385e93417c7b2a9a26e09ba779626148; first CHECK accepted, no fixes, no recurrence, no escalation); Steps 1-23 closed history preserved in status.
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 24 record; freeze sha256 d46f49cca366a6eb2b5f226e737fdd293544ce56289ffc76fce1098471a1fd2e, cmp exit 0, 938140/938140); packets/receipts `check-packet-step24-pending-attestation.md` sha256={refs['packet']}, `check-receipt-step24-ready.md` sha256={refs['ready']}; logs `logs/verify-step24.log` sha256={refs['verify']}`, `logs/compat-step24.log` sha256={refs['compat']}`, `logs/task-start-compat-step24.log` sha256={refs['taskstart']}`, `logs/frontend-summary.log` sha256={refs['summary']}`, `logs/metadata-inspector2.log` sha256={refs['metadata']}`; checkpoint log `../logs/external-checkpoint-copy-freeze-step24.log` sha256={refs['freeze_log']}`.
- Acceptance scope/limits: accepted Step 24 covers ONLY the compiler-boundary diagnosis for the three forms (obtain Task alone passes frontend syntax+admission; task.await member access passes syntactically; task.await() call rejected KFE0002 at syntax stage; direct caller rejection occurs inside callee; CLR fixture signature confirmed by metadata). It does NOT credit or establish CLR binding (binder unavailable), suspension inference/propagation, native lowering/execution, cross-thread resumption, completion/race handling, or the mixed synchronous prototype — all remaining #105 requirements stay preserved. It does NOT mark the campaign done (whole-goal CHECK remains) and does not by itself select/open Step 25 (planner boundary decision after ACT). No step-24 commit exists yet (local autocommit only after this retrospective closes ACT; push/PR require fresh user show+approve). GitHub issue statuses (#104 In review, #105 In progress) are user-approved provenance recorded in the attestation, not a grant from this step.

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
