#!/usr/bin/env python3
"""Assemble Step 9 retrospective packet (ready) from exact sources.
Contains ONLY complete ## Retrospective (mandatory, ACT) section of
pdca/references/act.md verbatim + exact scope inputs. No check.md, no
overlay, no verdict by this packet."""
import hashlib, os, sys
ACT_MD="/home/alex/.agents/skills/pdca/references/act.md"
STEP9="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step9"
OUT=os.path.join(STEP9,"retrospective-step9-ready.md")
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
      "plan":sha(os.path.join(root,"plan-step9-boundary.md")),
      "do":sha(os.path.join(STEP9,"do-report-step9.md")),
      "gen":sha(os.path.join(STEP9,"src/gen.cpp")),
      "pre":sha(os.path.join(STEP9,"ir/pre-lowering.ll")),
      "post":sha(os.path.join(STEP9,"ir/post-lowering.ll")),
      "obs":sha(os.path.join(STEP9,"observation-step9.md")),
      "verdict":sha(os.path.join(STEP9,"check-report-step9-accepted.md")),
      "indep":sha(os.path.join(STEP9,"check-independence-actual-runs-step9.md")),
      "ready":sha(os.path.join(STEP9,"check-receipt-step9-ready.md")),
      "packet":sha(os.path.join(STEP9,"check-packet-step9-pending-attestation.md")),
      "taskstart":sha(os.path.join(STEP9,"logs/task-start-compat-step9.log")),
      "verify":sha(os.path.join(STEP9,"logs/verify-step9.log")),
    }
    parts=[]
    parts.append("# Retrospective packet (ready) — Step 9, N=9/r=1/n=1/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 9 only; cycle N=9, plan revision r=1, attempt n=1/3; overlay pdca-coder; criteria 104-LLVM-IR-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step9-boundary.md` sha256={refs['plan']} (parent directory rv1/, not step9/; complete verbatim ref in check-receipt-step9-ready.md sha256={refs['ready']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status; ACT advance N=8→N=9 recorded by outgoing Step 8 writer before opening; historical STOP/campaign retrospective preserved).
- DO result (pinned): `do-report-step9.md` sha256={refs['do']} (candidate: src/gen.cpp sha256={refs['gen']}, isolated C++20 IRBuilder switched-resume generator; ir/pre-lowering.ll sha256={refs['pre']}, ir/post-lowering.ll sha256={refs['post']}; observation-step9.md sha256={refs['obs']}; runs 005/006 PASS with VERIFY_PRE/POST_OK and byte-identical IR, opt-verify exit 0 both snapshots, verify 49/49, compat + task-start-compat PASS in the first packet; pre-freeze failures 001-004 and textbook/plain-name probes preserved separately; no libuv linkage, no coroutine execution, no native object, no production/normal-build changes, no new provisioning).
- CHECK report (as returned, pinned verbatim): `check-report-step9-accepted.md` sha256={refs['verdict']} (verdict `accepted` at N=9/r=1/n=1/3 — 104-LLVM-IR-1/2/3 met, isolation/compatibility/Git/checkpoint met; CHECK session ses_d48adba0fffeMJ3CEYOFxIjD3T; no confirmed candidate defects, no exceptions required; route CHECK→ACT; autocommit must include accepted generator source + reproducible evidence, not status alone). Pending packet `check-packet-step9-pending-attestation.md` sha256={refs['packet']}; ready receipt {refs['ready']}.
- Independence (separate pinned record): `check-independence-actual-runs-step9.md` sha256={refs['indep']} (DO ses_d48b52031ffel4brs5MifKk3sa opencode-go/muse-ember-1.1#max 118 records vs CHECK ses_d48adba0fffeMJ3CEYOFxIjD3T openai/gpt-6.2-sol#high 6 records; 0 errors, no alternate model/variant or failover).
- Counters/defect history: N=9/r=1/n=1/3 throughout (single CHECK, no evidence rounds, no attempt spent); Step 9 defect history: none (no confirmed candidate defects; preserved failures runs 001-004 were pre-freeze build/run records fixed within the attempt, including the .p0i8 no-split negative control); Steps 1-8 closed history preserved in status (N=1/r=1/n=3/3, N=2..N=8 r=1/n=1/3, not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 9 record, freeze sha256 a1d9bf9006a01f21db521bb5058ae192433b8e2b8d6da9dc982d054b07f9e28b); logs `logs/run-step9-run-00{{1..6}}.log`, `logs/probe-optverify-{{pre,post}}.log`, `logs/verify-step9.log` sha256={refs['verify']}, `logs/compat-step9.log`, `logs/task-start-compat-step9.log` sha256={refs['taskstart']}; checkpoint logs `../logs/external-checkpoint-copy-boundary-step9.log`, `../logs/external-checkpoint-copy-freeze-step9.log`; receipt `check-receipt-step9-ready.md`.
- Acceptance scope/limits: accepted Step 9 covers only the isolated generator on LLVM 14.0.0 / x86_64-pc-linux-gnu producing verifier-accepted IR before and after actual coroutine lowering with outlined resume/destroy/cleanup and both snapshots preserved. It does not establish native object emission, libuv linking, runtime resume with a live saved value, either native handoff ordering, allocation elision, O0/O2 or direct/indirect behavior, measurements, the synchronous #62 baseline, the full gate, the LLVM-dependent remainder of #104, or any of #105; all remain open.

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
""")
    text="".join(parts)
    open(OUT,"w",encoding="utf-8").write(text)
    print(f"wrote {OUT} bytes={len(text.encode())} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0
if __name__=="__main__": sys.exit(main())
