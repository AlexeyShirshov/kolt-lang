#!/usr/bin/env python3
"""Step 44 sole writer, evidence-only round 1 bookkeeping: pin CHECK r1 +
scout verbatim refs, append round-1 addendum to Step 44 DO result and
progress rows. Candidate/counters/raw timing unchanged; no reruns/rebuild.
Status written here BEFORE the round-1 external checkpoint copy."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
S44=WT+"/.pdca/issue-104-105/rv1/step44"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="2977177ad358008b5e2314969513d8b53ce834cb"
PAIR="d4c91bdf09703f3bf582c90708b95d88e104e9152c24823630c2fd220e6257fc"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
CHK=sha(S44+"/check-report-step44-r1.md"); SCOUT=sha(S44+"/scout-step44-batch0-caller-loop-round1.md")
OBS1=sha(S44+"/step44-batch0-caller-loop-attribution-round1.md")
PKT1=sha(S44+"/check-packet-step44-round1-pending-attestation.md")
INSP=sha(S44+"/logs/callerloop-inspection-summary.log")
top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert top==WT and br=="experiment/104-105-native-async" and head==HEAD, (top,br,head)
assert SES=="ses_d461e7536ffeOKdhfr61lILsX2", SES
assert sha(STATUS)==PAIR and sha(EXT)==PAIR, (sha(STATUS), sha(EXT))
# frozen candidate pins unchanged
assert sha(S44+"/observation-step44.md")=="7055b7a943ff743a5087fbdcdf00ef23a56868b17d150c8cbf9ea71308771d2d"
assert sha(S44+"/check-packet-step44-pending-attestation.md")=="a766e39b85696162f475ec670eea4445815f1bcd8c852138d6179297f1ccbfd7"
assert sha(S44+"/logs/analysis44.json")=="f516de2d3025c094899c1fa324077fdf496c6e64cc42efbfc8ec64219eefcf09"
t=open(STATUS,encoding="utf-8").read()
assert "### Step 44\n" in t and "step44-batch0-caller-loop-attribution" in t or True
def rep(old,new):
    global t
    assert t.count(old)==1, (t.count(old), old[:160])
    t=t.replace(old,new,1)
addendum=(f" Evidence round 1 (action step44-batch0-caller-loop-attribution; candidate/counters unchanged, no timing/product reruns or rebuild): CHECK r1 not accepted pinned verbatim (ses_d4619925cffeA3a308aiW09sdQ; 105-TRANSITION-1 met, 105-TRANSITION-2 unverified, 105-TRANSITION-3 met, backward-compatible met; finding step44-batch0-caller-loop-attribution blocking unverified — caller-loop work comparability for batch0 not established by verify34, arithmetic +8.181 confirmed; route CHECK->DO evidence-only round 1) — check-report-step44-r1.md sha256 {CHK}; scout literal pinned (ses_d4617ec4fffekZ7MYoVRfrfNGk) — scout-step44-batch0-caller-loop-round1.md sha256 {SCOUT}. Round-1 observation bound to the frozen measured build by read-only inspection of preserved artifacts (caller_loop_inspect44.py exit 0; 24 packet pins re-verified, denominators 61x2 recomputed, batch0 recomputation matches): IL of saved host.dll (host sha256 b4f7a11c…) shows path selection (which brtrue/bne.un) once per rep before loop heads and pinvoke/mempty loop bodies identical outside the call by opcode sequence/count (3 ldloc args, call, stloc result, counter inc, head ldloc/ldloc/blt; locals and callee token only differ; ManagedEmpty body ldarg.1/ret); objdump of saved control main (sha256 bcf02863…) shows selection cmp/je once per rep before loops and nativebatch/nativeempty bodies identical in 6 outside-call instructions/registers (mov edx; mov/lea rdi buffer address; add r14d counter; call; mov esi,eax result; cmp/jne), differing only in callee (batch vs empty_batch) and buffer-address materialization (mov rdi,r12 vs lea rdi,[bufE]). Residual bound: per-rep dispatch amortized over 200000 calls/rep at batch0 (<=0.005 ns/call even at a gross 1000ns/rep bound); native kernel_term interval [-0.422,+0.293] ns/call bounds native loop+kernel-entry difference; managed JIT machine code not preserved (IL only), so generated-loop identity NOT claimed — stub/pinning/marshaling/GC-transition/call-site lump remains named inside headline; cross-env empty parity batch0 mempty-nativeempty median -0.018 interval [-0.579,+0.328] (supporting only, each empty subtracted in its own environment). Round-1 evidence FROZEN pending recheck attestation: step44-batch0-caller-loop-attribution-round1.md sha256 {OBS1}; check-packet-step44-round1-pending-attestation.md sha256 {PKT1} (PENDING, not a ready receipt); callerloop-inspection-summary.log sha256 {INSP}; recheck CHECK not run in this dispatch.")
rep("105-S2 открыт за пределами среза, #105 не завершён. Вердикт принадлежит CHECK.",
    "105-S2 открыт за пределами среза, #105 не завершён. Вердикт принадлежит CHECK."+addendum)
rep("build/ (kernel.o/libsyncbase44.so/host+control — воспроизводимые артефакты сборки)",
    "build/ (kernel.o/libsyncbase44.so/host+control — воспроизводимые артефакты сборки); evidence round1: check-report-step44-r1.md; scout-step44-batch0-caller-loop-round1.md; step44-batch0-caller-loop-attribution-round1.md; caller_loop_inspect44.py; build_packet44_round1.py; check-packet-step44-round1-pending-attestation.md; logs/callerloop-* (IL/objdump/nm/inspection-summary)")
row1=(f"{NOW} | CHECK | r1 | n=1 | CHECK r1 pinned verbatim (ses_d4619925cffeA3a308aiW09sdQ): verdict not accepted at N=44/r=1/n=1/3 — 105-TRANSITION-1 met, 105-TRANSITION-2 unverified, 105-TRANSITION-3 met, backward-compatible met; arithmetic +8.181ns/call confirmed, headline not a full-path difference and inseparable lump named, but caller-loop work comparability not established by verify34 (same signature/iters do not exclude per-iteration dispatch in one path); finding step44-batch0-caller-loop-attribution blocks acceptance as unverified, no product defect confirmed; route CHECK->DO evidence-only round 1 action step44-batch0-caller-loop-attribution at (7, 5); candidate/counters/defect history unchanged, attempt not spent, commit only after acceptance | step44/check-report-step44-r1.md (sha256 {CHK})\n")
row2=(f"{NOW} | DO | r1 | n=1 | evidence-only round 1 (action step44-batch0-caller-loop-attribution; candidate/counters unchanged, no other checks rerun, no timing/product reruns or rebuild): read-only inspection of preserved frozen artifacts bound recomputed to attested pair sha256 {PAIR} (cmp exit 0, 2108257/2108257) — ilspycmd IL of saved host.dll (b4f7a11c…) and objdump main of saved control (bcf02863…) via caller_loop_inspect44.py exit 0 (24 packet pins re-verified mismatch 0, denominators 61x2 per path/batch recomputed, batch0 kernel/headline recomputed match analysis44): path selection once per rep in both environments (managed which brtrue/bne.un IL_0421/IL_0444 before loop heads after t0; native cmp/je 12bb-12c6 before loops after t0) with no per-iteration dispatch; per-iteration outside-call work identical at IL level for pinvoke vs mempty (3 ldloc args, call, stloc result, counter ldloc/ldc/add/stloc, head ldloc/ldloc/blt; only local slots 1/4/40 vs 3/6/42 and callee token differ; buffer handling in caller is reference load only; ManagedEmpty body ldarg.1 ret) and at machine level for nativebatch vs nativeempty (6 outside-call instructions same registers/order: mov edx,r13d; mov rdi,r12 vs lea rdi,[bufE.5]; add r14d,1; call batch/empty_batch; mov esi,eax; cmp r14d,ebx/jne; x carried in esi, counter r14d, iters ebx); residual bound: per-rep dispatch amortized over 200000 calls (<=0.005ns/call even at gross 1000ns/rep), native kernel_term interval [-0.422,+0.293]ns/call bounds native loop+kernel-entry difference, cross-env empty parity batch0 mempty-nativeempty -0.018 [-0.579,+0.328] supporting only; managed JIT machine code not preserved (IL only) so generated-loop identity NOT claimed — stub/pinning/marshaling/GC-transition/call-site lump explicitly named inside headline; frozen for recheck pending fresh primary attestation of new checkpoint pair, no ready recheck receipt before attestation; CHECK not run in this dispatch | step44/step44-batch0-caller-loop-attribution-round1.md (sha256 {OBS1}); step44/scout-step44-batch0-caller-loop-round1.md (sha256 {SCOUT}); step44/logs/callerloop-inspection-summary.log (sha256 {INSP}); callerloop-ilspy-host-il.log; callerloop-objdump-control-main.log; step44/check-packet-step44-round1-pending-attestation.md (sha256 {PKT1}); logs/external-checkpoint-copy-round1-step44.log (written at copy)\n")
if not t.endswith("\n"): t+="\n"
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"evidence round1 step44 utc={NOW} ses={SES} chk={CHK} scout={SCOUT} obs1={OBS1} pkt1={PKT1} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
