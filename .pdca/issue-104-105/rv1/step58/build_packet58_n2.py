#!/usr/bin/env python3
"""Assemble Step 58 CORRECTIVE (n=2) do-report + CHECK packet (PENDING
attestation) for recheck: candidate identity with hashes, evidence index
(incl. preserved n=1 snapshot + negative diagnostic baseline and round-2
diagnostic on corrected build), full check.md + coder/dotnet overlays +
frozen PLAN verbatim. Packet end marker last line. Read-back verified."""
import hashlib, os
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S58 = WT + "/.pdca/issue-104-105/rv1/step58"
OUT = S58 + "/check-packet-step58-pending-attestation.md"
DO = S58 + "/do-report-step58.md"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
def rd(p):
    return open(p, encoding="utf-8").read()
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step58-boundary.md"
assert sha(PLAN) == "3e65ddd4eb54d0fa6bd20fb4cff1a9f4b0811b44e8e124e2f4f02be0d23ee281"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
assert SES.startswith("ses_"), SES
BA = "35016620fc9544b85d6c252cecfea429d8cba6028095ad8a66820fbcdad33da7"

do_report = f"""# DO report — Step 58 CORRECTIVE n=2 (candidate FROZEN pending primary attestation)

Sole writer: {SES}, N=58/r=1/n=2/3 (corrective fix 1; advanced n=1->2 at start of substantive correction), manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: `.pdca/issue-104-105/rv1/plan-step58-boundary.md` sha256 `3e65ddd4eb54d0fa6bd20fb4cff1a9f4b0811b44e8e124e2f4f02be0d23ee281`.
Attested round-1 pair before correction: `{BA}` (cmp exit 0, 2784425/2784425; superseding e7a9f8ec pair).
Defect: `105-SYNC-CONTAIN-2/callback-fault-diagnostic` — first confirmed at n=1/3 by recheck CHECK (`not accepted`, ses_d455bc17fffeN9NfYz56q6xR8H), no prior fix (verified in status history before editing: Step 58 Defect history was none). Fix 1: protected Message diagnostic read in the generated adapter catch (try/catch around ex.Message with `<message-getter-threw>` fallback) so diagnostic handling cannot interrupt conversion to fault. n=1 candidate preserved in `n1-snapshots/` (incl. negative seed-41 diagnostic trace) before any edit/rerun; Steps 26–57 artifacts preserved.

## Candidate identity (exact)

- `observation-step58.md` sha256 `{sha(S58+'/observation-step58.md')}` — corrected candidate: ONE common catch (System.Exception) handler with protected Message read; both fixture types on one corrected build; seed-41 diagnostic scenario now completes fault=1 with native refusal, exactly one caller refusal and exactly-once cleanup (see observation §0–5, §4b).
- `samples/unifiedfaultsync.kolt` sha256 `{sha(S58+'/samples/unifiedfaultsync.kolt')}` (byte-identical to Step 57, unchanged); probes `samples/r-*.kolt`, `samples/rejected-triple.kolt`.
- `compiler/kolt_unifiedfault_native.py` sha256 `{sha(S58+'/compiler/kolt_unifiedfault_native.py')}` (n=2 successor: eligibility/shape/outcome unchanged; protected Message read + capability containmentRule update); `fix58_n2.py` sha256 `{sha(S58+'/fix58_n2.py')}`; `snapshot_n1_58.py` sha256 `{sha(S58+'/snapshot_n1_58.py')}`; `open_corrective58.py` sha256 `{sha(S58+'/open_corrective58.py')}`; `transform58.py` sha256 `{sha(S58+'/transform58.py')}`; `bridge/bridge.c` sha256 `{sha(S58+'/bridge/bridge.c')}` (unchanged).
- `fixture/SyncProbe.cs` sha256 `{sha(S58+'/fixture/SyncProbe.cs')}` (unchanged from n=1); `host/Program.cs` sha256 `{sha(S58+'/host/Program.cs')}` (unchanged); `host/UnifiedFaultHost.csproj` sha256 `{sha(S58+'/host/UnifiedFaultHost.csproj')}`.
- `inspector/Program.cs` sha256 `{sha(S58+'/inspector/Program.cs')}`; `inspector/Step58Inspector.csproj` sha256 `{sha(S58+'/inspector/Step58Inspector.csproj')}`.
- Generated: `build/generated/ManagedCaller.cs` sha256 `{sha(S58+'/build/generated/ManagedCaller.cs')}` (protected Message read; zero FormatException/InvalidOperationException strings) + `build/generated/UnifiedFaultGenerated.csproj` sha256 `{sha(S58+'/build/generated/UnifiedFaultGenerated.csproj')}`; `build/unifiedfault.ll` sha256 `{sha(S58+'/build/unifiedfault.ll')}` (unchanged from n=1); capability `build/unifiedfault-capability.json` sha256 `{sha(S58+'/build/unifiedfault-capability.json')}`; `build/unifiedfault.o` sha256 `{sha(S58+'/build/unifiedfault.o')}`; `build/libunifiedfault.so` sha256 `{sha(S58+'/build/libunifiedfault.so')}` (unchanged native library).
- Drivers/verifier: `run_step58.py` sha256 `{sha(S58+'/run_step58.py')}`; `verify58.py` sha256 `{sha(S58+'/verify58.py')}` (n=2: protected-read + snapshot + round2-diag checks); `collect_compat58.py` sha256 `{sha(S58+'/collect_compat58.py')}`; `freeze_correct58.py` sha256 `{sha(S58+'/freeze_correct58.py')}`; `copy_checkpoint_freeze58_n2.py` sha256 `{sha(S58+'/copy_checkpoint_freeze58_n2.py')}`; `build_packet58_n2.py` (this script; identity is the frozen file at attestation).
- Preserved n=1: `n1-snapshots/manifest.log` sha256 `{sha(S58+'/n1-snapshots/manifest.log')}` + snapshot copies (n=1 do-report/packet/ready/recheck-ready/observation/compiler/generated/verify/summary + negative diagnostic trace/report/summary).
- Corrective diagnostic: `evidence-round2/evidence-report-step58-round2.md` sha256 `{sha(S58+'/evidence-round2/evidence-report-step58-round2.md')}`; `evidence-round2/runs/run-diag-seed41-badmessage.log` sha256 `{sha(S58+'/evidence-round2/runs/run-diag-seed41-badmessage.log')}`; `evidence-round2/logs/diag-summary.log` sha256 `{sha(S58+'/evidence-round2/logs/diag-summary.log')}`; `evidence-round2/run_diag58.py` sha256 `{sha(S58+'/evidence-round2/run_diag58.py')}` (diag fixture/host sources byte-identical to round 1).
- Negative baseline (unchanged): `evidence-round1/runs/run-diag-seed41-badmessage.log` sha256 `{sha(S58+'/evidence-round1/runs/run-diag-seed41-badmessage.log')}` (SIGABRT exit=-6 on n=1).

## Result in numbers

- Corrective diagnostic (same seed-41 scenario, corrected build; fresh process exit 0, stderr empty, single pid/osTid): HANDLE_ACQUIRED -> LINK1 stages 1/10 -> CALLBACK_ADAPTER_ENTER -> DIAG_FIXTURE_THROW BadMessageException -> DIAG_MESSAGE_GETTER_ATTEMPT (second ordinary exception from getter) -> CALLBACK_ADAPTER_CATCH exceptionMessage=<message-getter-threw> outcome=1 payload=0 -> stages 12/13 (no 11/2/3) -> LINK5 outcome=1 nativeReturned=true -> exactly one MixedFaultException (DIAG_CALLER_FAULT_OBSERVED) -> would-be 124 observed=fault -> CALLBACK_CLEARED/HANDLE_RELEASED exactly once before RESULT=DIAG_COMPLETED. n=1 baseline on the same scenario: exit=-6 SIGABRT, no catch/native/caller/cleanup markers (preserved).
- Targets on corrected build (fresh processes, exit 0): seed 29 System.FormatException and seed 30 System.InvalidOperationException, each throw->common-handler catch (same type/message)→stages 12/13→LINK5→exactly one MixedFaultException→handle once→RESULT=FAULT_CONTAINED (would-be 88/91 not delivered; each stdout absent the other type). Same-build binding via summary hashes re-verified by verify58.
- Preserved success: seed 7 -> 22 outcome=0; seed -2147483648 -> -2147483647 outcome=0 (traceCalls=5). Missing seed 7 -> outcome=2 stage14, no body. Probes 9/9 exit 1; usage 4x exit 2.
- Verification: `verify58.py` **211/211 PASS exit 0** (`logs/verify-step58.log` sha256 `{sha(S58+'/logs/verify-step58.log')}`) incl. protected-read, snapshot-manifest and round2-diag checks; compat per-step+cumulative PASS (`logs/compat-step58.log` sha256 `{sha(S58+'/logs/compat-step58.log')}`). No verify first-failure at n=2 (211/211 first run); n=1 first verify 195/196 preserved in snapshot/first-pass. Context7/codegraph from Step 58 DO dispatch applicable (no new APIs in fix; local try/catch around property read).

## Non-claims

Proven only on exercised scenarios (identity-kernel sample, one bound adapter, common handler with protected Message read, fixture types seeds 29/30 + diagnostic BadMessage type seed 41, single thread/process). Not claimed: other throwing diagnostic accessors (StackTrace/ToString), fatal process failures, other ABI paths, general CLR lowering, async paths, concurrent release/ABA, forced-GC cleanup, static ownership. Defect closure verdict belongs to recheck CHECK. #105 whole remains open.

## Freeze state

Corrected candidate FROZEN pending independent primary attestation of the freeze checkpoint pair. This do-report is NOT a ready receipt; recheck CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/publication.
"""
open(DO, "w", encoding="utf-8").write(do_report)
assert open(DO, encoding="utf-8").read() == do_report

def J(*parts):
    p = S58 + "/" + "/".join(parts)
    return sha(p) if os.path.isfile(p) else "MISSING"

identity = [
    ("observation-step58.md", J("observation-step58.md")),
    ("do-report-step58.md", sha(DO)),
    ("samples/unifiedfaultsync.kolt", J("samples", "unifiedfaultsync.kolt")),
    ("samples/rejected-triple.kolt", J("samples", "rejected-triple.kolt")),
    ("samples/r-adjust-nested.kolt", J("samples", "r-adjust-nested.kolt")),
    ("samples/r-await.kolt", J("samples", "r-await.kolt")),
    ("samples/r-managed-adjust.kolt", J("samples", "r-managed-adjust.kolt")),
    ("samples/r-stringtype.kolt", J("samples", "r-stringtype.kolt")),
    ("samples/r-unannotated.kolt", J("samples", "r-unannotated.kolt")),
    ("samples/r-unknown-call.kolt", J("samples", "r-unknown-call.kolt")),
    ("compiler/kolt_unifiedfault_native.py", J("compiler", "kolt_unifiedfault_native.py")),
    ("fix58_n2.py", J("fix58_n2.py")),
    ("snapshot_n1_58.py", J("snapshot_n1_58.py")),
    ("open_corrective58.py", J("open_corrective58.py")),
    ("transform58.py", J("transform58.py")),
    ("bridge/bridge.c", J("bridge", "bridge.c")),
    ("fixture/SyncProbe.cs", J("fixture", "SyncProbe.cs")),
    ("fixture/InteropProbe.csproj", J("fixture", "InteropProbe.csproj")),
    ("host/Program.cs", J("host", "Program.cs")),
    ("host/UnifiedFaultHost.csproj", J("host", "UnifiedFaultHost.csproj")),
    ("inspector/Program.cs", J("inspector", "Program.cs")),
    ("inspector/Step58Inspector.csproj", J("inspector", "Step58Inspector.csproj")),
    ("build/generated/ManagedCaller.cs", J("build", "generated", "ManagedCaller.cs")),
    ("build/generated/UnifiedFaultGenerated.csproj", J("build", "generated", "UnifiedFaultGenerated.csproj")),
    ("build/unifiedfault.ll", J("build", "unifiedfault.ll")),
    ("build/unifiedfault-capability.json", J("build", "unifiedfault-capability.json")),
    ("build/unifiedfault.o", J("build", "unifiedfault.o")),
    ("build/libunifiedfault.so", J("build", "libunifiedfault.so")),
    ("build/metadata-descriptor.json", J("build", "metadata-descriptor.json")),
    ("run_step58.py", J("run_step58.py")),
    ("verify58.py", J("verify58.py")),
    ("collect_compat58.py", J("collect_compat58.py")),
    ("freeze_correct58.py", J("freeze_correct58.py")),
    ("copy_checkpoint_freeze58_n2.py", J("copy_checkpoint_freeze58_n2.py")),
    ("build_packet58_n2.py", J("build_packet58_n2.py")),
    ("n1-snapshots/manifest.log", J("n1-snapshots", "manifest.log")),
    ("n1-snapshots/run-diag-seed41-badmessage-negative-n1.log", J("n1-snapshots", "run-diag-seed41-badmessage-negative-n1.log")),
    ("runs/run-registered-seed29-unified-fault-format.log", J("runs", "run-registered-seed29-unified-fault-format.log")),
    ("runs/run-registered-seed30-unified-fault-invalidoperation.log", J("runs", "run-registered-seed30-unified-fault-invalidoperation.log")),
    ("runs/run-registered-seed7.log", J("runs", "run-registered-seed7.log")),
    ("runs/run-registered-seed-2147483648-extreme.log", J("runs", "run-registered-seed-2147483648-extreme.log")),
    ("runs/run-missing-seed7.log", J("runs", "run-missing-seed7.log")),
    ("runs/run-usage-noargs.log", J("runs", "run-usage-noargs.log")),
    ("runs/run-usage-noseed.log", J("runs", "run-usage-noseed.log")),
    ("runs/run-usage-badmode.log", J("runs", "run-usage-badmode.log")),
    ("runs/run-usage-badseed.log", J("runs", "run-usage-badseed.log")),
    ("evidence-round1/runs/run-diag-seed41-badmessage.log", J("evidence-round1", "runs", "run-diag-seed41-badmessage.log")),
    ("evidence-round1/evidence-report-step58-round1.md", J("evidence-round1", "evidence-report-step58-round1.md")),
    ("evidence-round2/evidence-report-step58-round2.md", J("evidence-round2", "evidence-report-step58-round2.md")),
    ("evidence-round2/runs/run-diag-seed41-badmessage.log", J("evidence-round2", "runs", "run-diag-seed41-badmessage.log")),
    ("evidence-round2/logs/diag-summary.log", J("evidence-round2", "logs", "diag-summary.log")),
    ("evidence-round2/run_diag58.py", J("evidence-round2", "run_diag58.py")),
    ("logs/verify-step58.log", J("logs", "verify-step58.log")),
    ("logs/compat-step58.log", J("logs", "compat-step58.log")),
    ("logs/task-start-compat-step58.log", J("logs", "task-start-compat-step58.log")),
    ("logs/unifiedfault-summary.log", J("logs", "unifiedfault-summary.log")),
    ("logs/metadata-inspector-generated.log", J("logs", "metadata-inspector-generated.log")),
    ("logs/metadata-inspector-host.log", J("logs", "metadata-inspector-host.log")),
    ("logs/il-inspector-generated.log", J("logs", "il-inspector-generated.log")),
    ("logs/nm-unifiedfault.log", J("logs", "nm-unifiedfault.log")),
]
id_lines = "\n".join(f"- {name} {h}" for name, h in identity)

header = f"""# CHECK packet — Step 58 CORRECTIVE n=2 (PENDING primary attestation; NOT a ready receipt)

Status: PENDING attestation of the final freeze checkpoint pair by primary.
Ready recheck receipt is issued only after that attestation; do not run CHECK from
this pending packet. Sole writer Step 58 (corrective): {SES},
N=58/r=1/n=2/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step58-boundary.md sha256 {sha(PLAN)}.
Attested round-1 pair before correction: {BA}.
Prior CHECK: not accepted at n=1/3 (ses_d455bc17fffeN9NfYz56q6xR8H; defect 105-SYNC-CONTAIN-2/callback-fault-diagnostic confirmed by round-1 diagnostic, first occurrence, no prior fix).

## Candidate identity (exact files CHECK must judge)

{id_lines}

## Evidence index

- evidence-round2/runs/run-diag-seed41-badmessage.log (CORRECTED diagnostic, exit 0: throw BadMessageException -> DIAG_MESSAGE_GETTER_ATTEMPT -> CALLBACK_ADAPTER_CATCH exceptionMessage=<message-getter-threw> outcome=1 -> stages12/13 -> LINK5 nativeReturned=true -> exactly one DIAG_CALLER_FAULT_OBSERVED -> cleared/released once -> RESULT=DIAG_COMPLETED observed=fault, would-be 124)
- n1-snapshots/manifest.log + evidence-round1/runs/run-diag-seed41-badmessage.log (PRESERVED NEGATIVE n=1 baseline: SIGABRT exit=-6, no catch/native/caller/cleanup after getter attempt; snapshot copies verified by verify58 manifest checks)
- runs/run-registered-seed29-unified-fault-format.log + run-registered-seed30-unified-fault-invalidoperation.log (CORRECTED build targets: same chains as n=1, common handler, would-be 88/91 not delivered, handle once; same-build summary/logs/unifiedfault-summary.log)
- runs/run-registered-seed7.log + run-registered-seed-2147483648-extreme.log (success preserved outcome=0) + runs/run-missing-seed7.log (outcome=2 control)
- build/generated/ManagedCaller.cs (catch (Exception ex) with PROTECTED Message read: try {{ message = ex.Message; }} catch (Exception) {{ message = "<message-getter-threw>"; }}; zero fixture type names; no unprotected exceptionMessage={{ex.Message}}) + build/unifiedfault-capability.json (containmentRule incl. protected-read clause) + logs/il-inspector-generated.log
- build/unifiedfault.ll (UNCHANGED from n=1, opt verify exit 0) + logs/nm-unifiedfault.log (undefined only kolt_mixed_trace)
- logs/compile-probe-*.log (9 probes exit 1) + runs/run-usage-*.log (exit 2 x4); logs/env-*.log; logs/verify-step58.log (211/211 PASS); logs/compat-step58.log + logs/task-start-compat-step58.log; evidence-round1/evidence-report-step58-round1.md + evidence-round2/evidence-report-step58-round2.md

## Proving routes suggested for CHECK (CHECK owns the verdict)

- Defect route (105-SYNC-CONTAIN-2/callback-fault-diagnostic): compare preserved n=1 negative trace (evidence-round1 + n1-snapshots, SIGABRT after DIAG_MESSAGE_GETTER_ATTEMPT, stack get_Message at ContainedAdjust ManagedCaller.cs:89-n1) with corrected round-2 trace (same seed-41 scenario/sources, now CALLBACK_ADAPTER_CATCH exceptionMessage=<message-getter-threw> outcome=1 before C-ABI return, stages 12/13, LINK5 nativeReturned=true, exactly one caller refusal, cleanup once, exit 0 stderr empty). Confirm in compiler/generated/capability that the ONLY Message read on the conversion path is the protected try/catch read (no unprotected ex.Message interpolation remains), outcome/payload separation unchanged (code 1 separate, dummy payload 0, would-be 124 not delivered as success).
- 105-SYNC-CONTAIN-1 (no regression): corrected-build targets seed29 FormatException / seed30 InvalidOperationException on one build (summary hashes, same host exe/LD_LIBRARY_PATH), native-entered callback, each stdout absent the other type.
- 105-SYNC-CONTAIN-3 (no regression): handle exactly once in targets + diag round2 + successes; success/extreme outcome=0 preserved; missing outcome=2 distinct.
- Compatibility: verify58 + collect_compat58 vs HEAD and cumulative vs a35bd10c… confined to .pdca/.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)

"""
parts = [header,
         "===== pdca references/check.md =====\n" + rd("/home/alex/.agents/skills/pdca/references/check.md"),
         "===== pdca-coder SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-coder/SKILL.md"),
         "===== pdca-dotnet SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-dotnet/SKILL.md"),
         "===== frozen PLAN step58 boundary (verbatim) =====\n" + rd(PLAN),
         "<!-- end CHECK handoff -->"]
text = "".join(p if p.endswith("\n") else p + "\n" for p in parts)
open(OUT, "w", encoding="utf-8").write(text)
disk = open(OUT, encoding="utf-8").read()
assert disk == text and disk.splitlines()[-1] == "<!-- end CHECK handoff -->"
print(f"wrote {DO} sha256={sha(DO)}")
print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} last_line_ok=True")
