#!/usr/bin/env python3
"""Assemble Step 26 retrospective packet (ready) from exact sources.
Contains ONLY complete ## Retrospective section of act.md verbatim +
exact scope inputs. No check.md, no overlay, no verdict by this packet.
Last line: <!-- end CHECK handoff -->"""
import hashlib, os, sys
ACT_MD="/home/alex/.agents/skills/pdca/references/act.md"
STEP="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step26"
ROOT="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1"
OUT=os.path.join(STEP,"retrospective-step26-ready.md")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def extract(text):
    lines=text.splitlines(keepends=True)
    start=next(i for i,l in enumerate(lines) if l.startswith("## Retrospective (mandatory, ACT)"))
    end=len(lines)
    for j in range(start+1,len(lines)):
        if lines[j].startswith("## "): end=j; break
    return "".join(lines[start:end]).rstrip()+"\n"
def main():
    if os.path.exists(OUT):
        print(f"HOLD: {OUT} already exists",file=sys.stderr); return 1
    section=extract(open(ACT_MD,encoding="utf-8").read())
    R=lambda *a: sha(os.path.join(*a))
    refs={
      "plan":R(ROOT,"plan-step26-boundary.md"),
      "obs":R(STEP,"observation-step26.md"),
      "do":R(STEP,"do-report-step26.md"),
      "verdict_r1":R(STEP,"check-report-step26-r1.md"),
      "verdict":R(STEP,"check-report-step26-accepted.md"),
      "indep":R(STEP,"check-independence-actual-runs-step26.md"),
      "ready":R(STEP,"check-receipt-step26-ready.md"),
      "recheck_ready":R(STEP,"check-receipt-step26-recheck-ready.md"),
      "packet":R(STEP,"check-packet-step26-pending-attestation.md"),
      "scout":R(STEP,"step26-clr-root-lifecycle-observation.md"),
      "evidence_r1":R(STEP,"step26-clr-root-lifecycle-round1.md"),
      "binding":R(STEP,"logs/round1-binding-step26.log"),
      "verify":R(STEP,"logs/verify-step26.log"),
      "compat":R(STEP,"logs/compat-step26.log"),
      "taskstart":R(STEP,"logs/task-start-compat-step26.log"),
      "metadata_compare":R(STEP,"logs/metadata-blob-compare.log"),
      "task_summary":R(STEP,"logs/task-summary.log"),
      "sensitivity":R(STEP,"logs/sensitivity-summary.log"),
      "unsupported":R(STEP,"logs/unsupported-summary.log"),
      "freeze_log":sha(ROOT+"/logs/external-checkpoint-copy-freeze-step26.log"),
      "round1_log":sha(ROOT+"/logs/external-checkpoint-copy-round1-step26.log"),
    }
    parts=[]
    parts.append("# Retrospective packet (ready) — Step 26, N=26/r=1/n=1/3\n")
    parts.append(section)
    parts.append(f"""## Scope inputs (exact refs; reports as returned/pinned)

- Original task (verbatim, sole source in status §Original task): «pdca 104 105 автономно автокомит от релизной ветки 2». Governing verbatim blocks TASK / CAMPAIGN RULES / REPORT BACK and pinned #104/#105 bodies: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198), `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54).
- Cycle scope: campaign `issue-104-105` (pdca-incremental), Step 26 only (Task-only CLR interop slice of #105, opened by separate PLAN decision after accepted Step 25 synchronous slice); cycle N=26, plan revision r=1, attempt n=1/3 (first CHECK not accepted evidence-only, recheck accepted after round 1; counters unchanged throughout, no corrective attempt spent); overlay pdca-dotnet inheriting pdca-coder; criteria 105-TASK-ONLY-1..3 from frozen boundary PLAN `.pdca/issue-104-105/rv1/plan-step26-boundary.md` sha256={refs['plan']} (complete verbatim in check-receipt-step26-ready.md sha256={refs['ready']} and check-receipt-step26-recheck-ready.md sha256={refs['recheck_ready']}).
- PLAN report (as returned, pinned): boundary PLAN above (planner ses_d495c549affeIGzUPdT19y8OjG per status progress; ACT advance N=25→N=26 recorded by outgoing Step 25 writer ses_d477e6318ffegcJ4HxBXmAsPqQ before opening; Step 25 closed N=25/r=1/n=1/3 accepted synchronous slice only, #105 whole NOT accepted, calls/Task/suspension not checked, campaign NOT done; historical STOP/campaign retrospective preserved).
- DO result (pinned): `observation-step26.md` sha256={refs['obs']}, `do-report-step26.md` sha256={refs['do']} — isolated compiler `compiler/kolt_task_native.py` sha256 0ed87be4c6bfaa38f8ff86b200965422d1c2620bcd70016763f2232a5b164537 (documented two-shape subset: Step 25 Int slice unchanged in semantics + Task-only shape; a Reader.ReadAsync() call emitted only with a metadata descriptor resolving the exact declaration), actual .kolt `obtainTask` → generated LLVM IR (declare/call @kolt_clr_reader_read_async, ordinary ret, no llvm.coro intrinsics, x86_64-pc-linux-gnu) → `opt -passes=verify` exit 0 → `llc -O0` (`T obtainTask`, `U kolt_clr_reader_read_async`) → gcc-linked `libtask.so` exports both; native bridge forwards only the registered callback; managed adapter (single `Reader.ReadAsync()` call site) roots the returned Task behind an opaque i64 id with a strong `GCHandle`. Metadata inspector (System.Reflection.Metadata) over pending fixture and preserved Step 24 dll: resolved identity equal (public static, 0 generic params, Task`1/System.Threading.Tasks/I4), raw blob differing only in the assembly-local coded TypeRef row byte 15 vs 14 (`logs/metadata-blob-compare.log` sha256={refs['metadata_compare']}`). Three fresh host processes exit 0 (`logs/task-summary.log` sha256={refs['task_summary']}): InvocationCount 0 before AND after callback registration (no pre-created Task), 1 only inside the generated call (pending=True, sameAsLast=True); return at state=Pending strictly before the fixture gate opens (no suspension/wait/poll/continuation on the obtain path); Pending again after forced GC; after the gate the same handle Completed/result=35 (managed observer only, labelled not a native await); release first ret=1, second ret=0 with releaseCount staying 1, then Missing. Same-path sensitivity (`logs/sensitivity-summary.log` sha256={refs['sensitivity']}): identical argv/paths/signature/bridge/host, only body differs — call variant invocations=1/bridgeCalls=1 vs `return 0` variant 0/0 with no BRIDGE_ENTER. Integer slice through the new compiler: (7,5)/(0,0)=19/-7 (v1) and 51/11 (v2); Step 24 fixture/dll and Step 25 compiler/observation/samples hash-checked unchanged. Six unsupported/binding probes exit 1 `unsupported` with no output (`logs/unsupported-summary.log` sha256={refs['unsupported']}`). Verifier 49/49 PASS (`logs/verify-step26.log` sha256={refs['verify']}`; first pass 47/49 preserved, verifier-only defects); compat + task-start PASS (`logs/compat-step26.log` sha256={refs['compat']}`, `logs/task-start-compat-step26.log` sha256={refs['taskstart']}`, backward-compatible, delta confined to .pdca/). Evidence-only round 1 (`step26-clr-root-lifecycle-round1.md` sha256={refs['evidence_r1']}; binding `logs/round1-binding-step26.log` sha256={refs['binding']}`): pinned CHECK r1 + independent scout observation (`step26-clr-root-lifecycle-observation.md` sha256={refs['scout']}`), read-only binding of exact inspected `host/Program.cs` (packet pin matched) and assembled `build/host-out/TaskOnlyHost.dll` (sha256 16c5d854ba97a2df31b84e946eae5b545e902c855789f1a539834d374bf0665e) to the three preserved traces; source anchors show the single task variable Reader.ReadAsync() -> GCHandle.Alloc(Normal) -> Entry store returning its id, Release removes before Free() and missing id returns 0. No builds/reruns; candidate unchanged.
- CHECK reports (as returned, pinned verbatim): r1 `check-report-step26-r1.md` sha256={refs['verdict_r1']} (ses_d4765c474ffeXUR43BqCyf2DrD; verdict `not accepted` at N=26/r=1/n=1/3 — 105-TASK-ONLY-1 met, 105-TASK-ONLY-2 met, 105-TASK-ONLY-3 `unverified` (GC survival does not isolate adapter root from fixture references; Missing/liveRoots=0 do not distinguish CLR-root free from table removal with leaked GCHandle); no product defect confirmed; route CHECK→DO evidence-only round 1 `step26-clr-root-lifecycle`); recheck accepted `check-report-step26-accepted.md` sha256={refs['verdict']} (same CHECK session; verdict `accepted` — 105-TASK-ONLY-1 met, 105-TASK-ONLY-2 met, 105-TASK-ONLY-3 met (bound independent observation ties the opaque id to GCHandleType.Normal for exactly the Task returned by ReadAsync(); first release removes entry and Free()s, repeat exits before Free(), explaining all three preserved traces); r1 finding closed; no low-level CLR trace, concurrent release/GC guarantees/await/migration uncredited; result 35 read by managed observer, not native await; compat and integer-slice evidence remain applicable; route CHECK→ACT). Accepted scope is the Task-only slice only.
- Independence (separate pinned record): `check-independence-actual-runs-step26.md` sha256={refs['indep']} (literal primary attestation, live host DB re-read: Executor ses_d476c309cffehcgp4mmVAYy3T3 pdca-executor opencode-go/muse-ember-1.1#max 89 records, 1 error-flagged record recovered in-session, no alternate model/variant; CHECK ses_d4765c474ffeXUR43BqCyf2DrD pdca-check openai/gpt-6.2-sol#high 11 records (initial + recheck), 0 errors; Scout ses_d47645c65ffeKOwZTCIKDBhJx8 pdca-scout openai/gpt-6-luna#default 15 records, 0 errors; no failover anywhere — independence satisfied on actuals).
- Counters/defect history: N=26/r=1/n=1/3 (opened at n=1 by fresh sole writer ses_d476c309cffehcgp4mmVAYy3T3 against primary-attested boundary pair sha256 95bbb1104db0e30226bd9fc29ce51cf5fde5d62a07c54521842d2f71367e2291; CHECK r1 not accepted evidence-only on key 105-TASK-ONLY-3/clr-root-lifecycle (first occurrence Step 26, no prior fix/recurrence), round 1 closed the gap on the unchanged candidate with no new attempt and no fix applied, recheck accepted; defect history for the key records the unverified finding and its closure, no product defect confirmed); Steps 1-25 closed history preserved in status.
- Evidence pointers: status `.pdca/status/issue-104-105.md` (Step 26 record; round-1 pair sha256 23841128a77c90cc88dba98acaafeaf41ada506a982aa1eee09a79fbfb1b795a, cmp exit 0, 1038062/1038062); packets/receipts `check-packet-step26-pending-attestation.md` sha256={refs['packet']}, `check-receipt-step26-ready.md` sha256={refs['ready']}, `check-receipt-step26-recheck-ready.md` sha256={refs['recheck_ready']}`; logs `logs/verify-step26.log` sha256={refs['verify']}`, `logs/task-summary.log` sha256={refs['task_summary']}`, `logs/sensitivity-summary.log` sha256={refs['sensitivity']}`, `logs/unsupported-summary.log` sha256={refs['unsupported']}`, `logs/metadata-blob-compare.log` sha256={refs['metadata_compare']}`, `logs/compat-step26.log` sha256={refs['compat']}`, `logs/task-start-compat-step26.log` sha256={refs['taskstart']}`, `logs/round1-binding-step26.log` sha256={refs['binding']}`; checkpoint logs `../logs/external-checkpoint-copy-freeze-step26.log` sha256={refs['freeze_log']}`, `../logs/external-checkpoint-copy-round1-step26.log` sha256={refs['round1_log']}`.
- Acceptance scope/limits: accepted Step 26 covers ONLY the Task-only obtain path (Kolt-generated native code called the real Reader.ReadAsync() and returned the same still-Pending Task without suspension; opaque handle held a strong CLR root, released exactly once — first release Free()s, repeat does not). It does NOT credit await/continuation, suspension inference for a caller, direct CLR completion, completed fast-path, failure/cancellation, both handoff orderings, same-coroutine cross-thread migration (7+35=42), races/concurrent release, general GC guarantees, the mixed synchronous prototype, or a low-level CLR handle trace — all remaining #105 requirements stay preserved. It does NOT mark the campaign done (whole-goal CHECK remains) and does not by itself select/open Step 27 (planner boundary decision after ACT). No step-26 commit exists yet (local autocommit only after this retrospective closes ACT; push/PR require fresh user show+approve).

## Dispatch

mode: retrospective — return the analysis (what worked / what did not / lessons / categories / evidence / limits) and the completion signal; no verdict, no criteria matrix, no product change.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->", "end marker not last"
    assert section.rstrip() in text, "retrospective section not verbatim-complete"
    assert "## Contract: pdca/references/check.md" not in text, "candidate-check contract must not be in retrospective packet"
    assert "105-TASK-ONLY-3" in text and "step26-clr-root-lifecycle" in text
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(text.encode())} sha256={hashlib.sha256(text.encode()).hexdigest()}")
    return 0
if __name__=="__main__": sys.exit(main())
