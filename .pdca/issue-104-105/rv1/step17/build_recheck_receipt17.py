#!/usr/bin/env python3
"""Assemble Step 17 READY CHECK receipt from exact sources (no transcription
except the literal primary attestation supplied by the driver):
complete check.md verbatim + applicable pdca-coder sections verbatim +
boundary PLAN verbatim + cycle brief. Verifies the attested freeze pair
and frozen candidate pins BEFORE writing; holds (exit 1, no write) on
any mismatch. End marker is the last line."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step17"
OUT=STEP+"/check-receipt-step17-recheck-ready.md"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PAIR_SHA="2c1a6a57c20b43556ada217b6fc2a060edcea8a06492e5878277e21ddada0049"
HEAD="708961da585d796a4e87c955e0f006bb785ff450"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step17-boundary.md"
PINS={
 "src/gen17.cpp":"8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638",
 "src/host.cpp":"bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d",
 "ir/pre-lowering.ll":"a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a",
 "ir/post-lowering.ll":"8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551",
 "observation-step17.md":"9ea76ae29f5afafb6cca2fa09650c1da356fa958a738cdef40814332f641632b",
 "do-report-step17.md":"18c5b3318b000ea797fcf6c728e9cca97b641a39b1d9b866d3dfd4a1e25c03e9",
 "check-packet-step17-pending-attestation.md":"e98c6ca4ab3af939c0343073b4ba0909f69199b9e9e7c3079a22f59b902fc107",
 "build/run-001/o0.ll":"7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88",
 "build/run-001/o2.ll":"6a9f22d5bf7aaebba456e279ec154029124105936c8f05331404897a44d7494b",
 "build/run-001/o0.o":"f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0",
 "build/run-001/o2.o":"63145f9361d6d7e90052e724b8ce8d878ffb824fde2c33943249c063a877c925",
 "logs/run-step17-run-001.log":"028963f0698fc0859b4e7549672363331480889dcc4098f6a83c42fffc65cc89",
 "logs/run-step17-run-002.log":"3583562e4ff8d4e619f345d980aeba362f8332ddc400ebc70d5a427a33827c67",
 "logs/run-step17-run-003.log":"0c81eccd8474a61522eca3b57fdeeee6312e885117a2834a83a32a8264826022",
 "logs/verify-step17.log":"38a060b97056c0374fe294cf1456cbc1783482484158232774f50b78fdceda34",
 "logs/probe-wrongseed-step17.log":"e8193d1e3700529f409ccaa5c801b85ffd8acb9d1291a71b65b23c689fd81bae",
 "logs/compat-step17.log":"2000c7d43347425419115e2d708f4e240a56a377f0d0d7138308ec065bcb00e4",
 "logs/task-start-compat-step17.log":"c124293ddfd0086e5ebd0b49e1d9ee64ee73b18fa66c557ade4f2a51b556756e",
 "logs/gen-run001.log":"ac922e626163510173157ace22c528c4b874b391c3847069cb49210b39c868fb",
 "check-report-step17-r1.md":"014c4e7805fe30fab9fb13f6401f5d87edde04bbb592e2860fcfc2fd30ce5392",
 "observation-step17-n1-superseded.md":"43ee9334cf44c8d8641bb062d558340e7b977973a4726be35ed9781264d9d17c",
 "do-report-step17-n1-superseded.md":"77c23faf621591ae4561fc569cd3568fda0153da1668f6e597b8cf4ed78f6970",
 "advance_status17.py":"5492cbc3a282e4a938b2c55e2bdb3363dbf44a616a69e899dc7137193ddd6165",
 "freeze_correct_status17.py":"1cd6fc6adbe9d70ba21468f41651d359f07093c02dc67d7295d6f7c5c898ef79",
}
HEADINGS=["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase","### Security boundaries"]
ATTESTATION="""PRIMARY ATTESTATION — step-17 corrective-attempt checkpoint pair (N=17/r=1/n=2/3), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 2c1a6a57c20b43556ada217b6fc2a060edcea8a06492e5878277e21ddada0049 (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-corrective-step17.log`)
- cmp exit 0; sizes 651237/651237; mtimes 2026-12-27 19:06:37 +0500 / 19:06:37 +0500.
- Git: ahead 2 (steps 15–16 local commits, not pushed); only status file modified-uncommitted; no step-17 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 2c1a6a57…ddada0049, superseding 9c6de795… pair.

Proceed with recheck of step 17 (corrective attempt n=2/3): comparative report corrected — frame-preserved state is `seed` (plus eight source words for the large target); derived values are computed after resume; the .cleanup-merger claim is withdrawn (O2: absence of a separate .cleanup body confirmed, merger not claimed); code, IR and raw logs unchanged; no new runs. No commit before acceptance; no push/PR without fresh approval."""
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def extract_coder(text):
    lines=text.splitlines(keepends=True); starts=[]
    for i,l in enumerate(lines):
        for h in HEADINGS:
            if l.startswith(h): starts.append((h,i))
    out=[]
    for h,s in starts:
        e=len(lines)
        for j in range(s+1,len(lines)):
            if lines[j].startswith("## ") or lines[j].startswith("### "): e=j; break
        out.append((h,"".join(lines[s:e]).rstrip()+"\n"))
    return out
def main():
    errs=[]
    # pair + git verification (hold on mismatch)
    if sha(STATUS)!=PAIR_SHA: errs.append(f"status sha {sha(STATUS)}")
    if sha(EXT)!=PAIR_SHA: errs.append(f"external sha {sha(EXT)}")
    cmp_rc=subprocess.run(["cmp",STATUS,EXT],capture_output=True).returncode
    if cmp_rc!=0: errs.append(f"cmp exit {cmp_rc}")
    if os.path.getsize(STATUS)!=651237 or os.path.getsize(EXT)!=651237: errs.append("pair sizes")
    head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
    br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
    if head!=HEAD: errs.append(f"HEAD {head}")
    if br!="experiment/104-105-native-async": errs.append(f"branch {br}")
    if sha(PLAN)!="e481311dfa723b90cf8194d81bcbd0af2d089e887418a7741c56846d43b9a588": errs.append("plan sha")
    for rel,h in PINS.items():
        p=os.path.join(STEP,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"pin {rel}")
    st=open(STATUS).read()
    if "Step 17 candidate FROZEN pending attestation" not in st: errs.append("status frozen marker missing")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    sections=extract_coder(open(CODER).read())
    if len(sections)!=len(HEADINGS):
        print(f"HOLD coder sections {len(sections)}/{len(HEADINGS)}",file=sys.stderr); return 1
    plan_text=open(PLAN).read()
    files={n:sha(os.path.join(STEP,n)) for n in PINS}
    parts=[]
    parts.append("# CHECK receipt — Step 17 READY RECHECK (corrective freeze pair attested by primary)\n")
    parts.append("READY for independent CHECK: the freeze checkpoint pair below was attested by the primary (live reads); executor verified pair/candidate hashes before assembling this receipt (mismatch would hold packaging). Counters N=17/r=1/n=2/3 from status (corrective attempt).\n")
    parts.append("\n## Primary attestation (literal, supplied by driver)\n\n"+ATTESTATION+"\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay: pdca-coder sections applicable to Step 17 (verbatim)\n")
    for h,s in sections: parts.append("\n"+s)
    parts.append("\n## PLAN Step 17 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    prior_check=open(os.path.join(STEP,"check-report-step17-r1.md")).read()
    parts.append("\n## Prior CHECK report r1 (complete, verbatim; ses_d4832176cffeZZ0enJ2Z58rs0o)\n\n")
    parts.append(prior_check.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append("""mode: candidate

- Receipt kind: Step 17 RECHECK of corrected candidate (corrective attempt n=2/3; corrective freeze pair attested above). Prior CHECK r1 (inline above): not accepted at n=1/3 — MATRIX-1/2/4 met, MATRIX-3 unmet on confirmed key 104-INDIRECT-MATRIX-3/retained-state-attribution; route CHECK -> corrective DO -> recheck.
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 2c1a6a57c20b43556ada217b6fc2a060edcea8a06492e5878277e21ddada0049, == external copy, cmp exit 0 — attested above; supersedes n=1 freeze pair 9c6de795...)
- Evidence root (Step 17): .pdca/issue-104-105/rv1/step17/
- Form/scope: pdca-incremental campaign issue-104-105, Step 17 only; overlay pdca-coder; ONE reproducible 8-cell comparison matrix O0/O2 x direct/runtime-indirect entry x two ABI-compatible generated targets on the same successful read (fixture 20 bytes, seed 67, offset 0). Both targets share one calling ABI and differ in live state computed before suspension and really needed after resume; direct and runtime-selected entry calls work for each target at O0 and O2 with actual coroutine lowering in both. Machine code preserves the indirect ENTRY call of the selected target at O0 and O2; storage obligation for an unknown target is described and bound to observed layout/allocations. Per cell: IR, machine code and generated-code size over an explicitly defined comparable scope; retained spills/inlining/elision only where observable. Per cell: actually executed frame allocations/read and requested frame bytes/read (post-warmup); persistent frame size/alignment separately. Suspend/resume timing and native stack are NOT measured and NOT claimed (separate measurements); #105 not opened. Step 16 is a numeric control ONLY if conditions match (they do not — new generator/module/host successor; observation explains); comparison rests on direct controls inside the new matrix.
- Treatment definition (exact): common input = Step 17 post-lowering IR sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551 (gen17 CoroEarly->CoroSplit->CoroElide->CoroCleanup already applied by the Step 17 generator, verify pre/post). O0 = `opt -passes=default<O0>` then `llc -mtriple=x86_64-pc-linux-gnu -filetype=obj -relocation-model=pic -O0`. O2 = `opt -passes=default<O2>` then same llc at `-O2`. Pinned kit L=$HOME/.local/llvm-14/usr/lib/llvm-14 (1:14.0.0-1ubuntu1.1; llvm-config/opt/llc 14.0.0) with LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu for extracted tools; absolute tool paths; generator binary baked-rpath (run with LD unset in gen log). No provisioning/downloads/sudo. Host identical both variants: `g++ -std=c++20 -O2 -Wall -Wextra -Werror step17/src/host.cpp <variant.o> -o <exe> -luv -Wl,--wrap,malloc -Wl,--wrap,free` (host -O2 is a fixed background constant, not the treatment; treatment covers the generated module incl. in-module entry callers). Execution per cell identical: `<exe> build/run-00X/input.txt 67 20 100 <direct|indirect> <small|large>` (warmup 20, measured 100).
- Entry-call construction: in-module callers call_entry_direct_small/large (direct call to the ramp) and call_entry_indirect(fn,seed,op,buf) (call through the function-pointer argument), entry calls marked notail so the transfer stays a literal call instruction; ramps marked noinline and remain separate definitions. Indirect fn is produced host-side by noinline resolve_target(runtime target code) from argv; call_entry_indirect lives in the separately compiled generated object (no LTO), so fn is opaque at the call site. This entry indirect call is distinct from the coroutine .resume dispatch through adapter_resume_or_destroy (coroutine ABI), which is not counted as the entry call.
- Live-state construction (CORRECTED n=2, key 104-INDIRECT-MATRIX-3/retained-state-attribution): source IR computes %expected=seed+41 (small) and live.acc.0..7=adapter_live_word(op,i)+seed (large) BEFORE coro.save/suspend, but the PHYSICAL frame fields are seed (offset 32, both targets) and, for large, the eight RAW adapter_live_word results (offsets 36..64); derived values (+41, word+seed) are rematerialized in .resume at BOTH O0 and O2 (disassembly binding in observation). After resume the generated continuation compares the weighted checksum of the recomputed accumulators against adapter_live_checksum(op) (valid = first-byte && count!=0 && checksum-ok). A first probe with purely seed-derived accumulators was rematerialized by CoroSplit into identical frames — preserved in gen probes and recorded in observation; the opaque-word design is what makes the large frame physically larger (eight raw-word fields).
- Frame metric definition: denominator = successful reads (every per-iteration condition incl. generated result_valid=true and target-correct live-call counts: small 0/0, large 8 word + 1 checksum) with iteration >= warmup in the same process. A frame allocation is a wrapped (--wrap,malloc, statically linked objects only) malloc during the synchronous entry window whose returned pointer equals that iteration's frame handle; requested bytes = its size argument. Snapshot at first measured iteration excludes startup/warmup; shared-library internals unwrapped/excluded. Frame frees classified by handle equality over resume/destroy windows (balance check: matched=1 per iteration in every cell). Persistent frame layout reported separately; no native-stack claim.
- Counters (from status): Cycle N=17, Plan revision r=1, Attempt n=2/3 (corrective; first CHECK r1 at n=1 preserved as outgoing attempt), contract rv1. Step 16 closed N=16/r=1/n=2/3 (ACT completed, accepted, commit 708961da585d796a4e87c955e0f006bb785ff450); Steps 1-16 history, historical STOP and retrospective-campaign.md preserved.
- Defect history: 104-INDIRECT-MATRIX-3/retained-state-attribution — first occurrence N=17/r=1/n=1 (CHECK r1 confirmed; grep of status before correction: 0 prior occurrences/fixes/recurrences); fix 1 applied at n=2 corrective DO (observation/do-report attribution only + builder brief alignment; n=1 snapshots preserved; product untouched, no new runs); recurrence pending this recheck. Evidence-tooling first failures preserved, candidate unchanged at each fix: (1) generator probe build error (IRBuilder indirect-call FTy) and verify failure (function-pointer arg type) — logs/gen-probe001/002-first-failed.log, candidate fixed before freeze; (2) rematerialization probe (identical frames) — logs/gen-probe003/004-first-failed.log, design changed to opaque live words before freeze; (3) runner parser defects (i1/i32 layout, *_Q6 key regex) 307/321 x3 — logs/run-step17-run-00X-first-failed.log, objects byte-identical before/after runner-only fix. Campaign defect history (incl. closed 104-DIRECT-OPT-2/free-path-attribution at Step 16 n=2) preserved in status; no recurrence in this step.
- Criteria sources (exact refs): Step 17 boundary PLAN `.pdca/issue-104-105/rv1/plan-step17-boundary.md` sha256 e481311dfa723b90cf8194d81bcbd0af2d089e887418a7741c56846d43b9a588 (104-INDIRECT-MATRIX-1..4; derived from 104-O1/O2/O3, 104-E3 in scout-issue-104; full text inline above). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 16 @708961da585d796a4e87c955e0f006bb785ff450 (`step16/src/host.cpp` sha256 f545ec6473bbc397fa2909042d99c837a621cbfbf30143e5dbbbfdcf0bec781f unchanged; `step16/observation-step16.md` sha256 d6c95384114898a8059487882614d37ff6f865c43814ff266578d7284aa881e0; `step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; `step9/ir/post-lowering.ll` sha256 7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df; `step10/obj/suspend_read_104.o` sha256 c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9). Boundary pair for this step sha256 2e7e37b4b956fff7b96401cd0cbfd2739568f4acbeb417553c9ee301811cea26 (cmp exit 0, 626656/626656; log `../logs/external-checkpoint-copy-boundary-step17.log`); n=1 freeze pair 9c6de795... superseded as current record by the attested corrective freeze pair above (log `../logs/external-checkpoint-copy-corrective-step17.log`). Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14). No provisioning in this step.
- Frozen CORRECTED candidate (Step 17 n=2, source-bound; product/IR/raw logs identical to n=1 freeze — pins below include corrected docs, prior CHECK and n=1 snapshots; run-001..003 IR/objects/executables byte-identical by sha256):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/gen-run001.log — generator build (pinned llvm-config queries, baked rpath) + run exit 0, VERIFY_PRE_OK/VERIFY_POST_OK, pre/post IR identities. logs/gen-probe001..004-first-failed.log — preserved probe failures incl. rematerialization probe (exploratory, not candidate).
  - logs/run-step17-run-001.log / -002.log / -003.log — per run: opt/verify exits 0 both variants; llc exits 0 both objects; inspections (llvm-nm -S/-u, llvm-objdump -dr, llvm-readobj --sections) exit 0; identical host builds exit 0; 8 cell executions exit 0: checks 321/321 each. Key per-variant numbers (identical every run): IR 46589B (O0, sha256 7bb0bb54...) vs 16070B (O2, 6a9f22d5...); object 7200B (f47d59bb...) vs 3960B (63145f93...); .text 2835B vs 917B; cell code scope (caller + ramp/.resume/.destroy [+ .cleanup when a separate body exists]) O0: direct/small 943B, direct/large 1699B, indirect/small 980B, indirect/large 1736B; O2: 244B, 562B, 252B, 570B (separate .cleanup body absent at O2 by symbols — absence alone does not establish merge, not claimed); measured frame metric every cell: 100 allocations/100 successful reads = 1.000000/read, 4000B small / 7200B large = 40.000000 / 72.000000 requested bytes/read, zero variance across 24 cell executions; frame-free matched 100 measured per cell; matched-caller offset inside the chosen ramp (O0 32; O2 25-26 by target).
  - Per-iteration trace (every iteration, every cell): iteration_begin(entry_mode/selected_target) -> suspend_read_call_begin(selected_fn_ptr == runtime address of chosen ramp, direct_call/indirect_call token by mode) -> [large only: 8x adapter_live_word_call] -> adapter_submit_read(rc=0, LIBUV, offset=0) -> suspend_read_returned(done=0, mode/target tokens) -> frame_allocation_classified(matched=1, requested_size=40|72, overflow=0) -> yield_confirmed -> read_callback(result=20) -> read_bytes_copied(20) -> read_cleanup(1) -> outcome_published(tag=1) -> resume_begin -> generated tag/count/first getters [large: adapter_live_checksum_call] -> adapter_store_result_valid(1) inside resume -> resume_end(done=1) -> destroy(1) -> frame_free_classified(matched=1) -> iteration_complete(ok=1, live counts, mode/target). Snapshot event at iteration 20 binds measured delta; runner recomputes numerator/denominator from events independently of host summary (321 checks/runner run cover IR structure, symbols, disassembly shapes, per-cell traces/metrics).
  - IR/machine-code observations (in run logs, re-checked by verifier): frame types small {ptr,ptr,i8*,i8*,i32,i1} size 40 align 8 and large {ptr,ptr,i8*,i8*,i32x9,i1} size 72 align 8, identical across variants (dereferenceable(40)/(72) corroborate); malloc retained in both ramps (O2 literals 40/72, O0 coro.size resolved 40/72 by runner) and undefined malloc/free in both objects (no allocation elision observed); spills retained (ramp stores small 7 / large 15; resume loads small 8-12 / large 33-37 across variants; stored physical values are args seed/op/buf plus raw adapter_live_word results for large — %expected/live.acc derivatives are rematerialized in .resume, not frame fields; adapter_live_checksum only in large.resume); ramps remain separate noinline definitions and direct callers contain the ramp call, not its body (no inlining observed/claimed); call_entry_indirect IR is a single indirect call `call i8* %0(...)` with no @suspend_read_ reference, machine code `callq *%rax` at O0 and O2 with no PLT32 ramp relocation in that function, while direct callers carry `callq` + R_X86_64_PLT32 to their ramp (entry calls notail; distinct from coroutine resume dispatch via adapter_resume_or_destroy).
  - Frame layout (separate from runtime metric): small type elements at offsets 0/8/16/24/32/36 size 40B align 8; large adds eight i32 slots (nine i32 total incl. expected) size 72B align 8 (element sequence in observation; computed by runner/verifier from IR types + datalayout). Not native stack usage; allocator overhead not claimed.
  - logs/probe-wrongseed-step17.log — semantic probe (expected-negative): seed 0 for O0/direct/large, O2/indirect/small, O2/indirect/large gives real read but generated store=false, exit 1, 0 successful reads, frame allocation of the failed iteration still matched=1 at the target size (72/40/72B), live calls on the failed iteration as expected (large 8+1, small 0); 15/15 PASS. Success is not fabricated by the host.
  - logs/verify-step17.log — 37/37 PASS (exit 0), no product rerun: pin hashes, cross-run byte-identity of IR/objects/executables, run-log recounts (321/321, 8 cells, zero variance), independent llvm-objdump readback of indirect/direct shapes, dereferenceable 40/72.
  - logs/compat-step17.log — backward-compatible vs HEAD 708961da5...: exit 0 PASS, touches confined to status + step17/, no test/src/production touches, accepted Step 9/10/16 product hashes unchanged.
  - logs/task-start-compat-step17.log — cumulative from a35bd10c...: exit 0 PASS; 16 commits (Steps 1-16); 640 tracked paths confined to .pdca/, no sensitive paths; ignored step17 inputs 52 at recording.
  - Versions/target in run logs: g++ 11.4.0, libuv 1.43.0, uname -m x86_64, kit llvm-config/opt/llc 14.0.0 (pinned 1:14.0.0-1ubuntu1.1); selection per formal run = 2 opt + 2 verify + 2 llc + 8 inspections + 2 host builds + 8 executions of 120 reads (no stale executable, no zero-selection).
- DO method notes: Step 17 host reuses the accepted Step 16 success-path discipline (single entry call, single resume transition, generated validate from pre-suspension state, exactly-once cleanup/destroy, handle-pointer --wrap classification with caller-offset cross-check inside the chosen ramp) and adds runtime entry-mode/target selection plus the large target's opaque live words. Context7 (/llvm/llvm-project v14) supplied coroutine intrinsic/pass forms before first use; GNU ld --wrap inherited from accepted Step 16 measurement host. No new libuv API beyond the accepted surface.
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d48382fb1ffeEfaJUO1xwf6Hh3. CHECK independence is the driver's to verify from trusted run metadata.
- Known limits: one 20-byte workload at offset 0, one seed, one toolchain, two targets in one module; suspend/resume timing isolated from I/O NOT measured, native stack (entry/resume/destroy) NOT measured, full per-read cost accounting (request/buffer/adapter/libuv internals outside frame counters), sync baseline #62, and all of #105 remain open and are not claimed; ASan not run (--wrap harness; substitute bindings in evidence); Step 16 numeric values coincide for small cells but are NOT a control (conditions differ).
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    # readback verification incl. end marker last line
    rb=open("/dev/null").read() if False else None
    lines=text.splitlines()
    assert lines[-1]=="<!-- end CHECK handoff -->", lines[-1]
    assert check_md.rstrip() in text, "check.md verbatim missing"
    assert plan_text.rstrip() in text, "plan verbatim missing"
    assert ATTESTATION in text, "attestation missing"
    for h,s in sections:
        assert s.rstrip() in text, f"coder section missing {h}"
    assert prior_check.rstrip() in text, "prior CHECK verbatim missing"
    for n,d in files.items():
        assert d in text, f"hash missing {n}"
    open(OUT,"w").write(text)
    # complete readback from disk
    disk=open(OUT).read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={hashlib.sha256(disk.encode()).hexdigest()} sections={len(sections)} pair_sha={PAIR_SHA} last_line_ok=True")
    return 0
if __name__=="__main__": sys.exit(main())
