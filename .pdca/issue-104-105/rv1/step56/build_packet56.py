#!/usr/bin/env python3
"""Assemble Step 56 do-report + CHECK packet (PENDING attestation):
candidate identity with hashes, evidence index, full check.md + coder/dotnet
overlays + frozen PLAN verbatim. Packet end marker last line. Read-back verified."""
import hashlib, os
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S56 = WT + "/.pdca/issue-104-105/rv1/step56"
OUT = S56 + "/check-packet-step56-pending-attestation.md"
DO = S56 + "/do-report-step56.md"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
def rd(p):
    return open(p, encoding="utf-8").read()
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step56-boundary.md"
assert sha(PLAN) == "af9b28f3738f6e2977394e96e03bd198f5953f8134674acf7e1900844fcbce4a"
SES = os.environ.get("OPENCODE_SESSION_ID", "")

do_report = f"""# DO report — Step 56 (candidate FROZEN pending primary attestation)

Sole writer: {SES}, N=56/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: `.pdca/issue-104-105/rv1/plan-step56-boundary.md` sha256 `af9b28f3738f6e2977394e96e03bd198f5953f8134674acf7e1900844fcbce4a`.
Boundary pair opened against: `399442f55e882848a137d6b05ed071f13a93b065b825b556aeffd77f9d644003` (primary-attested, cmp exit 0, 2654775/2654775, mtimes 2026-12-28 07:43:32 +0500 both, superseding a140b794… pair).
Accepted basis: Step 55 closed N=55/r=1/n=1/3 @ `ffeb25ab1bf4f48fa2e885c033b6979a33c86ba8` (two-channel async outcome protocol; -2147483647/-2147483648 accepted as successful payloads outcome=0 in ack-first ordering; before/inline preserved on the new ABI with payload 42 only); Steps 26–55 artifacts preserved (verify56 pins step39/step55 observations, compiler, bridge, sample, fixtures, inspector, round-1 host and Step 55 lib; compat vs task-start confined to `.pdca/`).

## Candidate identity (exact)

- `observation-step56.md` sha256 `{sha(S56+'/observation-step56.md')}` — early-payload series: same accepted Step 55 two-channel library rebuilt byte-identical (lib sha256 `c424b4a9cd1a99d328cdca66c4d774d2fc261032e4f7d18a30a9ed4b0a96199a`); gate-parameterised handoff host exercises before/inline with seed/gate pairs (-2147483640/-7 -> -2147483647, -2147483648/0 -> -2147483648); before publishes after registration before ack and defers via trampoline stage=4, inline completes inside the still-unreturned registration from an initially-pending Task and defers before coro.suspend; in all four, ack after confirmed yield claims exactly once (origin=2), resume segment extracts the Task gate result, adds the frame-saved seed, and publishes the extreme payload outcome=0 at the native boundary (stage=2 / HOST_ACK_RETURN ack_payload / HOST_RESUME_OBSERVED / RESULT); cleanup exactly once, retired probes outcome=2; fast/after/obtain preserved (see observation §1–5).
- `samples/migrationawait.kolt` sha256 `{sha(S56+'/samples/migrationawait.kolt')}` (byte-identical to accepted Step 55/39 sample).
- `compiler/kolt_async_outcome.py` sha256 `{sha(S56+'/compiler/kolt_async_outcome.py')}`; `bridge/bridge.c` sha256 `{sha(S56+'/bridge/bridge.c')}` (both byte-identical to accepted Step 55).
- `host-handoff/Program.cs` sha256 `{sha(S56+'/host-handoff/Program.cs')}` (derived by transform56.py from accepted Step 55 round-1 handoff host sha256 `bd6249c48fc800cf126f31c1a07fe01b81ea65ff86ce576546a780c7c3558caa` only in gate argv/logging/thread-identity expects); `host-before/HandoffBeforeHost.csproj` sha256 `{sha(S56+'/host-before/HandoffBeforeHost.csproj')}`; `host-inline/HandoffInlineHost.csproj` sha256 `{sha(S56+'/host-inline/HandoffInlineHost.csproj')}`; `host-completed/HandoffCompletedHost.csproj` sha256 `{sha(S56+'/host-completed/HandoffCompletedHost.csproj')}`.
- `inspector/Program.cs` sha256 `{sha(S56+'/inspector/Program.cs')}`; `inspector/Step56Inspector.csproj` sha256 `{sha(S56+'/inspector/Step56Inspector.csproj')}`.
- Fixtures: `fixture-pending/Reader.cs` sha256 `{sha(S56+'/fixture-pending/Reader.cs')}`; `fixture-inline/Reader.cs` sha256 `{sha(S56+'/fixture-inline/Reader.cs')}`; `fixture-completed/Reader.cs` sha256 `{sha(S56+'/fixture-completed/Reader.cs')}` (all byte-identical to accepted predecessors).
- Generated: `build/migrationawait.ll` sha256 `{sha(S56+'/build/migrationawait.ll')}` (identical to Step 55); `build/migrationawait-lowered.ll` sha256 `{sha(S56+'/build/migrationawait-lowered.ll')}` (differs from Step 55 only in ModuleID path comment line, verifier-checked); capability `build/async-capability.json` sha256 `{sha(S56+'/build/async-capability.json')}`; `build/migrationawait.o` sha256 `{sha(S56+'/build/migrationawait.o')}`; `build/libasyncoutcome.so` sha256 `{sha(S56+'/build/libasyncoutcome.so')}` (identical to accepted Step 55 lib).
- Drivers/verifier: `run_step56.py` sha256 `{sha(S56+'/run_step56.py')}`; `verify56.py` sha256 `{sha(S56+'/verify56.py')}`; `collect_compat56.py` sha256 `{sha(S56+'/collect_compat56.py')}`; `open_status56.py` sha256 `{sha(S56+'/open_status56.py')}`; `transform56.py` sha256 `{sha(S56+'/transform56.py')}`; `fix_runner56.py` sha256 `{sha(S56+'/fix_runner56.py')}`; `fix_verify56.py` sha256 `{sha(S56+'/fix_verify56.py')}`; `freeze_status56.py` sha256 `{sha(S56+'/freeze_status56.py')}`; `copy_checkpoint_freeze56.py` sha256 `{sha(S56+'/copy_checkpoint_freeze56.py')}`; `build_packet56.py` (this script; identity is the frozen file at attestation).
- Build artifacts: `build/libasyncoutcome.so` + `build/migrationawait.o` under `build/` (canonical, reproducible from sources above); host binaries under `build/*-out` (reproducible).

## Result in numbers

- Before run 1 (`logs/run-before-minus2147483647.log`, fresh process, exit 0): TASK_QUERY completed=False -> CONTINUATION_REGISTERED antecedentCompleted=False continuationEnterSoFar=0 -> HOST_YIELD_OBSERVED Pending/outcome=0/acked=0/claim=0 (probe_before seq=1 on A) -> HOST_GATE_COMPLETED_BEFORE_ACK gateValue=-7 completeRet=1 taskState=Completed acked=0 on A -> CLR_CONTINUATION_ENTER pool thread (osTid!=A, same handle=1 taskId=1 token=0x8) -> RESUME_TRACE stage=4 outcome=1 acked=0 claim=0 resume_count=0 (trampoline accepts, active frame not resumed) -> HOST_DEFERRED_OBSERVED outcome=1 acked=0 -> ack: stage=6 claim=1 origin=2 resume_count=1 -> TASK_RESULT_EXTRACT result=-7 -> stage=2 result=-2147483647 -> HOST_ACK_RETURN ack_outcome=0 ack_payload=-2147483647 -> HOST_RESUME_OBSERVED tokenResult=-2147483647, probe_after seq=1 same child frame; destroys=2 tokenRelease=1/0.
- Before run 2 (`logs/run-before-minus2147483648.log`, exit 0): same chain seed=-2147483648 gate=0 -> extract result=0 -> stage=2/HOST_ACK_RETURN payload=-2147483648 outcome=0.
- Inline run 1 (`logs/run-inline-minus2147483647.log`, exit 0): TASK_QUERY completed=False (pending branch, not fast path) -> REGISTER_INLINE_GATE_BEFORE gateValue=-7 taskCompletedBeforeGate=False on A -> REGISTER_INLINE_GATE_DONE gateRet=1 taskCompletedAfterGate=True -> CLR_CONTINUATION_ENTER osTid=A (host CHECK_PASS same-thread) strictly before CONTINUATION_REGISTERED (continuationEnterSoFar=1, antecedentCompleted=True) -> stage=4 outcome=1 acked=0 on A before coro.suspend return -> HOST_YIELD_OBSERVED Completed/outcome=1/acked=0 -> HOST_DEFERRED_OBSERVED inlineAlready=True -> ack single claim origin=2 -> extract=-7 -> stage=2/HOST_ACK_RETURN payload=-2147483647 outcome=0, probe_after seq=1 same frame.
- Inline run 2 (`logs/run-inline-minus2147483648.log`, exit 0): same chain seed=-2147483648 gate=0 -> extract result=0 -> payload=-2147483648 outcome=0.
- In all four: no lost wakeup or repeated delivery (live reprobe second_outcome=0 with claim/resume still 1/1; continuationEnter=1, extract exactly once); continuation trampoline before ack returns deferred outcome=1/dummy payload 0 (cont_outcome=1 cont_payload=0) — extreme values are never delivered as deferred/retired responses; post-closure retired probes on both entrances outcome=2/dummy 0 via stage=13 protected generation resolution, retired claim unchanged 1/1, destroys=2 and tokenRelease=1/0 exactly once (guarded repeats refused), handle second release refused.
- Preserved controls on the same library: after seed7/gate35 exit 0 payload 42 outcome=0 origin=1 with deferred ack stage=5; fastcompleted exit 0 result=42 claim=0 bridgeRegister=0 no continuation; obtain exit 0 Task-only. Fault/cancel not rerun in Step 56 (byte-identical library accepted in Step 55; not claimed as new evidence).
- Verification: `verify56.py` **206/206 PASS exit 0** (`logs/verify-step56.log` sha256 `{sha(S56+'/logs/verify-step56.log')}`; first runner failure preserved under `logs/first-failed-runner/` — hosts already exit 0 with target payloads, runner demanded taskId on HOST_ACK_RETURN and lacked an inspector pin, runner-only fix in `fix_runner56.py`; first verifier failure preserved under `logs/first-failed-verify/` at 204/206 — verifier searched CONTINUATION_REGISTERED in the log header prose, verifier-only newline-anchor fix in `fix_verify56.py`, candidate unchanged); compat per-step + cumulative vs `a35bd10c…` PASS (only `.pdca/`, `logs/compat-step56.log` sha256 `{sha(S56+'/logs/compat-step56.log')}`). Context7 (/dotnet/runtime ContinueWith ExecuteSynchronously may run before registration returns; TCS without RunContinuationsAsynchronously allows inline continuations) consulted before the changed async/Task harness, codegraph C# semantic search consulted before code (isolated code not indexed; semantics by compiler+inspector+IR+execution). Env: dotnet 10.0.401, LLVM 14.0.0 pinned absolute paths + recorded LD_LIBRARY_PATH, gcc 11.4.0, target x86_64-pc-linux-gnu.

## Non-claims

Proven only on the four exercised combinations (before/inline × -2147483647/-2147483648 with the seed/gate pairs above) plus after/fastcompleted/obtain controls on the same byte-identical library. Delivery as data rests on the separate outcome channel (deferred dummy outcome=1 before ack, success outcome=0 with payload on the ack claim, retired outcome=2 dummy after closure) plus stage=2/HOST_ACK_RETURN native-boundary receipts in each trace. No transfer of A→B migration acceptance to before/inline, no claim for concurrent ABA or pool-slot reuse race, cleanup under forced GC, containment of other exceptions, other orderings/payload pairs, or single-scalar legacy entries. #105 whole remains open.

## Freeze state

Candidate FROZEN pending independent primary attestation of the freeze checkpoint pair. This do-report is NOT a ready receipt; CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/publication.
"""
open(DO, "w", encoding="utf-8").write(do_report)
assert open(DO, encoding="utf-8").read() == do_report

def J(*parts):
    p = S56 + "/" + "/".join(parts)
    return sha(p) if os.path.isfile(p) else "MISSING"

header = f"""# CHECK packet — Step 56 (PENDING primary attestation; NOT a ready receipt)

Status: PENDING attestation of the final freeze checkpoint pair by primary.
Ready CHECK receipt is issued only after that attestation; do not run CHECK from
this pending packet. Sole writer Step 56: {SES},
N=56/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step56-boundary.md sha256 {sha(PLAN)}.
Boundary pair opened against: 399442f55e882848a137d6b05ed071f13a93b065b825b556aeffd77f9d644003.

## Candidate identity (exact files CHECK must judge)

- observation-step56.md {J('observation-step56.md')}
- do-report-step56.md {sha(DO)}
- samples/migrationawait.kolt {J('samples','migrationawait.kolt')}
- compiler/kolt_async_outcome.py {J('compiler','kolt_async_outcome.py')}
- bridge/bridge.c {J('bridge','bridge.c')}
- host-handoff/Program.cs {J('host-handoff','Program.cs')}
- host-before/HandoffBeforeHost.csproj {J('host-before','HandoffBeforeHost.csproj')}
- host-inline/HandoffInlineHost.csproj {J('host-inline','HandoffInlineHost.csproj')}
- host-completed/HandoffCompletedHost.csproj {J('host-completed','HandoffCompletedHost.csproj')}
- inspector/Program.cs {J('inspector','Program.cs')}
- inspector/Step56Inspector.csproj {J('inspector','Step56Inspector.csproj')}
- fixture-pending/Reader.cs {J('fixture-pending','Reader.cs')}
- fixture-inline/Reader.cs {J('fixture-inline','Reader.cs')}
- fixture-completed/Reader.cs {J('fixture-completed','Reader.cs')}
- build/migrationawait.ll {J('build','migrationawait.ll')}
- build/migrationawait-lowered.ll {J('build','migrationawait-lowered.ll')}
- build/async-capability.json {J('build','async-capability.json')}
- build/migrationawait.o {J('build','migrationawait.o')}
- build/libasyncoutcome.so {J('build','libasyncoutcome.so')}
- run_step56.py {J('run_step56.py')}
- verify56.py {J('verify56.py')}
- collect_compat56.py {J('collect_compat56.py')}
- open_status56.py {J('open_status56.py')}
- transform56.py {J('transform56.py')}
- fix_runner56.py {J('fix_runner56.py')}
- fix_verify56.py {J('fix_verify56.py')}
- freeze_status56.py {J('freeze_status56.py')}
- copy_checkpoint_freeze56.py {J('copy_checkpoint_freeze56.py')}
- build_packet56.py {J('build_packet56.py')}
- logs/run-before-minus2147483647.log {J('logs','run-before-minus2147483647.log')}
- logs/run-before-minus2147483648.log {J('logs','run-before-minus2147483648.log')}
- logs/run-inline-minus2147483647.log {J('logs','run-inline-minus2147483647.log')}
- logs/run-inline-minus2147483648.log {J('logs','run-inline-minus2147483648.log')}
- logs/run-after-seed7-gate35.log {J('logs','run-after-seed7-gate35.log')}
- logs/run-fastcompleted-seed7.log {J('logs','run-fastcompleted-seed7.log')}
- logs/run-obtain-001.log {J('logs','run-obtain-001.log')}
- logs/verify-step56.log {J('logs','verify-step56.log')}
- logs/compat-step56.log {J('logs','compat-step56.log')}
- logs/task-start-compat-step56.log {J('logs','task-start-compat-step56.log')}
- logs/predecessor-pins.log {J('logs','predecessor-pins.log')}
- logs/metadata-blob-compare.log {J('logs','metadata-blob-compare.log')}
- logs/unsupported-summary.log {J('logs','unsupported-summary.log')}
- logs/first-failed-runner/run-before-minus2147483647.log {J('logs','first-failed-runner','run-before-minus2147483647.log')}
- logs/first-failed-runner/summary.log {J('logs','first-failed-runner','summary.log')}
- logs/first-failed-verify/verify-step56-first.log {J('logs','first-failed-verify','verify-step56-first.log')}

## Evidence index

- logs/run-before-minus2147483647.log + logs/run-before-minus2147483648.log (fresh processes exit 0: TASK_QUERY completed=False -> CONTINUATION_REGISTERED antecedentCompleted=False continuationEnterSoFar=0 -> HOST_YIELD_OBSERVED Pending/outcome=0/acked=0/claim=0 probe_before seq=1 on A -> HOST_GATE_COMPLETED_BEFORE_ACK gateValue/completeRet=1/taskState=Completed/acked=0 on A -> CLR_CONTINUATION_ENTER pool thread osTid!=A same handle/taskId/token -> RESUME_TRACE stage=4 outcome=1 acked=0 claim=0 resume_count=0 -> HOST_DEFERRED_OBSERVED outcome=1 acked=0 continuationOutcome=1 -> HOST_YIELD_ACK -> stage=6 claim=1 origin=2 resume_count=1 -> TASK_RESULT_EXTRACT result=gate -> stage=2 result=payload -> HOST_ACK_RETURN ack_outcome=0 ack_payload=payload -> HOST_RESUME_OBSERVED tokenResult=payload -> RESULT result=payload cont_outcome=1 cont_payload=0 destroys=2 tokenRelease=1/0 -> HOST_RETIRED_PROBE outcome=2 dummy stage=13 x2 claim unchanged)
- logs/run-inline-minus2147483647.log + logs/run-inline-minus2147483648.log (fresh processes exit 0: TASK_QUERY completed=False pending branch -> REGISTER_INLINE_GATE_BEFORE gateValue/taskCompletedBeforeGate=False -> REGISTER_INLINE_GATE_DONE gateRet=1/taskCompletedAfterGate=True, all on A same handle/token -> CLR_CONTINUATION_ENTER osTid=A strictly before CONTINUATION_REGISTERED (continuationEnterSoFar=1) -> stage=4 outcome=1 acked=0 claim=0 on A before HOST_YIELD_OBSERVED -> HOST_YIELD_OBSERVED Completed/outcome=1/acked=0 -> HOST_DEFERRED_OBSERVED inlineAlready=True -> ack stage=6 origin=2 -> extract=gate -> stage=2/HOST_ACK_RETURN payload outcome=0 -> same cleanup/retired probes)
- logs/run-after-seed7-gate35.log (payload 42 outcome=0 origin=1, ack deferred stage=5) + logs/run-fastcompleted-seed7.log (result 42 claim=0 bridgeRegister=0, no continuation — ordinary fast path distinct from inline pending branch) + logs/run-obtain-001.log (Task-only)
- build/migrationawait.ll (identical to Step 55) + build/migrationawait-lowered.ll (identical except ModuleID path line; verifier-checked) — both entries define void with i32* payload.out/outcome.out, entry stores 0/2, claim deferred stores 1, finish stores result/0, no -2147483647/-2147483648 literals in claim/entry segments, resolve_handle+stale_trace first in both entries; bridge/bridge.c byte-identical to accepted Step 39/55
- host-handoff/Program.cs (gate-parameterised derived host: delegate void out payload/outcome, classification by outcome only, no sentinel names, pending CompletePending(_gateValue) x3, HOST_START/gate logs/RESULT gateValue, inline same-thread and before pool-thread Expect checks)
- logs/metadata-inspector-*.log + logs/metadata-blob-compare.log (resolved TypeRef identity equal across pending/inline/completed fixtures); logs/unsupported-summary.log (tampered/no descriptor exit 1 no outputs); logs/nm-lib-migrationawait.log (kolt_resume_token/kolt_token_ack_yield/caller exported)
- logs/first-failed-runner/ (first runner pass: hosts exit 0 with target payloads, runner taskId/pin bugs) + logs/first-failed-verify/verify-step56-first.log (204/206, CONTINUATION_REGISTERED header-prose match) with fix scripts fix_runner56.py/fix_verify56.py
- logs/env-*.log (argv/versions/exits, pinned LLVM14 absolute paths + LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu); logs/verify-step56.log (206/206 PASS); logs/compat-step56.log + logs/task-start-compat-step56.log; logs/predecessor-pins.log (Step 39/55 pins + Step 56 byte-identical copies)

## Proving routes suggested for CHECK (CHECK owns the verdict)

- EARLY-PAYLOAD-1: before — registration completes with antecedent pending, yield observed Pending/unacked, gate completes on A before ack, real CLR continuation on a pool thread (same handle/taskId/token) publishes via native trampoline stage=4 outcome=1 dummy with claim/resume 0 (active frame not resumed), deferred observed before the ack call. Inline — generated code first observes the Task pending (TASK_QUERY completed=False), gate runs inside the still-unreturned registration callback on A, ExecuteSynchronously continuation enters on A strictly between gate-done and CONTINUATION_REGISTERED (continuationEnterSoFar=1) and publishes stage=4 outcome=1 before the registration mark returns and before HOST_YIELD_OBSERVED prints the genuine suspension return; same-thread TIMING distinguishes inline from the completed fast path (register=1, claim origin=2 later, query False; fast control register=0/claim=0) and from another thread's callback landing between registration marks (osTid=A, host CHECK_PASS same-thread expect, entry strictly inside the registration call window).
- EARLY-PAYLOAD-2: in each of the four runs, after confirmed yield (probe_before seq=1 on A, same child frame/token), the single ack claim (stage=6 origin=2 resume_count=1) resumes that same generated frame exactly once; the resume segment extracts the actual Task result (gate -7/0, same rooted handle) and adds the frame-saved seed; the native caller receives the extreme payload with success at the native-result boundary (stage=2 result=payload, HOST_ACK_RETURN ack_outcome=0 ack_payload=payload, HOST_RESUME_OBSERVED tokenResult=payload, RESULT result=payload); live reprobe returns outcome=0 with claim/resume still 1/1 (no repeated delivery, no lost wakeup — deferred event/ack ordering observed in trace).
- EARLY-PAYLOAD-3: rooted GCHandle/task, token and child frame stay identical from probe_before through extract and probe_after (seq=1/1, tokenChildNow==child) until cleanup after resume observation; destroys exactly 2 (child+parent, repeats guarded/refused in trace), tokenRelease 1/0, handle release exactly once (second release refused/Missing); post-closure opaque-handle probes on both entrances give outcome=2 dummy via stage=13 generation resolution before state access with retired claim unchanged and no additional resume/destroy/result; events are sequential in each checked run (no concurrent resume/destroy, no retired-token access after release beyond the refused probes).
- Compatibility: verify56.py + collect_compat56.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start. Step 56 library/compiler/bridge/sample/fixtures byte-identical to accepted Step 55 (verifier pins + lowered-IR ModuleID-only diff), so Step 55 after/fault/cancel acceptance is preserved by identity; Step 56 adds only the gate-parameterised harness and the four early-ordering extreme runs.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)

"""
parts = [header,
         "===== pdca references/check.md =====\n" + rd("/home/alex/.agents/skills/pdca/references/check.md"),
         "===== pdca-coder SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-coder/SKILL.md"),
         "===== pdca-dotnet SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-dotnet/SKILL.md"),
         "===== frozen PLAN step56 boundary (verbatim) =====\n" + rd(PLAN),
         "<!-- end CHECK handoff -->"]
text = "".join(p if p.endswith("\n") else p + "\n" for p in parts)
open(OUT, "w", encoding="utf-8").write(text)
disk = open(OUT, encoding="utf-8").read()
assert disk == text and disk.splitlines()[-1] == "<!-- end CHECK handoff -->"
print(f"wrote {DO} sha256={sha(DO)}")
print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
