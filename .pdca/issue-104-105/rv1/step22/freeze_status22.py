#!/usr/bin/env python3
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step22"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d47cd6d4bffeOHvZNz1oTGDRJ9")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
obs=sha(STEP+"/observation-step22.md"); dorep=sha(STEP+"/do-report-step22.md"); pkt=sha(STEP+"/check-packet-step22-pending-attestation.md")
gen=sha(STEP+"/src/gen22.cpp"); host=sha(STEP+"/src/host22.cpp"); ir=sha(STEP+"/ir/sync_kernel.ll")
o0o=sha(STEP+"/build/o0.o"); o2o=sha(STEP+"/build/o2.o")
runlog=sha(STEP+"/logs/run-step22.log"); verlog=sha(STEP+"/logs/verify-step22.log")
assert obs=="f6ff696a941efca2164696238ed1630d110546c7ebeff1f5617148220ea03873", obs
assert dorep=="4d4aa81eed1018bc396a3f9cc48ea69045d954f96c871ae8e1a51e3415511460", dorep
assert pkt=="b8bc7b517dd4e78062065d30aca64609bede71b158e17b9b7ae0c4f127e05b6f", pkt
t=open(STATUS).read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
# Steps index step22 segment surgery
i=t.index("22 → basis:")
j=t.index("→ verdict:",i)
seg=t[i:j]
assert "candidate FROZEN" not in seg
seg=seg.replace("overlay pdca-coder) ", f"overlay pdca-coder); candidate FROZEN pending primary attestation (gen22 sha256 {gen}; host22 sha256 {host}; raw IR sha256 {ir}; o0.o sha256 {o0o}; o2.o sha256 {o2o}; observation sha256 {obs}; do-report sha256 {dorep}) ",1)
seg=seg.replace("(candidate in progress; overlay pdca-coder)","(candidate FROZEN pending attestation; overlay pdca-coder)",1)
t=t[:i]+seg+t[j:]
rep(f"Step 22 opened at n=1 by fresh sole writer {SES} under N=22/r=1/n=1/3, manual",
    f"Step 22 opened at n=1 by fresh sole writer {SES} under N=22/r=1/n=1/3, manual; Step 22 candidate FROZEN pending attestation")
rep(f"Step 22 opened at n=1 by fresh sole writer {SES} под N=22/r=1/n=1/3 против этой пары.",
    f"Step 22 opened at n=1 by fresh sole writer {SES} под N=22/r=1/n=1/3 против этой пары. Step 22 candidate FROZEN pending attestation (gen22.cpp sha256 {gen}; host22.cpp sha256 {host}; raw IR sha256 {ir}; o0.o sha256 {o0o}; o2.o sha256 {o2o}; observation sha256 {obs}; do-report sha256 {dorep}); freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step22.log; аттестация пары PENDING primary, до неё reliance нет и ready receipt не выпускается; status после копии не изменяется до свежей аттестации.")
rep("pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step22/).",
    f"Кандидат заморожен pending primary attestation + CHECK: .pdca/issue-104-105/rv1/step22/do-report-step22.md (sha256 {dorep}); наблюдение step22/observation-step22.md (sha256 {obs}). LLVM IRBuilder-генератор gen22.cpp (sha256 {gen}) строит только через IRBuilder модуль sync_kernel_batch i32(i32*,i32,i32,i64*) для x86_64-pc-linux-gnu, verifyModule OK, raw IR sha256 {ir}; объект O0 (opt default<O0>+llc -O0) sha256 {o0o} и O2 (default<O2>+llc -O2) sha256 {o2o} определяют только T sync_kernel_batch с единственным U stamp (nm/objdump/readobj exit 0 в мастер-логе); C ABI uint32_t sync_kernel_batch(uint32_t*,uint32_t,int32_t,int64_t*) пригодна для ordinary P/Invoke (тот же шейп, что #62 DllImport; SysV rdi/rsi-esi/rdx-edx/rcx-rcx, возврат eax — O0 objdump в мастер-логе), контракт caller storage: a минимум min(n,4096) элементов при n>0 (workload 4096), p 1+число i%256==255 слотов всегда >=1, x seed/возврат carried. Сверка с #62 по фактическим исходникам kernel.c (sha256 66c775cc…)/Program.cs (7fa0ae13…) и report.md: host22 verify против скомпилированного неизменённого kernel.c batch на идентичных буферах j+17 — 16 случаев x O0/O2 (n=0/1/255/256/257/4095/4096/4097/65536/1048576, отрицательные n, seeds 0..4294967295, две carried-state цепочки): возвращённое состояние, checksum всего буфера hash*31, число/позиции stamp-слотов, sentinel-tails и монотонность совпадают с #62 batch и с независимым pure-Python пересчётом из исходников каждые случай (verify 202/202); значения stamp — CLOCK_MONOTONIC текущего прогона и с записанными #62 не сравниваются, имя символа отличается, эквивалентность с #62 timing не заявляется. Замер только нативной границы t0=stamp/call/t1 после warmup (reset+x=1, chained), знаменатель — refchain-подтверждённые завершённые batch: pooled медианы нс/batch O0 n=0 54/256 770/4096 11722/65536 184496/1048576 3022483, O2 50/412/5872/93127/1484150; harness floor n=0 ~50 нс не вычитается, дисперсия/p99/min-max в наблюдении и verify-логе; это не эквивалент #62 P/Invoke/GC времени. Сбойный первый запуск (link host_timing exit 1 + runner FileNotFound exit 1) сохранён как logs/run-step22-first-failed.log, исправлен в той же попытке; compat vs HEAD ee8e44819 + cumulative от a35bd10c PASS (21 коммит, 891 tracked только .pdca/). CHECK-пакет: check-packet-step22-pending-attestation.md (sha256 {pkt}; PENDING attestation, не ready receipt). Вердикт принадлежит CHECK.")
rep("- .pdca/status/issue-104-105.md → открытие шага 22 (память/координаты/Checkpoint/Step 22 record/Progress log); история шагов 1–21, исторический STOP и retrospective-campaign.md сохранены без изменений",
    f"""- .pdca/status/issue-104-105.md → открытие+freeze шага 22 (память/координаты/Checkpoint/Step 22 record/Progress log); история шагов 1–21, исторический STOP и retrospective-campaign.md сохранены без изменений
- .pdca/issue-104-105/rv1/step22/{{src/gen22.cpp, src/host22.cpp, ir/sync_kernel.ll}} → IRBuilder-генератор синхронного ядра, native host (verify/timing/refchain), сырой сгенерированный IR
- .pdca/issue-104-105/rv1/step22/{{observation-step22.md, do-report-step22.md, check-packet-step22-pending-attestation.md}} → наблюдение (ABI/эквивалентность/замер), DO-отчёт, CHECK-пакет pending attestation
- .pdca/issue-104-105/rv1/step22/{{build_run22.py, verify_step22.py, collect_compat22.py, open_status22.py, freeze_status22.py, copy_checkpoint_freeze22.py, build_packet22.py}} → build/run/verify/compat и bookkeeping-скрипты
- .pdca/issue-104-105/rv1/step22/build/ → O0/O2 IR+объекты/probes, kernel_ref.o из неизменённого kernel.c, host_verify/host_timing бинари (привязаны sha256 в наблюдении)
- .pdca/issue-104-105/rv1/step22/logs/* → свидетельства (master run RESULT=PASS, first-failed preserved, verify-o0/o2, refchain, timing 30 invocations, verify 202/202, compat + task-start PASS)""")
# Git state of step22 slice
si=t.index("### Step 22\n")
gj=t.index("#### Progress log",si)
slice_t=t[si:gj]
assert slice_t.count("коммита до независимого CHECK нет")==1
slice_t=slice_t.replace("коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking-изменения запрещены и не выполнялись.",
 "коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking-изменения запрещены и не выполнялись. Freeze-копия этого status в designated external path выполняется после этой финальной freeze-записи (лог: logs/external-checkpoint-copy-freeze-step22.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается.",1)
t=t[:si]+slice_t+t[gj:]
row1=f"{NOW} | DO | r1 | n=1 | runs recorded (recording-time row; per-run UTC inside logs): canonical build/run exit 0 RESULT=PASS (gen22 IRBuilder verify OK; kernel_ref gcc -O2 from unmodified #62 kernel.c; opt default<O0/O2>+verify+llc -O0/-O2, nm/objdump/readobj exit 0 per variant, only T sync_kernel_batch + U stamp; hosts g++ -O2); verify vs #62 batch 16/16 cases x O0/O2 equal returned state/whole-buffer hash*31/stamp slots/sentinels/monotonicity plus pure-Python source recomputation; timing 3 process runs x O0/O2 x n=0/256/4096/65536/1048576 after warmup+reset, all chains refchain-confirmed (pooled medians O0 54/770/11722/184496/3022483 ns, O2 50/412/5872/93127/1484150 ns; n=0 call-only floor ~50 ns not subtracted; no #62 transition/GC equivalence claimed); first attempt preserved (host_timing link exit 1 undefined batch + runner FileNotFound exit 1, logs/run-step22-first-failed.log) fixed same attempt by guarding verify-only code out of timing build; compat vs HEAD ee8e44819 PASS (status only) and cumulative from a35bd10c PASS (21 commits, 891 tracked .pdca-only); pinned LLVM 14 user-local absolute tools, LD_LIBRARY_PATH/rpath recorded, Context7 v14 before API use; no production/normal-build/existing-test/CLR/GC/#105/provisioning changes | step22/logs/run-step22.log; run-step22-first-failed.log; verify-o0.log; verify-o2.log; refchain-n*.log; timing-*.log\n"
row2=f"{NOW} | DO | r1 | n=1 | Step 22 candidate FROZEN pending attestation (observation sha256 {obs}; do-report sha256 {dorep}; check-packet sha256 {pkt} — PENDING, not a ready receipt; gen22 sha256 {gen}; host22 sha256 {host}; raw IR sha256 {ir}; o0.o {o0o}; o2.o {o2o}; run master sha256 {runlog}; verify 202/202 PASS sha256 {verlog}; compat PASS); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; no ready receipt before attestation; CHECK not run; no commit/push/PR/fetch/provisioning | step22/do-report-step22.md; step22/check-packet-step22-pending-attestation.md; logs/external-checkpoint-copy-freeze-step22.log (written at copy)\n"
assert t.endswith("\n")
t=t+row1+row2
open(STATUS,"w").write(t)
print(f"frozen step22 utc={NOW} obs={obs} dorep={dorep} pkt={pkt} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
