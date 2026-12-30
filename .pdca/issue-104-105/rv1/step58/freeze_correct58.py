#!/usr/bin/env python3
"""Step 58 corrective (n=2) sole-writer freeze: append corrective DO
result to Step 58 record, update CHECK record with confirmed-defect
route, Changed files + progress rows. Candidate/counters otherwise
unchanged (N=58/r=1/n=2/3). After this write: external checkpoint
copy only, then status unchanged."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
S58 = WT + "/.pdca/issue-104-105/rv1/step58"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD = "6fe6470f5170045f29fd5507e88dc31d06967f9d"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
OBS = sha(S58 + "/observation-step58.md"); DO = sha(S58 + "/do-report-step58.md")
PKT = sha(S58 + "/check-packet-step58-pending-attestation.md")
VER = sha(S58 + "/logs/verify-step58.log")
COMP = sha(S58 + "/compiler/kolt_unifiedfault_native.py")
DIAG2 = sha(S58 + "/evidence-round2/runs/run-diag-seed41-badmessage.log")
EVREP2 = sha(S58 + "/evidence-round2/evidence-report-step58-round2.md")
top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=WT, capture_output=True, text=True).stdout.strip()
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=WT, capture_output=True, text=True).stdout.strip()
assert top == WT and head == HEAD and SES.startswith("ses_"), (top, head, SES)
t = open(STATUS, encoding="utf-8").read()
assert "### Step 58\n" in t
def rep(old, new, cnt=1):
    global t
    assert t.count(old) == cnt, (t.count(old), old[:200])
    t = t.replace(old, new, cnt)
def rep_in_step58(old, new):
    global t
    i = t.index("### Step 58\n")
    assert t[i:].count(old) == 1, (t[i:].count(old), old[:200])
    j = t.index(old, i)
    t = t[:j] + new + t[j + len(old):]

corrective = (f"Corrective n=2 (fix 1 for confirmed defect `105-SYNC-CONTAIN-2/callback-fault-diagnostic`; n=1 snapshots preserved before editing in `n1-snapshots/` incl. negative seed-41 trace): generated adapter catch now PROTECTS the Message diagnostic read — `try {{ message = ex.Message; }} catch (Exception) {{ message = \"<message-getter-threw>\"; }}` (compiler/kolt_unifiedfault_native.py sha256 {COMP}, fix58_n2.py asserted replacements; generated ManagedCaller.cs has no unprotected exceptionMessage={{ex.Message}}, still zero fixture type names; capability containmentRule updated; native IR/lib unchanged sha256 ll 65cf3668…/lib 499d408d…). Same seed-41 diagnostic scenario on corrected build (evidence-only body byte-identical to round 1; `evidence-round2/runs/run-diag-seed41-badmessage.log` sha256 {DIAG2}): throw BadMessageException -> DIAG_MESSAGE_GETTER_ATTEMPT -> CALLBACK_ADAPTER_CATCH exceptionMessage=<message-getter-threw> outcome=1 payload=0 -> stages 12/13 (no success stages) -> LINK5 nativeReturned=true -> exactly one MixedFaultException after native return -> CALLBACK_CLEARED/HANDLE_RELEASED exactly once -> RESULT=DIAG_COMPLETED observed=fault would-be 124, exit 0 stderr empty (vs preserved n=1 baseline SIGABRT exit=-6 with no catch/native/caller/cleanup). Affected targets rerun on corrected build with no regression: seed29 FormatException + seed30 InvalidOperationException common-handler fault=1 (would-be 88/91 not delivered, handle once each), success seed7/extreme outcome=0 preserved, missing outcome=2 distinct. Verify 211/211 PASS exit 0 (logs/verify-step58.log sha256 {VER}; incl. snapshot-manifest + protected-read + round2-diag checks; first run clean at n=2); compat per-step+cumulative PASS confined to .pdca/. Candidate FROZEN pending primary attestation + recheck: observation-step58.md sha256 {OBS}; do-report-step58.md sha256 {DO}; check-packet-step58-pending-attestation.md sha256 {PKT} (PENDING). Defect closure verdict belongs to recheck CHECK; #105 remains open.")
rep_in_step58("summary `logs/diag-summary.log` sha256 2a4f91dfcdd6bc1bdc47b3b0b65063377e305b84bcc0053881e4a627d8c0c35b.",
               "summary `logs/diag-summary.log` sha256 2a4f91dfcdd6bc1bdc47b3b0b65063377e305b84bcc0053881e4a627d8c0c35b.\n\n" + corrective)
rep_in_step58("замороженный кандидат неизменен (bindings до/после равны), #105 остаётся открытым",
              "замороженный кандидат неизменен (bindings до/после равны), #105 остаётся открытым; recheck round 2 at n=2/3: not accepted (CHECK ses_d455bc17fffeN9NfYz56q6xR8H; 105-SYNC-CONTAIN-1 met, -2 unmet confirmed defect 105-SYNC-CONTAIN-2/callback-fault-diagnostic (Message read inside handler interrupted conversion, SIGABRT exit=-6, no native return), -3 unmet as consequence in seed-41 call (handle acquired, cleanup did not occur) → corrective DO fix 1 at n=2 (protected Message read, see DO result) executed; recheck CHECK pending on corrected candidate; counters N=58/r=1/n=2/3")
rep_in_step58("build/* (diag/host выходы)",
              "build/* (diag/host выходы)\n- .pdca/issue-104-105/rv1/step58/ (corrective n=2) → snapshot_n1_58.py; open_corrective58.py; fix58_n2.py; n1-snapshots/* (manifest + preserved n=1 candidate/evidence incl. negative trace); compiler/kolt_unifiedfault_native.py (fix 1 protected Message read); build/generated/ManagedCaller.cs+unifiedfault-capability.json+generated-out dll (corrected; ll/lib unchanged); evidence-round2/* (same seed-41 diagnostic now fault=1 exit0); logs/*+runs/* перезаписаны исправленным прогоном (n=1 копии в n1-snapshots/); verify58.py расширен (211 checks); observation-step58.md/do-report-step58.md/check-packet-step58-pending-attestation.md пересобраны на n=2; freeze_correct58.py/copy_checkpoint_freeze58_n2.py/build_packet58_n2.py")
row1 = (f"{NOW} | DO | r1 | n=2 | source-dependent evidence recorded (recording-time row; per-log UTC inside logs): opened corrective Step 58 at n=2/3 by sole writer {SES} for confirmed defect 105-SYNC-CONTAIN-2/callback-fault-diagnostic (first confirmed at n=1/3 by recheck CHECK ses_d455bc17fffeN9NfYz56q6xR8H, no prior fix — history verified before editing; defect history now records key with fix count 1 pending recheck); n=1 preserved BEFORE substantive correction in step58/n1-snapshots/ (snapshot_n1_58.py; manifest.log sha256 0107a29e… incl. negative seed-41 trace sha256 0082adf0… exit=-6 baseline); fix58_n2.py applied asserted replacements to compiler/kolt_unifiedfault_native.py sha256 {COMP}: generated adapter catch protects Message read (try {{ message = ex.Message; }} catch (Exception) {{ message = \"<message-getter-threw>\"; }}), capability containmentRule + scope comment updated, no unprotected exceptionMessage={{ex.Message}} remains, outcome/payload separation unchanged, native IR/lib byte-identical to n=1 (ll 65cf3668…, lib 499d408d…); rerun on corrected build: run_step58.py failures=[] exit 0 (targets seed29 FormatException/seed30 InvalidOperationException fault=1 would-be 88/91 not delivered handle once each, success seed7/extreme outcome=0, missing outcome=2, probes 9/9 exit1, usage 4x exit2); same seed-41 diagnostic scenario rerun in evidence-round2/ (diag sources byte-identical to round1, bindings before/after equal): DIAG_FIXTURE_THROW -> DIAG_MESSAGE_GETTER_ATTEMPT -> CALLBACK_ADAPTER_CATCH exceptionMessage=<message-getter-threw> outcome=1 payload=0 -> stages12/13 -> LINK5 nativeReturned=true -> exactly one MixedFaultException -> cleared/released once -> RESULT=DIAG_COMPLETED observed=fault would-be124 exit0 stderr empty (preserved n=1 baseline SIGABRT exit=-6 no markers); verify58.py 211/211 PASS exit 0 first run at n=2 (snapshot manifest + protected-read + round2 checks); compat PASS confined to .pdca/; pinned LLVM14, dotnet 10.0.401, target x86_64-pc-linux-gnu, no provisioning; other throwing accessors/fatal/other-ABI/async/ABA/forced-GC NOT claimed; defect closure verdict belongs to recheck CHECK | step58/observation-step58.md; step58/build/generated/ManagedCaller.cs; step58/runs/run-registered-seed29-unified-fault-format.log; run-registered-seed30-unified-fault-invalidoperation.log; step58/evidence-round2/runs/run-diag-seed41-badmessage.log (sha256 {DIAG2}); step58/evidence-round1/runs/run-diag-seed41-badmessage.log (preserved negative); step58/n1-snapshots/manifest.log; logs/verify-step58.log\n")
row2 = (f"{NOW} | DO | r1 | n=2 | Step 58 corrective candidate FROZEN pending primary attestation (observation sha256 {OBS}; do-report sha256 {DO}; check-packet sha256 {PKT} — PENDING, not ready receipt; verify 211/211 PASS, compat PASS, protected Message read fixes confirmed defect path on same seed-41 scenario (fault=1 native return one caller refusal cleanup once exit0), targets/success/missing no regression); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; recheck CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/publication | step58/do-report-step58.md; step58/check-packet-step58-pending-attestation.md; logs/external-checkpoint-copy-freeze58-n2.log (written at copy)\n")
if not t.endswith("\n"):
    t += "\n"
t = t + row1 + row2
open(STATUS, "w", encoding="utf-8").write(t)
print(f"froze step58 corrective n=2 utc={NOW} obs={OBS} do={DO} pkt={PKT} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
