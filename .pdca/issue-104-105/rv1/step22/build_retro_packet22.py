#!/usr/bin/env python3
"""Assemble Step 22 retrospective packet (ready) from exact sources.
Contains ONLY complete ## Retrospective section of act.md verbatim +
exact scope inputs. No check.md, no overlay, no verdict by this packet.
Last line: <!-- end CHECK handoff -->"""
import hashlib, os, sys
ACT_MD="/home/alex/.agents/skills/pdca/references/act.md"
STEP="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step22"
ROOT="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1"
OUT=os.path.join(STEP,"retrospective-step22-ready.md")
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
      "plan":R(ROOT,"plan-step22-boundary.md"),
      "do":R(STEP,"do-report-step22.md"),
      "obs":R(STEP,"observation-step22.md"),
      "gen":R(STEP,"src","gen22.cpp"),
      "host":R(STEP,"src","host22.cpp"),
      "ir":R(STEP,"ir","sync_kernel.ll"),
      "o0o":R(STEP,"build","o0.o"),
      "o2o":R(STEP,"build","o2.o"),
      "kernelc":R(ROOT,"..","issue-62","rv1","gc","kernel.c") if False else sha("/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-62/rv1/gc/kernel.c"),
      "verdict":R(STEP,"check-report-step22-accepted.md"),
      "indep":R(STEP,"check-independence-actual-runs-step22.md"),
      "ready":R(STEP,"check-receipt-step22-ready.md"),
      "packet":R(STEP,"check-packet-step22-pending-attestation.md"),
      "taskstart":R(STEP,"logs/task-start-compat-step22.log"),
      "compat":R(STEP,"logs/compat-step22.log"),
      "verify":R(STEP,"logs/verify-step22.log"),
      "run":R(STEP,"logs/run-step22.log"),
    }
    parts=[]
    parts.append("# Retrospective packet (ready) — Step 22, N=22/r=1/n=1/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 22 only; cycle N=22, plan revision r=1, attempt n=1/3 (single attempt, accepted at first CHECK); overlay pdca-coder; criteria 104-SYNC-NATIVE-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step22-boundary.md` sha256={refs['plan']} (complete verbatim in check-receipt-step22-ready.md sha256={refs['ready']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status progress; ACT advance N=21→N=22 recorded by outgoing Step 21 writer before opening; historical STOP/campaign retrospective preserved).
- DO result (pinned): `do-report-step22.md` sha256={refs['do']}; observation `observation-step22.md` sha256={refs['obs']}; transition-free synchronous native baseline — LLVM IRBuilder generator `src/gen22.cpp` sha256={refs['gen']} producing module `sync_kernel_batch` (raw IR `ir/sync_kernel.ll` sha256={refs['ir']}; O0 object sha256={refs['o0o']}, O2 object sha256={refs['o2o']}; only `T sync_kernel_batch` + `U stamp`), native host `src/host22.cpp` sha256={refs['host']} (verify vs compiled unmodified #62 `kernel.c` sha256={refs['kernelc']} `batch`, timing with identical-body host `stamp()`, refchain). DO-observed: 16 equivalence cases × O0/O2 (returned state, whole-buffer hash*31 checksum, stamp slot counts/positions/sentinels/monotonicity) equal to #62 C reference and to independent pure-Python recomputation from kernel.c/Program.cs sources; carried-seed chains included; stamp values are run CLOCK_MONOTONIC timestamps (positions compared, values not). Timing: 30 native invocations (3 runs × O0/O2 × n=0/256/4096/65536/1048576) after warmup+reset, chained state, denominators = refchain-confirmed completed batches; pooled medians O0 54/770/11722/184496/3022483 ns/batch, O2 50/412/5872/93127/1484150 ns/batch; n=0 ~50 ns harness floor reported and not subtracted; variance/p99/min-max in verify log; no equivalence claimed to #62 P/Invoke/GC timing. First runner attempt failed (timing-host link exit 1 + runner FileNotFound exit 1, preserved `logs/run-step22-first-failed.log`) and was fixed same-attempt before freeze; canonical master log `logs/run-step22.log` sha256={refs['run']} RESULT=PASS; verify 202/202 PASS (`logs/verify-step22.log` sha256={refs['verify']}`); compat + task-start-compat PASS; pinned LLVM 14 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, Context7 v14 before API use; no GC benchmark, no CLR/Kolt integration, no #105, no production/normal-build/existing-test edits, no provisioning.
- CHECK report (as returned, pinned verbatim): `check-report-step22-accepted.md` sha256={refs['verdict']} (verdict `accepted` at N=22/r=1/n=1/3, ses_d47c78c08ffeZUUq3mkUow2qIr — 104-SYNC-NATIVE-1 met, 104-SYNC-NATIVE-2 met (e.g. n=4096 seed 1: state 315715585, checksum 16052861133302284288, 17 stamps), 104-SYNC-NATIVE-3 met (n=4096 medians 11722/5872 ns/batch O0/O2, 6000 calls/variant); backward-compatible confirmed; no confirmed candidate defects; route CHECK→ACT. Limits recorded by CHECK: high confidence only for the verified cases/conditions of this host; measurement does not characterize P/Invoke or GC and establishes no universal distinguishability limit; CLR call, #104 GO/NO-GO conclusions and #105 requirements are not accepted by this verdict).
- Independence (separate pinned record): `check-independence-actual-runs-step22.md` sha256={refs['indep']} (DO ses_d47cd6d4bffeOHvZNz1oTGDRJ9 opencode-go/muse-ember-1.1#max 85 assistant records vs CHECK ses_d47c78c08ffeZUUq3mkUow2qIr openai/gpt-6.2-sol#high 6 records; 0 errors in either session; no alternate model/variant or failover).
- Counters/defect history: N=22/r=1/n=1/3 unchanged (accepted at first CHECK; no corrective attempt, no recurrence, no escalation for this step); Steps 1–21 closed history preserved in status (not re-judged here).
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 22 record; freeze sha256 0d051f086873ab992bb995be7f1b1785e902d0c416d11369229a1b08b4bf15e0, cmp exit 0, 854910/854910 — superseding boundary pair 1eb220af…); packets/receipts `check-packet-step22-pending-attestation.md` sha256={refs['packet']}, `check-receipt-step22-ready.md` sha256={refs['ready']}; logs `logs/run-step22.log` sha256={refs['run']}`, `logs/verify-step22.log` sha256={refs['verify']}`, `logs/compat-step22.log` sha256={refs['compat']}`, `logs/task-start-compat-step22.log` sha256={refs['taskstart']}`; checkpoint logs `../logs/external-checkpoint-copy-boundary-step22.log`, `../logs/external-checkpoint-copy-freeze-step22.log`.
- Acceptance scope/limits: accepted Step 22 covers only (a) the LLVM-generated synchronous kernel with ordinary-P/Invoke-suitable C ABI over caller-provided preallocated unmanaged storage (signature/representation/storage contract recorded; suitability shown, CLR loading not performed), (b) functional equivalence to #62 on the verified cases (4096 uint32, j+17 init, recurrence, seeds and carried state, returned state and whole-buffer checksum computed from sources; stamp positions/counts equal, stamp values run-dependent), and (c) reproducible ns-per-verified-batch timings at the native call boundary without managed/native transition under the stated conditions (O0/O2 objects, ~50 ns n=0 harness floor not subtracted, variance reported). It does not establish P/Invoke or GC timing equivalence to #62, any universal distinguishability limit, CLR/Kolt integration, #104 GO/NO-GO conclusions, or any of #105; #104 remains open. No commit for Step 22 exists yet (autocommit only after this retrospective closes ACT).

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->", "end marker not last"
    assert section.rstrip() in text, "retrospective section not verbatim-complete"
    assert "# CHECK: evidence, criteria and verdict" not in text, "candidate-check contract must not be in retrospective packet"
    assert "104-SYNC-NATIVE-1" not in section, "section sanity"
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(text.encode())} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0
if __name__=="__main__": sys.exit(main())
