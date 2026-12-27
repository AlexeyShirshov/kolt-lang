#!/usr/bin/env python3
"""Step 41 sole writer freeze: record DO candidate FROZEN pending primary
attestation in status (Step 41 DO result + Changed files + progress rows).
After this write: external checkpoint copy only, then status unchanged."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
S41=WT+"/.pdca/issue-104-105/rv1/step41"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="e0cf3fa41cb100cb7d3f924757c9a78bc2aa1139"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
OBS=sha(S41+"/observation-step41.md"); DO=sha(S41+"/do-report-step41.md")
PKT=sha(S41+"/check-packet-step41-pending-attestation.md")
VER=sha(S41+"/logs/verify-step41.log"); ANA=sha(S41+"/logs/analysis41.json")
top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert top==WT and head==HEAD and SES.startswith("ses_"), (top,head,SES)
t=open(STATUS,encoding="utf-8").read()
assert "### Step 41\n" in t
def rep(old,new):
    global t
    assert old in t, old[:200]
    t=t.replace(old,new,1)
frozen=(f"Кандидат заморожен pending primary attestation + CHECK: .pdca/issue-104-105/rv1/step41/observation-step41.md (sha256 {OBS}); "
 f"do-report-step41.md (sha256 {DO}); check-packet-step41-pending-attestation.md (sha256 {PKT}, PENDING attestation, не ready receipt). "
 "Один сопоставимый контроль для 105-S2: allocation-free IL (Program.IlKernel) и LLVM/native (рукописный IR src/kernel.ll → pinned opt/llc -O2) kernels выполняют одну recurrence #62 без stamps над заранее выделенным uint32[4096] ring и дают идентичные проверяемые результаты (verify IL≡P/Invoke≡native-only≡Python-модель: x=2732787679, fnv=6618627841944099107; checkpoint-траектории совпали во всех сравнениях). "
 "Managed→native путь — ordinary P/Invoke Cdecl EntryPoint=batch без SuppressGCTransition по исполненным метаданным (инспектор: PInvokeImpl+DllImportAttribute reflection, suppress-typeref-count=0; BCL ImplMap-ограничение отмечено); измеряемый участок отделён от reverse callback (callback в шаге отсутствует полностью). "
 "Native-only контроль — отдельный C-процесс с тем же kernel.o (отдельная TU), та же нагрузка без transition (2 процесса × 31 rep); оценка перехода нс/вызов = median P/Invoke − median native-only по batch: batch0 +5.943 [+5.822,+6.077] resolved; batch16 −0.044 [−0.473,+0.308], batch256 +0.677 [−2.718,+4.394], batch4096 +25.627 [−56.249,+116.472] — INCONCLUSIVE (интервал накрывает нуль); разница IL−native стоимостью перехода не считается. "
 "Повторы после прогрева: 31 rep/путь/batch, сырые t0/t1, progress points a[0]/a[2048]/a[4095], знаменатели завершённых вызовов 200000/50000/8000/300, разброс IQR и предел различимости q1−q3 в analysis41.json; таймер 1 тик=1 нс (freq 1e9). "
 "В измеряемых интервалах alloc-дельта 0 и gen0-дельта 0 во всех 248 строках хоста; forced GC отсутствует и за отсутствие обычной GC вне интервалов не выдаётся. "
 "Workload и отличия от методики #62 перечислены в observation явно. Сохранённые неудачи: logs/first-failed/ (opaque ptr opt exit1; inspector v1/v2). "
 "Verifier 46/46 PASS exit 0 (logs/verify-step41.log sha256 "+VER+"; analysis sha256 "+ANA+"); compat vs a35bd10c… PASS backward-compatible только .pdca/. "
 "Шаг 40 observation и оригиналы #104/#105 hash-checked неизменны. Не заявляются: forced-GC серия, pause progress, callback/re-entry delay, batch crossover, lend/lend mutable, failure-path containment, остальные eligibility, конкурентный ABA, cleanup под forced GC; 105-S2 открыт, #105 не завершён. Вердикт принадлежит CHECK.")
rep("pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step41/).", frozen)
rep("- .pdca/status/issue-104-105.md → открытие шага 41 (память/координаты/Checkpoint/Step 41 record/Progress log); история шагов 1–40, исторический STOP и retrospective-campaign.md сохранены без изменений",
    "- .pdca/status/issue-104-105.md → открытие и заморозка шага 41 (память/координаты/Checkpoint/Step 41 record/Progress log); история шагов 1–40, исторический STOP и retrospective-campaign.md сохранены без изменений\n"
    "- .pdca/issue-104-105/rv1/step41/ → кандидат шага 41: observation-step41.md; do-report-step41.md; check-packet-step41-pending-attestation.md; src/kernel.ll+control.c; host/Program.cs+host.csproj; inspector/Program.cs+csproj; run_step41.py/fix_inspector41.py/analyze41.py/verify_step41.py/build_packet41.py/open_status41.py/freeze_status41.py/inspect_status41.py; logs/* (env/build/inspector/verify/timing×3/analysis/verify-step41/first-failed); build/ (kernel.o/libsyncbase.so/control — воспроизводимые артефакты сборки)")
row1=(f"{NOW} | DO | r1 | n=1 | source-dependent evidence recorded (recording-time row; per-log UTC inside logs): Step 41 opened N=41/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 f5c9d41b5effcf7b922150f6080afc9f171f0e797a750dfae6a1d2ad021c4eaa (cmp exit 0, 1931600/1931600); comparable kernels: allocation-free IL Program.IlKernel vs LLVM IR src/kernel.ll (typed pointers, #62 recurrence minus stamps) via pinned opt/llc -O2, same preallocated uint32[4096] workload, identical verified results (verify IL=PInvoke=native-only=Python model x=2732787679 fnv=6618627841944099107); ordinary P/Invoke Cdecl no SuppressGCTransition per executed metadata (inspector PInvokeImpl+DllImportAttribute, suppress-typeref-count=0), measured section separated from any reverse callback (none in this step); native-only control same kernel.o separate TU, no transition, 2 processes x31 reps; host timing 31 reps x4 batches interleaved, raw t0/t1 + progress checkpoints, alloc/gen0 deltas 0 in all 248 measured intervals (no forced GC; ordinary GC outside intervals not claimed absent); transition estimate ns/call batch0 +5.943 [+5.822,+6.077] resolved, batch16/256/4096 INCONCLUSIVE (intervals cover zero); IL-native difference never used as transition; verifier 46/46 PASS exit 0; compat vs a35bd10 PASS confined to .pdca/; first-failed preserved (opaque-ptr opt, inspector v1/v2); Context7 consulted for timing/GC APIs, codegraph symbol not in index for new .pdca code (compiler+inspector used); pinned LLVM14 absolute paths + LD_LIBRARY_PATH caveat, dotnet SDK 10.0.401, gcc 11.4.0, target x86_64 WSL2; no claim for forced-GC comparison, pause progress, callback delay, batch crossover, lend, failure-path containment, remaining eligibility, concurrent ABA, forced-GC-overlap cleanup; 105-S2 remains open, #105 whole preserved | step41/observation-step41.md; step41/logs/host-timing-1.log; control-timing-1.log; control-timing-2.log; inspector-host.log; analysis41.json; verify-step41.log; host-verify.log; control-verify.log\n")
row2=(f"{NOW} | DO | r1 | n=1 | Step 41 candidate FROZEN pending primary attestation (observation sha256 {OBS}; do-report sha256 {DO}; check-packet sha256 {PKT} — PENDING, not a ready receipt; verify 46/46 PASS, compat PASS, batch0 resolved +5.943ns/call, batches 16/256/4096 INCONCLUSIVE); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; no ready receipt before attestation; CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/GitHub-status | step41/do-report-step41.md; step41/check-packet-step41-pending-attestation.md; logs/external-checkpoint-copy-freeze-step41.log (written at copy)\n")
if not t.endswith("\n"): t+="\n"
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"froze step41 utc={NOW} obs={OBS} do={DO} pkt={PKT} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
