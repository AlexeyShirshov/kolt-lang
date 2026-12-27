#!/usr/bin/env python3
"""Step 28 ACT closure (after retrospective pinned): fill ACT record +
Lessons learned + closure log event + record completed in ONE update.
Candidate unchanged; local autocommit immediately after this write by
commit_local28.py with a narrow explicit manifest (no post-commit edit)."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step28"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="69ac3dd47789e5d2e92dfcd783ee03547cb8465c"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
RETRO=sha(STEP+"/retrospective-step28.md")
RETRO_READY=sha(STEP+"/retrospective-step28-ready.md")
ACC=sha(STEP+"/check-report-step28-accepted.md")
assert SES=="ses_d4745dc82ffepUc9HpVyMiTQq8", SES
assert sha(STEP+"/host/Program.cs")=="ee5a54e12394a39807c89b9031fe3da953cb53162e8d06134e8ac7104399d118"
assert sha(STEP+"/observation-step28.md")=="83f59fc41ca4599ad962bd4152f1f9924c002675d68b1baee86720e37f9180b6"
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
pre=sha(STATUS)
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, old[:220]
    t=t.replace(old,new,cnt)
# Steps index + current-step tail + checkpoint
rep("ACT opened accepted, record OPEN pending retrospective; overlay pdca-dotnet)",
    "ACT closed accepted (completed; retrospective pinned); overlay pdca-dotnet)")
rep("; CHECK accepted on regression recheck (ses_d473c3ed5ffed37RVyXbXnDzwj; 105-PENDING-1..4 met; defect not reproduced); ACT opened accepted (record OPEN pending retrospective; Step 28 phase aligned DO->ACT at the actual transition))",
    "; CHECK accepted on regression recheck (ses_d473c3ed5ffed37RVyXbXnDzwj; 105-PENDING-1..4 met; defect not reproduced); ACT closed accepted (completed; retrospective pinned))")
anchor="master"  # placeholder no-op guard
chk_anchor="шаг 29 не открыт и не выбран."
assert t.count(chk_anchor)>=1
t=t.replace(chk_anchor, chk_anchor+f" Ретроспектива шага 28 припинована дословно (retrospective-step28.md sha256 {RETRO}; сигнал: ретроспектива шага 28 завершена) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно); далее авторизованный локальный автокоммит принятого шага 28 выполняется сразу после closure-записи узким манифестом (status, plan, observation/do-report, компилятор/мост/хост/fixture/inspector исходники, образцы, canonical IR/objects/descriptor/capability, red/green+regression свидетельства и скрипты, логи, пакеты/receipts, все CHECK-вердикты и независимость, retrospective ready+pinned — не status в одиночку; transient executables/shared libraries/caches/duplicates исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты шагов 1–27 только hash-checked; хеш коммита — в отчёте исполнителя, послекоммитная правка этого файла не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=28/r=1/n=2/3 сохранены). Внешнего refresh в этом closure-диспетче нет.",1)
# Step 28 scoped edits
marker="### Step 28\n"
idx=t.find(marker)
assert idx>=0 and t.count(marker)==1
head_sec, sec = t[:idx], t[idx:]
def srep(old,new):
    global sec
    assert sec.count(old)>=1, old[:220]
    sec=sec.replace(old,new,1)
srep("- phase: `ACT` · record: `open` · outcome: `accepted`",
     "- phase: `ACT` · record: `completed` · outcome: `accepted`")
# ACT record: replace the ACT-opened paragraph (ends before Lessons heading)
i_act=sec.index("\n#### ACT record\n")
i_less=sec.index("\n#### Lessons learned\n", i_act)
closure=(f"""
Outcome (шаг 28): ACCEPTED по независимому CHECK (ses_d473c3ed5ffed37RVyXbXnDzwj при n=2/3, regression recheck; дефект подтверждён на исходном варианте и устранён первым исправлением, при финальной приёмке не воспроизводится). Принят только первый реальный pending await с loop dispatch шага 28, не #105 целиком: 105-PENDING-1 met (реальный CLR Task остаётся pending после регистрации continuation и возврата обеих frames; поток-владелец выполнил три независимые работы с artifact-сверенными результатами после подтверждения yield и до открытия gate того же Task; один и тот же исполняемый regression-тест без переключения режима отклонил исходную трассу exit 1 именно за отсутствие dispatch (0 вместо 3) и принял все пять исправленных трасс exit 0), 105-PENDING-2 met (CLR continuation напрямую вызывает C ABI trampoline тем же токеном; возобновляются те же frames не через очередь цикла; повтор отклонён без нового resume), 105-PENDING-3 met (lowered IR связывает сохранение/восстановление seed с той же frame; из того же Task извлечено 35; пять прогонов exit 0: 7→42×3, 0→35, 10→45), 105-PENDING-4 met (корень снят один раз; после возврата из trampoline поток-владелец уничтожил обе frames по одному разу, затем освободил токен; команды/exits/версии/target зафиксированы). Dispatch никогда не доставляет resume (доставка — только прямым вызовом trampoline из CLR continuation); пока Task pending, поток-владелец обрабатывает независимую работу; миграция A→B этим шагом НЕ принята: реальная приостановка на неполном Task, сохранение frame и межпоточный resume как наблюдаемое поведение acceptance-границы не являются доказательством обязательного переноса той же корутины A→B с OS TIDs внутри неё при живом A; раннее/inline completion, гонки, ошибки, отмена, GC-стресс, измерения и смешанный синхронный прототип остаются открытыми требованиями #105 и не засчитаны. Ретроспектива припинована дословно (step28/retrospective-step28.md, sha256 {RETRO}; сигнал: ретроспектива шага 28 завершена) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 28 выполняется сразу после closure-записи узким манифестом, включающим этот status, plan-step28-boundary.md, boundary/freeze/round1/regression checkpoint логи, observation/do-report, компилятор, мост, хост (исправленный + сохранённый red-old-host исходник и его csproj), .kolt-образцы, fixture-completed/fixture-pending/inspector исходники, canonical IR/objects/descriptor/capability, red/green+regression свидетельства, скрипты, логи, пакеты/receipts, все CHECK-вердикты (r1, recheck, corrective accepted, independence), retrospective ready+pinned — не status в одиночку; временные исполняемые файлы, shared-библиотеки, dotnet build-кэши (obj/bin/out, build/*-out), дубликаты sensitivity/work, __pycache__/core/секреты исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты #104 и исходные замороженные кандидаты шагов 1–27 только hash-check'ятся и повторно не добавляются как новые (хеш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=28/r=1/n=2/3 сохранены). Внешнего refresh в этом closure-диспетче нет (refresh — на следующей границе по свежей аттестации).
""")
sec=sec[:i_act]+closure+sec[i_less:]
# Lessons learned scoped
i_less=sec.index("\n#### Lessons learned\n")
i_rev=sec.index("\n#### Revision history\n", i_less)
lessons=(f"""
Ретроспектива: step28/retrospective-step28.md (дословный оригинал ses_d473c3ed5ffed37RVyXbXnDzwj — сессия CHECK в retrospective mode; пакет: retrospective-step28-ready.md sha256 {RETRO_READY}). Уроки: (1) Наблюдаемость — для неблокирующего ожидания проверять выполненную независимую работу и её результат между подтверждением yield и завершением того же Task; метка цикла и итоговое значение сами по себе не различают рабочий и дефектный сценарии. (2) Регрессии — применять одну и ту же исполняемую проверку к сопоставимым прогонам до и после исправления, сохранять код выхода и причину отказа (исходная трасса отклонена за 0 событий вместо 3, а не из-за ошибки запуска; первый запуск red без сопутствующей DLL с кодом 154 ничего не доказал о поведении). Категории: наблюдаемость, регрессии. Пределы: один управляемый порядок завершения после yield; миграция A→B внутри той же корутины, раннее/inline completion, гонки/отмена/GC-стресс и производительность не установлены; новых проверок в ретроспективе не было. Сигнал: ретроспектива шага 28 завершена.
""")
sec=sec[:i_less]+lessons+sec[i_rev:]
# Defect history recurrence note (scoped)
srep("regression receipt round1 recorded); escalation: n/a (first fix)",
     "regression receipt round1 recorded; final accepted recheck at n=2 defect not reproduced); escalation: n/a (first fix)")
# Changed files append after regression bullet line (scoped)
marker2="- .pdca/issue-104-105/rv1/step28/{check-report-step28-corrective-recheck.md, regression_loop_dispatch28.py, run_regression_receipt28.py, regression_status28.py}"
assert marker2 in sec
i2=sec.index(marker2); j2=sec.index("\n", i2)
add=(f"\n- .pdca/issue-104-105/rv1/step28/{{retrospective-step28.md, close_act_status28.py, commit_local28.py}} → припиненная дословно ретроспектива шага 28 (ses_d473c3ed5ffed37RVyXbXnDzwj; сигнал: ретроспектива шага 28 завершена; sha256 {RETRO}) + closure-запись ACT + локальный автокоммит принятого шага 28 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)")
sec=sec[:j2]+add+sec[j2:]
# Git state scoped append
srep("шаг 29 не открыт.",
     "шаг 29 не открыт. ACT closed accepted этой записью (completed+Lessons+closure одновременно); согласованный локальный автокоммит принятого шага 28 выполняется сразу после этой closure-записи узким манифестом (хеш — в отчёте исполнителя, послекоммитная правка этого файла не вносится); внешнего refresh в этом диспетче нет.")
t=head_sec+sec
row=f"{NOW} | ACT | r1 | n=2 | retrospective pinned verbatim (ses_d473c3ed5ffed37RVyXbXnDzwj; signal: Ретроспектива завершена); Step 28 ACT CLOSED accepted pending-await+loop-dispatch scope only (105-PENDING-1..4 met incl. corrective fix 1 at n=2 and regression receipt red-exit1/green-exit0; defect step28-pending-loop-dispatch-absent confirmed on original, eliminated by fix 1, not reproduced at final acceptance; direct trampoline delivery not via host queue, original Task still pending during loop dispatch); record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate unchanged; outgoing counters N=28/r=1/n=2/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 28 authorized and executed immediately after this write with narrow explicit manifest incl. status + plan/checkpoint refs + observation/do-report/compiler/bridge/host(sources incl. corrected pending host + preserved red-old-host)/fixtures/inspector/canonical IR+objects+descriptor+capability/samples/red-green+regression evidence/scripts/logs/packets/receipts/all CHECK verdicts/independence/retrospective (temporary executables, shared libraries, dotnet build caches, sensitivity/work duplicates, __pycache__/core/secrets excluded, reproducible sources/scripts/logs/IR/objects persist; status in commit = this snapshot; earlier accepted artifacts hash-checked only, not re-added; no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests) | step28/retrospective-step28.md (sha256 {RETRO}); step28/check-report-step28-accepted.md (sha256 {ACC})\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT closed step28 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} retro={RETRO}")
