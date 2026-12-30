#!/usr/bin/env python3
"""Transform accepted make_ready51.py into make_ready52.py (packaging only)."""
import hashlib, os
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S51 = WT + "/.pdca/issue-104-105/rv1/step51/make_ready51.py"
S52 = WT + "/.pdca/issue-104-105/rv1/step52"
OUT = S52 + "/make_ready52.py"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
src = open(S51, encoding="utf-8").read()

def must(old, new, cnt=1):
    global src
    assert src.count(old) >= cnt, old[:200]
    src = src.replace(old, new, cnt)

must('"""Assemble Step 51 READY receipt from the frozen PENDING packet.',
     '"""Assemble Step 52 READY receipt from the frozen PENDING packet.')
must('STEP = WT + "/.pdca/issue-104-105/rv1/step51"', 'STEP = WT + "/.pdca/issue-104-105/rv1/step52"')
must('PACKET = STEP + "/check-packet-step51-pending-attestation.md"', 'PACKET = STEP + "/check-packet-step52-pending-attestation.md"')
must('OUT = STEP + "/check-receipt-step51-ready.md"', 'OUT = STEP + "/check-receipt-step52-ready.md"')
must('PAIR_SHA = "dfdc7cbe3c062600c250f522ee2ab18641bd9228b2092b876e10d55ef356116a"',
     'PAIR_SHA = "4a6a988ee54c2cd1c239e7bcd9ffdd2f2788d52d497e0eba5e9647d3805ae1b7"')
must('PAIR_SIZE = 2423712', 'PAIR_SIZE = 2470292')
must('PACKET_SHA = "2619606b6f85ed1ffd9393a89c653a1d96e08e20eb6f541f210b892061b6ed82"',
     'PACKET_SHA = "b768a7f6ece9498b9ad3a5357ce7cb9f011ef7abe783351d0f0139085918c930"')
must('PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step51-boundary.md"', 'PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step52-boundary.md"')
must('PLAN_SHA = "4624be470faecf72d90aa84cbec9a47617ccc373ed3a727fff7167535b20a19f"',
     'PLAN_SHA = "0ffdf0ef01c6a4faff21138e5d80516fd3d37dea02169d7855b79305063d7a16"')
must('HEAD = "1429a104f7991fd45bdd5399cbbeab197043659d"', 'HEAD = "6cadaabeaa2047fdda4be02d4378d018bb59565a"')
must('FREEZELOG_SHA = "182143fa2155a4848662c74afb8bca7dc92a0cacc91cd1855702b40e099ed2ba"',
     f'FREEZELOG_SHA = "{sha(S52 + "/logs/external-checkpoint-copy-freeze-step52.log")}"')
must('FREEZE_SCRIPT_SHA = "53acb75a6200e0ae1e025059aa3d3104e9e92cd90a81f11dd4d0b4fa32074d83"',
     f'FREEZE_SCRIPT_SHA = "{sha(S52 + "/freeze_status52.py")}"')
must('# No MISSING pins in the Step 51 packet (freeze/copy scripts existed\n# before the packet was built; verified at packaging below).',
     '# No MISSING pins in the Step 52 packet (freeze/copy scripts existed\n# before the packet was built; verified at packaging below).')

# attestation block
a = src.index('ATTESTATION = """')
b = src.index('\nLIMITS = ', a)
att = '''ATTESTATION = """PRIMARY ATTESTATION — step-52 freeze checkpoint pair (N=52/r=1/n=1/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 4a6a988ee54c2cd1c239e7bcd9ffdd2f2788d52d497e0eba5e9647d3805ae1b7 (identical on both copies, primary-computed)
- cmp exit 0; sizes 2470292/2470292; mtimes 2026-12-28 06:48:04 +0500 / 06:48:04 +0500.
- Git: ahead 21 (steps 31–51 local commits, not pushed); only status file modified-uncommitted; no step-52 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 4a6a988e…805ae1b7, superseding ab6a0655… pair.

Proceed with independent CHECK of the frozen step-52 candidate (two-channel outcome ABI: successful -2147483647 and -2147483648 pass as payload data on BOTH boundaries, while fault and missing-callback on the same protocol yield distinguishable refusals without unwinding; executor checks 174/174 as reported). No commit before acceptance; no push/PR without fresh approval."""'''
src = src[:a] + att + src[b:]

# limits block
a = src.index('LIMITS = """')
b = src.index('\n"""\n', a) + 5
limits = '''LIMITS = """
## Ready scope and known limits (judge transparently)
- Ready scope is the frozen Step 52 candidate at N=52/r=1/n=1/3 (no CHECK finding yet, no corrective rounds): one unambiguous outcome boundary for the mixed synchronous Kolt call — success with an arbitrary Int payload is distinguishable from callback-fault and missing-callback independently of the successful numeric value, on both checked boundaries (reverse callback into native, final native return into the managed caller). The sample `samples/outcomesync.kolt` is the identity-kernel variant of the accepted Step 40/49 sample (`@native kernel { val mid = SyncProbe.Adjust(seed); return mid }`, `@managed managedCaller { return kernel(seed) }`); the adapter-route shape, eligibility rule 105-S4, parser and metadata binding are unchanged from Step 49 in successor compiler `compiler/kolt_outcome_native.py`. Step 52 scope is the reverse callback and final return only; the lend -21 ABI is not redefined in this slice.
- ABI-OUTCOME-1 evidence (judge from contract/IR/generated source/IL + saved traces): outcome code (0=success/1=callback-fault/2=missing-callback) and Int payload travel in SEPARATE channels on both boundaries — the callback delegate returns the code and writes payload via `out int`, the generated stub returns code 2 itself before any call on a null pointer, the kernel is `void(seed, code_out*, payload_out*)` storing code+payload, and the generated caller branches only on `outcomeCode`. IR shows the stub branching on `code == 0`, the kernel comparing its code with 2 (missing) then 0 (success) and storing 2/propagated/0, and the generated caller checking missing before fault before success; neither IR nor generated C# contains -2147483647/-2147483648 literals, and no comparison applies to the payload — so every Int in the full range is a permitted successful payload and former sentinel values are not excluded to hide ambiguity. Discrimination follows from this representation, not from exercised values; exhaustive Int enumeration is not claimed or required.
- ABI-OUTCOME-2 evidence: in fresh-process real runs of this candidate, successful -2147483647 (seed -2147483648, fixture `*3+1` wrap) and successful -2147483648 (seed -715827883) each pass as data at BOTH boundaries with full same-call linkage — `FIXTURE_ADJUST_RETURN` payload -> `CALLBACK_ADAPTER_RETURN outcome=0 payload` -> stub stage 11 value -> kernel stages 2/3 -> `LINK5_MANAGED_CALLER_RETURN outcome=0 payload` -> `LOADER_RETURN payload` (single pid/osTid, invocation=1) — distinguishing delivered success payloads from false refusals and from any host-canned value (the value is computed by the fixture body and traced independently at adapter, stub, kernel, generated caller and loader; ordinary seed 7 -> 22 shows the chain computes rather than echoing the seed). Prior step seeds are not relied on.
- ABI-OUTCOME-3 evidence: on the same outcome protocol, registered seed 13 executes a real controlled `InvalidOperationException` from the fixture body, caught only inside the generated adapter on the managed side (outcome 1, dummy payload 0, stub/kernel stages 12/13, exactly one `MixedFaultException` thrown by the generated caller after the native call normally returned, would-be 40 not delivered, no success stages) and the unregistered-callback control (host creates no delegate/handle and calls no setter yet still invokes the generated caller; stub stage 14 before any call, outcome 2, exactly one `MixedMissingCallbackException`, adapter/fixture invocations 0, would-be 22 and -2147483648 not delivered) produce the two corresponding refusals, not a successful Int. The discriminating pair — the same would-be -2147483648 delivered with outcome 0 when registered and refused with outcome 2 when missing — shows discrimination is by code channel, not value. There is no managed unwinding through the C ABI (the exception never leaves the managed adapter; only the i32 code and out-payload cross, and both refusals are thrown after `nativeReturned=true` in trace order); actually acquired resources are released exactly once (registered handle acquired before the call, registration cleared then freed once after LINK5 before RESULT; missing mode acquires nothing and releases nothing).
- NOT proven and not to be credited: lend `-21` discrimination (outside this slice; Step 51 did not establish whole-Int -21 uniqueness); containment of exception types other than the controlled `InvalidOperationException` (narrow catch only); async retired-token paths; concurrent ABA; cleanup under forced GC; static ownership guarantees; exhaustive enumeration of every Int (representation property is shown in contract/IR/IL, runs exercise the former conflicting values). Results are limited to the exercised scenario and environment (identity-kernel sample, one bound adapter, synchronous single process/thread, x86_64-pc-linux-gnu, dotnet 10.0.401, pinned user-local LLVM 14 with recorded LD_LIBRARY_PATH, gcc 11.4.0). Executor verification is verify52.py 174/174 PASS exit 0 over saved artifacts; compat per-step and cumulative vs task-start a35bd10c… confined to .pdca/ (baseline make verify-frontend exit 0, 32 passed at task start, not a full gate). #105 whole remains open.
- Freeze-log disclosure (verified explicitly at packaging): `logs/external-checkpoint-copy-freeze-step52.log` was written after the pending packet was built in the same DO dispatch, so it is not among the packet pins; its current sha256 is `@@FREEZELOG_SHA@@` and its body binds `sha_src=4a6a988ee54c2cd1c239e7bcd9ffdd2f2788d52d497e0eba5e9647d3805ae1b7` with `cp_exit=0`/`cmp_exit=0` (verified by this packaging script). The Step 52 packet has no MISSING pin: `freeze_status52.py` and `copy_checkpoint_freeze52.py` existed before the packet builder ran and their packet pins are verified live below as part of all packet pins. This receipt's own builder `make_ready52.py` is post-packet packaging. Originals bound by hash in the brief below (step1 receipt + scout-104/105 snapshots) were verified unchanged at packaging. Failed runs preserved: runner1 (inspector csproj name in runner), runner2 (LLVM typed-pointer in emitted IR), verify1 (173/174, verifier-only global-search bug) — all under `logs/first-failed/`, disclosed in the observation.
"""
'''
limits = limits.replace("@@FREEZELOG_SHA@@", sha(S52 + "/logs/external-checkpoint-copy-freeze-step52.log"))
src = src[:a] + limits + src[b:]

must('freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step51.log"',
     'freezelog = STEP + "/logs/external-checkpoint-copy-freeze-step52.log"')
must('old_title = "# CHECK packet — Step 51 (PENDING primary attestation; NOT a ready receipt)"',
     'old_title = "# CHECK packet — Step 52 (PENDING primary attestation; NOT a ready receipt)"')
must('preamble = preamble.replace(old_title, "# CHECK receipt — Step 51 READY (freeze pair attested by primary)", 1)',
     'preamble = preamble.replace(old_title, "# CHECK receipt — Step 52 READY (freeze pair attested by primary)", 1)')
must('"Packet kind: Step 51 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)',
     '"Packet kind: Step 52 candidate freeze, READY receipt (freeze pair attested by primary; dispatch independent CHECK from this receipt).", 1)')
must('assert "N=51/r=1/n=1/3" in preamble', 'assert "N=52/r=1/n=1/3" in preamble')
must('orig_block = ("\\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready51.py): "',
     'orig_block = ("\\nOriginals bound unchanged at packaging (exact hashes re-verified by make_ready52.py): "')
must('header = """# CHECK receipt — Step 51 READY (freeze pair attested by primary)',
     'header = """# CHECK receipt — Step 52 READY (freeze pair attested by primary)')
must('Counters N=51/r=1/n=1/3 from status.', 'Counters N=52/r=1/n=1/3 from status.')
for bad in ["Step 51 READY", "step51-freeze", "freeze-step51"]:
    pass
open(OUT, "w", encoding="utf-8", newline="\n").write(src)
print("wrote", OUT)
