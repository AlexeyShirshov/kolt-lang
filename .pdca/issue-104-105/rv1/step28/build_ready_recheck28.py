#!/usr/bin/env python3
"""Assemble Step 28 READY recheck receipt from exact sources after primary
attestation of the freeze checkpoint pair. Includes: literal primary
attestation verbatim (supplied by driver) + complete check.md verbatim +
PLAN-selected pdca-coder/pdca-dotnet sections verbatim (exact headings) +
boundary PLAN verbatim + unchanged complete #104/#105 scout originals
verbatim + cycle brief. Packaging only: verifies pair hashes/sizes/cmp,
plan hash, frozen packet pins (parsed from the pending packet and
re-verified against disk), original hashes, pending-packet end marker
and freeze log BEFORE writing; holds on any mismatch. Runs no product
build/test and no reruns. Does not modify status/counters/candidate.
Static suspension capability and runtime pending behavior are kept
as separate claims in the brief."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
DOTNET="/home/alex/.agents/skills/pdca-dotnet/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step28"
OUT=STEP+"/check-receipt-step28-recheck-ready.md"
HEAD="69ac3dd47789e5d2e92dfcd783ee03547cb8465c"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step28-boundary.md"
PLAN_SHA="15e16afd20b5737fa9c71a73e0fbca6a19919af92c60c192da2a6eda5a7c546a"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PAIR_SHA="b0770302ca3a0b357a53d6ee368ff22b7e8557aab4e604717d4eda7e2928b1f0"
PAIR_SIZE=1144762
FREEZELOG=WT+"/.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-round1-step28.log"
FREEZELOG_SHA="9f576ede15666ea880088ae19b219672407991cdf45d4bd6afc5da94a5f8a246"
PACKET="check-packet-step28-pending-attestation.md"
PACKET_SHA="d2ded1ccd928df041a9f207dd68e3e10f197f104816cd463d0fdd97468d125d6"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d4745dc82ffepUc9HpVyMiTQq8")
ATTESTATION="""PRIMARY ATTESTATION — step-28 evidence-round-1 checkpoint pair (N=28/r=1/n=1/3; candidate and counters unchanged), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: b0770302ca3a0b357a53d6ee368ff22b7e8557aab4e604717d4eda7e2928b1f0 (identical on both copies, primary-computed)
- cmp exit 0; sizes 1144762/1144762; mtimes 2026-12-27 23:32:23 +0500 / 23:32:27 +0500.
- Git: ahead 2 (steps 26–27 local commits, not pushed); only status file modified-uncommitted; no step-28 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to b0770302…eda7e2928b1f0, superseding 163f8b82… pair.

Proceed with recheck of step 28 (evidence round): source reconciliation shows that between yield confirmation and gate opening the unchanged host only polls Task/token state and does NOT process queued work — so a rerun of the frozen candidate cannot produce loop-dispatch evidence; confirming the loop-progress requirement would need a host change, whose route (new attempt within this revision vs separate step/recorded limitation) is for CHECK to determine. Confirmed so far: real suspension, direct resume of the same frame via trampoline from the CLR continuation, result 42, repeated resume rejected; A→B migration remains NOT credited. No commit before acceptance; no push/PR without fresh approval."""
REFS={
 ".pdca/issue-104-105/rv1/check-receipt-step1-ready.md":"e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
 ".pdca/issue-104-105/rv1/scout-issue-104.md":"182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
 ".pdca/issue-104-105/rv1/scout-issue-105.md":"9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
}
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
    cmp_rc=subprocess.run(["cmp",STATUS,EXTERNAL],cwd=WT,capture_output=True,text=True).returncode
    if head!=HEAD: errs.append(f"HEAD {head}")
    if br!="experiment/104-105-native-async": errs.append(f"branch {br}")
    if top!=WT: errs.append(f"top {top}")
    if cmp_rc!=0: errs.append(f"cmp exit {cmp_rc}")
    if sha(STATUS)!=PAIR_SHA: errs.append(f"status sha {sha(STATUS)}")
    if sha(EXTERNAL)!=PAIR_SHA: errs.append(f"external sha {sha(EXTERNAL)}")
    if os.path.getsize(STATUS)!=PAIR_SIZE or os.path.getsize(EXTERNAL)!=PAIR_SIZE: errs.append("pair sizes")
    if sha(PLAN)!=PLAN_SHA: errs.append("plan sha")
    for rel,h in REFS.items():
        p=os.path.join(WT,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"ref {rel}")
    pkt_path=os.path.join(STEP,PACKET)
    if not os.path.exists(pkt_path) or sha(pkt_path)!=PACKET_SHA: errs.append("pending packet sha")
    pkt_text=open(pkt_path,encoding="utf-8").read() if os.path.exists(pkt_path) else ""
    pkt_lines=pkt_text.splitlines()
    if not pkt_lines or pkt_lines[-1]!="<!-- end CHECK handoff -->": errs.append("pending packet end marker")
    pins=dict(re.findall(r"^  - (\S+) sha256=([0-9a-f]{64})$", pkt_text, re.M))
    if len(pins)<140: errs.append(f"packet pins parsed {len(pins)} < 140")
    for rel,h in pins.items():
        p=os.path.join(STEP,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"frozen pin {rel} got {sha(p) if os.path.exists(p) else 'missing'}")
    for rel,h in [("observation-step28.md","a3f3541d0d6e5bd51dda6fed23d18810aa5d96ddf8a64f046ba15d7c11a422ce"),
                  ("do-report-step28.md","3bc08fa09acb5d408884350dec7b76548815f1a94ac55e322d42b88d81eab866"),
                  ("compiler/kolt_pending_native.py","eec333fcf239a250906c2f16b07d4668e9d403669426ed55871b04b45e7f3387"),
                  ("logs/verify-step28.log","96cfcbdabdf2bf596e68c747fbbf79716108478818faeccb464e2ecf11bae506"),
                  ("check-report-step28-r1.md","0e255fccaad13117889a134b80a342df926177a8b21c7e7094ab80917ab3d30f"),
                  ("step28-pending-loop-dispatch-round1.md","dfb828f8a3274a693198436a9577ac188812bf723248e0fd42b66e64b27dca37")]:
        disk_h = sha(os.path.join(STEP,rel)) if os.path.exists(os.path.join(STEP,rel)) else None
        if rel in pins:
            if pins.get(rel)!=h: errs.append(f"hard pin {rel} in packet")
        elif disk_h!=h:
            errs.append(f"hard pin {rel} on disk (round-1 file, not in packet)")
    if sha(FREEZELOG)!=FREEZELOG_SHA: errs.append("freeze log sha")
    if PAIR_SHA not in open(FREEZELOG,encoding="utf-8").read(): errs.append("freeze log pair sha absent")
    if os.path.exists(OUT): errs.append("ready receipt already exists (hold, do not overwrite)")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md"),encoding="utf-8").read()
    plan_text=open(PLAN,encoding="utf-8").read()
    scout104=open(WT+"/.pdca/issue-104-105/rv1/scout-issue-104.md",encoding="utf-8").read()
    scout105=open(WT+"/.pdca/issue-104-105/rv1/scout-issue-105.md",encoding="utf-8").read()
    coder_secs=[extract(CODER,h) for h in CODER_HEADINGS]
    dotnet_secs=[extract(DOTNET,h) for h in DOTNET_HEADINGS]
    files=dict(pins)
    for rel in ["build_packet28.py","make_packet28.py","verify_packet28.py","make_ready28.py","build_ready_receipt28.py","freeze_status28.py","copy_checkpoint_freeze28.py","check-report-step28-r1.md","step28-pending-loop-dispatch-round1.md","round1_status28.py","copy_checkpoint_round1_28.py","make_recheck28.py","build_ready_recheck28.py"]:
        files[rel]=sha(os.path.join(STEP,rel))
    parts=[]
    parts.append("# CHECK receipt — Step 28 READY RECHECK (round-1 pair attested by primary)\n")
    parts.append("READY for independent RECHECK: the round-1 checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); packaging verified pair/original/frozen-packet-pin hashes before assembling this receipt (mismatch would hold packaging). Prior CHECK r1 (not accepted, evidence-only) and the round-1 investigation are included by exact reference/hash for CHECK to judge the route. Counters N=28/r=1/n=1/3 from status. Packaging only: candidate, status and counters unchanged, no reruns, no tests, no corrective work.\n")
    parts.append("\n## Primary attestation — round-1 pair (literal, supplied by driver)\n\n")
    parts.append(ATTESTATION.rstrip()+"\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay contract: pdca-coder selected sections (verbatim, exact headings)\n\n")
    for s in coder_secs: parts.append(s+"\n")
    parts.append("\n## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)\n\n")
    for s in dotnet_secs: parts.append(s+"\n")
    parts.append("\n## PLAN Step 28 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Original #104 (complete, unchanged verbatim: scout-issue-104.md sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487)\n\n")
    parts.append(scout104.rstrip()+"\n")
    parts.append("\n## Original #105 (complete, unchanged verbatim: scout-issue-105.md sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54)\n\n")
    parts.append(scout105.rstrip()+"\n")
    parts.append("""
## Governing originals by exact reference (unchanged)

- TASK / CAMPAIGN RULES / REPORT BACK and source reconciliation: `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` sha256 `e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198` (complete persisted artefact; Step 1 §0 proves scout bodies byte-identical to REST API bodies).
- User task verbatim: «pdca 104 105 автономно автокомит от релизной ветки 2» (exact source in top-level status record).
- Governing clause verbatim: "Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics."
""")
    parts.append("\n## Cycle brief\n\n")
    parts.append(f"""mode: candidate

- Receipt kind: Step 28 candidate freeze, READY RECHECK after evidence-only round 1 (round-1 pair attested above; pending packet `check-packet-step28-pending-attestation.md` sha256 {PACKET_SHA} preserved unchanged in place, its last line is the end marker `<!-- end CHECK handoff -->`; every candidate pin below was parsed from that packet and re-verified against disk at packaging time; prior CHECK r1 and round-1 files are pinned by exact hash below and in the file list).
- Prior CHECK (to judge, not to re-derive silently): `check-report-step28-r1.md` sha256 0e255fccaad13117889a134b80a342df926177a8b21c7e7094ab80917ab3d30f (CHECK session ses_d473c3ed5ffed37RVyXbXnDzwj, verdict `not accepted` at N=28/r=1/n=1/3): 105-PENDING-2 met, 105-PENDING-3 met, 105-PENDING-4 met; 105-PENDING-1 `unverified` solely because the three LOOP_PROGRESS entries show only host Task/token state checks, not event-loop work processing while the same Task is pending (`logs/run-pending-001.log:17–46`); no product defect confirmed; route CHECK→DO evidence-only round 1, action `step28-pending-loop-dispatch`. NOTE: the prior ready receipt `check-receipt-step28-ready.md` (sha256 96463e5da282e7a9a4a0b8b59a1a1f55d4dafbcb5d5bc9cbe691830dfa9723eb) is the superseded first-CHECK transport for that r1; this recheck receipt supersedes it for the recheck round (candidate unchanged).
- Round-1 evidence-only finding (for CHECK to judge the route): `step28-pending-loop-dispatch-round1.md` sha256 dfb828f8a3274a693198436a9577ac188812bf723248e0fd42b66e64b27dca37 — read-only investigation of the unchanged frozen candidate (host Program.cs sha256 802231121e53895a03f95fdffc9570e1948124b5325d7e2a049c046cc9dc7b0e; libpendingawait.so 067dc548bc1fccda7804700a0cc9f79618ba013761a3e681ef68550a4e5dae8e; host exe e11ac5a7e7eb2e1cd69cc3228a42191995a7e0ac4df8880c774adc2fa2193dc2; run-pending-001.log 0b2f04408c74294d115ec25ba4b323d4247a106e8521ff08ff1c0cb325902a0a) establishes: (a) in the frozen host's only pending mode, between HOST_YIELD_ACK (Program.cs:442–444) and Reader.CompletePending (Program.cs:459) the loop-owner thread executes only the LOOP_PROGRESS diagnostic cycle (Program.cs:445–454: QueryState + print + Expect); (b) no Queue/Timer/SynchronizationContext/Post/Send/Run/Dispatch mechanism exists in the frozen host or bridge (the only wait is _doneEvent.Wait after the gate, Program.cs:465); (c) preserved traces therefore contain only Task/token checks in that window — a rerun of the frozen candidate cannot produce loop-dispatch evidence; (d) permitted routes considered and rejected with reasons: existing host modes (no dispatch), a separate probe host on the same library (substitutes the host — forbidden under evidence-only), external LD_PRELOAD/debugger/signal instrumentation (work would be enacted by the shim/debugger inside a foreign syscall, not by the candidate's loop — not honest candidate evidence), and repeats with external pause/backpressure (the frozen code has no window waiting on an external event). Exact conclusion of round 1: producing the requested trace requires a substantive change to the frozen host (a required-deliverable change: a pending mode processing real work unrelated to resume delivery on the loop-owner thread between yield acknowledgement and gate opening); evidence-only work therefore stopped with recorded limits, no substitute host, no product work, no reruns, candidate/counters unchanged. Whether confirming the loop-progress requirement needs a new attempt within this revision, a separate step, or a recorded limitation is for CHECK to determine (per primary attestation); DO takes no verdict on the route.
- Criteria sources: boundary PLAN inline above (105-PENDING-1..4 for this step, from 105-T / 105-P1..4 / 105-D1 / part 105-D2 / 105-E1 / 105-E2). Full originals #104/#105 inline above; ALL other 105-T/P/M/E/D/S requirements stay preserved unchanged (mandatory same-coroutine A→B migration with OS TIDs inside the same coroutine while A is live, early/inline completion, races, failure/cancellation, measurements, mixed synchronous prototype, both handoff orderings as CLR-completion claims) — this slice receipt neither narrows nor credits them, and is NOT a whole-goal CHECK. The Step-15 native-hook handoff boundary stays distinct: no test-hook outcome publication is used or credited here; completion is delivered by the real CLR Task.
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD {HEAD}.
- Status path: .pdca/status/issue-104-105.md (sha256 {PAIR_SHA}, == external copy, cmp exit 0 — round-1 pair attested above). Status/candidate/counters preserved by this packaging; no new tests/commit/remote/publication.
- Evidence root (Step 28): .pdca/issue-104-105/rv1/step28/.
- Form/scope: pdca-incremental campaign issue-104-105, Step 28 only; overlay pdca-dotnet inheriting pdca-coder (selected sections above). ONE successful pending await from actual Kolt source: a generated native coroutine awaits a real pending `Task<int>` from `Reader.ReadAsync()`, registers a continuation, genuinely suspends and returns control to the loop without synchronous wait or polling; completion is held until confirmed yield and observable loop progress while the Task is still pending; a managed Task continuation calls a native C ABI trampoline with an opaque operation token directly, and the same generated coroutine resumes exactly once after yield acknowledgement — no libuv wakeup, no dedicated waiting thread, no Kolt scheduler (an existing CLR worker is allowed; loop-affine operations stay on the loop-owner thread). The continuation of the same frame uses the pre-suspension `seed=7` value and the actual Task result `35`; the native caller receives one terminal result `42`. The Task is held by an opaque rooted handle; frame and token stay valid to last use; resources are released exactly once with no concurrent resume/destroy. Mandatory A→B migration is NOT credited by this step. The production parser/binder and stage-0 `koltc` are expressly not the required route; no production/frontend/backend/stdlib/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- DO claims to judge — STATIC capability (source/IR-derived, judged separately from runtime): (1) Compiler `compiler/kolt_pending_native.py` sha256 eec333fcf239a250906c2f16b07d4668e9d403669426ed55871b04b45e7f3387 is a general parser/emitter for the documented multi-function subset plus pending lowering; capability is inferred as in Step 27 (`readValue` directAwait=true/canSuspend=true; `caller` directAwait=false/canSuspend=true propagated; Task-only `obtainTask` canSuspend=false; no `suspend` marker in the canonical source and `suspend fun` rejected). Documented subset limits of this step: at most one await per function, the await is its only suspend point, and propagated suspension is supported only as a whole-return tail call in a single host-entry function — other shapes are rejected exit 1 (probes u-two-awaits, u-suspending-call).
- DO claims to judge — metadata binding: (2) A Reader.ReadAsync() call is emitted only with a metadata descriptor resolving the exact declaration. Inspector (System.Reflection.Metadata, metadata-only) over completed, pending and preserved Step 24 assemblies: resolved identity equal in all three — public static, 0 generic params, return TypeRef `Task`1` in `System.Threading.Tasks`, 1 generic arg `System.Int32`; completed raw blob `00001512390108` byte-identical to Step 24, pending blob differs only in the assembly-local coded TypeRef row byte (row 15 `0x3d` vs 14 `0x39`). Descriptor `build/metadata-descriptor.json` built from the completed assembly.
- DO claims to judge — generated coroutine IR + trampoline: (3) Pre-lowering IR `build/pendingawait.ll` sha256 5eedcf9827bfbc1a6a40b8d1812deec449b9aafd9014ae200996f513f22ee4d6 (8358 B): `@readValue.coro`/`@caller.coro` are real LLVM coroutine ramps (`coroutine.presplit`; coro.id/alloc/begin/save/suspend/done/resume/destroy/free/end — the accepted Step 9 pattern). Child pending branch: read_async -> single is_completed query -> `kolt_clr_task_register_continuation(handle, token)` -> `coro.suspend` -> return frame handle; completed branch keeps the Step-27 fast path (extract/release/add/store token result/final suspend). Resume segment: result_i32 -> release -> `add i32 %seed, %v` -> store token+16 -> final suspend. Parent ramp calls the child ramp with the same token, suspends itself when the child is not done, and on resume republishes the token result and marks token done. Exported plain-C-ABI trampoline `@kolt_resume_token(i8*) -> i32`: trace stage 1, claim guard on token+24 (0->1), `coro.resume(child)`, trace stage 2, `coro.resume(parent)` when present, trace stage 3, returns token result; a second entry sees claim!=0 and is refused at stage 9 without resuming. Lowering by the pinned LLVM 14 legacy coroutine passes (`opt --enable-new-pm=0 -coro-early -coro-split -coro-elide -coro-cleanup`; new-PM pass names are unknown to this opt — probe preserved in logs/probe-opt28.log) + verify pre/post exit 0; lowered IR `build/pendingawait-lowered.ll` sha256 6659556a413324ee26bc00d2f26b9f5adb026f313e8b46787966b553606acd86 contains outlined `.resume/.destroy/.cleanup` for both frames; seed is spilled to child-frame slot 4 before suspend and reloaded in the resume segment (`%seed.reload`, `add`). `llc -O0 -mtriple=x86_64-pc-linux-gnu` exit 0 (link warning DT_TEXTREL from the lowered resumers table, exit 0, recorded in link log); `libpendingawait.so` sha256 067dc548bc1fccda7804700a0cc9f79618ba013761a3e681ef68550a4e5dae8e exports caller/ramps/trampoline/helpers/obtainTask; bridge `bridge/bridge.c` only forwards registered callbacks plus token/trace ops (no Kolt body logic, no CLR call, no libuv).
- DO claims to judge — RUNTIME pending execution (the core slice): (4) Five pending-fixture runs (seed 7 x3, seed 0, seed 10; logs/run-pending-001..003.log + seed0/seed10, each exit 0, order machine-verified): the task is created INSIDE the generated call (invocations 0 before/after callback registration, 1 inside) already `completed=False status=WaitingForActivation sameAsLast=True`; exactly ONE is_completed query (no polling); `CONTINUATION_REGISTERED` with `antecedentCompleted=False` (registration on the still-pending task, from the generated pending branch, before suspend); both ramps return handles with coro.done=0 (`HOST_AFTER_YIELD_RETURN`, `HOST_YIELD_OBSERVED parentDone=0 … childDone=0`) — a genuine suspension returning control to the loop with NO synchronous wait (no `.Result` read while pending can occur on this path — the adapter refuses it, and the trace contains no TASK_RESULT line before the gate) and NO polling. (5) Outcome held until confirmed yield (105-PENDING-1, as far as the frozen candidate goes): after the yield return, the loop-owner thread records `HOST_YIELD_ACK` and THREE `LOOP_PROGRESS` iterations, each `taskState=Pending tokenDone=0 claim=0 continuationEnter=0`; only then does the host call `Reader.CompletePending(35)` (ret=1). The token publishes result/done only in trampoline traces stage 2/3. Prior CHECK r1 found this window to contain only Task/token checks, not event-loop work processing; round-1 (above) reconciles the frozen source: the host contains no dispatch mechanism in this window at all. (6) Direct resume, exactly once (105-PENDING-2): the registered CLR continuation (`Task.ContinueWith`, `ExecuteSynchronously`, `TaskScheduler.Default`) enters on an existing CLR worker thread (recorded thread/OS-TID, consistent between CLR_CONTINUATION_ENTER and HOST_RESUME_OBSERVED) and DIRECTLY calls the exported native `@kolt_resume_token` with the opaque token pointer: RESUME_TRACE stage 1 (claim 0) -> child resume executes `TASK_RESULT_EXTRACT result=35` on the same handle/taskId (adapter re-checks completed_before_extract=True before the single `.Result` read) -> generated release ret=1 -> stage 2 (result=42, child_done=1) -> parent resume -> stage 3 (done=1) -> `CLR_CONTINUATION_AFTER_TRAMPOLINE trampoline_result=42`. Child/parent frame pointers in the traces are exactly the handles returned at yield (same frames). Exactly once: claim=1, continuationEnter=1; the deliberate trampoline reprobe after done is refused (stage 9, claim stays 1, no repeated result/release bridge calls, no re-entry). No libuv wakeup, no dedicated waiting thread and no Kolt scheduler participate in delivery — completion comes from the fixture TCS gate through the CLR Task; the host's single ManualResetEventSlim wait after gate completion is outcome observation, not resume delivery. Loop-affine operations (yield ack, loop progress, gate completion, both destroys, token release) run on the loop-owner OS thread in every run (verifier checks). The continuation running on a CLR worker thread is recorded evidence only: the mandatory A→B migration property (OS TIDs inside the same coroutine with A live) is explicitly NOT credited by this step. (7) Data flow (105-PENDING-3): seed is the runtime host argument (7->42 x3, 0->35, 10->45); the value computed before await is spilled into the child frame and reloaded in the resume segment, which adds it to the same Task's actual result 35 in native code; the native caller receives the single terminal token/trampoline result. (8) Lifetime (105-PENDING-4): strong `GCHandle` Normal roots the task from creation through registration/suspend to extraction in the resume segment (liveRoots=1); generated release exactly once there (host probe second_ret=0, state Missing); both frames destroyed exactly once via the exported `@kolt_coro_destroy` by the loop thread AFTER observed done of both frames and after the continuation completed (signaled outcome wait) — no concurrent resume/destroy in any trace, repeats guarded without native calls; token released exactly once by the bridge (1 then 0), after the destroys; frame/token valid to last use.
- DO claims to judge — controls: (9) Fastcompleted control on the SAME module (logs/run-fastcompleted-001.log): completed fixture -> done immediately, bridgeRegister=0, claim=0, continuationEnter=0, no RESUME_TRACE, result 42, destroys/token-release exactly once (the Step-27 fast path preserved inside the pending artifact). (10) Obtain control in the same module (logs/run-obtain-001.log, pending fixture): bridges read/isCompleted/result/release/register/tokenCreate = 1/0/0/0/0/0, handle to the still-pending task, Pending after return and after forced GC, release 1 then 0. (11) Same-path sensitivity (identical argv/input/output paths, signatures, bridge and the same pending-host binary; only the readValue body differs): call body runs the full pending route with invocations=1/result=42; const body (`return seed + 35` / `return 0`) gives invocations=0/bridgeRead=0/result=42 with no BRIDGE_ENTER, no coro in IR and all-false capability. Recorded caveat: the host MODE differs (pending vs nocall) because the caller ABI differs (coro handle vs plain i32), so this is a body-sensitivity control, not a single-variable runtime control; execution conclusions rest on the main traces and lowered IR. (12) Preserved integer slice through the new compiler: (7,5)/(0,0) = 19/-7 (v1) and 51/11 (v2); Step 24/25/26/27 compilers, observations, fixtures and samples hash-checked unchanged. (13) Refusals/binding: ten probes exit 1 `unsupported` with no output (suspend modifier, task-as-Int, await on non-task, unknown call, await in return expression, Reader.OtherAsync, two awaits in one function, suspension-capable call inside a direct-await function, missing metadata descriptor, tampered descriptor). (14) Verify 124/124 PASS (logs/verify-step28.log sha256 96cfcbdabdf2bf596e68c747fbbf79716108478818faeccb464e2ecf11bae506; first pass 122/124 preserved — verifier-only defects, candidate unchanged; probe-opt/smoke/first-runner failures preserved in logs/); compat + task-start PASS, backward-compatible (delta confined to .pdca/).
- Counters: Cycle N=28, Plan revision r=1, Attempt n=1/3, contract rv1 (evidence root rv1/step28/). Step 27 closed N=27/r=1/n=1/3 @{HEAD} preserved (fast-path slice only accepted, static capability judged separately from runtime, pending explicitly refused not suspended in that artifact, #105 whole NOT accepted, campaign not done); outgoing Step 27 writer ses_d47576f4cffeF5IoT97Waa0QDs idle/manual, no live handles. Step 28 opened by fresh sole writer {SES} against the primary-attested boundary pair sha256 9ba9e49f63781e64e1108588f5efccb8596f823f28eebe681b4b9be7a155c008. CHECK r1 not accepted (evidence-only) at the same counters; round 1 spent no attempt and changed no counters.
- Defect history: none confirmed for Step 28 (CHECK r1 finding 105-PENDING-1 loop-dispatch is an evidence gap, `unverified`, not a confirmed product defect; round-1 investigation recorded on the unchanged candidate). Campaign defect history preserved in status.
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/fetch/provisioning/remote/tracking/publication; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session {SES}. CHECK independence is the driver's to verify from trusted run metadata.
- Frozen candidate (Step 28 pending slice, unchanged since freeze; pins parsed from the pending packet and re-verified at packaging, plus prior-CHECK/round-1 files and post-packet bookkeeping scripts):
""")
    for n,h in files.items(): parts.append(f"  - {n} sha256={h}\n")
    parts.append("""- Evidence pointers (full logs under evidence root, not summaries):
  - check-report-step28-r1.md — prior CHECK r1 verbatim (not accepted; 105-PENDING-1 unverified loop-dispatch, 105-PENDING-2..4 met, no product defect confirmed; route CHECK→DO evidence-only round 1).
  - step28-pending-loop-dispatch-round1.md — round-1 read-only investigation on the unchanged candidate: frozen host window lines, absence of any dispatch mechanism, trace identity limits, considered routes (existing modes / probe host / external instrumentation / repeats) with rejection reasons, and the exact stop conclusion (a rerun cannot produce loop-dispatch evidence; a host change would be required-deliverable work outside evidence-only).
  - observation-step28.md — route, fixture/metadata binding, capability + pre/lowered coroutine IR with seed spill, ordered pending traces (register/suspend/yield-ack/loop-progress/gate/continuation/trampoline stages/reprobe), lifetime/destroy, fastcompleted/obtain/sensitivity controls, integer slice, refusals, preserved first failures, pinned toolchain/recipe, limits/non-claims.
  - logs/pending-summary.log + logs/run-pending-001..003.log, logs/run-pending-seed0.log, logs/run-pending-seed10.log — canonical ordered traces (pending at yield, outcome held through 3 loop-progress events, exactly one direct trampoline resume of the same frames, 42/35/45); logs/run-fastcompleted-001.log — completed fast path same module; logs/run-obtain-001.log — Task-only control.
  - logs/run-sens-call.log, logs/run-sens-nocall.log, logs/sensitivity-summary.log, sensitivity/preserved/{call,nocall}/ — same-path body control with preserved artifacts incl. capability JSONs.
  - logs/metadata-inspector-completed.log, logs/metadata-inspector-pending.log, logs/metadata-inspector-step24.log, logs/metadata-blob-compare.log, build/metadata-descriptor.json, build/pendingawait-capability.json — exact resolved CLR declaration on three assemblies + inferred capability.
  - logs/compile-*.log, logs/opt-verify-*-pre.log, logs/opt-lower-*.log, logs/opt-verify-*-lowered.log, logs/llc-*.log, logs/nm-*.log, logs/nm-lib-*.log, logs/objdump-*.log, logs/link-*.log — argv/exit/stdout/stderr per stage; logs/unsupported-summary.log — 10 rejections.
  - logs/env-*-version.log, logs/env-tool-identity.log, logs/artifact-manifest.log — pinned tool versions/hashes (LLVM 14.0.0 absolute paths with recorded LD_LIBRARY_PATH, dotnet SDK 10.0.401, gcc 11.4.0), Step 24/25/26/27 preservation pins, artifact provenance.
  - logs/probe-opt28.log, logs/first-smoke-failed.log, logs/first-runner-failed/, logs/verify-step28-first-failed.log — preserved first failures (new-PM opt names, host build errors, runner marker/mode/path/pin defects, verifier defects).
  - logs/verify-step28.log — 124/124 PASS independent recomputation from logs/artifacts; logs/compat-step28.log and logs/task-start-compat-step28.log — backward-compatible PASS vs HEAD and cumulative vs a35bd10c.
  - ../logs/external-checkpoint-copy-freeze-step28.log — original freeze cp/cmp exits 0, both sha256 163f8b82…ac5b74c83d9db99, sizes 1135804/1135804; ../logs/external-checkpoint-copy-round1-step28.log — round-1 cp/cmp exits 0, both sha256 b0770302…eda7e2928b1f0, sizes 1144762/1144762; round-1 pair attested above (literal).
  - do-report-step28.md — DO summary of runs, exits and non-claims.
- Known limits (judge transparently): isolated prototype route only, not the production parser/binder or stage-0 `koltc` (plan expressly allows DO to choose the route and the interop boundary); experimental subset forms (`task.await()` as whole val initializer, `OpaqueTask`, token layout, capability JSON) are documented prototype syntax, not a language claim, and the documented subset admits one await per function and one propagated tail-call parent; exactly one controlled ordering is proven — the fixture gate holds completion until after registration, suspension and yield acknowledgement, so early/inline completion (including completion racing the register/suspend window, where a continuation could in principle enter before the suspend point) is NOT checked and NOT claimed; races of completion/cancellation/release/destroy, failure and cancellation paths, GC stress/concurrency, and measurements are NOT asserted; the continuation thread differing from the loop thread in the runs is recorded observation only — mandatory A→B migration is NOT credited; token/bridge registry and host handling cover one token/handle cycle per process; the trampoline reprobe in the host is a diagnostic claim-guard probe after done, not a delivery mechanism; the link step recorded a DT_TEXTREL warning (exit 0) from the lowered coroutine resumers table. Round-1 limit (the recheck question): the frozen host polls Task/token state between yield acknowledgement and gate opening and processes no queued work there; producing loop-dispatch evidence would require changing that host (required-deliverable work), whose route CHECK is to determine — no such change is included in this frozen candidate.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->"
    assert check_md.rstrip() in text, "check.md incomplete"
    assert plan_text.rstrip() in text, "plan incomplete"
    assert ATTESTATION.rstrip() in text, "attestation missing"
    assert scout104.rstrip() in text, "scout104 incomplete"
    assert scout105.rstrip() in text, "scout105 incomplete"
    for s in coder_secs+dotnet_secs: assert s.rstrip() in text, s.splitlines()[0]
    assert PAIR_SHA in text and "105-PENDING-1" in text and "seed=7" in text
    for n,d in files.items(): assert d in text, n
    for rel,d in REFS.items(): assert d in text, rel
    open(OUT,"w",encoding="utf-8").write(text)
    disk=open(OUT,encoding="utf-8").read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True coder_sections={len(coder_secs)} dotnet_sections={len(dotnet_secs)} pins={len(files)}")
    return 0
if __name__=="__main__": sys.exit(main())
