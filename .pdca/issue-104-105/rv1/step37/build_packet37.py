#!/usr/bin/env python3
"""Assemble Step 37 PENDING-attestation CHECK packet from exact sources:
complete check.md verbatim + PLAN-selected pdca-coder and pdca-dotnet
sections verbatim + boundary PLAN verbatim + cycle brief.
NOT a ready receipt. Holds on pin mismatch."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step37"
OUT=STEP+"/check-packet-step37-pending-attestation.md"
HEAD="5a43431cae97dc75780af9811b8f491644aee68b"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step37-boundary.md"
PLAN_SHA="de345bcbd3bae7eab3722917d614eb71815fcdc29bdcf7a183d70271a2ce75b2"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d46b0cd5cffePXPyCwh60lsI1q")
BOUNDARY_PAIR="85db056f873947f8e7bdc3a417c3de7838e10eaa38c09e21d251b3e1f4662a10"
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
    for rel in ["observation-step37.md","do-report-step37.md","run_step37.py","verify_step37.py","collect_compat37.py","multi_predicate37.py","open_status37.py","scaffold37.py","adapt_packet37.py","build_packet37.py","compiler/kolt_multi_native.py","bridge/bridge.c","host/Program.cs","host-completed/MigrationCompletedHost.csproj","host-fault/FaultHost.csproj","host-cancel/CancelHost.csproj","host-race/RaceHost.csproj","host-multi/MultiHost.csproj","fixture-completed/Reader.cs","fixture-completed/InteropProbe.csproj","fixture-pending/Reader.cs","fixture-pending/InteropProbe.csproj","fixture-fault/Reader.cs","fixture-fault/InteropProbe.csproj","fixture-cancel/Reader.cs","fixture-cancel/InteropProbe.csproj","fixture-race/Reader.cs","fixture-race/InteropProbe.csproj","fixture-multi/Reader.cs","fixture-multi/InteropProbe.csproj","inspector/Program.cs","inspector/Step37Inspector.csproj"]:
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

- Packet kind: Step 37 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD 5a43431cae97dc75780af9811b8f491644aee68b.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 37): .pdca/issue-104-105/rv1/step37/.
- Counters (from status): N=37, r=1, n=1/3; contract rv1. Step 36 closed N=36/r=1/n=1/3 @5a43431cae97dc75780af9811b8f491644aee68b preserved (accepted only two managed callback-vs-teardown orders for one operation after confirmed yield with overlapping attempts, plus ownership-record lifetime evidence without candidate change; neither proves multiple simultaneous operations or general registry safety; 105-TEARDOWN-RACE-1..3 met, #105 whole NOT accepted, campaign not done); outgoing Step 36 writer ses_d46c42e5affeWyKXm1lz4mKQpO idle/manual, no live handles. Step 37 opened by fresh sole writer %SES% against primary-attested boundary pair sha256 %PAIR% (cmp exit 0, 1666142/1666142; superseding f3f51c35 pair). Defect history for Step 37: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iterations at n=1 before freeze are recorded in observation §5 and logs/first-failed/ (shell redirect miss before logs/ existed, candidate not run, rerun after mkdir; pre-run predicate-smoke anchor fixes, instrumentation only; verifier first pass 314/316 failed its preservation check and the host-gc-source-order anchor, snapshot preserved in logs/first-failed/verify-step37-firstpass.log, verifier anchor fixed, candidate unchanged); campaign history preserved (accepted teardown-race Step 36, gc Step 35, late Step 34, race Step 33, sequential cancel Step 32, fault Step 31, ordered handoff Step 30, migration Step 29, pending Step 28, completed Step 27, Task-only Step 26 and #104 artifacts unchanged).
- Form/scope: pdca-incremental campaign, Step 37 only, overlay pdca-dotnet inheriting pdca-coder (selected sections above). Two genuinely generated Kolt coroutines simultaneously pending on two distinct real CLR Task<int>s after acknowledged yields in one shared-adapter process, with overlapping delivery attempts for both successful completions across distinct OS threads (serialization inside a protected section acceptable), each Task -> opaque token -> frame -> single synchronized claim -> exactly one resume -> native result delivered exclusively to its own operation with distinguishable seeds/results so a swap is detectable; each operation retains its rooted handle/frame through last use, cleanup once with no interference, no repeated resume/destroy or use of a retired token, no lost wakeup; loop-affine work only on the loop owner; direct CLR continuation -> C ABI trampoline with no libuv wakeup/polling/synchronous wait/dedicated waiting thread/Kolt scheduler for delivery. Credited only for the two verified successful completions: no claim for simultaneous internal CAS execution for Task sources (ownership decisions are serialized by the bridge mutex, which is the protocol; overlapping attempt intervals, including both continuations simultaneously inside the protected section, are the credited overlap), migration proof from participant TIDs, general registry safety beyond the tested paths, ABA/token-pointer reuse, GC overlap, measurements or a mixed synchronous prototype. Full original #105 remains open. No production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline above (105-MULTI-COMPLETE-1 from 105-P1..2/105-E2; 105-MULTI-COMPLETE-2 from 105-T/105-P3/105-E2/105-D1..2; 105-MULTI-COMPLETE-3 from 105-P3..4/105-E2). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Candidate identity: compiler `compiler/kolt_multi_native.py` sha256 7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d byte-identical to accepted Step 36 (ownership-first @kolt_resume_token, single cmpxchg claim point, cancel/fault/success branches retained; one cmpxchg in pre-lowering sha256 541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b and lowered sha256 617ea8c7d214e7840c7956b3ab4f2260672fc5909151dc2cf2aa078f4718f544 IR); bridge `bridge/bridge.c` sha256 b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490 byte-identical to accepted Step 36 (pointer-value ownership control records under one recursive mutex+cond; refusal paths never dereference the token); host `host/Program.cs` sha256 00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0 derived from the pristine accepted Step 36 host with the multi branch added; new fixture `fixture-multi/Reader.cs` sha256 1d890039ba700e380a27a20cc18d24a61361aa9114a1168b2ee151534d095841 (same ReadAsync declaration, distinct pending Task per invocation slot, CompleteSlot control surface, no .Result). (2) Both-live binding: two caller() calls on loop owner A yield two distinct handles/tokens/child+parent frames bound by tokenParent/tokenChild per operation; single is_completed completed=False per operation, registration once per operation (registrations=2), probe_before per token on A (tid=A, seq=1), genuine suspension of both (WaitingForActivation, claim/result/outcome/acked=0), liveRoots=2; both yields acknowledged (HOST_MULTI_ACK1/2 acked=1 outcome=0 claim=0) before 3 loop dispatches observed Pending for BOTH operations (claim=0/0, continuationEnter=0); HOST_MULTI_BEGIN_COMPLETIONS binds both acknowledged live operations (liveRoots=2) before any gate; only then A completes slot0=111 and slot1=222 (each ret=1). Task objects are distinct real CLR Task<int> objects in invocation order (TaskAt(0/1) same-object, taskIds 1/2). (3) Overlap: each actual CLR continuation enters MULTI_ATTEMPT_ENTER (beforeTrampoline=True) on a distinct pool OS tid (neither is A), acquires ONLY its own token ownership (OWNERSHIP_RESUME_ACQUIRED seq=1 and seq=2 in some order, state OPEN->RESUME_HELD), and holds inside its own resumed frame (MULTI_RESUME_INSIDE_ENTER ownershipState=1): the first arrival observes bothInsideSignaled=True only after the second has entered, the second is held until the first trampoline returns (firstDoneSignaled=True). Predicate/runner/verifier require the second acquire AND the second inside-enter strictly before the first TASK_RESULT_EXTRACT and the first MULTI_ATTEMPT_RETURN, and the second acquire strictly before the first ownership release — a sequential second delivery fails. Decisions are serialized by the bridge mutex; simultaneous internal CAS is NOT claimed. (4) Per-operation delivery (105-MULTI-COMPLETE-2): op1 extracts only its own Task value 111 and returns seed1+111; op2 extracts only 222 and returns seed2+222 (seed7: 118/1122; seed0: 111/1115), each with claim=1 resume_count=1 origin=1 exactly once, CORO_PROBE_AFTER seq=1 on its continuation tid with the same childframe as its probe_before, antecedentSameObject=True against its own Task snapshot, ownershipState DONE=3 after its generated release; live reprobe of each token returns only its own result with claim guard refusing a second resume (stage9 x2). Swapped results (1122/118) would fail predicate and verifier. Completion order is not fixed (seed7: op2 acquired seq=1, op1 was inside-first and finished first). (5) Lifetime/cleanup (105-MULTI-COMPLETE-3): each generated segment releases only its own rooted handle exactly once (allocRoots=2, releaseCount=2, second releases 0/0, liveRoots=0 before exit); loop owner A destroys child+parent of each operation exactly once (destroys=4, all on A), op1 cleanup first with op2 result/claim/frame snapshot unchanged afterwards, then op2 cleanup; tokenRelease exactly 1/0 per token (bridgeTokenRelease=2); retired probes of both tokens refused INT_MIN (resume+ack, stage10 x4) with retired claim snapshots 1/1 unchanged; no concurrent resume/destroy and no use of a retired token. (6) Controls earn no multi credit: retained own-resume/own-teardown Step 36, gc Step 35, late Step 34, sequential cancel Step 32, fault Step 31, after success 42/35, race Step 33 both modes — all on the same libmultiawait.so; fastcompleted claim=0; obtain Task-only. (7) Same-executable receipt: multi_predicate37.py sha256 0c59d52bb93ebeebd7f4a3d0bd0ff792b586695793518dcf70d51a46a2cb2b6f accepts multi traces only under mode=multi with seq/index overlap, per-operation Task/token/frame/TID binding, own extract/return values, exactly-once cleanup and no-interference snapshot, and sequential/race/late/gc/own traces only under their modes, rejecting all cross-mode multi traces and the fastcompleted control (15 accept / 28 reject in logs/regression-multi-summary.log sha256 d1d18a91375393f181c9e30564f19226cfddaeab7adee208d89fbfc33ffe94a7). (8) Body sensitivity: same argv paths/host binary, call body (cancel mode) invocations=1 result=-987654322 outcomeKind=3 cancelFlag=1 vs nocall invocations=0 no BRIDGE_ENTER. (9) Integer slice (7,5)/(0,0)=19/-7 v1 and 51/11 v2; 10 unsupported/binding probes exit 1 no output. (10) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no new .NET API beyond those already used by the accepted host code was introduced (no separate Context7 query required), codegraph consulted first for production C# symbols (production untouched; .pdca prototype not in index, facts verified by reading/compiler). Steps 24-36 artifacts hash-checked unchanged (runner pins + verifier §1, including Step 36 compiler/bridge/host/fixture pins). (11) Preserved DO dev failures before freeze: shell redirect miss (logs/ absent, candidate not run; rerun exit 0); pre-run predicate-smoke anchor fixes (HOST_MULTI_BEGIN prefix match, destroys REFUSED filter; instrumentation only, before the formal runner); verifier first pass 314/316 failed only preservation + host-gc-source-order anchor (multi LOOP_DISPATCH_EXECUTED found before the single-op ack in a global find; verifier search anchored after ackResult, candidate unchanged) — snapshot logs/first-failed/verify-step37-firstpass.log sha256 5a109ce37420700141a85a81b34ab52ccd4112ebcb4b019756c4f49fc1d4cb73; final runner exit 0 failures=[], final verify 316/316 PASS (logs/verify-step37.log sha256 85f86e3b176e47616823720f1df8dfaaf4604dd06a4c4089ff57c1efd35e6b88), compat + task-start-compat PASS backward-compatible confined to .pdca/.
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session %SES%. Independence is driver to verify.
- Frozen candidate pins (sha256):
""".replace("%SES%", SES).replace("%PAIR%", BOUNDARY_PAIR)
    parts=[]
    parts.append("# CHECK packet — Step 37 PENDING primary attestation (NOT a ready receipt)\n")
    parts.append("PENDING: freeze status write and external checkpoint copy happen after this packet in the same DO dispatch; the attested pair is returned to the driver and NO ready receipt is issued before primary attestation. Candidate/check content below is frozen as pinned by sha256.\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 37 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append(brief)
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (full logs under evidence root):
  - observation-step37.md — multi-operation protocol (both yields/acks, in-frame overlap hold, per-op binding, exactly-once cleanup, controls/predicate, preserved dev failures and explicit non-claims: simultaneous internal CAS, general registry safety, ABA, GC overlap, TID-migration, measurements/mixed).
  - logs/run-multi-seed7.log, logs/run-multi-seed0.log — credited multi traces (HOST_MULTI_YIELD1/2 distinct tokens/frames -> HOST_MULTI_ACK1/2 acked=1 -> 3x LOOP_PROGRESS both Pending claim=0 -> HOST_MULTI_BEGIN_COMPLETIONS liveRoots=2 -> HOST_MULTI_GATE1 slot0=111 + GATE2 slot1=222 ret=1 -> MULTI_ATTEMPT_ENTERx2 distinct pool tids -> OWNERSHIP_RESUME_ACQUIRED seq=1,2 own tokens -> MULTI_RESUME_INSIDE_ENTERx2 ownershipState=1 both before first extract/return -> first extract own value (111 or 222) -> MULTI_ATTEMPT_RETURN own result -> second extract/return own result -> HOST_MULTI_OP1/2_OBSERVED tokenResult own claim=1 resume_count=1 antecedentSameObject=True -> reprobe stage9 own results -> cleanup op1 (op2 snapshot unchanged) -> cleanup op2 -> retired INT_MIN probes -> RESULT mode=multi result1/result2 claim=1/1 destroys=4).
  - logs/run-own-resume-seed7.log, logs/run-own-resume-seed0.log, logs/run-own-teardown-seed7.log, logs/run-own-teardown-seed0.log — retained Step 36 regressions on the same library (no multi credit).
  - logs/run-gc-seed7.log, logs/run-gc-seed0.log — retained Step 35 gc regression on the same library (no multi credit).
  - logs/run-late-seed7.log, logs/run-late-seed0.log — retained Step 34 late regression on the same library (stage10 ordered refusal; no multi credit).
  - logs/run-cancel-seed7.log, logs/run-cancel-seed0.log — sequential Step 32 cancel regression on the same library (no multi credit).
  - logs/run-faultreg-seed7.log, logs/run-faultreg-seed0.log — retained fault regression on the same library (result -987654321, faultKind=2, cancel query negative).
  - logs/run-after-seed7.log, logs/run-after-seed0.log — sequential success regression on the same cancel executable/library (result 42/35, outcomeKind=0, exactly one extraction; live path preserved).
  - logs/run-race-success-seed7.log, logs/run-race-success-seed0.log, logs/run-race-cancel-seed7.log, logs/run-race-cancel-seed10.log — retained Step 33 race regressions on the same library (no multi credit).
  - logs/multi-summary.log — all multi/own/gc/sequential/late/race/control run rows with exits and RESULT fields.
  - logs/run-fastcompleted-001.log — completed fast path same module (no register/claim/probes/fault-or-cancel queries; retired probes refused).
  - logs/run-obtain-001.log — Task-only control in same module (no query/extract/fault/cancel/register/token/claim).
  - logs/regression-*.log + logs/regression-multi-summary.log + multi_predicate37.py — same-executable predicate: multi traces exit 0 only under mode=multi requiring attempt-overlap seq/index evidence + per-op Task/token/frame/TID binding + own results + exactly-once cleanup/no-interference; sequential/race/late/gc/own traces only under their modes; all cross-mode multi traces and fastcompleted exit 1 (15 accept / 28 reject).
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/ — same-path body control + capability contrast.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-fault.log, logs/metadata-inspector-cancel.log, logs/metadata-inspector-race.log, logs/metadata-inspector-multi.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/multiawait-capability.json — exact resolved CLR declaration + inferred capability.
  - logs/compile-*.log, opt-verify-*-pre.log, opt-lower-*.log, opt-verify-*-lowered.log, llc-*.log, nm-*.log, objdump-*.log, link-*.log — argv/exit per stage; logs/unsupported-summary.log + logs/int-summary.log — 10 rejections + integer slice.
  - logs/first-failed/ — preserved verifier first pass (314/316: preservation check + host-gc-source-order verifier anchor; anchor fixed in verifier only, candidate unchanged).
  - logs/verify-step37.log — 316/316 PASS; logs/compat-step37.log, logs/task-start-compat-step37.log — backward-compatible PASS.
  - do-report-step37.md — DO summary of runs and non-claims.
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
