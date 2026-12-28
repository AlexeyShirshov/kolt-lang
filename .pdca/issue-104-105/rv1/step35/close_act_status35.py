#!/usr/bin/env python3
"""Step 35 ACT closure (after retrospective pinned): fill ACT record +
Lessons learned + closure log event + record completed in ONE update.
Candidate unchanged; local autocommit immediately after this write by
commit_local35.py with a narrow explicit manifest (no post-commit edit)."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step35"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="7c78b9c5a703f4a3d5f78c98ae7d8a3618c4991a"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
RETRO=sha(STEP+"/retrospective-step35.md")
RETRO_READY="75f8293a1785906289ce4e2485b659f964915e20a1d873bd40573368ca23e83f"
ACC=sha(STEP+"/check-report-step35-accepted.md")
OBS="62ff445c5754751d68317855f22c729da25f1ea3488653d4dbe69dff3c8ed9a7"
assert SES.startswith("ses_"), SES
assert ACC=="602be89cd4fa7463696841183ae5f03a3a08b511c2575ad8ea5277a41677e67a", ACC
assert sha(STEP+"/host/Program.cs")=="b240f70a41e69069dce941e175b57e5a0d3f54889cabac609ec7b397dfc30082"
assert sha(STEP+"/observation-step35.md")==OBS
assert sha(STEP+"/retrospective-step35-ready.md")==RETRO_READY
assert sha(STEP+"/compiler/kolt_gc_native.py")=="0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232"
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
pre=sha(STATUS)
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, old[:220]
    t=t.replace(old,new,cnt)
rep("ACT opened accepted, record OPEN pending retrospective; overlay pdca-dotnet)",
    "ACT closed accepted (completed; retrospective pinned); overlay pdca-dotnet)")
chk="шаг 36 не открыт и не выбран."
assert t.count(chk)==1, t.count(chk)
t=t.replace(chk, chk+f" Ретроспектива шага 35 припинована дословно (retrospective-step35.md sha256 {RETRO}; сигнал: ретроспектива готова к сохранению в Lessons learned) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно); далее авторизованный локальный автокоммит принятого шага 35 выполняется сразу после closure-записи узким манифестом (status, plan, observation/do-report, компилятор/мост/хост/fixture-completed/fixture-pending/fixture-fault/fixture-cancel/fixture-race/host/host-completed/host-fault/host-cancel/host-race/inspector исходники, образцы, canonical IR/objects/descriptor/capability, gc/late/sequential-cancel/faultreg/after/race/regression свидетельства и скрипты, логи, пакеты/receipts, accepted verdict и независимость, retrospective ready+pinned — не status в одиночку; transient executables/shared libraries/caches/duplicates исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты шагов 1–34 только hash-checked; хеш коммита — в отчёте исполнителя, послекоммитная правка этого файла не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=35/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет.",1)
marker="### Step 35\n"
idx=t.find(marker)
assert idx>=0 and t.count(marker)==1
head_sec, sec = t[:idx], t[idx:]
def srep(old,new):
    global sec
    assert sec.count(old)>=1, old[:220]
    sec=sec.replace(old,new,1)
srep("- phase: `ACT` · record: `open` · outcome: `accepted`",
     "- phase: `ACT` · record: `completed` · outcome: `accepted`")
i_act=sec.index("\n#### ACT record\n")
i_less=sec.index("\n#### Lessons learned\n", i_act)
outcome=(f"""
Outcome (шаг 35): ACCEPTED по независимому CHECK (ses_d46cbc75dffev5Zser83wc4XPZ при n=1/3, первый CHECK; подтверждённых дефектов кандидата по критериям нет). Принят только подтверждённый порядок forced-GC интервала, не #105 целиком: 105-GC-LIFETIME-1 met (в обоих прогонах после подтверждённого yield и трёх проходов loop блокирующая forced GC завершилась, пока тот же Task<int> оставался WaitingForActivation: CollectionCount(2) вырос с 0 до 1, после возврата из GC корневой handle оставался выделенным (liveRoots=1, releaseCount=0), обе frames оставались приостановлены, только затем открыли gate завершения Task; logs/run-gc-seed{{7,0}}.log:35–73), 105-GC-LIFETIME-2 met (continuation того же объекта Task передал тот же token напрямую в native trampoline, адреса child frame до и после yield совпали, зарегистрированы один claim, один resume и одно извлечение 35, trampoline вернул 42 при seed 7 и 35 при seed 0, сигнал о завершении получен, supervisor успешно дождался потока; logs/run-gc-seed{{7,0}}.log:74–119,137–138; logs/verify-step35.log:71–84,198–221), 105-GC-LIFETIME-3 met (после извлечения результата handle освобождён один раз, до выхода процесса на loop-owner уничтожены та же child frame и та же parent frame по одному разу, token release вернул 1/0, повторный handle release — 0, итог liveRoots=0 releaseCount=1 Missing, retired-пробы отклонены до разыменования, claim не изменился; logs/run-gc-seed{{7,0}}.log:88–92,120–138; logs/verify-step35.log:172–177). Собственные прогоны CHECK CancelHost gc seed 7/0 exit 0 stderr пуст; основное доказательство — трассы, verify_step35.py exit 0 234/234 подтверждает их и проверяет сгенерированный IR. Совместимость с HEAD и task-start baseline exit 0, изменения ограничены .pdca/. Подтверждённые неблокирующие: DT_TEXTREL (link exit 0; библиотека работает на проверенном target x86_64-pc-linux-gnu, переносимость на окружения, запрещающие TEXTREL, не установлена) и диагностическая неточность описания порядка loop-проходов (observation-step35.md:112: сырые трассы показывают три прохода loop после HOST_ACK_RETURN, а не до него; сам критерий выполнен) — оба сохранены как ACT metadata, не дефекты кандидата; замороженный кандидат и отчёт этой записью не изменяются. Предел доказательства — высокая уверенность для проверенного порядка yield → завершившаяся GC при pending Task → completion → один resume → cleanup; безопасность при перекрытии callback/release/destroy, ABA, GC-нагрузка и немедленная сборка объекта Task не проверялись и остаются открытыми требованиями #105; ранее принятые late/race/cancel/fault/handoff пути сохранены и перепроверены регрессиями на том же lib. Ретроспектива припинована дословно (step35/retrospective-step35.md, sha256 {RETRO}; сигнал: ретроспектива готова к сохранению в Lessons learned) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 35 выполняется сразу после closure-записи узким манифестом, включающим этот status, plan-step35-boundary.md, boundary/freeze checkpoint логи, observation/do-report, компилятор, мост, хост, .kolt-образцы, fixture-completed/fixture-pending/fixture-fault/fixture-cancel/fixture-race/host/host-completed/host-fault/host-cancel/host-race/inspector исходники, canonical IR/objects/descriptor/capability, gc/late/sequential-cancel/faultreg/after/race/fastcompleted/obtain/sensitivity/regression свидетельства, скрипты, логи, пакеты/receipts, accepted verdict, independence, retrospective ready+pinned — не status в одиночку; временные исполняемые файлы, shared-библиотеки, dotnet build-кэши (obj/bin/out, build/*-out), дубликаты sensitivity/work, __pycache__/core/секреты исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты шагов 1–34 только hash-check'ятся и повторно не добавляются как новые (хеш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=35/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет (refresh — на следующей границе по свежей аттестации).
""")
sec=sec[:i_act]+"\n#### ACT record\n"+outcome+sec[i_less:]
i_less=sec.index("\n#### Lessons learned\n")
i_rev=sec.index("\n#### Revision history\n", i_less)
lessons=(f"""
Ретроспектива: step35/retrospective-step35.md (дословный оригинал ses_d46cbc75dffev5Zser83wc4XPZ — сессия CHECK в retrospective mode; пакет: retrospective-step35-ready.md sha256 {RETRO_READY}). Что сработало: изолированный режим gc сохранил прежние компилятор и мост; управляемое завершение Task позволило отделить сборку от возобновления — в двух прогонах счётчик gen2 вырос 0→1, пока тот же Task оставался pending; трассы связали Task, token и frame с одним возобновлением и освобождением ресурсов до выхода процесса; контрольные режимы отличили этот сценарий от обычного pending-успеха (свидетельства: logs/run-gc-seed{{7,0}}.log, logs/regression-gc-summary.log). Что не сработало: до заморозки в runner исправили синтаксическую ошибку; первый проход verifier дал 232/234 — проверка режима late захватила соседний блок gc, а проверка сохранности искала снимок первого прохода до его создания (первый результат сохранён; итоговый 234/234 получен без изменений host/compiler/bridge/IR); кроме того, observation-step35.md:112 перепутал порядок — три прохода loop были после HOST_ACK_RETURN (свидетельства: observation-step35.md §6, logs/first-failed/verify-step35-firstpass.log, logs/verify-step35.log, сохранённый CHECK-отчёт). Уроки: (1) эксперимент — удерживать completion за явным gate и измерять эффект по обе стороны проверяемого события: счётчик gen2 и идентичность Task отличили завершившуюся сборку внутри нужного интервала от простого вызова GC.Collect; (2) инструментарий — ограничивать проверки границами конкретного режима, а проверку сохранности первого отчёта выполнять после его записи, чтобы добавление режима не ломало соседнюю проверку и не создавало ложного отказа первого прохода; (3) отчётность — брать краткую последовательность событий из сырой трассы и ссылаться на её строки, чтобы не перепутать порядок событий или принять порядок печати разных потоков за причинный. Категории: эксперимент, инструментарий, отчётность. Пределы: наблюдения относятся только к упорядоченному сценарию на испытанной конфигурации; не устанавливают безопасность при перекрытии callback/release/destroy, ABA или под GC-нагрузкой, не доказывают немедленную сборку объекта Task или переносимость DT_TEXTREL; новых проверок не проводилось. Сигнал: ретроспектива готова к сохранению в Lessons learned.
""")
sec=sec[:i_less]+"\n#### Lessons learned\n"+lessons+sec[i_rev:]
cf_anchor="- .pdca/issue-104-105/rv1/step35/{retrospective-step35-ready.md, build_retro_packet35.py, make_ready35.py, open_act_status35.py}"
assert cf_anchor in sec
i2=sec.index(cf_anchor); j2=sec.index("\n", i2)
add=(f"\n- .pdca/issue-104-105/rv1/step35/{{retrospective-step35.md, close_act_status35.py, commit_local35.py, fix_open_act35_anchor.py}} → припиненная дословно ретроспектива шага 35 (ses_d46cbc75dffev5Zser83wc4XPZ; сигнал: ретроспектива готова к сохранению в Lessons learned; sha256 {RETRO}) + closure-запись ACT + локальный автокоммит принятого шага 35 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)")
sec=sec[:j2]+add+sec[j2:]
gi=sec.index("#### Git state")
tail=sec[gi:]
old_tail="шаг 36 не открыт и не выбран."
assert old_tail in tail
tail=tail.replace(old_tail, "шаг 36 не открыт. ACT closed accepted этой записью (completed+Lessons+closure одновременно); согласованный локальный автокоммит принятого шага 35 выполняется сразу после этой closure-записи узким манифестом (хеш — в отчёте исполнителя, послекоммитная правка этого файла не вносится); внешнего refresh в этом диспетче нет.",1)
sec=sec[:gi]+tail
t=head_sec+sec
row=f"{NOW} | ACT | r1 | n=1 | retrospective pinned verbatim (ses_d46cbc75dffev5Zser83wc4XPZ; signal: ретроспектива готова к сохранению в Lessons learned); Step 35 ACT CLOSED accepted forced-GC-lifetime scope only (105-GC-LIFETIME-1..3 met at first CHECK n=1; only the verified order accepted: yield -> completed forced gen2 GC at the same WaitingForActivation Task (CollectionCount(2) 0->1 inside the interval, completion withheld) -> completion of that Task -> direct CLR continuation to native trampoline resuming the same frame exactly once returning seed+35 -> exactly-once frame/token/handle cleanup observed before process exit with retired refusal; callback/release/destroy overlap safety, ABA, general GC stress and immediate Task-object collection uncredited, high confidence only for the verified order on the tested configuration; DT_TEXTREL and the observation loop-pass order description note (observation-step35.md:112, raw traces show the three loop passes after HOST_ACK_RETURN) confirmed non-blocking ACT metadata only, frozen candidate/report unchanged); record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate unchanged; outgoing counters N=35/r=1/n=1/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 35 authorized and executed immediately after this write with narrow explicit manifest incl. status + plan/checkpoint refs + observation/do-report/compiler/bridge/host/fixtures/inspector/canonical IR+objects+descriptor+capability/samples/gc-late-sequential-cancel-faultreg-after-race+regression evidence/scripts/logs/packets/receipts/accepted verdict+independence/retrospective (temporary executables, shared libraries, dotnet build caches, sensitivity/work duplicates, __pycache__/core/secrets excluded, reproducible sources/scripts/logs/IR/objects persist; status in commit = this snapshot; earlier accepted artifacts hash-checked only, not re-added; no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests) | step35/retrospective-step35.md (sha256 {RETRO}); step35/check-report-step35-accepted.md (sha256 {ACC})\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT closed step35 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} retro={RETRO}")
