#!/usr/bin/env python3
"""Assemble Step 33 PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim + PLAN-selected pdca-coder and pdca-dotnet
sections verbatim + boundary PLAN verbatim + cycle brief.
NOT a ready receipt. Holds on pin mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step33"
OUT=STEP+"/check-packet-step33-pending-attestation.md"
HEAD="fd42fd405389a8f172eee8d33a83ee6b0423d242"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step33-boundary.md"
PLAN_SHA="11531d6798c16f67d257a0dcb8424b8a60d3e9835a75f013ea4bacdc3799d4ba"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d46ee7ff7ffe4r0hJJZfKEW3m2")
BOUNDARY_PAIR="d7084fb4aef90e65968128c12c3b8a02ae23a4bc4a96f0b8267faafc23625bc6"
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
    for rel in ["observation-step33.md","do-report-step33.md","run_step33.py","verify_step33.py","collect_compat33.py","race_predicate33.py","open_status33.py","scaffold33.py","adapt_runner33.py","adapt_verify33.py","make_packet33.py","compiler/kolt_race_native.py","bridge/bridge.c","host/Program.cs","host-completed/MigrationCompletedHost.csproj","host-fault/FaultHost.csproj","host-cancel/CancelHost.csproj","host-race/RaceHost.csproj","fixture-completed/Reader.cs","fixture-completed/InteropProbe.csproj","fixture-pending/Reader.cs","fixture-pending/InteropProbe.csproj","fixture-fault/Reader.cs","fixture-fault/InteropProbe.csproj","fixture-cancel/Reader.cs","fixture-cancel/InteropProbe.csproj","fixture-race/Reader.cs","fixture-race/InteropProbe.csproj","inspector/Program.cs","inspector/Step33Inspector.csproj"]:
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

- Packet kind: Step 33 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD fd42fd405389a8f172eee8d33a83ee6b0423d242.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 33): .pdca/issue-104-105/rv1/step33/.
- Counters (from status): N=33, r=1, n=1/3; contract rv1. Step 32 closed N=32/r=1/n=1/3 @fd42fd405389a8f172eee8d33a83ee6b0423d242 preserved (accepted only the sequential ack->cancel ordering: same Task Pending->Canceled after proven yield acknowledgement with the cancellation request alone not credited, one terminal native canceled code 32031, no managed exception through C ABI, DT_TEXTREL confirmed non-blocking; the sequential ordering does not prove concurrent safety and presence of claim point/registries in sources does not substitute a race check; #105 whole NOT accepted, campaign not done); outgoing Step 32 writer ses_d46fd8b54ffeaTfnY80z6zRxF6 idle/manual, no live handles. Step 33 opened by fresh sole writer %SES% against primary-attested boundary pair sha256 %PAIR% (cmp exit 0, 1415100/1415100). Defect history for Step 33: none (no prior CHECK/fix/recurrence); campaign history preserved (accepted sequential Step 32 cancel, Step 31 fault, Step 30 ordered handoff, Step 29 A->B control, Step 28 pending, Step 27 completed, Step 26 Task-only and #104 artifacts preserved).
- Form/scope: pdca-incremental campaign, Step 33 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). Controlled success/cancellation race for exactly one same pending CLR Task after confirmed yield (105-CANCEL-RACE-1..3): two controlled runs in which success and cancellation genuinely overlap in time after confirmed yield on distinct OS threads, one success-win and one cancel-win; a sequential second call beginning after termination does not count; Task/token/frame/TIDs and confirmed yield correlated to the single synchronized claim and exactly one resume of the same generated frame; native terminal outcome is the success value (seed + same Task result) or pure canceled distinct from fault, with no second outcome/re-entry/lost wakeup; resources valid to last use with exactly-once cleanup and no concurrent destroy/retired access within the tested scenarios; accepted sequential Step 32 cancel and earlier task/fault/migration/success paths preserved; no claim of general registry race safety, ABA, late teardown/GC stress, timings/mixed prototype; direct trampoline without libuv wakeup, dedicated waiting thread for the await, Kolt scheduler, synchronous wait or polling, loop-affine work stays on the loop owner. Full #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-CANCEL-RACE-1..3, from 105-M2/105-D2/105-E2/105-P2..4/105-D1..2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Compiler `compiler/kolt_race_native.py` sha256 0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232 is byte-identical to the accepted Step 32 compiler (hash-checked unchanged); bridge unchanged; the generated resume segment still branches canceled -> faulted -> success with exactly one cmpxchg claim point in pre-lowering and lowered IR. Step 33 delta is fixture/host race orchestration only. (2) Race protocol: fixture-race Reader (same ReadAsync(): Task<int> declaration) adds ArmRace gates and an Interlocked race sequence; RaceCompletePending(35) (TrySetResult) and RaceCancelPending() (CTS.Cancel -> synchronous TrySetCanceled callback) each print RACE_ATTEMPT_ENTER with seq/taskId/managed/OS tid on their own dedicated thread. In race-success the cancel callback prints RACE_CANCEL_CALLBACK_ENTER and blocks inside Cancel() before TrySetCanceled until the success thread (which waited for that flag) has won with TrySetResult; in race-cancel the success thread blocks inside RaceCompletePending before TrySetResult until the cancel thread (which waited for success ENTER) has won with TrySetCanceled. Attempt intervals therefore overlap deterministically: both ENTER seqs precede the winner TRY_RETURN seq and the loser TRY_RETURN follows it — a sequential second call beginning after termination fails this seq predicate. DO does NOT claim simultaneous execution of both CAS instructions inside the TCS (no hook exists there); TrySet* first-wins semantics (Context7) make exactly one attempt win. (3) Host ordering on loop-owner A: pending observation (single is_completed completed=False), continuation registration, probe_before on A, genuine suspension; yield ack proven FIRST (stage11/stage5 -> HOST_ACK_RETURN acked=1 outcome=0 claim=0), 3 loop dispatches while Pending with bridgeRelease=0, HOST_RACE_REQUESTING taskStatusBefore=WaitingForActivation acked=1 bridgeReleaseBefore=0 intendedWinner=success|cancel; two dedicated threads race-success-thread/race-cancel-thread enter attempts (distinct OS tids, distinct from A and from each other, matching RESULT raceSuccessOsTid/raceCancelOsTid), HOST_RACE_JOINED/HOST_RACE_GATE_DONE with exactly one ret=1 one ret=0 and terminal task status of the winner; continuation antecedentStatus equals the winner on the same handle/taskId/token, single claim origin=1, probe_after same frame/token, winner extraction (TASK_RESULT_EXTRACT result=35 exactly once with seed+35 in race-success; TASK_CANCEL_EXTRACT status=Canceled cancelCode=32031 exactly once with no result/fault extraction in race-cancel), first and only handle release strictly after the winner extract, trampoline returns the native outcome normally, live reprobe refused stage 9, destroys/token-release/handle-release exactly once, retired probes refused INT_MIN. Runs: race-success seed7/seed0 (result 42/35) and race-cancel seed7/seed10 (result -987654322) all exit 0 with stderr empty. (4) Controls earn no race credit: sequential Step 32 cancel regression on the same library via CancelHost mode=cancel (no race events); fault regression via FaultHost (-987654321 kind2/31031, cancel query negative); after-mode success regression on the same cancel executable (42/35 outcomeKind=0); fastcompleted result 42 claim=0 zero fault/cancel queries; obtain Task-only bridges 1/0/0/0/0/0. (5) Same-executable receipt: race_predicate33.py accepts race traces only under their race modes and sequential traces only under their sequential modes, rejecting cross-mode traces and the fastcompleted control (5 accept / 8 reject in logs/regression-race-summary.log), with race acceptance additionally requiring both ENTER seqs before the winner TRY_RETURN seq on distinct OS tids. (6) Body sensitivity: same argv paths/host binary, call body (cancel mode) invocations=1 result=-987654322 outcomeKind=3 cancelFlag=1 vs nocall invocations=0 no BRIDGE_ENTER. (7) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (8) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0; Context7 consulted before new APIs (TrySetResult/TrySetCanceled return false on an already-final task so first completion wins; Cancel does not return until callbacks complete and callbacks run synchronously on the calling thread), codegraph consulted first for C# (production untouched; .pdca prototype not in index). Steps 24-32 artifacts hash-checked unchanged. (9) First runner pass exit 0 failures=[] (no preserved runner failure); first verifier pass 166/167 failed only its own first-pass-preservation check (snapshot not yet copied; candidate unchanged), preserved in logs/first-failed/; final verify 167/167 PASS; compat + task-start-compat PASS backward-compatible confined to .pdca/. Race attempts release nothing themselves; cleanup after the outcome is the same exactly-once host sequence on loop owner A as in Steps 30-32, with no concurrent destroy/retired access in the tested scenarios.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session %SES%. Independence is driver to verify.
- Frozen candidate pins (sha256):
""".replace("%SES%", SES).replace("%PAIR%", BOUNDARY_PAIR)
    parts=[]
    parts.append("# CHECK packet — Step 33 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 33 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(brief)
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - observation-step33.md — race protocol (fixture gates inside the losing attempt, attempt-interval overlap by Interlocked seq/TIDs, explicit non-claim of simultaneous TCS CAS), ack-before-race ordering, winner/loser TrySet returns, single-claim exactly-one-resume outcome binding, retention-before-release lifetime, controls, predicate receipt, preserved first verifier pass, limits/non-claims.
  - logs/run-race-success-seed7.log, logs/run-race-success-seed0.log — success-win race traces (HOST_RACE_REQUESTING intendedWinner=success, both RACE_ATTEMPT_ENTER seqs < winner TRY_RETURN seq=7, cancel callback blocked then tryOk=False, continuation antecedentStatus=RanToCompletion, TASK_RESULT_EXTRACT result=35, result=seed+35, outcomeKind=0).
  - logs/run-race-cancel-seed7.log, logs/run-race-cancel-seed10.log — cancel-win race traces (intendedWinner=cancel, both ENTER seqs < winner TRY_RETURN seq=5, success attempt blocked then tryOk=False, antecedentStatus=Canceled, TASK_CANCEL_EXTRACT -> 32031, result=-987654322 outcomeKind=3 cancelFlag=1, no result/fault extraction).
  - logs/run-cancel-seed7.log, logs/run-cancel-seed0.log — sequential Step 32 cancel regression on the same library (no race events; no race credit).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — retained fault regression on the same library (result -987654321, faultKind=2, cancel query negative).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — sequential success regression on the same cancel executable/library (result 42/35, outcomeKind=0, exactly one extraction).
  - logs/race-summary.log — all race/sequential/control run rows with exits and RESULT fields.
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault-or-cancel queries; retired probes refused).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/cancel/register/token/claim).
  - logs/regression-*.log + logs/regression-race-summary.log + race_predicate33.py — same-executable predicate: race traces exit 0 only under their race modes, sequential traces only under their sequential modes, cross-mode traces and the fastcompleted control exit 1; race acceptance additionally requires the ENTER-before-winner-TRY_RETURN seq overlap on distinct OS tids.
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-cancel.log, logs/metadata-inspector-race.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/raceawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved first verifier pass (166/167, preservation-check only; candidate unchanged; first runner pass exit 0).
  - logs/verify-step33.log — 167/167 PASS; logs/compat-step33.log, logs/task-start-compat-step33.log — backward-compatible PASS.
  - do-report-step33.md — DO summary of runs and non-claims.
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
