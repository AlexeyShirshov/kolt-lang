#!/usr/bin/env python3
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step17"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d48382fb1ffeEfaJUO1xwf6Hh3")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
obs=sha(STEP+"/observation-step17.md"); dorep=sha(STEP+"/do-report-step17.md"); pkt=sha(STEP+"/check-packet-step17-pending-attestation.md")
host=sha(STEP+"/src/host.cpp"); gen=sha(STEP+"/src/gen17.cpp")
t=open(STATUS).read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
# Campaign Steps line: inside step17 segment add frozen note before verdict
i=t.index("17 → basis:")
j=t.index("→ verdict:",i)
seg=t[i:j]
assert "candidate FROZEN" not in seg
seg=seg.replace("overlay pdca-coder) ", f"overlay pdca-coder; candidate FROZEN pending primary attestation (host sha256 {host}; gen17 sha256 {gen}; observation sha256 {obs}) ",1)
t=t[:i]+seg+t[j:]
# Current step attempt suffix (unique phrase with SES)
rep(f"Step 17 opened at n=1 by fresh sole writer {SES} under N=17/r=1/n=1/3, manual)",
    f"Step 17 opened at n=1 by fresh sole writer {SES} under N=17/r=1/n=1/3, manual; Step 17 candidate FROZEN pending attestation)")
# Checkpoint: append freeze sentence after opened sentence
rep(f"Step 17 opened at n=1 by fresh sole writer {SES} под N=17/r=1/n=1/3 против этой пары.",
    f"Step 17 opened at n=1 by fresh sole writer {SES} под N=17/r=1/n=1/3 против этой пары. Step 17 candidate FROZEN pending attestation (host sha256 {host}; gen17 sha256 {gen}; observation sha256 {obs}; do-report sha256 {dorep}); freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step17.log; аттестация пары PENDING primary, до неё reliance нет и ready receipt не выпускается; status после копии не изменяется до свежей аттестации.")
# Step 17 DO result
rep("pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step17/).",
    f"Кандидат заморожен pending primary attestation + CHECK: .pdca/issue-104-105/rv1/step17/do-report-step17.md (sha256 {dorep}); наблюдение step17/observation-step17.md (sha256 {obs}). Продукт: step17/src/gen17.cpp (sha256 {gen}; две цели suspend_read_small/suspend_read_large с одним ABI, entry callers direct/indirect в одном модуле, live-слова large до suspend и checksum после resume, verify до/после, CoroEarly/Split/Elide/Cleanup) и step17/src/host.cpp (sha256 {host}; последователь шага 16 с runtime-выбором direct/indirect и small/large, --wrap учёт ptr==handle); канонические артефакты build/run-001 (o0.ll 46589B sha256 7bb0bb54…f88, o2.ll 16070B sha256 6a9f22d5…b4d, o0.o 7200B sha256 f47d59bb…2e0, o2.o 3960B sha256 63145f93…925; байт-идентичны по прогонам 001–003). Лечение O0/O2 = opt default + llc на уровне модуля целиком; хост g++ -O2 идентичен (фон). Результаты: кадры small 40B/align8 и large 72B/align8 в обоих вариантах; direct — callq+PLT32, indirect — callq *%reg (notail entry) при O0 и O2, входной вызов цели, не coroutine resume; malloc(40)/malloc(72) сохранены; код ячеек O0: 943/1699/980/1736 B, O2: 244/562/252/570 B; runtime во всех 8 ячейках ×3 прогона: 1.000000 alloc и 40.000000/72.000000 B на успешное measured-чтение (100/100, ноль разброса); wrong-seed проба expected-negative. Evidence: run_gen 001 exit 0; run_matrix ×3 321/321 PASS (первые 307/321 по парсеру раннера сохранены *-first-failed.log ×3, кандидат не менялся); verify 37/37; probe-wrongseed 15/15; compat + task-start-compat PASS (16 коммитов, 640 tracked только под .pdca/, ignored step17 — 52). CHECK-пакет: check-packet-step17-pending-attestation.md (sha256 {pkt}; PENDING attestation, не ready receipt). Вердикт принадлежит CHECK.")
# Step17 Changed files: replace single bullet (last occurrence pattern unique to step17 section intro)
rep("- .pdca/status/issue-104-105.md → открытие шага 17 (память/координаты/Checkpoint/Step 17 record/Progress log); история шагов 1–16, исторический STOP и retrospective-campaign.md сохранены без изменений",
    f"""- .pdca/status/issue-104-105.md → открытие+freeze шага 17 (память/координаты/Checkpoint/Step 17 record/Progress log); история шагов 1–16, исторический STOP и retrospective-campaign.md сохранены без изменений
- .pdca/issue-104-105/rv1/step17/src/gen17.cpp → генератор матрицы (две цели, entry callers, live-state large)
- .pdca/issue-104-105/rv1/step17/src/host.cpp → измерительный хост матрицы (runtime direct/indirect × small/large, --wrap учёт)
- .pdca/issue-104-105/rv1/step17/ir/{{pre,post}}-lowering.ll, ir/gen → IR генератора шага 17 (post — общий вход ветвей)
- .pdca/issue-104-105/rv1/step17/build/run-001|002|003/{{o0,o2}}.{{ll,o}},host-o0,host-o2,input.txt → per-run IR/объекты/executable/fixture (байт-идентичны по прогонам)
- .pdca/issue-104-105/rv1/step17/{{observation-step17.md, do-report-step17.md, check-packet-step17-pending-attestation.md}} → наблюдение, DO-отчёт, CHECK-пакет pending attestation
- .pdca/issue-104-105/rv1/step17/{{run_matrix.py, verify_step17.py, probe_wrongseed.py, collect_compat17.py, run_gen.py, patch_host.py, patch_host2.py, open_status.py, freeze_status.py, copy_checkpoint_freeze.py}} → раннер/верификатор/проба/compat и bookkeeping-скрипты
- .pdca/issue-104-105/rv1/step17/logs/* → свидетельства (gen run-001 + пробы gen-probe001…004/first-failed, runs 001–003 PASS 321/321 + first-failed 307/321 ×3, verify 37/37, wrongseed 15/15, compat/task-start PASS)""")
# Git state of step17 section: append freeze note
rep("коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking-изменения запрещены и не выполнялись.\n\n#### Progress log\n\nСм. общий `## Progress log` ниже (шаг 17, cycle 17, r1, attempt 1).",
    "коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking-изменения запрещены и не выполнялись. Freeze-копия этого status в designated external path выполняется после этой финальной freeze-записи (лог: logs/external-checkpoint-copy-freeze-step17.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается.\n\n#### Progress log\n\nСм. общий `## Progress log` ниже (шаг 17, cycle 17, r1, attempt 1).")
# Progress rows
row1=f"{NOW} | DO | r1 | n=1 | runs recorded (recording-time row; per-run UTC inside logs): step17 gen-run001 exit 0 (VERIFY_PRE/POST_OK; probes gen-probe001…004-first-failed preserved incl. rematerialization probe that changed design); run_matrix runs 001–003 from common post-lowering sha256 8603e0bd…551: O0 opt default<O0>+llc -O0 (IR 46589B sha256 7bb0bb54…; object 7200B .text 2835B) and O2 opt default<O2>+llc -O2 (IR 16070B sha256 6a9f22d5…; object 3960B .text 917B) with identical Step 17 hosts (g++ -O2 both, background constant) and 8 executions per run (direct/indirect x small/large, seed=67 warmup=20 measured=100): every iteration real uv_fs_read rc=0 LIBUV result=20, pending yield, exactly one resume of same frame with generated validate store=true (large: 8 live-word calls before suspend + 1 live-checksum after; small: none), exactly one destroy; frame metric per cell recomputed: 100 alloc/100 reads (1.000000) and 4000B small / 7200B large (40.000000/72.000000 B per read), zero variance across 24 cell executions; frames layout small 40B/large 72B align 8 both variants; indirect entry callq *%reg at O0+O2, direct callq+PLT32; malloc retained, no elision observed; 321/321 PASS each run exit 0 (first attempt 307/321 runner-parser defects, preserved *-first-failed.log ×3, candidate objects byte-identical after runner-only fix); wrong-seed probe 15/15 expected-negative exit 0 (store=false, successful=0, frame matched 40/72B); verify 37/37 PASS; compat + task-start-compat PASS (16 commits, 640 tracked paths .pdca/-only, ignored step17 at recording 52); accepted Step 9/10/16 artifacts hash-unchanged; Step 16 not used as numeric control (conditions differ) | step17/logs/run-step17-run-*.log; verify-step17.log; probe-wrongseed-step17.log; compat-step17.log; task-start-compat-step17.log; gen-run001.log\n"
row2=f"{NOW} | DO | r1 | n=1 | Step 17 candidate FROZEN pending attestation (host sha256 {host}; gen17 sha256 {gen}; observation sha256 {obs}; do-report sha256 {dorep}; check-packet sha256 {pkt} — PENDING, not a ready receipt; runs 001–003 PASS 321/321, verify 37/37, wrong-seed 15/15, compat PASS); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; no ready receipt before attestation; CHECK not run; no commit/push/PR/fetch/provisioning | step17/do-report-step17.md; step17/check-packet-step17-pending-attestation.md; logs/external-checkpoint-copy-freeze-step17.log (written at copy)\n"
assert t.endswith("\n")
t=t+row1+row2
open(STATUS,"w").write(t)
print(f"frozen step17 utc={NOW} obs={obs} dorep={dorep} pkt={pkt} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
