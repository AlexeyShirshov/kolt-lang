#!/usr/bin/env python3
"""Build Step 69 CHECK packet (PENDING attestation): verbatim CHECK/coder/
dotnet contract prefix from the accepted Step 67 pending packet (title
adjusted), boundary PLAN Step 69 verbatim, and a Step 69 cycle brief with
frozen pins computed from the current candidate files."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S67P=WT+"/.pdca/issue-104-105/rv1/step67/check-packet-step67-pending-attestation.md"
PLANP=WT+"/.pdca/issue-104-105/rv1/plan-step69-boundary.md"
S69=WT+"/.pdca/issue-104-105/rv1/step69"
OUT=S69+"/check-packet-step69-pending-attestation.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
assert SES.startswith("ses_"), SES
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(PLANP)=="e0d58e52e94adabbb84002b16a753c152b0d9d33478ce2c3daddac724d0bbee8"
pkt67=open(S67P,encoding="utf-8").read()
marker="## PLAN Step 67 boundary (complete, verbatim)"
assert marker in pkt67
prefix=pkt67.split(marker,1)[0]
assert prefix.startswith("# CHECK packet — Step 67 PENDING primary attestation (NOT a ready receipt)")
prefix=prefix.replace("# CHECK packet — Step 67 PENDING primary attestation (NOT a ready receipt)",
                      "# CHECK packet — Step 69 PENDING primary attestation (NOT a ready receipt)",1)
for needle in ["## Contract: pdca/references/check.md (complete, verbatim)",
               "## Overlay contract: pdca-coder selected sections (verbatim, exact headings)",
               "## Existing-test compatibility",
               "## Overlay contract: pdca-dotnet selected sections (verbatim, exact headings)",
               "## .NET toolchain and commands",
               "### Freeze order and line endings",
               "### Test host safety (DO and CHECK)"]:
    assert needle in prefix, needle
plan=open(PLANP,encoding="utf-8").read()
pins=[]
def add(rel):
    p=os.path.join(S69,rel)
    if os.path.isfile(p):
        pins.append(rel)
for rel in ["observation-step69.md","do-report-step69.md"]:
    add(rel)
for fn in sorted(os.listdir(S69)):
    if fn.endswith(".py"):
        add(fn)
pbase=os.path.join(S69,"proto")
for root,dirs,files in os.walk(pbase):
    dirs[:]=[x for x in dirs if x not in ("obj","__pycache__","bin")]
    for f in sorted(files):
        add(os.path.relpath(os.path.join(root,f),S69))
bdir=os.path.join(S69,"build")
for f in sorted(os.listdir(bdir)):
    if os.path.isfile(os.path.join(bdir,f)):
        add("build/"+f)
lbase=os.path.join(S69,"logs")
for root,dirs,files in os.walk(lbase):
    for f in sorted(files):
        if f.endswith(".log") and f != "external-checkpoint-copy-freeze-step69.log":
            add(os.path.relpath(os.path.join(root,f),S69))
pins=sorted(set(pins))
pin_lines="\n".join(f"  - {rel} sha256={sha(os.path.join(S69,rel))}" for rel in pins)
OBS=sha(S69+"/observation-step69.md"); DOREP=sha(S69+"/do-report-step69.md")
HOST=sha(S69+"/proto/host69/Program.cs"); BRIDGE=sha(S69+"/proto/bridge/bridge.c")
COMP=sha(S69+"/proto/compiler/kolt_repeat_native.py"); LIB=sha(S69+"/build/librepeat69.so")
VER=sha(S69+"/logs/verify-step69.log"); RUNS=sha(S69+"/logs/run-summary.log")
tail = """## Cycle brief

mode: candidate

- Packet kind: Step 69 candidate freeze, PENDING primary attestation of the freeze checkpoint pair (do not dispatch CHECK from this packet alone; ready receipt follows attestation).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2» — exact source in top-level status record.
- Governing refs: TASK/RULES/REPORT BACK `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md`; scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md`; `.pdca/issue-104-105/rv1/scout-issue-105.md` (exact refs; not retyped). Governing clause verbatim in PLAN/observation: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105; branch experiment/104-105-native-async; HEAD bdb5f420d051372527ac1b06c25d3a796aef533f.
- Status path: .pdca/status/issue-104-105.md; Evidence root (Step 69): .pdca/issue-104-105/rv1/step69/.
- Counters (from status): N=69, r=1, n=1/3; contract rv1. Step 68 closed N=68/r=1/n=2/3 @bdb5f420d preserved (accepted local final-report scope only; whole-goal NOT accepted, sole mandatory remainder 105-D2/G1; #105 whole NOT accepted, campaign not done); outgoing Step 68 writer ses_d44cc4e7effeVK5mqLooi7F3HB idle/manual, no live handles. Step 69 opened by fresh sole writer __SES__ against primary-attested boundary pair sha256 362bf8d6d327d31d5b6b37cda9f99feba8fcde9a4a90476ea5dcb52a09f109b8 (cmp exit 0, 3391627/3391627; mtimes 2026-12-28 11:10:05 +0500 / 11:10:10 +0500; superseding 99a2fe88 pair). Defect history for Step 69: none from CHECK (no prior CHECK/fix/recurrence at n=1); preserved DO dev iterations at n=1 before freeze are recorded in observation §7 and logs/first-failed/ (runner pass 1 raw-blob vs resolved-identity mismatch, build green runs not started; pass 2 runner ownershipActive expectation on POSTCOMPLETE, host Expects green; library sha unchanged between attempts); campaign history preserved (accepted final #105 report Step 68 incl. wg104 preservation scope; sequential retired refusal Step 39 fix1+fix2; #104 artifacts unchanged, hash-checked in runner pins and verifier §1).
- Form/scope: pdca-incremental campaign, Step 69 only, overlay pdca-dotnet (selected sections above). ONE protective-evidence scenario for 105-D2/G1 on the checked step-39 generation-aware prototype line: cycles 1..9 pending await on the actual generated Kolt path in one process per run; cycle 1 closed+released; cycle 9 (generation 9) reoccupies the same physical slot 0 (TOKEN_CREATE same pointer); while cycle 9 is live pending the closed generation-1 opaque identity is presented at current/stale/concurrent-hammer/post-completion stations; admission of the current identity is distinguished from refusal of the old before any right to access the new Task/frame/outcome; the new operation receives exactly one terminal outcome and one cleanup on the generated path. No physical-address coincidence provoked, no freed-memory access, no claim of general registry thread-safety or arbitrary GC orderings. Local Step 69 PASS permits a local commit only; STOP/done still requires an explicit independent PASS of the whole original goal (may be given in the same CHECK; a separate final CHECK gets no new step number). Full original #105 remains open until that whole-goal verdict; no production/normal-build/existing-test changes; accepted #104/#105 artifacts unchanged (hash-checked).
- Criteria sources: boundary PLAN inline below (105-G1-1 from 105-D2 + whole-goal CHECK Step 68; 105-G1-2 from 105-D2/105-P4; 105-G1-3 from 105-E2 + whole-goal CHECK Step 68). Full original #105 text preserved via scout refs — this slice does not narrow or credit it.
- DO claims to judge: (1) Protocol unchanged from accepted Step 39 fix2: compiler `proto/compiler/kolt_repeat_native.py` sha256 __COMP__ and bridge `proto/bridge/bridge.c` sha256 __BRIDGE__ byte-identical (copies in proto/; accepted originals pinned unchanged); built library `build/librepeat69.so` sha256 __LIB__ byte-identical to the accepted Step 39 fix2 library `b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987`; pre-IR sha256 09c0e30a3bcab18914e0a069bf9e45b3272f8589698b878d43b9eac44b2284fd identical to Step 39 n=2 pre-IR. Host `proto/host69/Program.cs` sha256 __HOST__ is the accepted Step 39 probe host plus mode g1reuse only (patch_host69.py; original pinned f1374a60eeaaaad92bfa7fd5571974ac429549b57fd4255143569eb3e8e83eea). Generated @kolt_resume_token/@kolt_token_ack_yield resolve the opaque handle FIRST (lowered IR lines 218/259; stale block traces stage=13 and returns INT_MIN before ownership/frame access — verifier IR checks); every bridge host entry revalidates generation per call before dereference/state change (resolve/live_for_presented, generation_of mismatch -1, is_retired, retired_claim, ownership try/close/wait/release/state, token_release, getters — verifier anchors). (2) Same slot / closed-prev vs live-new (105-G1-1): TOKEN_CREATE gen1 and gen9 share one slot pointer, slot 0, handles 0x8->0x48 (natural round-robin, no forced coincidence); cycle 1 completed+released (SEQ_CLEANUP cycle=1 destroys=2 tokenRelease=1/0); at cycle 9 live pending: G1_CURRENT_ADMIT_1 (resolve=current slot ptr, genQuery=9, ownershipState=OPEN, isRetired=0, child via current == yield child) then G1_STALE_REFUSE_1 (gen/isRetired/retiredClaim/ownershipState=-1, resolve=NULL, try/close/wait/tokenRelease/resume/ack all refused, stage=13 trace ordered between ADMIT_1 and REFUSE_1) then G1_CURRENT_ADMIT_2 (same resolved pointer, genQuery=9). Two different processes (seed 7, seed 1000) exit 0. (3) No effect / no substitution at subsequent access (105-G1-2): after every stale station the live operation is verified untouched (claim/outcome/acked/done/resume_count=0, frames not done, WaitingForActivation, liveTokens=1, ownershipActive=1, genQuery(current)=9); G1_HAMMER presents the stale identity from a second OS thread 300x12 times while cycle 9 is pending (all 3600 presentations refused, joined=True, other tid) with the operation untouched after join; G1_STALE_POSTCOMPLETE refuses stale again after the single outcome before cleanup (liveTokens=1). Equivalence justification in observation §5: the rejected entry never receives the slot pointer (resolve-first IR + per-entry revalidation on the same executable protocol, not a separate model). (4) Exactly one outcome + one cleanup on the actual generated path (105-G1-3): ack(current) -> gate CompletePending(35) ret=1 -> SEQ_RESUMED cycle=9 (pool continuation, origin=1, claim=1, resume_count=1, result seed+35 = 50 / 1043, exactly one TASK_RESULT_EXTRACT for the cycle-9 handle) -> POSTCOMPLETE (liveTokens=1) -> SEQ_CLEANUP cycle=9 (destroys=2, tokenRelease 1/0, handleSecondRelease=0, live/active=0); bridge deltas per cycle asserted inside the host (CHECK_FAIL-free) and re-parsed by runner/verifier; stage=13 traces 622 per process (2+600+2+18 decomposition in observation §3). (5) Controls earn no G1 credit by themselves: after seed7 (result 42 claim=1) and obtain Task-only on the same library; 2 binding probes exit 1 without output. (6) Pinned LLVM 14.0.0 user-local absolute tools with recorded LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no provisioning/downloads/sudo; Context7 not needed (no new .NET APIs beyond accepted host); production C# untouched and not the route. (7) Preserved DO dev iterations before freeze: logs/first-failed/ (runner pass 1 raw-blob identity — resolved TypeRef identity matches descriptor, raw coded byte assembly-local; pass 2 POSTCOMPLETE ownershipActive expectation 1 vs actual 0=DONE, host green); library sha unchanged across attempts; final verify 86/86 PASS (logs/verify-step69.log sha256 __VER__), compat + task-start-compat PASS backward-compatible confined to .pdca/ (9676 cumulative paths).
- Git policy: no commit before independent CHECK acceptance; no push/PR/fetch/tracking/GitHub-status/publication in this dispatch; no done declaration.
- Executor exposed binding (self-report): opencode-go muse-ember-1.1 session __SES__. Independence is driver to verify.
- Frozen candidate pins (sha256):
__PINS__
- Evidence pointers (full logs under evidence root):
  - observation-step69.md — unchanged Step 39 fix2 protocol/boundary analysis, g1reuse scenario, G1-1/G1-2/G1-3 mapping with equivalence justification, preserved dev iterations and explicit non-claims (general thread-safety, arbitrary GC orderings, pointer-form post-resolve boundary).
  - do-report-step69.md sha256 __DOREP__ — DO summary of runs and non-claims.
  - logs/run-g1reuse-seed7.log, logs/run-g1reuse-seed1000.log — credited traces (TOKEN_CREATE gen1/gen9 same slot -> SEQ_YIELD(9) -> G1_CURRENT_ADMIT_1 -> stage=13 -> G1_STALE_REFUSE_1 -> G1_CURRENT_ADMIT_2 -> G1_HAMMER 300x12 -> ack -> gate -> SEQ_RESUMED(9) result 50/1043 origin=1 -> G1_STALE_POSTCOMPLETE -> SEQ_CLEANUP(9) destroys=2 tokenRelease=1/0 -> RESULT mode=g1reuse cycles=9).
  - logs/run-after-seed7.log, logs/run-obtain.log — canonical controls on the same library (no G1 credit).
  - logs/run-summary.log sha256 __RUNS__ — runner summary rows + library/bridge/compiler/host sha256.
  - logs/compile-*.log, opt-verify-*.log, opt-lower.log, llc.log, nm-*.log, link-lib.log — argv/exit per build stage; logs/unsupported-summary.log — 2 binding rejections.
  - logs/scaffold69-identity.log, logs/identity-pins.log, logs/metadata-blob-compare.log, logs/env-tool-identity.log — copy identity, pins, resolved-identity compare, pinned tools.
  - logs/first-failed/ — preserved runner pass 1 (identity) and pass 2 (expectation) snapshots.
  - logs/verify-step69.log — 86/86 PASS; logs/compat-step69.log, logs/task-start-compat-step69.log — backward-compatible PASS.
- CHECK independence/evidence note: candidate frozen; any CHECK-directed observation must be recorded as a new run/evidence under this evidence root, candidate unchanged unless CHECK routes a defect to DO.

<!-- end CHECK handoff -->
"""
tail=tail.replace("__SES__", SES).replace("__PINS__", pin_lines)
tail=tail.replace("__HOST__", HOST).replace("__COMP__", COMP).replace("__BRIDGE__", BRIDGE)
tail=tail.replace("__LIB__", LIB).replace("__VER__", VER).replace("__RUNS__", RUNS).replace("__DOREP__", DOREP)
text = prefix + "## PLAN Step 69 boundary (complete, verbatim)\n\n" + plan
if not text.endswith("\n"):
    text += "\n"
text += "\n" + tail
open(OUT,"w",encoding="utf-8").write(text)
print(f"packet written sha256={sha(OUT)} size={os.path.getsize(OUT)} pins={len(pins)} ses={SES}")
