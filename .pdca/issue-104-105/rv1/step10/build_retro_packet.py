#!/usr/bin/env python3
"""Assemble Step 10 retrospective packet (ready) from exact sources.
Contains ONLY complete ## Retrospective (mandatory, ACT) section of
pdca/references/act.md verbatim + exact scope inputs. No check.md, no
overlay, no verdict by this packet."""
import hashlib, os, sys
ACT_MD="/home/alex/.agents/skills/pdca/references/act.md"
STEP10="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step10"
OUT=os.path.join(STEP10,"retrospective-step10-ready.md")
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
      "plan":sha(os.path.join(root,"plan-step10-boundary.md")),
      "do":sha(os.path.join(STEP10,"do-report-step10.md")),
      "obj":sha(os.path.join(STEP10,"obj/suspend_read_104.o")),
      "obs":sha(os.path.join(STEP10,"observation-step10.md")),
      "verdict":sha(os.path.join(STEP10,"check-report-step10-accepted.md")),
      "indep":sha(os.path.join(STEP10,"check-independence-actual-runs-step10.md")),
      "ready":sha(os.path.join(STEP10,"check-receipt-step10-ready.md")),
      "packet":sha(os.path.join(STEP10,"check-packet-step10-pending-attestation.md")),
      "taskstart":sha(os.path.join(STEP10,"logs/task-start-compat-step10.log")),
      "verify":sha(os.path.join(STEP10,"logs/verify-step10.log")),
    }
    parts=[]
    parts.append("# Retrospective packet (ready) — Step 10, N=10/r=1/n=1/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 10 only; cycle N=10, plan revision r=1, attempt n=1/3; overlay pdca-coder; criteria 104-NATIVE-OBJ-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step10-boundary.md` sha256={refs['plan']} (parent directory rv1/, not step10/; complete verbatim ref in check-receipt-step10-ready.md sha256={refs['ready']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status; ACT advance N=9→N=10 recorded by outgoing Step 9 writer before opening; historical STOP/campaign retrospective preserved).
- DO result (pinned): `do-report-step10.md` sha256={refs['do']} (candidate: obj/suspend_read_104.o sha256={refs['obj']}, 3624-byte ELF64 relocatable x86_64 object emitted by pinned LLVM 14 llc (-O0/pic, recorded LD_LIBRARY_PATH) from accepted Step 9 post-lowering IR; observation-step10.md sha256={refs['obs']}; runs 001–003 PASS with byte-identical objects (cmp 0), verify 56/56 (first verifier run 51/56 on verifier-side bugs preserved separately), pre-lowering probe llc -11 outside candidate preserved, compat + task-start-compat PASS in the first packet; no libuv linkage, no coroutine execution, no edits to original generator/production/normal-build, no new provisioning).
- CHECK report (as returned, pinned verbatim): `check-report-step10-accepted.md` sha256={refs['verdict']} (verdict `accepted` at N=10/r=1/n=1/3 — 104-NATIVE-OBJ-1/2/3 met, isolation/compatibility/Git/checkpoint met; CHECK session ses_d48a0a252ffeESQ6LZtvR1bc3B; no confirmed candidate defects, no exceptions required; route CHECK→ACT; autocommit must include accepted object + reproducible recipe, not status alone). Pending packet `check-packet-step10-pending-attestation.md` sha256={refs['packet']}; ready receipt {refs['ready']}.
- Independence (separate pinned record): `check-independence-actual-runs-step10.md` sha256={refs['indep']} (DO ses_d48a54ddbffeinH6B1QvhWbLX9 opencode-go/muse-ember-1.1#max 64 records vs CHECK ses_d48a0a252ffeESQ6LZtvR1bc3B openai/gpt-6.2-sol#high 7 records; 0 errors, no alternate model/variant or failover).
- Counters/defect history: N=10/r=1/n=1/3 throughout (single CHECK, no evidence rounds, no attempt spent); Step 10 defect history: none (no confirmed candidate defects; the pre-lowering probe SIGSEGV was an exploratory outside-candidate record and the verifier's first 51/56 run failed on verifier-side ELF/regex bugs only, both preserved without candidate change); Steps 1-9 closed history preserved in status (N=1/r=1/n=3/3, N=2..N=9 r=1/n=1/3, not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 10 record, freeze sha256 0a5f8bcd7d30d8d368761d7ae5bf0ebbc486599c09c51ec44592eb2389e6fa86); logs `logs/run-step10-run-00{{1,2,3}}.log`, `logs/probe-pre-lowering-object.log`, `logs/verify-step10.log` sha256={refs['verify']}, `logs/compat-step10.log`, `logs/task-start-compat-step10.log` sha256={refs['taskstart']}; checkpoint logs `../logs/external-checkpoint-copy-boundary-step10.log`, `../logs/external-checkpoint-copy-freeze-step10.log`; receipt `check-receipt-step10-ready.md`.
- Acceptance scope/limits: accepted Step 10 covers only the deterministic relocatable x86-64 object emitted by pinned LLVM 14 from the accepted lowered IR (3 identical emissions, coroutine machine code, defined entry points, 9 external dependencies, preserved object + recipe). It does not establish libuv linking or adapter bodies, coroutine execution or runtime resume with a live saved value, either native handoff ordering, allocation elision, O0/O2 or direct/indirect behavior, measurements, the synchronous #62 baseline, the full gate, the LLVM-dependent remainder of #104, or any of #105; all remain open.

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
""")
    text="".join(parts)
    open(OUT,"w",encoding="utf-8").write(text)
    print(f"wrote {OUT} bytes={len(text.encode())} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0
if __name__=="__main__": sys.exit(main())
