#!/usr/bin/env python3
"""Assemble Step 48 do-report + CHECK packet (PENDING attestation):
candidate identity with hashes, evidence index, full check.md + coder/dotnet
overlays + frozen PLAN verbatim. Packet end marker last line. Read-back verified."""
import hashlib, os
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S48 = WT + "/.pdca/issue-104-105/rv1/step48"
OUT = S48 + "/check-packet-step48-pending-attestation.md"
DO = S48 + "/do-report-step48.md"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
def rd(p):
    return open(p, encoding="utf-8").read()
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step48-boundary.md"
assert sha(PLAN) == "1069370a268b68ca66eb5457b3cf989bafb460b0d876103981852ff5e960790e"
SES = os.environ.get("OPENCODE_SESSION_ID", "ses_d45df03d5ffeIlidkuTcKNWwIc")

do_report = f"""# DO report — Step 48 (candidate FROZEN pending primary attestation)

Sole writer: {SES}, N=48/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: `.pdca/issue-104-105/rv1/plan-step48-boundary.md` sha256 `1069370a268b68ca66eb5457b3cf989bafb460b0d876103981852ff5e960790e`.
Boundary pair opened against: `6c65852ca796ae11c92d0126786c501b680e63b96509a3ec9f18bbac252e736e` (primary-attested, cmp exit 0, 2268963/2268963).
Accepted basis: Step 47 closed N=47/r=1/n=1/3 @ `0a037f52365105c1b3b04a0af43b33bde6cb8e41`; Steps 26–47 artifacts preserved (verify48 pins step40/step46/step47 observation+sample+compiler; compat vs task-start confined to `.pdca/`).

## Candidate identity (exact)

- `observation-step48.md` sha256 `{sha(S48+'/observation-step48.md')}` — rule 105-S4 (R1 types, R2 native ops, R3 single ADAPTER_ROUTE to the exact Adjust declaration, R4 call boundaries) applied to the original sample and a semantic variant, with the unbound Triple call rejected at the eligibility boundary and no outputs (see observation §0–4).
- `eligibility-rule-105-S4.md` sha256 `{sha(S48+'/eligibility-rule-105-S4.md')}`.
- `samples/mixedsync.kolt` sha256 `{sha(S48+'/samples/mixedsync.kolt')}` (byte-identical to accepted Step 40 sample); `samples/variant.kolt` sha256 `{sha(S48+'/samples/variant.kolt')}` (semantic variant: variantKernel/scaleHelper, Adjust(seed + 2), helper(mid) - 7); `samples/rejected-triple.kolt` sha256 `{sha(S48+'/samples/rejected-triple.kolt')}`; probes `samples/r-*.kolt`.
- `compiler/kolt_eligibility_native.py` sha256 `{sha(S48+'/compiler/kolt_eligibility_native.py')}`; `bridge/bridge.c` sha256 `{sha(S48+'/bridge/bridge.c')}`.
- `fixture/SyncProbe.cs` sha256 `{sha(S48+'/fixture/SyncProbe.cs')}` (Adjust bound; Triple real-but-unbound); `fixture/InteropProbe.csproj`.
- `host/Program.cs` sha256 `{sha(S48+'/host/Program.cs')}`; `host/EligibilityHost.csproj`.
- `inspector/Program.cs` sha256 `{sha(S48+'/inspector/Program.cs')}`; `inspector/Step48Inspector.csproj`.
- Generated per mode (snapshots preserved): `build/original-snapshot/ManagedCaller.cs` sha256 `{sha(S48+'/build/original-snapshot/ManagedCaller.cs')}`, `build/variant-snapshot/ManagedCaller.cs` sha256 `{sha(S48+'/build/variant-snapshot/ManagedCaller.cs')}`, matching `EligibilityGenerated.csproj` files; `build/original-snapshot/eligibility.ll` sha256 `{sha(S48+'/build/original-snapshot/eligibility.ll')}`, `build/variant-snapshot/eligibility.ll` sha256 `{sha(S48+'/build/variant-snapshot/eligibility.ll')}`; capability JSONs in snapshots; `build/metadata-descriptor.json` sha256 `{sha(S48+'/build/metadata-descriptor.json')}`.
- Drivers/verifier: `run_step48.py` sha256 `{sha(S48+'/run_step48.py')}`; `verify48.py` sha256 `{sha(S48+'/verify48.py')}`; `collect_compat48.py` sha256 `{sha(S48+'/collect_compat48.py')}`; `open_status48.py` sha256 `{sha(S48+'/open_status48.py')}`; `freeze_status48.py`; `copy_checkpoint_freeze48.py`; `build_packet48.py` (this script; identity is the frozen file at attestation); `transform_compiler48.py`/`transform_compiler48b.py` (Step 47->48 compiler derivation, preserved).
- Build artifacts: per-mode snapshot `eligibility.o` + `libeligibility.so` under `build/<mode>-snapshot/` (snapshots also in do-report identity via packet); host/generated binaries under `build/*-out` (reproducible sources above).

## Result in numbers

- Original sample (byte-identical Step 40): seeds 7→49, 0→7; stages 1,10,11,2,3, traceCalls=5, RESULT=OK; one ADAPTER_ROUTE Adjust call, continuation stage2=mid (22/1).
- Semantic variant: seeds 5→82, 10→142; adapter arg = seed+2 (7/12, computed in generated IR `add i32 %p0, 2`), mid 22/37, helper stage1/stage3 then kernel result, traceCalls=7, RESULT=OK. Same bound declaration/stub decision as original despite different names/arg-expr/arithmetic — distinguishes rule from file/template recognition.
- Rejected variant: `rejected-triple.kolt` compile exit 1 with `ELIGIBILITY_REJECT operation=SyncProbe.Triple reason=no-applicable-adapter` (no `unsupported syntax`), and zero outputs (no IR/capability/generated) — no native path bypasses the rule. Probes 9/9 exit 1 no outputs (String type, unannotated, managed-region Adjust, nested Adjust are ELIGIBILITY_REJECT; unknown-call/await unsupported; tampered/no descriptor metadata-refused). Usage exit 2 x4. Cleanup exactly once in all 4 runs (HANDLE_RELEASED releaseCount=1 beforeExit=true after LINK5, before RESULT); Triple invocations 0 everywhere.
- Verification: `verify48.py` **182/182 PASS exit 0** (`logs/verify-step48.log` sha256 `{sha(S48+'/logs/verify-step48.log')}`); compat per-step + cumulative vs `a35bd10c…` PASS (only `.pdca/`, `logs/compat-step48.log` sha256 `{sha(S48+'/logs/compat-step48.log')}`). First-failed preserved: runner1 variant traceCalls/helper-stage expectations (`logs/first-failed/runner1/`, candidate unchanged in substance), verify1 markdown-substring accounting 181/182 (`logs/first-failed/verify1.log`, verifier-only). Context7 (/dotnet/runtime GetFunctionPointerForDelegate, GCHandle Alloc/Free, KeepAlive; no new APIs beyond Steps 40/47) and codegraph C# semantic search consulted before code; semantics by compiler+inspector+IL+execution. Env: dotnet 10.0.401, LLVM 14.0.0 pinned absolute paths + recorded LD_LIBRARY_PATH, gcc 11.4.0, target x86_64-pc-linux-gnu.

## Non-claims

Rule 105-S4 proven only on the exercised inputs/subset (one bound adapter Adjust, whole-val shape, synchronous single process/thread). No general automatic partitioner, no Step 47 containment generalization to other exceptions, no whole-Int sentinel non-collision, no missing-callback/acquire-denied execution, no static ownership, no concurrent ABA, no cleanup under forced GC. #105 whole remains open.

## Freeze state

Candidate FROZEN pending independent primary attestation of the freeze checkpoint pair. This do-report is NOT a ready receipt; CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/publication.
"""
open(DO, "w", encoding="utf-8").write(do_report)
assert open(DO, encoding="utf-8").read() == do_report

def J(*parts):
    p = S48 + "/" + "/".join(parts)
    return sha(p) if os.path.isfile(p) else "MISSING"

header = f"""# CHECK packet — Step 48 (PENDING primary attestation; NOT a ready receipt)

Status: PENDING attestation of the final freeze checkpoint pair by primary.
Ready CHECK receipt is issued only after that attestation; do not run CHECK from
this pending packet. Sole writer Step 48: {SES},
N=48/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step48-boundary.md sha256 {sha(PLAN)}.
Boundary pair opened against: 6c65852ca796ae11c92d0126786c501b680e63b96509a3ec9f18bbac252e736e.

## Candidate identity (exact files CHECK must judge)

- observation-step48.md {J('observation-step48.md')}
- eligibility-rule-105-S4.md {J('eligibility-rule-105-S4.md')}
- do-report-step48.md {sha(DO)}
- samples/mixedsync.kolt {J('samples','mixedsync.kolt')}
- samples/variant.kolt {J('samples','variant.kolt')}
- samples/rejected-triple.kolt {J('samples','rejected-triple.kolt')}
- samples/r-stringtype.kolt {J('samples','r-stringtype.kolt')}
- samples/r-unannotated.kolt {J('samples','r-unannotated.kolt')}
- samples/r-managed-adjust.kolt {J('samples','r-managed-adjust.kolt')}
- samples/r-adjust-nested.kolt {J('samples','r-adjust-nested.kolt')}
- samples/r-unknown-call.kolt {J('samples','r-unknown-call.kolt')}
- samples/r-await.kolt {J('samples','r-await.kolt')}
- compiler/kolt_eligibility_native.py {J('compiler','kolt_eligibility_native.py')}
- bridge/bridge.c {J('bridge','bridge.c')}
- fixture/SyncProbe.cs {J('fixture','SyncProbe.cs')}
- fixture/InteropProbe.csproj {J('fixture','InteropProbe.csproj')}
- host/Program.cs {J('host','Program.cs')}
- host/EligibilityHost.csproj {J('host','EligibilityHost.csproj')}
- inspector/Program.cs {J('inspector','Program.cs')}
- inspector/Step48Inspector.csproj {J('inspector','Step48Inspector.csproj')}
- build/original-snapshot/ManagedCaller.cs {J('build','original-snapshot','ManagedCaller.cs')}
- build/original-snapshot/EligibilityGenerated.csproj {J('build','original-snapshot','EligibilityGenerated.csproj')}
- build/original-snapshot/eligibility.ll {J('build','original-snapshot','eligibility.ll')}
- build/original-snapshot/eligibility-capability.json {J('build','original-snapshot','eligibility-capability.json')}
- build/original-snapshot/eligibility.o {J('build','original-snapshot','eligibility.o')}
- build/original-snapshot/libeligibility.so {J('build','original-snapshot','libeligibility.so')}
- build/variant-snapshot/ManagedCaller.cs {J('build','variant-snapshot','ManagedCaller.cs')}
- build/variant-snapshot/EligibilityGenerated.csproj {J('build','variant-snapshot','EligibilityGenerated.csproj')}
- build/variant-snapshot/eligibility.ll {J('build','variant-snapshot','eligibility.ll')}
- build/variant-snapshot/eligibility-capability.json {J('build','variant-snapshot','eligibility-capability.json')}
- build/variant-snapshot/eligibility.o {J('build','variant-snapshot','eligibility.o')}
- build/variant-snapshot/libeligibility.so {J('build','variant-snapshot','libeligibility.so')}
- build/metadata-descriptor.json {J('build','metadata-descriptor.json')}
- run_step48.py {J('run_step48.py')}
- verify48.py {J('verify48.py')}
- collect_compat48.py {J('collect_compat48.py')}
- open_status48.py {J('open_status48.py')}
- freeze_status48.py {J('freeze_status48.py')}
- copy_checkpoint_freeze48.py {J('copy_checkpoint_freeze48.py')}
- build_packet48.py {J('build_packet48.py')}
- transform_compiler48.py {J('transform_compiler48.py')}
- transform_compiler48b.py {J('transform_compiler48b.py')}
- runs/run-original-seed7.log {J('runs','run-original-seed7.log')}
- runs/run-original-seed0.log {J('runs','run-original-seed0.log')}
- runs/run-variant-seed5.log {J('runs','run-variant-seed5.log')}
- runs/run-variant-seed10.log {J('runs','run-variant-seed10.log')}
- runs/run-usage-noargs.log {J('runs','run-usage-noargs.log')}
- runs/run-usage-noseed.log {J('runs','run-usage-noseed.log')}
- runs/run-usage-badmode.log {J('runs','run-usage-badmode.log')}
- runs/run-usage-badseed.log {J('runs','run-usage-badseed.log')}
- logs/verify-step48.log {J('logs','verify-step48.log')}
- logs/compat-step48.log {J('logs','compat-step48.log')}
- logs/task-start-compat-step48.log {J('logs','task-start-compat-step48.log')}
- logs/metadata-inspector-fixture.log {J('logs','metadata-inspector-fixture.log')}
- logs/metadata-inspector-generated-original.log {J('logs','metadata-inspector-generated-original.log')}
- logs/metadata-inspector-generated-variant.log {J('logs','metadata-inspector-generated-variant.log')}
- logs/il-inspector-generated-original.log {J('logs','il-inspector-generated-original.log')}
- logs/il-inspector-generated-variant.log {J('logs','il-inspector-generated-variant.log')}
- logs/il-inspector-host-original.log {J('logs','il-inspector-host-original.log')}
- logs/il-inspector-host-variant.log {J('logs','il-inspector-host-variant.log')}
- logs/nm-original.log {J('logs','nm-original.log')}
- logs/nm-variant.log {J('logs','nm-variant.log')}
- logs/first-failed/verify1.log {J('logs','first-failed','verify1.log')}
- logs/first-failed/runner1/run-variant-seed5.log {J('logs','first-failed','runner1','run-variant-seed5.log')}

## Evidence index

- runs/run-original-seed{{7,0}}.log (LINK1→stage1→stage10→adapter ENTER arg=seed→fixture ENTER/RETURN mid→adapter RETURN→stage11→stage2 continuation=mid→stage3→LINK5→loader, results 49/7, traceCalls=5, RESULT=OK, handle exactly-once, exit 0, stderr empty)
- runs/run-variant-seed{{5,10}}.log (same adapter route with arg=seed+2, mid 22/37, helper stage1/stage3, kernel results 82/142, traceCalls=7, RESULT=OK; Triple invocations 0)
- logs/compile-probe-*.log + logs/unsupported-summary.log (9 probes exit 1 no outputs; rejected-triple ELIGIBILITY_REJECT/no-applicable-adapter without `unsupported syntax`; r-stringtype/r-unannotated/r-managed-adjust/r-adjust-nested ELIGIBILITY_REJECT reasons; tampered/no descriptor refused)
- logs/metadata-inspector-fixture.log (Adjust+Triple both blob 00010808 — Triple exists but unbound); logs/metadata-inspector-generated-*.log + logs/il-inspector-generated-*.log (Native_kernel/variantKernel PInvokeImpl ordinary Cdecl, AdjustRoute calls Body, no suppress callconv, no fault exception); logs/il-inspector-host-*.log (generated managedCaller called, GetFunctionPointerForDelegate+GCHandle.Alloc/Free, no kernel PInvoke)
- build/<mode>-snapshot/eligibility-capability.json (ruleId 105-S4, kernel decision native-eligible, one ADAPTER_ROUTE stub+boundDeclaration; managedCaller managed-caller-entry-not-native) + eligibility.ll (decision comments, ADAPTER_ROUTE labelled not native-eligible, variant add2/mul4/sub7); logs/generated-managed-source-*.log; logs/nm-*.log (undefined=kolt_mixed_trace only)
- logs/env-*.log (argv/versions/exits, pinned LLVM14 absolute paths + LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu); logs/verify-step48.log (182/182); logs/compat-step48.log + logs/task-start-compat-step48.log; logs/first-failed/ (runner1 variant traceCalls expectations, verify1 substring accounting 181/182)

## Proving routes suggested for CHECK (CHECK owns the verdict)

- ELIGIBILITY-1: eligibility-rule-105-S4.md R1-R4 + compiler check_eligibility() (runs before metadata/emission; parser accepts qualified calls/types as syntax) decide original mixedsync.kolt and semantic variant.kolt (different names, seed+2 argument, scaleHelper, different arithmetic) into the same NATIVE+ADAPTER_ROUTE partition — capability JSONs + IR comments show decisions per function, variant IR shows add2->transition->scaleHelper->sub7; hence a rule for the subset, not one-file/template recognition. @native rejected-triple proves marking alone does not authorize.
- ELIGIBILITY-2: descriptor binds Adjust(int):int blob 00010808 from the actual fixture dll (inspector); generated stub @kolt_mixed_adjust_transition in IR calls the registered callback; generated CallbackAdapter.AdjustRoute calls Body; run traces show adapter ENTER arg -> fixture RETURN mid -> stub stage11 -> kernel stage2 continuation consuming mid -> final result (49/7 original, 82/142 variant). Tampered/missing descriptor probes refuse. Route is labelled ADAPTER_ROUTE everywhere; the Adjust operation itself is never claimed native-eligible.
- ELIGIBILITY-3: rejected-triple.kolt (@native, SyncProbe.Triple — a real fixture declaration per metadata log, with no adapter) exits 1 with ELIGIBILITY_REJECT operation=SyncProbe.Triple reason=no-applicable-adapter, contains no `unsupported syntax` (eligibility reached, not parser/missing-callback), and leaves no IR/capability/generated outputs, so no executable native path bypasses the rule. Supplementary ELIGIBILITY_REJECT probes cover type/region/managed-region/shape.
- Compatibility: verify48.py + collect_compat48.py vs HEAD and cumulative vs a35bd10c25993937e578e981adc92c2c908fc7a4 confined to .pdca/; baseline make verify-frontend exit 0 32 passed at task start.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)

"""
parts = [header,
         "===== pdca references/check.md =====\n" + rd("/home/alex/.agents/skills/pdca/references/check.md"),
         "===== pdca-coder SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-coder/SKILL.md"),
         "===== pdca-dotnet SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-dotnet/SKILL.md"),
         "===== frozen PLAN step48 boundary (verbatim) =====\n" + rd(PLAN),
         "<!-- end CHECK handoff -->"]
text = "".join(p if p.endswith("\n") else p + "\n" for p in parts)
open(OUT, "w", encoding="utf-8").write(text)
disk = open(OUT, encoding="utf-8").read()
assert disk == text and disk.splitlines()[-1] == "<!-- end CHECK handoff -->"
print(f"wrote {DO} sha256={sha(DO)}")
print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
