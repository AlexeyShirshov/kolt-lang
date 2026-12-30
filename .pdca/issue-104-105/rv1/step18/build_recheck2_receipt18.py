#!/usr/bin/env python3
"""Assemble Step 18 READY RECHECK #2 receipt from exact sources (no transcription
except the literal primary attestation supplied by the driver):
complete check.md verbatim + applicable pdca-coder sections verbatim +
boundary PLAN verbatim + cycle brief incl. prior CHECK/fix/recurrence/
expert history and the expert's requested focused checks unchanged.
Verifies the attested corrective-2 freeze pair and frozen candidate
pins BEFORE writing; holds (exit 1, no write) on any mismatch.
End marker is the last line. Packaging only: status, candidate and
counters untouched, no reruns."""
import hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
BASE="/home/alex/.agents/skills/pdca"
CODER="/home/alex/.agents/skills/pdca-coder/SKILL.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step18"
OUT=STEP+"/check-receipt-step18-recheck2-ready.md"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PAIR_SHA="79b67a07811e416db7894fdbe47e842f01d3b721c6c14698775a1b4457b7e1ae"
HEAD="89882b0c507611050b570f3dcdaafe3db48c3c90"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step18-boundary.md"
FREEZE_LOG=WT+"/.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-corrective2-step18.log"
ORIGINALS={
 WT+"/.pdca/issue-104-105/rv1/check-receipt-step1-ready.md":"e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
 WT+"/.pdca/issue-104-105/rv1/scout-issue-104.md":"182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
 WT+"/.pdca/issue-104-105/rv1/scout-issue-105.md":"9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
}
PINS={
 "src/host.cpp":"8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9",
 "run_timing.py":"723ca54f29ab133dbd305f984b6c31a97d4d8bd5ccc9a11b2519927c70dd9068",
 "verify_step18.py":"4028af7042832327152e1d512f877f21b927ef8408e305c87c206f441b9b67cc",
 "probe_wrongseed.py":"bfacfcd5296bf171354ef2fa46ec2483c471b3e0211d45849ed266aaa5fe0cb9",
 "collect_compat18.py":"5632a07cf6e8f570a7f97cabf7829e82655c2e93ddd8681ef52aa7fc6e4ca9b9",
 "observation-step18.md":"6ac9cfa4c8b7c5783757790bf10b433d231c971697b799e4b71c11d0c2e4af7a",
 "do-report-step18.md":"92e57cf4d0d60362b08ca67632f302bdeb6cd31bb7bc1303dea8c3a8b49a0557",
 "observation-step18-n2-superseded.md":"b4d1f8a7bfe38128de203c81bc9616e2212b10bf7847ab3cb911787c50a054b4",
 "do-report-step18-n2-superseded.md":"b2e0cf69423bef2fcb6c33ff30fc5a5a96b1a22517e6fdbf86d027d1c8a29407",
 "check-report-step18-recheck-r1.md":"e42b99a5792800c890d4cf1db9a2fc9c9d3e608b565d1cb5cd187be68abbc2bf",
 "check-expert-conclusion-step18.md":"c7a624373c11ef3cdd8b0aa306b0a1848d17fd4e1ed5acea544d8800e0ceb510",
 "verify_claims18.py":"c72988115ddd22f84335458a4c3fec2ee2ea37416c6a855b582cc36a862b272a",
 "logs/corrective-claims-check-step18.log":"f58011dd5689c55a60938c05940f72ccaa519d8c361e5ed576d1fb8687a5c7e8",
 "check-receipt-step18-recheck-ready.md":"7285a15573e42abc0097b562b01fb04655cd130e593b95cc84fa4d9049a8afbc",
 "observation-step18-n1-superseded.md":"aee8d2291856a070a48947960e325ae40b9381e2efc784800050d22258c23ed8",
 "do-report-step18-n1-superseded.md":"a3f7793696ae51e4f429a1898f76d77dab2cabad27268eaf7909da20f96a29a5",
 "check-report-step18-r1.md":"c57842b17caaf472bc44d8a1c1305a2acc8dec2b4d541c43e43996c186f2b136",
 "corrective_stats18.py":"adc908b41fd1308dfc2bc84f2efb6341d71878027863b90aeabb1802dc7b1cd9",
 "logs/corrective-stats-step18.log":"5cff385905eb7911c264292f764c76510b51214f23570b2a5ba8110eb4f5cff5",
 "check-packet-step18-pending-attestation.md":"6d8cb588dbe9c42d2761932e311a1d5af98d9c4c3d4d240eb8aa517dab3a78d1",
 "build/run-001/o0.ll":"7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88",
 "build/run-001/o2.ll":"6a9f22d5bf7aaebba456e279ec154029124105936c8f05331404897a44d7494b",
 "build/run-001/o0.o":"f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0",
 "build/run-001/o2.o":"63145f9361d6d7e90052e724b8ce8d878ffb824fde2c33943249c063a877c925",
 "build/run-001/host-o0":"f654e9da2007e0fc8e9de0bfbdef1b8cdccff043dfe0fb94ab5833ebdb72d23f",
 "build/run-001/host-o2":"f36ebd965a6e83378fc5cc1bd0cb9f2346a795901c5610922ea1c34eab1e9380",
 "logs/run-step18-run-001.log":"862da960eb8d7a77bafcf89ec646cd25c4be6b6c72571b7f398382b78ecd8dd8",
 "logs/run-step18-run-002.log":"1fc24d096202aea29d3900351bb0e03d933ed367d51cde79d92c08d93aaa0b91",
 "logs/run-step18-run-003.log":"84e106984f53aac76d6e83f2b2eeb493cc019c70d6d734002eb4de14ccd3a73b",
 "logs/verify-step18.log":"0489d99488f2b0359b1b89ce7c7ad938723fc68b10aaedebea6f77431a55e410",
 "logs/verify-step18-first-failed.log":"bd32d1c34b6f476fa0d2a9cac6736e5adac5b4862538b47643f5844105532d22",
 "logs/probe-wrongseed-step18.log":"3b8e56b2b8d3a6aee45ab696b0446d8f59c2a1b6b86e2fc16acec1b1b767ddc0",
 "logs/compat-step18.log":"3fea30f068580538045b18ce75e9266917a41f68ff581fbdb3014c9d264a5b4e",
 "logs/task-start-compat-step18.log":"ad9ab2c9bf85e93a9cfb78ec8ad7ab95decf940c1410633139434a17ee1486fe",
}
HEADINGS=["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase","### Security boundaries"]
ATTESTATION="""PRIMARY ATTESTATION — step-18 corrective-attempt-2 checkpoint pair (N=18/r=1/n=3/3, final attempt of this revision; escalation expert diagnosis pinned per recurring-defect protocol), independent verification by primary (live reads, this session):

- Source: /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md
- External: /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md
- sha256 BOTH: 79b67a07811e416db7894fdbe47e842f01d3b721c6c14698775a1b4457b7e1ae (identical, matches log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-corrective2-step18.log`)
- cmp exit 0; sizes 711119/711119; mtimes 2026-12-27 19:46:56 +0500 / 19:46:59 +0500.
- Git: only status file modified-uncommitted; no step-18 commit yet; no new publication/PR.

Attested: same current record accessible externally, byte-identical. Binds to 79b67a07…447b7e1ae, superseding 237fdc11… pair.

Proceed with recheck of step 18 (attempt n=3/3 after mandatory pdca-escalate for the recurring report-reconciliation defect): report corrected with entry and resume metrics reconciled SEPARATELY (expert root cause: prior script checked small-vs-large for entry but not resume; saved data confirms resume_ns median difference ≤11 ns in 10 of 12 comparisons, not 9), actual run order (direct/indirect pairs not immediately adjacent) stated, timer calibration and summary numbers reconciled; observed variance attributed to neither optimization nor call mode; code and raw measurements unchanged. No commit before acceptance; no push/PR without fresh approval."""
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
    if os.path.exists(OUT):
        print(f"HOLD output already exists: {OUT}",file=sys.stderr); return 1
    errs=[]
    if sha(STATUS)!=PAIR_SHA: errs.append(f"status sha {sha(STATUS)}")
    if sha(EXT)!=PAIR_SHA: errs.append(f"external sha {sha(EXT)}")
    cmp_rc=subprocess.run(["cmp",STATUS,EXT],capture_output=True).returncode
    if cmp_rc!=0: errs.append(f"cmp exit {cmp_rc}")
    if os.path.getsize(STATUS)!=711119 or os.path.getsize(EXT)!=711119: errs.append("pair sizes")
    head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
    br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
    top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
    if head!=HEAD: errs.append(f"HEAD {head}")
    if br!="experiment/104-105-native-async": errs.append(f"branch {br}")
    if top!=WT: errs.append(f"top {top}")
    if sha(PLAN)!="a5618298c22c74a7f11a7879b6383287f6ab87867134b3a643de8d140a0e82f3": errs.append("plan sha")
    for p,h in ORIGINALS.items():
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"original {p}")
    fl=open(FREEZE_LOG).read() if os.path.exists(FREEZE_LOG) else ""
    if PAIR_SHA not in fl or "RESULT=PASS" not in fl or "cmp" not in fl: errs.append("freeze log binding")
    for rel,h in PINS.items():
        p=os.path.join(STEP,rel)
        if not os.path.exists(p) or sha(p)!=h: errs.append(f"pin {rel}")
    st=open(STATUS).read()
    if "Step 18 candidate FROZEN pending attestation" not in st: errs.append("status frozen marker missing")
    if "Phase: DO   Cycle: 18   Plan revision: r1   Attempt: 3/3" not in st: errs.append("status counters marker missing")
    if errs:
        print("HOLD mismatch:",errs,file=sys.stderr); return 1
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    sections=extract_coder(open(CODER).read())
    if len(sections)!=len(HEADINGS):
        print(f"HOLD coder sections {len(sections)}/{len(HEADINGS)}",file=sys.stderr); return 1
    plan_text=open(PLAN).read()
    files={n:sha(os.path.join(STEP,n)) for n in PINS}
    parts=[]
    parts.append("# CHECK receipt — Step 18 RECHECK #2 READY (corrective freeze #2 pair attested by primary)\n")
    parts.append("READY for independent RECHECK #2: the corrective-attempt-2 freeze checkpoint pair below was attested by the primary (live reads, literal attestation supplied by driver and reproduced verbatim); executor verified pair/candidate/original hashes before assembling this receipt (mismatch would hold packaging). Counters N=18/r=1/n=3/3 from status (final attempt of this revision). Packaging only: candidate, status and counters unchanged, no reruns.\n")
    parts.append("\n## Primary attestation (literal, supplied by driver)\n\n"+ATTESTATION+"\n")
    parts.append("\n## Contract: pdca/references/check.md (complete, verbatim)\n\n")
    parts.append(check_md.rstrip()+"\n")
    parts.append("\n## Overlay: pdca-coder sections applicable to Step 18 (verbatim)\n")
    for h,s in sections: parts.append("\n"+s)
    parts.append("\n## PLAN Step 18 boundary (complete, verbatim)\n\n")
    parts.append(plan_text.rstrip()+"\n")
    parts.append("\n## Cycle brief\n\n")
    parts.append("""mode: candidate

- Receipt kind: Step 18 TWICE-CORRECTED candidate freeze (corrective attempt #2), READY for RECHECK #2 (corrective-2 freeze pair attested above; pending packet `check-packet-step18-pending-attestation.md` sha256 6d8cb588dbe9c42d2761932e311a1d5af98d9c4c3d4d240eb8aa517dab3a78d1, first ready receipt `check-receipt-step18-ready.md` sha256 b32153f7df4218d8ba2ee1e386f1678f201d8a5bf0e9bf73726ccde3d7ca1d0c and recheck receipt `check-receipt-step18-recheck-ready.md` sha256 7285a15573e42abc0097b562b01fb04655cd130e593b95cc84fa4d9049a8afbc preserved unchanged in place).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK in `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (sha256 e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198) and pinned scout bodies `.pdca/issue-104-105/rv1/scout-issue-104.md` (sha256 182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487), `.pdca/issue-104-105/rv1/scout-issue-105.md` (sha256 9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54) (exact refs; not retyped here).
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md (sha256 79b67a07811e416db7894fdbe47e842f01d3b721c6c14698775a1b4457b7e1ae, == external copy, cmp exit 0 — attested above)
- Evidence root (Step 18): .pdca/issue-104-105/rv1/step18/
- Form/scope: pdca-incremental campaign issue-104-105, Step 18 only; overlay pdca-coder; ONE comparable suspend/resume timing series on the same eight generated matrix variants with controlled completion after acknowledgement instead of file I/O. All eight variants execute the same controlled scenario: coroutine yields, prepared outcome published after yield acknowledgement, same frame actually resumed exactly once with verified result. Generated coroutine lowering at both levels; runtime-indirect remains indirect in the measured code. Timing per confirmed pair = entry-call to suspended-return interval PLUS resume-call to continuation-return interval; inter-interval wait excluded. Completion source stated explicitly: this path does not call uv_fs_read and does not wait on the libuv worker pool. Native stack, full per-read cost accounting and #105 out of scope.
- Treatment definition (exact): common input = accepted Step 17 post-lowering IR sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551 (gen17 CoroEarly->CoroSplit->CoroElide->CoroCleanup already applied; pre sha256 a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a). O0 = `opt -passes=default<O0>` then `llc -mtriple=x86_64-pc-linux-gnu -filetype=obj -relocation-model=pic -O0`; O2 = `opt -passes=default<O2>` then same llc at `-O2`. Pinned kit L=$HOME/.local/llvm-14/usr/lib/llvm-14 (1:14.0.0-1ubuntu1.1; llvm-config/opt/llc 14.0.0) with LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu for extracted tools; absolute tool paths. No provisioning/downloads/sudo. Host identical both variants: `g++ -std=c++20 -O2 -Wall -Wextra -Werror step18/src/host.cpp <variant.o> -o <exe>` — WITHOUT -luv and WITHOUT --wrap (host -O2 is a fixed background constant; treatment is the generated module). Execution per cell identical and sequential: `<exe> 63 500 2000 <direct|indirect> <small|large>` (seed 63, warmup 500, measured 2000); order O0(direct/small,direct/large,indirect/small,indirect/large) then O2(same). Conditions recorded per run log: WSL2 kernel uname, AMD Ryzen 7 5800HS, loadavg ~1.2 before/after, per-process timer calibration.
- Measured-site construction: synchronous host main thread, no file argument at all. Per iteration: reset + one-time resolve_target OUTSIDE intervals; t0=steady_clock::now immediately before entry call statement; entry = call_entry_direct_small/large (direct) or call_entry_indirect(selected_fn,...) (indirect through function-pointer argument in the generated object); t1 immediately after ramp returns pending (done_before=0, submit_source=HOOK=3, large: 8 silent adapter_live_word calls inside entry). Then pending check + yield acknowledgement + single hook publish (tag=1, count=15, first_byte='h'=104, payload `hook-step18-ok\\n` in operation record) — inter-interval preparation excluded as gap_ns=t2-t1. Then t2, exactly one adapter_resume_or_destroy(handle,false), t3; continuation: getters tag/count/first x1, validation, large: term recomputation + 1 silent adapter_live_checksum, adapter_store_result_valid=true (done_after=1). Separate destroy after t3 (destroy_ns reported, NOT in pair). One TIMING printf per iteration AFTER destroy (between iterations, outside intervals). Adapter functions are silent counters/arithmetic (no printf, no I/O) — their cost is inside intervals as dispatch/adapter path, identical by construction except large live calls.
- Interval inclusions (exact, also in observation/run logs): entry_ns in = host->wrapper call, wrapper->ramp call (direct callq PLT / indirect callq *reg), coro.alloc branch, plain malloc(frame 40/72), coro.begin, seed+41, large 8x adapter_live_word, coro.save, hook adapter_submit_read (silent, returns 0, NO uv_fs_read), suspend switch/return, t1 timestamp capture. resume_ns in = generated helper branch, coro.resume load ResumeFn from frame slot0 + indirect continuation call through frame table (DISTINCT from entry indirect), getters, validation arithmetic, large checksum recomputation + adapter_live_checksum, store_result_valid, final suspend/return, t3 capture. Excluded from pair_ns: reset/resolve/calibration/startup before t0; done-check/ack/publish/claim between t1-t2 (gap_ns); done-check after t3; separate destroy; per-iteration printf. pair_ns=entry_ns+resume_ns ns per CONFIRMED pair (denominator: measured iterations with pending yield, exactly one resume of same frame, result_valid=true; 2000/2000 every cell). Result is not time of one instruction.
- Hook separation from file/libuv worker I/O: host takes no file path; linked without -luv; llvm-nm -u of both executables and both objects contains NO uv_* undefined symbol (runner + verifier); LIBUV_CALLED_TOTAL=0 and READ_CALLBACK_TOTAL=0 asserted per cell; hook payload lives in operation record, never read from a file.
- Indirect ENTRY proof: call_entry_indirect machine code `callq *%rax` at O0 and O2 with no PLT32 ramp relocation (objdump -dr in run logs), runtime selected_fn_ptr equals chosen ramp address (HOST_START) and repeats in every TIMING line of indirect cells; direct callers carry callq+R_X86_64_PLT32 to their ramp. Resume dispatch via adapter_resume_or_destroy/coro.resume is a separate path counted only inside resume_ns.
- Counters (from status): Cycle N=18, Plan revision r=1, Attempt n=3/3 (second corrective attempt, final of this revision; n=4 not authorized), contract rv1. Step 17 closed N=17/r=1/n=2/3 (ACT completed, accepted, commit 89882b0c507611050b570f3dcdaafe3db48c3c90); Steps 1-17 history, historical STOP and retrospective-campaign.md preserved.
- Defect history (prior CHECKs + fixes + expert, binding for this recheck): FIRST CHECK at N=18/r=1/n=1/3 `not accepted` — 104-ISO-TIME-1 met, 104-ISO-TIME-2 met, 104-ISO-TIME-3 unmet on confirmed key `104-ISO-TIME-3/report-vs-run-logs` (FIRST occurrence; key absent from status before correction, grep count 0, no earlier fix/recurrence; pinned verbatim `check-report-step18-r1.md` sha256 c57842b17caaf472bc44d8a1c1305a2acc8dec2b4d541c43e43996c186f2b136, ses_d4819ec69ffeUUn6CI8ftBGKqp). Attempt advanced 1/3→2/3 at corrective DO start. FIX 1 applied at n=2 (report-only): comparative conclusions corrected against all 24 saved distributions (logs/corrective-stats-step18.log, recomputed from saved TIMING lines, NO new experimental runs); n=1 snapshots preserved (observation `aee8d229…`, do-report `a3f77936…`). RECHECK at n=2/3 `not accepted` (ses_d4819ec69ffeUUn6CI8ftBGKqp; pinned verbatim `check-report-step18-recheck-r1.md` sha256 e42b99a5792800c890d4cf1db9a2fc9c9d3e608b565d1cb5cd187be68abbc2bf): TIME-1/2 met, TIME-3 unmet — same key CONFIRMED RECURRING on new assertions after fix 1 (resume_ns large−small ≤11ns claimed 9/12 vs actual 10/12; 'direct immediately before indirect' vs fixed order). EXPERT escalation for this recurrence (mandatory per recurring-defect protocol): ses_d48108c5cffeJj5srqduPLI94C, pinned verbatim `check-expert-conclusion-step18.md` sha256 c7a624373c11ef3cdd8b0aa306b0a1848d17fd4e1ed5acea544d8800e0ceb510 (scout ses_d48104b59ffegBmRdm0cwuQf12: corrective_stats18.py:47-66 computed entry small→large but not resume = root cause; control values resume small 32ns all 12 cells, diffs 0×1/+1×4/+11×5/+32×1/+44×1 = 10/12, entry 10/12 different exceptions not to conflate; CHECK additionally: separately verify quantum/calibration assertions, episode descriptions, repeated aggregates; p10-p90 touching counts as overlap). Attempt advanced 2/3→3/3 at fix-2 start under that release. FIX 2 applied at n=3 (report-only, release CONSUMED by this single fix; must not be reused for a later fix; n=4 not authorized): remaining assertions corrected from saved logs only (logs/corrective-claims-check-step18.log, sha256 f58011dd…: resume separately, exact order/no adjacency, calibration min21/medians{22,32}/p90 exactly33 over all 24, episodes per interval, touching rule); n=2 snapshots preserved (observation `b4d1f8a7…`, do-report `b2e0cf69…`); code/IR/objects/binaries/raw logs unchanged (pins below). Recurrence of this key after fix 2 is for THIS recheck to confirm or refute. Evidence-tooling first failures preserved, candidate unchanged at each fix: smoke-probe shell quoting; verifier 277/278 probe-log check bug (logs/verify-step18-first-failed.log), rerun 278/278. Campaign defect history (incl. closed Step 16/17 keys) preserved in status.
- Criteria sources (exact refs): Step 18 boundary PLAN `.pdca/issue-104-105/rv1/plan-step18-boundary.md` sha256 a5618298c22c74a7f11a7879b6383287f6ab87867134b3a643de8d140a0e82f3 (104-ISO-TIME-1..3, from 104-O2; full text inline above). Global criteria unchanged in PLAN r1 (ref in status).
- Accepted basis: Step 17 @89882b0c507611050b570f3dcdaafe3db48c3c90 (`step17/src/gen17.cpp` sha256 8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638; `step17/ir/post-lowering.ll` sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551; `step17/ir/pre-lowering.ll` sha256 a4e9a3356f67c4c04b27bccf9cd7f7f8f4e899e504fb61a447d688a7df28973a; `step17/src/host.cpp` sha256 bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d; Step 15 hook host `step15/src/host.cpp` sha256 d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4; `step9/src/gen.cpp` sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; `step10/obj/suspend_read_104.o` sha256 c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9). Boundary pair for this step sha256 ba186918094c986c0ae5c576acd9d35689af8e026f185e4218328d571e126020 (cmp exit 0, 669564/669564; log `../logs/external-checkpoint-copy-boundary-step18.log`), superseded as current record by the attested corrective-2 freeze pair above (superseding corrective freeze pair sha256 237fdc113601d577aba42bd6bc122785a7871deb3f6bec7c0e17510ffe028e9f, log `../logs/external-checkpoint-copy-corrective-step18.log`, which superseded the n=1 freeze pair sha256 c76b581b352e6427b5d39ae53f04c257a25c2812df951c0a866e9faa18be4e71, log `../logs/external-checkpoint-copy-freeze-step18.log`). Primary provisioning attestation `../provisioning-resume-attestation-step9.md` (exact log `../logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070, pinned kit 1:14.0.0-1ubuntu1.1 at ~/.local/llvm-14). No provisioning in this step.
- Frozen candidate (Step 18, source-bound; run-001..003 IR/objects/executables byte-identical by sha256, o0/o2 objects+IR identical to Step 17 canonical run-001):
""")
    for n,d in files.items(): parts.append(f"  - {n} sha256={d}\n")
    parts.append("""- Evidence pointers (all under evidence root; full logs, not summaries):
  - logs/run-step18-run-001.log / -002.log / -003.log — per run: opt/verify exits 0 both variants; llc exits 0; inspections (llvm-nm -S/-u, llvm-objdump -dr, llvm-readobj --sections) exit 0; identical host builds exit 0 (no -luv/--wrap argv recorded); exe nm -u has no uv_* and undefined steady_clock::now; 8 cell executions exit 0: checks 190/190 each. Raw per-iteration TIMING lines (entry/resume/pair/gap/destroy ns, ok, handle, selected_fn_ptr, done flags, result_valid, counts) embedded in command records — 2500 lines per cell process (500 warmup + 2000 measured), nothing dropped. Header stats per cell recomputed by runner from measured lines (quantile = linear interpolation at q*(n-1)); sums recomputed vs host SUMMARY (entry/resume/pair/gap/destroy) all match.
  - Timing results (pair_ns medians, runs 001/002/003): O0 direct/small 64/64/64, O0 direct/large 76/86/152(outlier process), O0 indirect/small 64/64/64, O0 indirect/large 76/97/86; O2 direct/small 54/64/64, O2 direct/large 75/76/97, O2 indirect/small 54/64/55, O2 indirect/large 75/75.5/76. Entry medians small 32 / large 43 ns (except slow processes 54/76); resume medians small 32 ns in all 12 cells / large 32-76 ns (upper values only in slow run-002/003 processes). Full min/p10/p90/p99/max/mean/stdev per metric per cell in run-log headers.
  - Practical resolution/noise (DO-claimed limits, judge independently; CORRECTED n=2, re-verified n=3 per 104-ISO-TIME-3/report-vs-run-logs): per-process calibration 10000 back-to-back steady_clock::now() deltas — min 21 ns, median 22 or 32 ns, p90 exactly 33 ns in all 24 processes; observed duration quantum ~11 ns (21,32,43,54,...). Intervals include timestamp-capture overhead of order one now() call, so single intervals below ~20-30 ns are not resolvable as single values by this means. OBSERVED comparisons (descriptive only, recomputed in logs/corrective-stats-step18.log and logs/corrective-claims-check-step18.log): direct-vs-indirect pair-median abs differences 0-66 ns across the 12 within-series comparisons (<=11 ns in 10/12; exceptions run-003 O0/large 152 vs 86 with disjoint p10-p90 [130,195.1]/[75,88], run-003 O2/large 97 vs 76; intervals disjoint in 2/12); O0-vs-O2 pair medians satisfy O0>=O2 in all 12 comparisons, differences 0-55 ns (intervals disjoint in 2/12). NO causal attribution to entry mode or optimization level is claimed: cell order was fixed and exact in all series (direct/small -> direct/large -> indirect/small -> indirect/large within each variant, O0 processes before O2; comparable direct/indirect processes are never adjacent) and whole-process shifts of unexplained cause occur (run-003 O0/direct/large pair median 152 ns p10 130 — both intervals shifted; run-002 O0/indirect/large 97 ns concentrated in resume with entry normal at 43; run-003 O2/direct/large 97 ns), all preserved unexcluded; p10-p90 boundary touching counts as overlap (no touching cases among the paired comparisons); single-iteration spikes to ~31 us inflate some means/stdevs (medians/quantiles reported alongside). Small-vs-large entry medians differ by exactly +11 ns in 10/12 comparisons (large includes 8 live_word calls inside entry by construction; exceptions +44 run-003 O0/direct and +22 run-003 O2/direct). Resume small-vs-large separately: small resume medians 32 ns in all 12 cells, large 32-76 ns, differences 0x1/+1x4/+11x5/+32x1/+44x1 so <=11 ns in 10/12 (exceptions run-002 O0/indirect +32, run-003 O0/direct +44) — entry also 10/12 but with different exceptions, do not conflate (logs/corrective-claims-check-step18.log). No performance threshold exists or is claimed. (n=1 pending packet/ready receipt preserved unchanged in place; this recheck attestation above is the corrective freeze pair.)
  - Per-iteration trace (every iteration, every cell): TIMING(warmup|measured, entry/resume/pair/gap/destroy ns, ok=1, done_before=0, done_after=1, result_valid=1, resume_count=1, destroy_count=1, submit_source=3, selected_fn_ptr=ramp ptr, live counts small 0/0 large 8/1). HOST_START binds runtime ramp/callers addresses + clock=steady_clock + submit_path=HOOK_NO_LIBUV. CALIB line per process binds timer floor.
  - IR/machine-code observations (in run logs, re-checked by verifier): both targets outlined (.resume/.destroy) at O0 and O2; frame layout small 40B/align8, large 72B/align8 both variants; malloc retained in both ramps at expected sizes; adapter/malloc/free undefined in objects, no uv_* anywhere; call_entry_indirect single indirect call in IR and `callq *%rax` in machine code at O0/O2.
  - logs/probe-wrongseed-step18.log — semantic probe (expected-negative): seed 0 (expected byte 41 != hook 'h'=104) for O0/direct/large, O2/indirect/small, O2/indirect/large gives host exit 1, RESULT=FAIL_HOOK_TIMING_PAIRS, zero confirmed pairs, generated result_valid=0 with resume_count=1/destroy_count=1 — success not fabricated; 15/15 PASS.
  - logs/corrective-stats-step18.log — corrective recomputation (exit 0, NO new experimental runs): all 24 entry/resume/pair distributions plus direct-vs-indirect, O0-vs-O2 and small-vs-large comparisons (medians, p10-p90 overlap/disjoint, signed O0-O2) recomputed from the saved TIMING lines; basis of the corrected comparative conclusions. check-report-step18-r1.md — prior CHECK pinned verbatim (not accepted at n=1, key 104-ISO-TIME-3/report-vs-run-logs).
  - logs/corrective-claims-check-step18.log — fix-2 verification (n=3, exit 0, NO new runs): calibration over all 24 processes (min 21, medians {22,32}, p90 exactly 33), exact sequential cell order, resume-vs-entry small→large distributions separately, pair-median ranges, p10-p90 touching cases (none; touching would count as overlap), episode cells per interval. check-report-step18-recheck-r1.md + check-expert-conclusion-step18.md — recurrence CHECK and expert conclusion pinned verbatim (refs/hashes in Defect history above); expert's requested focused checks (quantum/calibration assertions, episode descriptions, repeated aggregates) are the claims this log recomputes from saved data.
  - logs/verify-step18.log — 278/278 PASS (exit 0), no timing reruns: pin hashes, cross-run byte-identity vs Step 17 canonical, TIMING recount + stats/sums recomputation from raw lines (tolerance 0.11 ns float formatting only), independent objdump/nm-u re-reads (indirect callq *, direct PLT, no uv_*), probe/compat PASS. logs/verify-step18-first-failed.log — preserved 277/278 verifier-logic first pass.
  - logs/compat-step18.log — backward-compatible vs HEAD 89882b0c5...: exit 0 PASS, touches confined to status + step18/, no test/src/production touches, accepted Step 9/10/15/17 product hashes unchanged.
  - logs/task-start-compat-step18.log — cumulative from a35bd10c...: exit 0 PASS; 17 commits (Steps 1-17); 709 tracked paths confined to .pdca/, no violations; ignored step18 inputs 30 at recording.
  - Versions/target in run logs: g++ 11.4.0 (host), kit llvm-config/opt/llc 14.0.0 (pinned 1:14.0.0-1ubuntu1.1), uname x86_64 WSL2, Ryzen 7 5800HS; selection per formal run = 2 opt + 2 verify + 2 llc + 8 inspections + 2 host builds + 2 exe nm-u + 8 executions of 2500 iterations (no stale executable, no zero-selection; vacuous-run guard: denominator 2000 confirmed pairs asserted per cell).
- DO method notes: Step 18 host reuses Step 17 generated targets/entry callers unchanged and Step 15 hook-publish discipline after acknowledgement, moved to a synchronous no-libuv context so the measured path contains no file I/O or worker wait; silent adapters keep printf cost outside intervals (TIMING printed between iterations); Context7 (/websites/cppreference, std::chrono::steady_clock monotonic interval semantics) consulted before first use of steady_clock in this codebase lineage. No new libuv API used at all.
- Git policy (frozen for this dispatch): NO commit before independent CHECK acceptance; NO push/PR/issue-write/merge/fetch/remote or tracking changes; never main. Autocommit applies only to an accepted step after CHECK (separate ACT dispatch).
- Executor exposed binding (self-report only): provider opencode-go, model muse-ember-1.1, session ses_d481fa8eeffecjHp6uiqWj3o46. CHECK independence is the driver's to verify from trusted run metadata.
- Known limits: timer quantum/floor above; WSL2 virtualized clock/CPU frequency episodes (one 2x process preserved); intervals include malloc + silent adapter/getter costs + timestamp capture (not one instruction, not whole read cost); native stack NOT measured; full per-read cost accounting, handwritten LOC + libuv worker-pool caveat, ABI conclusions/recommendation/integration estimate and sync baseline #62 remain #104 remainder; #105 not opened; ASan not run (no --wrap in this host; bindings are IR/object/nm evidence); results under this toolchain/ABI/host only.
""")
    parts.append("\n<!-- end CHECK handoff -->\n")
    text="".join(parts)
    lines=text.splitlines()
    assert lines[-1]=="<!-- end CHECK handoff -->", lines[-1]
    assert check_md.rstrip() in text, "check.md verbatim missing"
    assert plan_text.rstrip() in text, "plan verbatim missing"
    assert ATTESTATION in text, "attestation missing"
    assert "mode: candidate" in text
    for h,s in sections:
        assert s.rstrip() in text, f"coder section missing {h}"
    for n,d in files.items():
        assert d in text, f"hash missing {n}"
    for p,h in ORIGINALS.items():
        assert h in text, f"original hash missing {p}"
    assert PAIR_SHA in text
    open(OUT,"w").write(text)
    disk=open(OUT).read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={hashlib.sha256(disk.encode()).hexdigest()} sections={len(sections)} pair_sha={PAIR_SHA} last_line_ok=True")
    return 0
if __name__=="__main__": sys.exit(main())
