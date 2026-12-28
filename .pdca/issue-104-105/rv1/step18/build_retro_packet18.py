#!/usr/bin/env python3
"""Assemble Step 18 retrospective packet (ready) from exact sources.
Contains ONLY complete ## Retrospective section of act.md verbatim +
exact scope inputs. No check.md, no overlay, no verdict by this packet.
Last line: <!-- end CHECK handoff -->"""
import hashlib, os, sys
ACT_MD="/home/alex/.agents/skills/pdca/references/act.md"
STEP="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step18"
ROOT="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1"
OUT=os.path.join(STEP,"retrospective-step18-ready.md")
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
      "plan":R(ROOT,"plan-step18-boundary.md"),
      "do":R(STEP,"do-report-step18.md"),
      "obs":R(STEP,"observation-step18.md"),
      "obs_n1":R(STEP,"observation-step18-n1-superseded.md"),
      "obs_n2":R(STEP,"observation-step18-n2-superseded.md"),
      "dorep_n1":R(STEP,"do-report-step18-n1-superseded.md"),
      "dorep_n2":R(STEP,"do-report-step18-n2-superseded.md"),
      "host":R(STEP,"src/host.cpp"),
      "post":R(ROOT,"step17","ir","post-lowering.ll"),
      "verdict":R(STEP,"check-report-step18-accepted.md"),
      "verdict_r1":R(STEP,"check-report-step18-r1.md"),
      "verdict_recheck":R(STEP,"check-report-step18-recheck-r1.md"),
      "expert":R(STEP,"check-expert-conclusion-step18.md"),
      "indep":R(STEP,"check-independence-actual-runs-step18.md"),
      "ready":R(STEP,"check-receipt-step18-recheck2-ready.md"),
      "ready1":R(STEP,"check-receipt-step18-ready.md"),
      "ready_recheck1":R(STEP,"check-receipt-step18-recheck-ready.md"),
      "packet":R(STEP,"check-packet-step18-pending-attestation.md"),
      "taskstart":R(STEP,"logs/task-start-compat-step18.log"),
      "verify":R(STEP,"logs/verify-step18.log"),
      "run001":R(STEP,"logs/run-step18-run-001.log"),
      "claims":R(STEP,"logs/corrective-claims-check-step18.log"),
      "corrstats":R(STEP,"logs/corrective-stats-step18.log"),
    }
    parts=[]
    parts.append("# Retrospective packet (ready) — Step 18, N=18/r=1/n=3/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 18 only; cycle N=18, plan revision r=1, attempts n=1/3 (original) → n=2/3 (fix 1) → n=3/3 (fix 2 after mandatory escalate; final attempt, n=4 not authorized); overlay pdca-coder; criteria 104-ISO-TIME-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step18-boundary.md` sha256={refs['plan']} (complete verbatim in check-receipt-step18-recheck2-ready.md sha256={refs['ready']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status progress; ACT advance N=17→N=18 recorded by outgoing Step 17 writer before opening; historical STOP/campaign retrospective preserved).
- DO result incl. corrective attempts (pinned): `do-report-step18.md` sha256={refs['do']}; observation `observation-step18.md` sha256={refs['obs']}; host `src/host.cpp` sha256={refs['host']} (synchronous, no file/libuv in measured path, silent adapters, steady_clock intervals entry t0->t1 + resume t2->t3, gap/destroy excluded); common input accepted Step17 post-lowering sha256={refs['post']}; O0/O2 = opt default + llc per run, objects/IR byte-identical to Step 17 canonical; 24 cell executions seed=63 warmup=500 measured=2000 confirmed pairs each; runs 001–003 190/190 PASS each; verify 278/278; wrong-seed probe 15/15 expected-negative; compat + task-start-compat PASS; evidence-tooling first failures preserved (smoke quoting; verifier 277/278 probe-log check bug — candidate unchanged). CORRECTIVE attempt #1 (n=2, fix 1 for 104-ISO-TIME-3/report-vs-run-logs): comparative conclusions corrected against all 24 saved distributions (`logs/corrective-stats-step18.log` sha256={refs['corrstats']}), median 65→64 fixed, causal attribution withdrawn; n=1 snapshots preserved (observation sha256={refs['obs_n1']}, do-report sha256={refs['dorep_n1']}). CORRECTIVE attempt #2 (n=3, fix 2 after recurrence + expert release): remaining assertions corrected from saved logs only (`logs/corrective-claims-check-step18.log` sha256={refs['claims']}) — resume small→large separately from entry, exact sequential order with no direct/indirect adjacency, calibration over all 24 processes, episodes per interval, p10–p90 touching=overlap; n=2 snapshots preserved (observation sha256={refs['obs_n2']}, do-report sha256={refs['dorep_n2']}); sources/IR/objects/binaries/raw logs hash-unchanged throughout; NO new experimental runs in either correction.
- CHECK reports (as returned, pinned verbatim): first `check-report-step18-r1.md` sha256={refs['verdict_r1']} (verdict `not accepted` at n=1/3 — ISO-TIME-1/2 met, ISO-TIME-3 unmet, key 104-ISO-TIME-3/report-vs-run-logs first occurrence); recheck `check-report-step18-recheck-r1.md` sha256={refs['verdict_recheck']} (verdict `not accepted` at n=2/3 — TIME-1/2 met, TIME-3 unmet, SAME key confirmed recurring on new assertions after fix 1: resume 9/12 vs actual 10/12, direct 'immediately before indirect' vs fixed order; first-CHECK discrepancies confirmed resolved); accepted recheck #2 `check-report-step18-accepted.md` sha256={refs['verdict']} (verdict `accepted` at n=3/3 — TIME-1..3 met; recurrence refuted: resume ≤11ns in 10/12 with exceptions +32/+44, entry 10/12 different exceptions, exact order confirmed, first-CHECK fixes retained; route CHECK→ACT). Expert conclusion for the recurrence (mandatory pdca-escalate, advisory only): `check-expert-conclusion-step18.md` sha256={refs['expert']} (ses_d48108c5cffeJj5srqduPLI94C; scout ses_d48104b59ffegBmRdm0cwuQf12: corrective_stats18.py:47-66 computed entry but not resume small→large = root cause of the miss; control values + requested focused checks on quantum/calibration, episodes, repeated aggregates; touching p10–p90 = overlap) — release consumed by fix 2, must not be reused for a later fix.
- Independence (separate pinned record): `check-independence-actual-runs-step18.md` sha256={refs['indep']} (DO ses_d481fa8eeffecjHp6uiqWj3o46 opencode-go/muse-ember-1.1#max 189 records incl. both corrective attempts vs CHECK ses_d4819ec69ffeUUn6CI8ftBGKqp openai/gpt-6.2-sol#high 18 records initial + 2 rechecks; escalation ses_d48108c5cffeJj5srqduPLI94C openai/gpt-6.3-astra#xhigh 3 records advisory only; 0 errors, no alternate model/variant or failover).
- Counters/defect history: N=18/r=1, attempts n=1/3 → n=2/3 (fix 1) → n=3/3 (fix 2, final; n=4 not authorized); defect key 104-ISO-TIME-3/report-vs-run-logs: observed n=1 (confirmed, first occurrence, grep status before correction = 0), fix 1 applied n=2, recurrence CONFIRMED at recheck n=2 on new assertions, mandatory expert consulted (above), fix 2 applied n=3 under that release (consumed), recurrence REFUTED at recheck #2 n=3; evidence-tooling first failures preserved as history, not recurrences; Steps 1–17 closed history preserved in status (not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 18 record; corrective-2 freeze sha256 79b67a07811e416db7894fdbe47e842f01d3b721c6c14698775a1b4457b7e1ae, cmp exit 0, 711119/711119 — superseding corrective pair 237fdc11…, which superseded n=1 freeze c76b581b… and boundary ba186918… pairs); packets/receipts `check-packet-step18-pending-attestation.md` sha256={refs['packet']}, `check-receipt-step18-ready.md` sha256={refs['ready1']}, `check-receipt-step18-recheck-ready.md` sha256={refs['ready_recheck1']}, `check-receipt-step18-recheck2-ready.md` sha256={refs['ready']}; logs `logs/run-step18-run-00{{1,2,3}}.log` (run-001 sha256={refs['run001']}), `logs/verify-step18.log` sha256={refs['verify']}, `logs/probe-wrongseed-step18.log`, `logs/compat-step18.log`, `logs/task-start-compat-step18.log` sha256={refs['taskstart']}, `logs/corrective-stats-step18.log`, `logs/corrective-claims-check-step18.log`; checkpoint logs `../logs/external-checkpoint-copy-boundary-step18.log`, `../logs/external-checkpoint-copy-freeze-step18.log`, `../logs/external-checkpoint-copy-corrective-step18.log`, `../logs/external-checkpoint-copy-corrective2-step18.log`.
- Acceptance scope/limits: accepted Step 18 (incl. both corrective attempts) covers only file-I/O-free suspend/resume timing over all 8 cells (O0/O2 × direct/indirect × small/large, accepted Step 17 generated targets, hook completion after acknowledgement, no uv_fs_read/libuv worker wait): 2000 confirmed pairs per cell × 3 series; pair medians 54–152 ns (54–97 in 23 of 24 processes, one preserved 152 ns episode); entry/resume intervals with gap and separate destroy excluded; observed variance attributed to NEITHER optimization level NOR call mode (fixed order, cause not established); timer calibration characterizes this stand only. It does not establish native stack, full per-read cost accounting, handwritten LOC/worker-pool assessment, ABI conclusions/integration recommendation, sync baseline #62, the full gate, or any of #105; all remain open. No commit for Step 18 exists yet (autocommit only after this retrospective closes ACT).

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
