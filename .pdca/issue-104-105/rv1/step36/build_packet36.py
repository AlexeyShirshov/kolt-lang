#!/usr/bin/env python3
"""Assemble Step 36 PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim + PLAN-selected pdca-coder and pdca-dotnet
sections verbatim + boundary PLAN verbatim + cycle brief.
NOT a ready receipt. Holds on pin mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step36"
OUT=STEP+"/check-packet-step36-pending-attestation.md"
HEAD="1bfac8f95ab788ebdbb5db333193346bb4626e38"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step36-boundary.md"
PLAN_SHA="96e7f92c9bbe82d9cede5ad4886cf39bb11854d8f28702b4559df9ef9d8ab891"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d46c42e5affeWyKXm1lz4mKQpO")
BOUNDARY_PAIR="3aa671de1ee05a9963d1737bfacdfc90b2433c0aaf1d9c36bcfdc4ba477b7e15"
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
    for rel in ["observation-step36.md","do-report-step36.md","run_step36.py","verify_step36.py","collect_compat36.py","own_predicate36.py","open_status36.py","scaffold36.py","adapt_runner36.py","adapt_verify36.py","adapt_compat36.py","fix_predicate36.py","collect_hashes36.py","adapt_packet36.py","build_packet36.py","compiler/kolt_own_native.py","bridge/bridge.c","host/Program.cs","host-completed/MigrationCompletedHost.csproj","host-fault/FaultHost.csproj","host-cancel/CancelHost.csproj","host-race/RaceHost.csproj","fixture-completed/Reader.cs","fixture-completed/InteropProbe.csproj","fixture-pending/Reader.cs","fixture-pending/InteropProbe.csproj","fixture-fault/Reader.cs","fixture-fault/InteropProbe.csproj","fixture-cancel/Reader.cs","fixture-cancel/InteropProbe.csproj","fixture-race/Reader.cs","fixture-race/InteropProbe.csproj","inspector/Program.cs","inspector/Step36Inspector.csproj"]:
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

- Packet kind: Step 36 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 1bfac8f95ab788ebdbb5db333193346bb4626e38.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 36): .pdca/issue-104-105/rv1/step36/.
- Counters (from status): N=36, r=1, n=1/3; contract rv1. Step 35 closed N=35/r=1/n=1/3 @1bfac8f95ab788ebdbb5db333193346bb4626e38 preserved (accepted only yield -> forced GC at pending Task -> completion -> one resume -> cleanup; Step 34 verified callback after completed teardown; neither acceptance proves callback/teardown overlap safety and a claim in generated IR alone does not protect the whole frame/handle lifecycle; #105 whole NOT accepted, campaign not done); outgoing Step 35 writer ses_d46d1682affeptD1X9QSwIEGIr idle/manual, no live handles. Step 36 opened by fresh sole writer %SES% against primary-attested boundary pair sha256 %PAIR% (cmp exit 0, 1598491/1598491; superseding 262a53ed pair). Defect history for Step 36: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iterations at n=1 before freeze are recorded in observation §6 and logs/first-failed/ (runner attempt 1 predicate-own receipts failed on wait-seq semantics and the shared HOST_LATE_OUTCOME_WAIT print, fixed instrumentation-only by fix_predicate36.py with runtime traces preserved in logs/first-failed/runner1/; runner attempt 2 taskId=-1 joined-print, traces in logs/first-failed/runner2/, fixed print source; verifier first pass 292/293 failed only its own preservation check, snapshot preserved; candidate protocol unchanged by instrumentation fixes except the two recorded print/predicate corrections, each followed by a full runner rerun); campaign history preserved (accepted gc Step 35, late Step 34, race Step 33, sequential cancel Step 32, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts unchanged).
- Form/scope: pdca-incremental campaign, Step 36 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). Safe resolution of competition between the real registered CLR continuation and a teardown request for one suspended generated Kolt coroutine after confirmed yield (105-TEARDOWN-RACE-1..3), both winning orders with genuinely overlapping attempts bound to the same Task/token/frame: callback-wins gives exactly one direct resume of the same frame with the correct result while teardown waits and does not destroy the in-use frame; teardown-wins closes the resume right first and the same actual CLR continuation is then safely refused before freed-state access with no resume, second outcome or repeat destroy; unified synchronized ownership/claim across callback and teardown in the tested paths, resources valid through last use, exactly-once cleanup, loop-affine work on the loop owner. Credited only for these two deterministic cases: no claim for general registry safety, ABA/token-pointer reuse, GC overlap, migration, concurrent completions of independent operations, error/timing measurements or a mixed synchronous prototype, and no claim of simultaneous internal CAS execution (decisions are serialized by the bridge mutex, which is the protocol). Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-TEARDOWN-RACE-1 from 105-P4/105-M2/105-D2; 105-TEARDOWN-RACE-2 from 105-M2/105-E2/105-D1..2; 105-TEARDOWN-RACE-3 from 105-P3..4/105-E2/105-D2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Unified ownership gate: bridge `bridge/bridge.c` sha256 b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490 adds pointer-value control records (OPEN=0/RESUME_HELD=1/TEARDOWN_CLOSED=2/RESUME_DONE=3) under one recursive mutex plus condition variable; try_resume/refused_trace/state never dereference the token (verifier bodies contain no -> and decide from registries); close returns won=1/held=2/done=3/already-closed=0/unknown=-1; wait sleeps on cond while HELD; generated release on the claimed finish.exit path does HELD->DONE+broadcast and the refused stage-9 block does not release. Compiler `compiler/kolt_own_native.py` sha256 7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d: @kolt_resume_token FIRST calls @kolt_clr_token_ownership_try_resume before any getelementptr/load (verifier asserts this and that the is_retired call is absent from resume_token); teardown-closed block (stage 12) only traces and returns INT_MIN; unknown/retired block (stage 10) only traces and returns INT_MIN; single cmpxchg claim point and cancel/fault/success resume branches retained (one cmpxchg in pre-lowering and lowered IR). Host `host/Program.cs` sha256 1a3722641b6abee57d82dbdf1191d6e1c7782435bf031d225fe68ca50c6a5ba7 (derived from pristine accepted Step 35 host): own-resume/own-teardown modes, teardown attempt thread, deterministic gates inside the attempts (inside-frame hold in OnIsCanceled for own-resume; before-trampoline hold in the actual continuation for own-teardown), loop-affine destroys only on owner A. The ack entry remains retired-first and runs before both attempts; ack-vs-teardown racing is not claimed. (2) Common binding both scenarios: single is_completed completed=False, registration once, probe_before on A, genuine suspension, HOST_ACK_RETURN acked=1 outcome=0 claim=0, 3 loop dispatches Pending; HOST_OWN_BEGIN binds same handle=1/taskId=1/token/child/parent/Task-object with WaitingForActivation, ownershipState=0, liveRoots=1, continuationEnter=0, bridge release/result 0; teardown attempt thread ENTERS (OWN_TEARDOWN_ATTEMPT_ENTER, distinct OS tid) before A completes the SAME Task; exactly one actual CLR_CONTINUATION_ENTER on a distinct pool tid (A alive) with antecedentStatus=RanToCompletion and CLR_CONTINUATION_IDENTITY antecedentTaskObjectId equal to the HOST_OWN_BEGIN snapshot (not a manual trampoline probe). Overlap is of attempt intervals with gate decisions serialized by the mutex: predicate/verifier require both ENTERs before the winner decision returns and the loser attempt to finish only afterwards (bridge seq + stdout indices), rejecting a sequential second attempt. (3) Callback-wins (own-resume seed7/seed0, exit 0, result 42/35): OWNERSHIP_RESUME_ACQUIRED seq=1 OPEN->HELD on the continuation tid; resume segment stage1/stage6, CORO_PROBE_AFTER seq=1 same childframe, TASK_CANCEL_QUERY then OWN_RESUME_INSIDE_ENTER ownershipState=1 (frame executing under HELD) held inside the attempt; teardown close then gets OWNERSHIP_TEARDOWN_HELD seq=2 ret=2 and OWNERSHIP_TEARDOWN_WAIT_ENTER seq=3 on the teardown tid while the resume is in flight; only after teardown-waiting is signalled does the resume segment proceed (TASK_RESULT_EXTRACT result=35, tokenResult=seed+35, generated handle release, stage2/stage3, OWNERSHIP_RESUME_RELEASED seq=4 HELD->DONE broadcast); teardown wait returns (WAIT_RETURNED waited=1, carries entry seq 3), attempt returns closeRet=2, A joins it (HOST_OWN_TEARDOWN_JOINED closeRet=2 ownershipState=3) BEFORE any destroy; exactly one claimed resume (claim=1 resume_count=1 origin=1), then generic exactly-once cleanup on A (destroys=2, tokenRelease 1/0, retired probes INT_MIN claim unchanged 1, liveRoots=0 before exit). No teardown-won/stage12/destroy-by-teardown events occur. (4) Teardown-wins (own-teardown seed7/seed0, exit 0, result=none_closed): actual continuation enters and holds before the trampoline (OWN_CALLBACK_ATTEMPT_ENTER beforeTrampoline=True, continuationEnter=1); teardown close wins OWNERSHIP_TEARDOWN_WON seq=1 OPEN->CLOSED ret=1 on its tid; loop owner A observes won, destroys child/parent exactly once on A, tokenRelease first=1 (retired snapshot claim=0 separated in bridge registry, then free) and handleRelease first=1 (liveRoots=0), HOST_OWN_TEARDOWN_COMPLETE ownershipState=2, and only then releases the continuation; it calls the trampoline and is refused by the gate from separate pointer-value control records (OWNERSHIP_RESUME_REFUSED_CLOSED seq=2 > won seq, stage=12 trace, INT_MIN) before any token-field access — no stage1/6/9/10, no probe_after, no result/fault/cancel extraction and no generated bridge release/result/fault/cancel calls, no second terminal outcome, no repeat destroy/release (second probes 0, destroys stay 2, retired claim 0/0, ownershipState persists 2 after free, observed before exit). (5) Controls earn no own credit: retained gc Step 35 (gen2 rise inside interval), late Step 34 (stage10 none_retired), sequential cancel Step 32, fault Step 31, after success 42/35, race Step 33 both modes — all on the same library with the ownership-first trampoline; fastcompleted claim=0; obtain Task-only. (6) Same-executable receipt: own_predicate36.py sha256 161580379a9b44883d91cfe9f50c6948b86fc16af95b916abedc31050f4e3986 accepts each own mode only under its own name with seq/index overlap, same-object identity, distinct attempt TIDs, winner-specific gate/refusal events and exactly-once cleanup, and sequential/race/late/gc traces only under their modes, rejecting all cross-mode own traces and the fastcompleted control (13 accept / 21 reject in logs/regression-own-summary.log sha256 ba16424897bed1692cba4b19fa9059f72e2a5da18ebdef38e28407380fd2f88e). (7) Body sensitivity: same argv paths/host binary, call body (cancel mode) invocations=1 result=-987654322 outcomeKind=3 cancelFlag=1 vs nocall invocations=0 no BRIDGE_ENTER. (8) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (9) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0; no new .NET API beyond those already used by the accepted host code was introduced (no separate Context7 query required), codegraph consulted first for production C# symbols (production untouched; .pdca prototype not in index, facts verified by reading/compiler). Steps 24-35 artifacts hash-checked unchanged. (10) Preserved DO dev failures before freeze: runner attempt 1 exit 1 only on own predicate receipts (wait-seq semantics; shared HOST_LATE_OUTCOME_WAIT print) with all runtime runs passing — snapshots logs/first-failed/runner1/, fix_predicate36.py instrumentation/print-only, full rerun; runner attempt 2 exit 0 with taskId=-1 in the joined print — traces logs/first-failed/runner2/, print fixed from snapshot, full rerun; verifier first pass 292/293 failed only its own preservation check — snapshot logs/first-failed/verify-step36-firstpass.log sha256 6ac0bca5244e9f7d7c7c5b3a1c9aee10f5afc25f316e5ef41025481b5ea4e894, candidate unchanged; final runner exit 0 failures=[], final verify 293/293 PASS (logs/verify-step36.log sha256 c652fea2ce0d2c623d8b526569ac7c59ff54e7162aee55e467cd0abb10a28733), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session %SES%. Independence is driver to verify.
- Frozen candidate pins (sha256):
""".replace("%SES%", SES).replace("%PAIR%", BOUNDARY_PAIR)
    parts=[]
    parts.append("# CHECK packet — Step 36 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 36 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(brief)
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - observation-step36.md — ownership protocol (bridge gate + generated entry + host attempts), both winning orders with overlap/seq evidence, exactly-once lifetimes, controls/predicate, preserved dev failures (runner attempts 1-2, verifier first pass) and explicit non-claims (general registry safety, ABA, GC overlap, migration, concurrent independent completions, internal-CAS simultaneity, ack race, measurements/mixed).
  - logs/run-own-resume-seed7.log, logs/run-own-resume-seed0.log — credited callback-wins traces (HOST_ACK_RETURN -> HOST_OWN_BEGIN ownershipState=0 -> OWN_TEARDOWN_ATTEMPT_ENTER distinct tid -> gate -> CLR_CONTINUATION_ENTER same token/Task object -> OWNERSHIP_RESUME_ACQUIRED seq=1 -> stage6 claim once + CORO_PROBE_AFTER same frame -> OWN_RESUME_INSIDE_ENTER state=1 -> OWNERSHIP_TEARDOWN_HELD seq=2 ret=2 + WAIT_ENTER seq=3 same teardown tid -> INSIDE_RELEASED -> TASK_RESULT_EXTRACT 35 -> tokenResult=seed+35 -> OWNERSHIP_RESUME_RELEASED seq=4 -> WAIT_RETURNED -> HOST_OWN_TEARDOWN_JOINED closeRet=2 state=3 before HOST_DESTROY -> destroys x2 -> TOKEN_RELEASE 1/0 + retired stage10 -> RESULT mode=own-resume claim=1 ownTeardownRet=2).
  - logs/run-own-teardown-seed7.log, logs/run-own-teardown-seed0.log — credited teardown-wins traces (OWN_TEARDOWN_ATTEMPT_ENTER -> gate -> CLR_CONTINUATION_ENTER/IDENTITY same Task object -> OWN_CALLBACK_ATTEMPT_ENTER beforeTrampoline=True -> OWNERSHIP_TEARDOWN_WON seq=1 CLOSED -> HOST_OWN_DESTROY_CHILD/PARENT x1 on A -> HOST_OWN_TOKEN_RELEASE/HANDLE_RELEASE first=1 -> HOST_OWN_TEARDOWN_COMPLETE state=2 -> OWN_CALLBACK_ATTEMPT_RELEASED -> OWNERSHIP_RESUME_REFUSED_CLOSED seq=2 + stage12 -> RESULT mode=own-teardown result=none_closed claim=0 ownershipState=2; no probe_after/extracts/generated release).
  - logs/run-gc-seed7.log, logs/run-gc-seed0.log — retained Step 35 gc regression on the same library (no own credit).
  - logs/run-late-seed7.log, logs/run-late-seed0.log — retained Step 34 late regression on the same library (stage10 ordered refusal; no own credit).
  - logs/run-cancel-seed7.log, logs/run-cancel-seed0.log — sequential Step 32 cancel regression on the same library (no own credit).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — retained fault regression on the same library (result -987654321, faultKind=2, cancel query negative).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — sequential success regression on the same cancel executable/library (result 42/35, outcomeKind=0, exactly one extraction; live path preserved).
  - logs/run-race-success-seed7.log, logs/run-race-success-seed0.log, logs/run-race-cancel-seed7.log, logs/run-race-cancel-seed10.log — retained Step 33 race regressions on the same library (no own credit).
  - logs/own-summary.log — all own/gc/sequential/late/race/control run rows with exits and RESULT fields.
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault-or-cancel queries; retired probes refused).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/cancel/register/token/claim).
  - logs/regression-*.log + logs/regression-own-summary.log + own_predicate36.py — same-executable predicate: own traces exit 0 only under their own modes requiring attempt-overlap seq/index evidence + same Task/token/frame/TID binding + exactly-one winner + exactly-once cleanup; sequential/race/late/gc traces only under their modes; all cross-mode own traces and fastcompleted exit 1 (13 accept / 21 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-cancel.log, logs/metadata-inspector-race.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/ownawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved runner attempt 1 (predicate receipts only), runner attempt 2 traces (joined taskId print), and verifier first pass (292/293 preservation check only); instrumentation/print-only fixes, candidate protocol unchanged as recorded in observation §6.
  - logs/verify-step36.log — 293/293 PASS; logs/compat-step36.log, logs/task-start-compat-step36.log — backward-compatible PASS.
  - do-report-step36.md — DO summary of runs and non-claims.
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
