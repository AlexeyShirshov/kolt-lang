#!/usr/bin/env python3
"""Assemble Step 55 do-report + CHECK packet (PENDING attestation):
candidate identity with hashes, evidence index, full check.md + coder/dotnet
overlays + frozen PLAN verbatim. Packet end marker last line. Read-back verified."""
import hashlib, os
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S55 = WT + "/.pdca/issue-104-105/rv1/step55"
OUT = S55 + "/check-packet-step55-pending-attestation.md"
DO = S55 + "/do-report-step55.md"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
def rd(p):
    return open(p, encoding="utf-8").read()
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step55-boundary.md"
assert sha(PLAN) == "d164d8653ee2c43406e62939fd6f2d85abeddf745230c46e1f469e79e20f0a90"
SES = os.environ.get("OPENCODE_SESSION_ID", "")

do_report = f"""# DO report — Step 55 (candidate FROZEN pending primary attestation)

Sole writer: {SES}, N=55/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: `.pdca/issue-104-105/rv1/plan-step55-boundary.md` sha256 `d164d8653ee2c43406e62939fd6f2d85abeddf745230c46e1f469e79e20f0a90`.
Boundary pair opened against: `402b9935089a0346fdb93d3f6df5e6ec0cb9964e9c4efe1faae141c3bd945662` (primary-attested, cmp exit 0, 2596169/2596169).
Accepted basis: Step 54 closed N=54/r=1/n=1/3 @ `340ee364e5071c4224edfe8a66e776a3b8b6746d`; direct async basis is accepted Step 39 final (n=3): generation-aware opaque handle, bridge `b3cd3118…a383`, compiler `a1477e10…ae504`, sequential retired refusal confirmed but deferred ack returned -2147483647 and retired refusal -2147483648 in the payload channel; Steps 52–54 two-channel outcome pattern on synchronous boundaries is the design basis; Steps 26–54 artifacts preserved (verify55 pins step39/step52/step53/step54 observations + step39 compiler/bridge/host/fixtures/sample; compat vs task-start confined to `.pdca/`).

## Candidate identity (exact)

- `observation-step55.md` sha256 `{sha(S55+'/observation-step55.md')}` — async outcome separation: exported `@kolt_resume_token`/`@kolt_token_ack_yield` become void C ABI taking separate `payload.out`/`outcome.out` channels assigned on every path (entry stores payload=0/outcome=2; claim stores deferred outcome=1/dummy 0 or published outcome=0/result); outcome codes 0 success-result / 1 deferred / 2 retired; no -2147483647/-2147483648 sentinel returns in generated IR; host delegate `void (IntPtr, out payload, out outcome)` classifies only by outcome; pending runs deliver -2147483647 (seed -2147483640 + gate -7) and -2147483648 (seed -2147483648 + gate 0) as successful payloads trampoline_outcome=0; deferred ack before gate; retired sequential probes outcome=2/dummy 0 via stage=13 protected resolution with counters unchanged; fast/fault/cancel/obtain preserved (see observation §1–5).
- `samples/migrationawait.kolt` sha256 `{sha(S55+'/samples/migrationawait.kolt')}` (byte-identical to accepted Step 39 sample); probes `samples/u-*.kolt`.
- `compiler/kolt_async_outcome.py` sha256 `{sha(S55+'/compiler/kolt_async_outcome.py')}` (successor of accepted Step 39 compiler: subset/coroutine/fault/cancel segments unchanged; claim + both entries gain the two out-channels, sentinel returns removed); `bridge/bridge.c` sha256 `{sha(S55+'/bridge/bridge.c')}` (byte-identical to accepted Step 39 bridge).
- `host/Program.cs` sha256 `{sha(S55+'/host/Program.cs')}` (successor of accepted Step 39 canonical host: out-delegate, outcome-only classification, optional after-gate value, retired-probe counter snapshots); `host-cancel/CancelHost.csproj` sha256 `{sha(S55+'/host-cancel/CancelHost.csproj')}`; `host-completed/MigrationCompletedHost.csproj` sha256 `{sha(S55+'/host-completed/MigrationCompletedHost.csproj')}`.
- `inspector/Program.cs` sha256 `{sha(S55+'/inspector/Program.cs')}`; `inspector/Step55Inspector.csproj` sha256 `{sha(S55+'/inspector/Step55Inspector.csproj')}`.
- Fixtures: `fixture-pending/Reader.cs` sha256 `{sha(S55+'/fixture-pending/Reader.cs')}`; `fixture-cancel/Reader.cs` sha256 `{sha(S55+'/fixture-cancel/Reader.cs')}`; `fixture-completed/Reader.cs` sha256 `{sha(S55+'/fixture-completed/Reader.cs')}` (all byte-identical to Step 39).
- Generated: `build/migrationawait.ll` sha256 `{sha(S55+'/build/migrationawait.ll')}`; `build/migrationawait-lowered.ll` sha256 `{sha(S55+'/build/migrationawait-lowered.ll')}`; capability `build/async-capability.json` sha256 `{sha(S55+'/build/async-capability.json')}`; `build/migrationawait.o` sha256 `{sha(S55+'/build/migrationawait.o')}`; `build/libasyncoutcome.so` sha256 `{sha(S55+'/build/libasyncoutcome.so')}`.
- Drivers/verifier: `run_step55.py` sha256 `{sha(S55+'/run_step55.py')}`; `verify55.py` sha256 `{sha(S55+'/verify55.py')}`; `collect_compat55.py` sha256 `{sha(S55+'/collect_compat55.py')}`; `open_status55.py` sha256 `{sha(S55+'/open_status55.py')}`; `transform55.py` sha256 `{sha(S55+'/transform55.py')}`; `fix_first_attempt55.py` sha256 `{sha(S55+'/fix_first_attempt55.py')}`; `fix_runner_order55.py` sha256 `{sha(S55+'/fix_runner_order55.py')}`; `build_packet55.py` (this script; identity is the frozen file at attestation); `freeze_status55.py` sha256 `{sha(S55+'/freeze_status55.py')}`; `copy_checkpoint_freeze55.py` sha256 `{sha(S55+'/copy_checkpoint_freeze55.py')}`.
- Build artifacts: `build/libasyncoutcome.so` + `build/migrationawait.o` under `build/` (canonical, reproducible from sources above); host binaries under `build/*-out` (reproducible).

## Result in numbers

- Outcome run 1 (`logs/run-outcome-minus2147483647.log`, fresh process, exit 0): yield confirmed (probe_before seq=1 on A, Task WaitingForActivation) -> HOST_ACK_RETURN ack_outcome=1 ack_payload=0 acked=1 claim=0 (stage=5 deferred, no premature resume) -> gate CompletePending(-7)=1 -> CLR_CONTINUATION_ENTER (pool) -> TASK_RESULT_EXTRACT result=-7 -> stage=6 claim=1/resume_count=1/origin=1 -> stage=2 result=-2147483647 -> CLR_CONTINUATION_AFTER_TRAMPOLINE trampoline_result=-2147483647 trampoline_outcome=0 -> RESULT=OK result=-2147483647 cont_outcome=0 cont_payload=-2147483647 seed=-2147483640; destroys=2 tokenRelease=1/0 exactly once.
- Outcome run 2 (`logs/run-outcome-minus2147483648.log`, exit 0): same chain with seed=-2147483648 gate=0 -> TASK_RESULT_EXTRACT result=0 -> stage=2 result=-2147483648 -> trampoline_result=-2147483648 trampoline_outcome=0 -> RESULT cont_payload=-2147483648 cont_outcome=0.
- Deferred (all pending runs): ack before gate gives outcome=1/dummy payload 0 with acked=1, outcome_ready=0, claim=0, continuationEnter=0 through loop dispatches; operation not terminated, later gate completes it with exactly one claim.
- Retired sequential control (every run after cleanup): HOST_RETIRED_PROBE resume_outcome=2 resume payload dummy 0, ack_outcome=2 ack_payload=0, retired_claim unchanged (1/1 pending, 0/0 fast), RESUME_TRACE stage=13 twice (protected generation resolution before any state access), counters before/after equal (contEnterSum 2/2, bridgeCounters 3/3, destroys 2/2) — no additional resume/destroy/result, cleanup exactly once, no forced address reuse (opaque generation handle `0x8` as presented).
- Preserved controls: fastcompleted exit 0 result=42 claim=0 register=0; after seed7/gate35 exit 0 payload 42 outcome=0 with live reprobe outcome=0 claim still 1/1; fault exit 0 payload=-987654321 outcomeKind=2 cont_outcome=0 bridgeResult=0; cancel exit 0 payload=-987654322 outcomeKind=3 cont_outcome=0; obtain exit 0.
- Generated/IR: both entries `define void ...(i8*, i32* %payload.out, i32* %outcome.out)`, entry-init stores payload 0/outcome 2 dominate refusal paths, deferred stores outcome 1, finish stores result/outcome 0; no -2147483647/-2147483648 literals in claim/entry segments of pre-IR or lowered IR (verifier-checked segments); host has no DeferredSentinel/RetiredSentinel names and branches only on outcome.
- Verification: `verify55.py` **141/141 PASS exit 0** (`logs/verify-step55.log` sha256 `{sha(S55+'/logs/verify-step55.log')}`; first host-build failure preserved under `logs/first-failed/` — CS0103 in fastcompleted probe log line, host-log-only fix in `fix_first_attempt55.py`, compiler/bridge unchanged; runner ordering assertion failure preserved under `logs/first-failed-runner-order/` — runner-only ordering fix in `fix_runner_order55.py` (ack < continuation < extract), candidate unchanged, hosts already exit 0 with target payloads); compat per-step + cumulative vs `a35bd10c…` PASS (only `.pdca/`, `logs/compat-step55.log` sha256 `{sha(S55+'/logs/compat-step55.log')}`). Context7 (/dotnet/runtime unmanaged Cdecl delegate out-parameters marshal as int* assigned by native callee) consulted before the delegate/ABI change, codegraph C# semantic search consulted before code (isolated code not indexed; semantics by compiler+inspector+IR+execution). Env: dotnet 10.0.401, LLVM 14.0.0 pinned absolute paths + recorded LD_LIBRARY_PATH, gcc 11.4.0, target x86_64-pc-linux-gnu.

## Non-claims

Proven only on the exercised orderings (ack-after-yield -> gate -> continuation for after/fault/cancel, fast completed, obtain; two payloads -2147483647/-2147483648 only in the two seeded runs above). Independence of success/deferred/retired from the numeric payload rests on the representation (separate out-channels assigned on every path, branches only on outcome in host and on claim flags/generation in generated code, no sentinel literals in claim/entry IR segments) plus executed payloads 42/-2147483647/-2147483648/-987654321/-987654322. No claim for other orderings with these payloads, migration in new scenarios, concurrent ABA or pool-slot reuse race, cleanup under forced GC, containment of other exceptions, or single-scalar legacy entries (superseded by the two-channel ABI). #105 whole remains open.

## Freeze state

Candidate FROZEN pending independent primary attestation of the freeze checkpoint pair. This do-report is NOT a ready receipt; CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/publication.
"""
open(DO, "w", encoding="utf-8").write(do_report)
assert open(DO, encoding="utf-8").read() == do_report

def J(*parts):
    p = S55 + "/" + "/".join(parts)
    return sha(p) if os.path.isfile(p) else "MISSING"

header = f"""# CHECK packet — Step 55 (PENDING primary attestation; NOT a ready receipt)

Status: PENDING attestation of the final freeze checkpoint pair by primary.
Ready CHECK receipt is issued only after that attestation; do not run CHECK from
this pending packet. Sole writer Step 55: {SES},
N=55/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step55-boundary.md sha256 {sha(PLAN)}.
Boundary pair opened against: 402b9935089a0346fdb93d3f6df5e6ec0cb9964e9c4efe1faae141c3bd945662.

## Candidate identity (exact files CHECK must judge)

- observation-step55.md {J('observation-step55.md')}
- do-report-step55.md {sha(DO)}
- samples/migrationawait.kolt {J('samples','migrationawait.kolt')}
- compiler/kolt_async_outcome.py {J('compiler','kolt_async_outcome.py')}
- bridge/bridge.c {J('bridge','bridge.c')}
- host/Program.cs {J('host','Program.cs')}
- host-cancel/CancelHost.csproj {J('host-cancel','CancelHost.csproj')}
- host-completed/MigrationCompletedHost.csproj {J('host-completed','MigrationCompletedHost.csproj')}
- inspector/Program.cs {J('inspector','Program.cs')}
- inspector/Step55Inspector.csproj {J('inspector','Step55Inspector.csproj')}
- fixture-pending/Reader.cs {J('fixture-pending','Reader.cs')}
- fixture-cancel/Reader.cs {J('fixture-cancel','Reader.cs')}
- fixture-completed/Reader.cs {J('fixture-completed','Reader.cs')}
- build/migrationawait.ll {J('build','migrationawait.ll')}
- build/migrationawait-lowered.ll {J('build','migrationawait-lowered.ll')}
- build/async-capability.json {J('build','async-capability.json')}
- build/migrationawait.o {J('build','migrationawait.o')}
- build/libasyncoutcome.so {J('build','libasyncoutcome.so')}
- run_step55.py {J('run_step55.py')}
- verify55.py {J('verify55.py')}
- collect_compat55.py {J('collect_compat55.py')}
- open_status55.py {J('open_status55.py')}
- transform55.py {J('transform55.py')}
- fix_first_attempt55.py {J('fix_first_attempt55.py')}
- fix_runner_order55.py {J('fix_runner_order55.py')}
- freeze_status55.py {J('freeze_status55.py')}
- copy_checkpoint_freeze55.py {J('copy_checkpoint_freeze55.py')}
- build_packet55.py {J('build_packet55.py')}
- logs/run-outcome-minus2147483647.log {J('logs','run-outcome-minus2147483647.log')}
- logs/run-outcome-minus2147483648.log {J('logs','run-outcome-minus2147483648.log')}
- logs/run-after-seed7.log {J('logs','run-after-seed7.log')}
- logs/run-fastcompleted-001.log {J('logs','run-fastcompleted-001.log')}
- logs/run-fault-seed7.log {J('logs','run-fault-seed7.log')}
- logs/run-cancel-seed7.log {J('logs','run-cancel-seed7.log')}
- logs/run-obtain-001.log {J('logs','run-obtain-001.log')}
- logs/verify-step55.log {J('logs','verify-step55.log')}
- logs/compat-step55.log {J('logs','compat-step55.log')}
- logs/task-start-compat-step55.log {J('logs','task-start-compat-step55.log')}
- logs/predecessor-pins.log {J('logs','predecessor-pins.log')}
- logs/metadata-blob-compare.log {J('logs','metadata-blob-compare.log')}
- logs/unsupported-summary.log {J('logs','unsupported-summary.log')}
- logs/first-failed/build-host-cancel.log {J('logs','first-failed','build-host-cancel.log')}
- logs/first-failed-runner-order/run-outcome-minus2147483647.log {J('logs','first-failed-runner-order','run-outcome-minus2147483647.log')}

## Evidence index

- logs/run-outcome-minus2147483647.log + logs/run-outcome-minus2147483648.log (fresh processes exit 0: probe_before on A, WaitingForActivation -> HOST_ACK_RETURN ack_outcome=1 ack_payload=0 acked=1 outcome=0 claim=0 + stage=5 deferred before gate, loop dispatches continuationEnter=0 -> HOST_COMPLETING_GATE gateValue/seed/expectedResult -> CompletePending ret=1 same Task -> CLR_CONTINUATION_ENTER pool thread -> TASK_RESULT_EXTRACT result=gate -> stage=6 claim=1 resume_count=1 origin=1 -> stage=2 result=payload -> CLR_CONTINUATION_AFTER_TRAMPOLINE trampoline_result=payload trampoline_outcome=0 -> HOST_RESUME_OBSERVED tokenResult=payload -> RESULT cont_outcome=0 cont_payload=payload claim=1 resume_count=1 destroys=2 tokenRelease=1/0 -> HOST_RETIRED_PROBE resume_outcome=2 dummy0 ack_outcome=2 dummy0 stage=13 x2 counters unchanged 2/2,3/3,2/2)
- logs/run-after-seed7.log (canonical pending regression payload 42 outcome=0, live reprobe second_outcome=0 claim/resume still 1/1, retired probes outcome=2) + logs/run-fastcompleted-001.log (result 42 claim=0 register=0, retired outcome=2) + logs/run-fault-seed7.log (payload -987654321 outcomeKind=2 cont_outcome=0 bridgeResult=0) + logs/run-cancel-seed7.log (payload -987654322 outcomeKind=3 cont_outcome=0) + logs/run-obtain-001.log (Task-only)
- build/migrationawait.ll + build/migrationawait-lowered.ll (both entries define void with i32* payload.out/outcome.out; entry stores 0/2; claim deferred stores 1, finish stores result/0; no -2147483647/-2147483648 literals in claim/entry segments; resolve_handle+stale_trace first in both entries; single cmpxchg in claim) + build/async-capability.json; bridge/bridge.c byte-identical to accepted Step 39 (stage13 generation resolution, ownership gate, retired registry unchanged)
- host/Program.cs (delegate void out payload/outcome; continuation branches rOutcome only; no DeferredSentinel/RetiredSentinel names; ack/reprobe/retired logs carry outcome+payload separately; after-gate parameter seed+gateValue)
- logs/inspector-*.log + logs/metadata-blob-compare.log (resolved TypeRef identity equal across fixtures/step24); logs/unsupported-summary.log (tampered/no descriptor exit 1 no outputs); logs/nm-lib-migrationawait.log (kolt_resume_token/kolt_token_ack_yield/caller exported)
- logs/first-failed/build-host-cancel.log (first host build CS0103) + logs/first-failed-runner-order/run-outcome-minus2147483647.log (first runner ordering assertion; hosts exit 0) with fix scripts fix_first_attempt55.py/fix_runner_order55.py
- logs/env-*.log (argv/versions/exits, pinned LLVM14 absolute paths + LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu); logs/verify-step55.log (141/141 PASS); logs/compat-step55.log + logs/task-start-compat-step55.log; logs/predecessor-pins.log (step39/52/53/54 pins + step55 bridge == step39)

## Proving routes suggested for CHECK (CHECK owns the verdict)

- ASYNC-OUTCOME-1: on checked ack/resume entrances protocol outcome is separate from Int payload — IR shows both entries void with payload.out/outcome.out assigned on every path (entry payload=0/outcome=2 dominates stale/retired/closed refusals; claim deferred payload=0/outcome=1; finish payload=result/outcome=0), no sentinel literals in claim/entry segments, host branches only on outcome (verifier-checked); deferred ack in live ops (HOST_ACK_RETURN outcome=1 acked=1 claim=0, stage=5, continuationEnter=0 before gate) does not terminate or resume; retired probes publish dummy 0 with outcome=2 and no result; successful payloads are never classified by value (42, -2147483647, -2147483648, fault/cancel payloads all arrive with outcome=0 as data).
- ASYNC-OUTCOME-2: in both target runs the Kolt-generated continuation delivers the former sentinels as successful results at the native boundary — seed in frame (-2147483640 / -2147483648) plus actual Task data (extract -7 / 0) computed in the resumed segment (stage=2 result=payload), received by the native caller as trampoline_result=payload with trampoline_outcome=0, HOST_RESUME_OBSERVED tokenResult=payload, RESULT cont_payload=payload; exactly one resume (claim=1 resume_count=1, probe_after seq=1, same child frame/token, afterTid=continuationOsTid) after confirmed yield (probe_before) via direct CLR continuation -> native C ABI trampoline (no libuv/wait/poll/scheduler in the path; bridge unchanged from step 39).
- ASYNC-OUTCOME-3: ack before outcome publication gives deferred (outcome=1 dummy, stage=5, no extract/resume/terminal before gate); after closure (destroys=2 tokenRelease=1/0) opaque handle probes give outcome=2 dummy via stage=13 protected generation resolution before state access, with continuation/bridge/destroy counters identical before/after in the probe line and retired claim snapshot unchanged; cleanup exactly once per run; no freed-memory dereference (resolution by registry value precedes any token access) and no forced address reuse (handle presented as-is, generation-encoded).
- Compatibility: verify55.py + collect_compat55.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)

"""
parts = [header,
         "===== pdca references/check.md =====\n" + rd("/home/alex/.agents/skills/pdca/references/check.md"),
         "===== pdca-coder SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-coder/SKILL.md"),
         "===== pdca-dotnet SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-dotnet/SKILL.md"),
         "===== frozen PLAN step55 boundary (verbatim) =====\n" + rd(PLAN),
         "<!-- end CHECK handoff -->"]
text = "".join(p if p.endswith("\n") else p + "\n" for p in parts)
open(OUT, "w", encoding="utf-8").write(text)
disk = open(OUT, encoding="utf-8").read()
assert disk == text and disk.splitlines()[-1] == "<!-- end CHECK handoff -->"
print(f"wrote {DO} sha256={sha(DO)}")
print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
