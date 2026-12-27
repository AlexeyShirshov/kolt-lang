#!/usr/bin/env python3
"""Assemble Step 35 PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim + PLAN-selected pdca-coder and pdca-dotnet
sections verbatim + boundary PLAN verbatim + cycle brief.
NOT a ready receipt. Holds on pin mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step35"
OUT=STEP+"/check-packet-step35-pending-attestation.md"
HEAD="7c78b9c5a703f4a3d5f78c98ae7d8a3618c4991a"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step35-boundary.md"
PLAN_SHA="217541f0c4fc9c678fe7856336b2efff910eac51095f468c27702b824da723e8"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d46d1682affeptD1X9QSwIEGIr")
BOUNDARY_PAIR="d64074e1730c8270e458f65d99b33236ed2d4b7b58bc6a36b75127a8077f7009"
CODER_HEADINGS=[
 "## Existing-test compatibility",
 "### Code evidence requirements",
 "### Semantic probes",
 "### Coverage evidence lifecycle",
 "### Build and test command forms",
 "### Test run safety (every phase — DO and CHECK)",
 "### Security boundaries",
]
DOTNET_HEADINGS=[
 "## .NET toolchain and commands",
 "### Semantic tooling for C# symbols",
 "### Tests are judged on the applicable complete scope",
 "### Coverage comparison and report reuse",
 "### Freeze order and line endings",
 "### Integration lane",
 "### Test host safety (DO and CHECK)",
]
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def extract(path, heading):
    lines=open(path,encoding="utf-8").read().splitlines()
    lvl=len(heading)-len(heading.lstrip("#"))
    start=None
    for i,ln in enumerate(lines):
        if ln.rstrip()==heading:
            start=i; break
    if start is None: raise AssertionError(f"heading not found {heading} in {path}")
    out=[lines[start]]
    for ln in lines[start+1:]:
        if ln.startswith("#"):
            l2=len(ln)-len(ln.lstrip("#"))
            if l2<=lvl: break
        out.append(ln)
    while out and out[-1]=="": out.pop()
    return "\n".join(out)+"\n"
def main():
    errs=[]
    head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
    br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
    top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
    if head!=HEAD: errs.append(f"HEAD {head}")
    if br!="experiment/104-105-native-async": errs.append(f"branch {br}")
    if top!=WT: errs.append(f"top {top}")
    if sha(PLAN)!=PLAN_SHA: errs.append("plan sha")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    pins=[]
    for rel in ["observation-step35.md","do-report-step35.md","run_step35.py","verify_step35.py","collect_compat35.py","gc_predicate35.py","open_status35.py","scaffold35.py","adapt_runner35.py","adapt_verify35.py","adapt_host35.py","adapt_predicate35.py","adapt_compat35.py","fix_runner_note35.py","fix_verify35_late_scope.py","make_packet35.py","compiler/kolt_gc_native.py","bridge/bridge.c","host/Program.cs","host-completed/MigrationCompletedHost.csproj","host-fault/FaultHost.csproj","host-cancel/CancelHost.csproj","host-race/RaceHost.csproj","fixture-completed/Reader.cs","fixture-completed/InteropProbe.csproj","fixture-pending/Reader.cs","fixture-pending/InteropProbe.csproj","fixture-fault/Reader.cs","fixture-fault/InteropProbe.csproj","fixture-cancel/Reader.cs","fixture-cancel/InteropProbe.csproj","fixture-race/Reader.cs","fixture-race/InteropProbe.csproj","inspector/Program.cs","inspector/Step35Inspector.csproj"]:
        pins.append(rel)
    for sub in ["samples","build"]:
        for fn in sorted(os.listdir(os.path.join(STEP,sub))):
            p=os.path.join(STEP,sub,fn)
            if not os.path.isfile(p): continue
            if fn.startswith("native-") or fn.startswith("host-"): continue
            pins.append(f"{sub}/{fn}")
    for name in ("call","nocall"):
        d=os.path.join(STEP,"sensitivity","preserved",name)
        for fn in sorted(os.listdir(d)):
            pins.append(f"sensitivity/preserved/{name}/{fn}")
    for root,dirs,filenames in os.walk(os.path.join(STEP,"logs")):
        for fn in sorted(filenames):
            p=os.path.join(root,fn)
            pins.append(os.path.relpath(p,STEP))
    files={}
    for n in pins:
        p=os.path.join(STEP,n)
        if not os.path.exists(p): errs.append(f"missing {n}")
        else: files[n]=sha(p)
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md"),encoding="utf-8").read()
    plan_text=open(PLAN,encoding="utf-8").read()
    coder_secs=[extract(CODER,h) for h in CODER_HEADINGS]
    dotnet_secs=[extract(DOTNET,h) for h in DOTNET_HEADINGS]
    brief = """mode: candidate

- Packet kind: Step 35 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 7c78b9c5a703f4a3d5f78c98ae7d8a3618c4991a.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 35): .pdca/issue-104-105/rv1/step35/.
- Counters (from status): N=35, r=1, n=1/3; contract rv1. Step 34 closed N=34/r=1/n=1/3 @7c78b9c5a703f4a3d5f78c98ae7d8a3618c4991a preserved (accepted only the verified ordered late callback after teardown: yield → teardown while the same Task was WaitingForActivation → completion of the same CLR Task → actual invocation of the previously registered continuation → refusal before access to freed state, no resume and no repeated destroy, live direct path preserved, DT_TEXTREL confirmed non-blocking; Step 33 limits apply to its own runs and do not undo this result, and no step proves concurrent-release safety or forced-GC behaviour; #105 whole NOT accepted, campaign not done); outgoing Step 34 writer ses_d46dfd095ffe26J4B2Nvd75Jl5 idle/manual, no live handles. Step 35 opened by fresh sole writer %SES% against primary-attested boundary pair sha256 %PAIR% (cmp exit 0, 1536026/1536026). Defect history for Step 35: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iterations at n=1 before freeze are recorded in observation §6 and logs/first-failed/ (verifier first pass 232/234: preservation-snapshot check plus inherited late-segment scope overtaken by the gc block; candidate host/compiler/bridge/IR unchanged by instrumentation-only fixes fix_runner_note35.py/fix_verify35_late_scope.py); campaign history preserved (accepted late Step 34, race Step 33, sequential cancel Step 32, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts preserved).
- Form/scope: pdca-incremental campaign, Step 35 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). One reproducible successful pending await with a forced managed GC while the generated Kolt coroutine is suspended (105-GC-LIFETIME-1..3): a real Task<int> stays pending after a confirmed yield; inside that interval a forced managed GC actually completes (the Task completion is withheld until it ends; the operation keeps a valid opaque rooted handle and its suspended frame); afterwards the result of the same Task passes through the real managed continuation → native C ABI trampoline, the same generated coroutine resumes exactly once using its preserved pre-await seed and returns one verified result with no lost wakeup; after last use the acquired handles/frames are released exactly once, no operation-owned live handles/frames remain before process exit, and no access goes through a retired token. Credited only for this verified ordering: GC during suspension does not prove overlap safety of callback/release/destroy, ABA, migration, general GC stress, concurrent completions, timings or a mixed synchronous prototype. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-GC-LIFETIME-1 from 105-P1..4/105-E2/105-D2; 105-GC-LIFETIME-2 from 105-T/105-E1..2/105-D1; 105-GC-LIFETIME-3 from 105-P4/105-E2/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Compiler `compiler/kolt_gc_native.py` sha256 0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232 is byte-identical to the accepted Step 32–34 compiler (hash-checked unchanged); bridge sha256 0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101 unchanged; generated @kolt_resume_token checks the bridge retired registry by pointer value BEFORE any getelementptr/load of the token and its retired branch only traces stage 10 and returns INT_MIN (verifier IR checks). Step 35 delta is the host mode=gc forced-GC interval only (host sha256 b240f70a41e69069dce941e175b57e5a0d3f54889cabac609ec7b397dfc30082, derived by adapt_host35.py from the pristine accepted Step 34 host). (2) GC interval on loop-owner A after proven yield (single is_completed completed=False, registration once, probe_before, genuine suspension, HOST_ACK_RETURN acked=1 outcome=0 claim=0, 3 loop dispatches Pending): HOST_GC_BEGIN proves WaitingForActivation/acked=1/claim=0/resumeCount=0/bridgeReleaseBefore=0/bridgeResultBefore=0/continuationEnter=0/liveRoots=1/rootAllocated=True/sameTaskObject=True for the same handle=1/taskId=1/token/child/parent; 8388608 bytes of unreachable garbage are allocated (HOST_GC_GARBAGE_ALLOCATED, still pending); GC.CollectionCount(0/1/2) and GetTotalMemory(false) are read immediately before HOST_GC_FORCING; exactly one GC.Collect(2, GCCollectionMode.Forced, blocking:true, compacting:true) plus WaitForPendingFinalizers runs; HOST_GC_COLLECT_RETURNED then shows gen2Delta>=1 with gen2After-gen2BeforeCollect==gen2Delta (0→1 in both seeds, also gen0/gen1 delta 1), which is the documented CollectionCount way to determine that a collection actually occurred since the previous read, and the blocking forced form returns when finished — a bare source call or a collection outside the interval cannot satisfy the predicate/verifier checks; in the same returned line the SAME Task object is still WaitingForActivation (sameTaskObject=True against the pre-GC snapshot), the rooted handle is still allocated with liveRoots=1/releaseCount=0, child/parent frames are not done with tokenChildSame=True, tokenDone/outcome/claim/resumeCount and continuationEnter and bridge release/result are all 0 — i.e. the collection completed before any gate, result extraction or cleanup, with completion withheld. HOST_GC_COMPLETE_CONFIRMED (gcCompleted=1) precedes HOST_GC_COMPLETING_GATE; HOST_GC_GATE_COMPLETED may print before or after the pool continuation ENTER (concurrent stdout; causal order is collect < gate-request < ENTER < extract, checked by indices). (3) Same-Task direct resume after the collection: exactly one CLR_CONTINUATION_ENTER on a pool thread (distinct from A, A alive) with the same handle/taskId/token and antecedentStatus=RanToCompletion; CLR_CONTINUATION_IDENTITY binds the antecedent Task object (t.Id equal to the pre-GC snapshot, sameAsGcSnapshot=True); exactly one claimed resume of the SAME frame (CORO_PROBE_AFTER seq=1 with the pre-suspension childframe, claim=1 resume_count=1 origin=1, stage6 once, stage5 once for the ack, stage9 once for the refused live reprobe); TASK_RESULT_EXTRACT result=35 completed_before_extract=True and tokenResult=seed+35 (42/35) with resultExtracts=1 and no fault/cancel extraction; the done event signalled by the actual continuation and the supervisor join exclude a lost wakeup; no manual trampoline probe is the source of the resume. (4) Exactly-once cleanup observed before process exit: frames destroyed once each (destroys=2), HOST_TOKEN_RELEASE first=1 second=0 (bridgeTokenRelease=1), retired resume/ack probes refused with -2147483648 and retired claim unchanged at 1, HOST_RELEASE_PROBE second_ret=0 liveRoots=0 releaseCount=1 state_after_release=Missing — no operation-owned live handles/frames remain and no access goes through the retired token beyond those pointer-value probes; immediate collection of the Task object itself is not claimed (fixture TCS is a lawful other owner). Runs: gc seed7/seed0 exit 0 stderr empty, RESULT=OK mode=gc result=42/35 gcCompleted=1 gcGen2Delta=1. (5) Controls earn no gc credit: sequential Step 32 cancel regression on the same library (mode=cancel); retained Step 31 fault regression (-987654321 kind2/31031, cancel query negative); after-mode success regression on the same cancel executable (42/35 outcomeKind=0, live operations keep the direct CLR-to-native path); retained Step 33 race-success/race-cancel on fixture-race; retained Step 34 late mode (none_retired teardown refusal); fastcompleted result 42 claim=0 zero fault/cancel queries; obtain Task-only bridges 1/0/0/0/0/0. (6) Same-executable receipt: gc_predicate35.py accepts gc traces only under mode=gc (requiring each HOST_GC_* marker once, gen2 CollectionCount strictly increasing inside the interval with same-object pending retention, rooted-handle/frame validity before the gate, causal collect<gate<continuation<extract indices, single same-frame resume and exactly-one cleanup) and sequential/race/late traces only under their own modes, rejecting gc traces under after/cancel/fault/late, non-gc traces under gc and the fastcompleted control (9 accept / 13 reject in logs/regression-gc-summary.log). (7) Body sensitivity: same argv paths/host binary, call body (cancel mode) invocations=1 result=-987654322 outcomeKind=3 cancelFlag=1 vs nocall invocations=0 no BRIDGE_ENTER. (8) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (9) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0; Context7 consulted before the new GC code (GC.CollectionCount returns collections per generation since process start and is documented to determine whether GC occurred since a previous call; Forced blocking Collect returns when the collection is finished, generation 2 blocking waits for/triggering a blocking gen2 collection then returns), codegraph consulted first for C# (production untouched; .pdca prototype not in index). Steps 24–34 artifacts hash-checked unchanged. (10) Preserved DO dev failures before freeze (candidate host/compiler/bridge/IR unchanged by their fixes): runner-note string-concatenation SyntaxError in the runner adaptation, fixed by fix_runner_note35.py before the first runner launch (candidate never ran broken); first verifier pass 232/234 failed only its own first-pass-preservation check (snapshot not yet copied) and the inherited Step-34 late-segment scope check overtaken by the intervening gc block (fixed instrumentation-only by scoping the segment to the late block end, fix_verify35_late_scope.py; first pass preserved in logs/first-failed/); final runner exit 0 failures=[]; final verify 234/234 PASS; compat + task-start-compat PASS backward-compatible confined to .pdca/. The GC itself releases nothing: the token/handle validity is re-observed after the returned collection and cleanup runs only after the resumed result, exactly once.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session %SES%. Independence is driver to verify.
- Frozen candidate pins (sha256):
""".replace("%SES%", SES).replace("%PAIR%", BOUNDARY_PAIR)
    parts=[]
    parts.append("# CHECK packet — Step 35 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 35 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(brief)
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - observation-step35.md — GC-interval protocol and completion observation (CollectionCount rise inside the suspension interval), same-Task/frame retention, direct resume after the collection, exactly-once cleanup before exit, controls, predicate receipt, preserved dev failures (runner-note syntax fix; verifier first pass) and limits/non-claims.
  - logs/run-gc-seed7.log, logs/run-gc-seed0.log — credited gc traces (HOST_ACK_RETURN acked=1 -> 3 pending loop dispatches -> HOST_GC_BEGIN WaitingForActivation liveRoots=1 rootAllocated=True -> GARBAGE_ALLOCATED -> HOST_GC_FORCING -> HOST_GC_COLLECT_RETURNED gen2Delta=1 sameTaskObject=True taskStatusAfterGc=WaitingForActivation childDone=0 continuationEnter=0 -> HOST_GC_COMPLETE_CONFIRMED -> HOST_GC_COMPLETING_GATE -> same-Task RanToCompletion -> CLR_CONTINUATION_ENTER/IDENTITY same token/Task object -> stage1/stage6 claim once -> CORO_PROBE_AFTER same childframe seq=1 -> TASK_RESULT_EXTRACT 35 -> tokenResult=seed+35 -> DESTROY x2 -> TOKEN_RELEASE 1/0 + retired stage10 probes -> HOST_RELEASE_PROBE liveRoots=0 -> RESULT mode=gc claim=1 gcCompleted=1).
  - logs/run-late-seed7.log, logs/run-late-seed0.log — retained Step 34 late regression on the same library (no gc credit).
  - logs/run-cancel-seed7.log, logs/run-cancel-seed0.log — sequential Step 32 cancel regression on the same library (live direct path; no gc credit).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — retained fault regression on the same library (result -987654321, faultKind=2, cancel query negative).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — sequential success regression on the same cancel executable/library (result 42/35, outcomeKind=0, exactly one extraction; live path preserved).
  - logs/run-race-success-seed7.log, logs/run-race-success-seed0.log, logs/run-race-cancel-seed7.log, logs/run-race-cancel-seed10.log — retained Step 33 race regressions on the same library (no gc credit).
  - logs/gc-summary.log — all gc/sequential/late/race/control run rows with exits and RESULT fields.
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault-or-cancel queries; retired probes refused).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/cancel/register/token/claim).
  - logs/regression-*.log + logs/regression-gc-summary.log + gc_predicate35.py — same-executable predicate: gc traces exit 0 only under mode=gc requiring a gen2 CollectionCount rise inside the pending interval + same-object retention + causal collect<gate<continuation<extract order + single same-frame resume + exactly-once cleanup; sequential/race/late traces only under their modes; cross-mode traces (incl. gc on after, after/cancel/fault/late on gc) and fastcompleted exit 1 (9 accept / 13 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-cancel.log, logs/metadata-inspector-race.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/gcawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved first verifier pass (232/234: preservation-snapshot check + inherited late-segment scope overtaken by the gc block; instrumentation-only fix, candidate unchanged).
  - logs/verify-step35.log — 234/234 PASS; logs/compat-step35.log, logs/task-start-compat-step35.log — backward-compatible PASS.
  - do-report-step35.md — DO summary of runs and non-claims.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->"
    assert check_md.rstrip() in text
    assert plan_text.rstrip() in text
    for s in coder_secs+dotnet_secs: assert s.rstrip() in text, s.splitlines()[0]
    for n,d in files.items(): assert d in text, n
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True coder_sections={len(coder_secs)} dotnet_sections={len(dotnet_secs)} pins={len(files)}")
    return 0
if __name__=="__main__": sys.exit(main())
