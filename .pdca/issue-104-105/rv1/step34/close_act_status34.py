#!/usr/bin/env python3
"""Step 34 ACT closure (after retrospective pinned): fill ACT record +
Lessons learned + closure log event + record completed in ONE update.
Candidate unchanged; local autocommit immediately after this write by
commit_local34.py with a narrow explicit manifest (no post-commit edit)."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step34"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="3a6f370982e2d331b41f43ca3a8f1aadb8b2fe0b"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
RETRO=sha(STEP+"/retrospective-step34.md")
RETRO_READY="2caee3e40cc6550b701b11325f0eba8ed4dfca6ac81d9b2fcd71554fe75eedad"
ACC=sha(STEP+"/check-report-step34-accepted.md")
OBS="2dc02d8c25a4f8c62ae8f1bb90a09fc6a0dd25284972cc450b4305d4ad89bc4c"
assert SES.startswith("ses_"), SES
assert ACC=="4baf77a5f3fe3e619cfd73c24f3f89e51e6d6a79647c9666389ab6375c431b93", ACC
assert sha(STEP+"/host/Program.cs")=="3a633d03dfc1ea05b4edf84880caa22f70f2abfcf52e862721632af47e7e8421"
assert sha(STEP+"/observation-step34.md")==OBS
assert sha(STEP+"/retrospective-step34-ready.md")==RETRO_READY
assert sha(STEP+"/compiler/kolt_late_native.py")=="0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232"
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
chk="шаг 35 не открыт и не выбран."
assert t.count(chk)>=1, t.count(chk)
t=t.replace(chk, chk+f" Ретроспектива шага 34 припинована дословно (retrospective-step34.md sha256 {RETRO}; сигнал: ретроспектива готова к сохранению в Lessons learned) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно); далее авторизованный локальный автокоммит принятого шага 34 выполняется сразу после closure-записи узким манифестом (status, plan, observation/do-report, компилятор/мост/хост/fixture-completed/fixture-pending/fixture-fault/fixture-cancel/fixture-race/host/host-completed/host-fault/host-cancel/host-race/inspector исходники, образцы, canonical IR/objects/descriptor/capability, late/sequential-cancel/faultreg/after/race/regression свидетельства и скрипты, логи, пакеты/receipts, accepted verdict и независимость, retrospective ready+pinned — не status в одиночку; transient executables/shared libraries/caches/duplicates исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты шагов 1–33 только hash-checked; хеш коммита — в отчёте исполнителя, послекоммитная правка этого файла не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=34/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет.",1)
marker="### Step 34\n"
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
Outcome (шаг 34): ACCEPTED по независимому CHECK (ses_d46d7ff08ffedqtTIH7Lz7RIDH при n=1/3, первый CHECK; подтверждённых дефектов кандидата по критериям нет). Принят только упорядоченный late callback после teardown, не #105 целиком: 105-LATE-CALLBACK-1 met (compile/llc/link логи связывают Kolt-исходник с загруженной библиотекой, каждый этап exit 0; в обоих late-прогонах exit 0 видны одна регистрация на pending Task, подтверждённый yield, три диспетчеризации цикла и teardown при WaitingForActivation, только затем тот же Task перешёл в RanToCompletion и зарегистрированный continuation вошёл с теми же handle, token и объектом Task — не ручная проба), 105-LATE-CALLBACK-2 met (в обоих late-прогонах фактический callback получил stage=10 и -2147483648; claim и resume остались 0, извлечения исхода и повторного destroy не было; проверки IR и моста verify-step34.log:160–189 подтверждают, что ветка отказа проверяет реестр по значению указателя до чтения полей token; живой контроль CancelHost after seed7 exit 0 прошёл напрямую с CLR-потока в тот же native frame с одним resume и результатом 42), 105-LATE-CALLBACK-3 met (child и parent уничтожены по одному разу, token и адаптерный handle освобождены по одному разу, liveRoots=0 ещё до завершения Task; один терминальный переход Task, закрытая корутина результата не выдала; callback использовал отдельно живущие данные замыкания и retired-реестра, а не освобождённую frame/token; команды, exit codes и среда зафиксированы: x86_64-pc-linux-gnu, LLVM 14.0.0, .NET 10.0.401). Совместимость с HEAD и task-start baseline exit 0, изменения ограничены .pdca/; финальный verifier 202/202 exit 0. Подтверждённое неблокирующее DT_TEXTREL (link exit 0) сохранено как ACT metadata: библиотека работает на проверенном target x86_64-pc-linux-gnu, переносимость на окружения, запрещающие TEXTREL, не установлена. Гонки callback с teardown, ABA, forced GC и общая конкурентная безопасность остаются открытыми требованиями #105 и не засчитаны; ранее принятые race/cancel/fault/handoff пути сохранены и перепроверены регрессиями на том же lib. Ретроспектива припинована дословно (step34/retrospective-step34.md, sha256 {RETRO}; сигнал: ретроспектива готова к сохранению в Lessons learned) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 34 выполняется сразу после closure-записи узким манифестом, включающим этот status, plan-step34-boundary.md, boundary/freeze checkpoint логи, observation/do-report, компилятор, мост, хост, .kolt-образцы, fixture-completed/fixture-pending/fixture-fault/fixture-cancel/fixture-race/host/host-completed/host-fault/host-cancel/host-race/inspector исходники, canonical IR/objects/descriptor/capability, late/sequential-cancel/faultreg/after/race/fastcompleted/obtain/sensitivity/regression свидетельства, скрипты, логи, пакеты/receipts, accepted verdict, independence, retrospective ready+pinned — не status в одиночку; временные исполняемые файлы, shared-библиотеки, dotnet build-кэши (obj/bin/out, build/*-out), дубликаты sensitivity/work, __pycache__/core/секреты исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты шагов 1–33 только hash-check'ятся и повторно не добавляются как новые (хеш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=34/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет (refresh — на следующей границе по свежей аттестации).
""")
sec=sec[:i_act]+"\n#### ACT record\n"+outcome+sec[i_less:]
i_less=sec.index("\n#### Lessons learned\n")
i_rev=sec.index("\n#### Revision history\n", i_less)
lessons=(f"""
Ретроспектива: step34/retrospective-step34.md (дословный оригинал ses_d46d7ff08ffedqtTIH7Lz7RIDH — сессия CHECK в retrospective mode; пакет: retrospective-step34-ready.md sha256 {RETRO_READY}). Что сработало: изолированный сценарий на неизменных компиляторе и мосте позволил проверить именно позднюю доставку; в обоих прогонах ранее зарегистрированный continuation вызвался после teardown на том же объекте Task и получил отказ до разыменования токена; живой контроль на той же библиотеке отличил этот отказ от поломки обычного пути CLR → native (свидетельства: logs/run-late-seed{{7,0}}.log, logs/run-after-seed7.log, logs/verify-step34.log:160–191). Что не сработало: первый запуск остановила опечатка в host; во втором инструментирование приняло порядок печати из разных потоков за порядок событий, а чтение статуса через таблицу могло прийтись на момент после освобождения handle; первый проход верификатора также проверял наличие собственной архивной копии до её создания (сбои зафиксированы отдельно от поведения late-сценария: observation-step34.md §6, logs/dev-failed-runner{{1,2}}/, logs/first-failed/). Уроки: (1) доказательство поведения — для поздней доставки связывать регистрацию, teardown и фактический callback по идентичности Task и операции; ручной вызов trampoline проверяет отказ, но не доставку; (2) инструментирование многопоточности — проверять причинные границы (teardown завершён, запрос завершения сделан, callback вошёл), а не порядок печати на разных потоках; после освобождения handle брать статус из независимо живущего объекта; (3) сохранение свидетельств — отделять проверки поведения от проверки архива: сначала сохранить отчёт запуска, затем проверить его сохранность; отсутствие копии не должно выглядеть как сбой продукта. Категории: доказательство поведения, инструментирование многопоточности, сохранение свидетельств. Пределы: наблюдения относятся к двум контролируемым прогонам с одним токеном на процесс и не устанавливают безопасность при одновременных teardown и callback, переиспользовании адреса или forced GC; новых проверок не было. Сигнал: ретроспектива готова к сохранению в Lessons learned.
""")
sec=sec[:i_less]+"\n#### Lessons learned\n"+lessons+sec[i_rev:]
cf_anchor="- .pdca/issue-104-105/rv1/step34/{retrospective-step34-ready.md, build_retro_packet34.py, make_ready34.py, open_act_status34.py}"
assert cf_anchor in sec
i2=sec.index(cf_anchor); j2=sec.index("\n", i2)
add=(f"\n- .pdca/issue-104-105/rv1/step34/{{retrospective-step34.md, close_act_status34.py, commit_local34.py}} → припиненная дословно ретроспектива шага 34 (ses_d46d7ff08ffedqtTIH7Lz7RIDH; сигнал: ретроспектива готова к сохранению в Lessons learned; sha256 {RETRO}) + closure-запись ACT + локальный автокоммит принятого шага 34 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)")
sec=sec[:j2]+add+sec[j2:]
gi=sec.index("#### Git state")
tail=sec[gi:]
old_tail="шаг 35 не открыт."
assert old_tail in tail
tail=tail.replace(old_tail, "шаг 35 не открыт. ACT closed accepted этой записью (completed+Lessons+closure одновременно); согласованный локальный автокоммит принятого шага 34 выполняется сразу после этой closure-записи узким манифестом (хеш — в отчёте исполнителя, послекоммитная правка этого файла не вносится); внешнего refresh в этом диспетче нет.",1)
sec=sec[:gi]+tail
t=head_sec+sec
row=f"{NOW} | ACT | r1 | n=1 | retrospective pinned verbatim (ses_d46d7ff08ffedqtTIH7Lz7RIDH; signal: ретроспектива готова к сохранению в Lessons learned); Step 34 ACT CLOSED accepted late-callback scope only (105-LATE-CALLBACK-1..3 met at first CHECK n=1; only the verified ordered sequence accepted: yield -> teardown while the same Task was WaitingForActivation -> completion of the same CLR Task -> actual invocation of the previously registered continuation -> refusal at the retired stage before dereferencing freed state, with no resume and no repeated destroy; live after control passed directly with one resume and result 42; separated callback-data lifetimes (bridge retired registry + managed closure/antecedent) vs freed token/frames proven in the ordered scenario; callback/teardown races, ABA, forced GC and general concurrent safety uncredited, high confidence only for two controlled runs with one token per process; DT_TEXTREL confirmed non-blocking ACT metadata, portability not established); record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate unchanged; outgoing counters N=34/r=1/n=1/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 34 authorized and executed immediately after this write with narrow explicit manifest incl. status + plan/checkpoint refs + observation/do-report/compiler/bridge/host/fixtures/inspector/canonical IR+objects+descriptor+capability/samples/late-sequential-cancel-faultreg-after-race+regression evidence/scripts/logs/packets/receipts/accepted verdict+independence/retrospective (temporary executables, shared libraries, dotnet build caches, sensitivity/work duplicates, __pycache__/core/secrets excluded, reproducible sources/scripts/logs/IR/objects persist; status in commit = this snapshot; earlier accepted artifacts hash-checked only, not re-added; no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests) | step34/retrospective-step34.md (sha256 {RETRO}); step34/check-report-step34-accepted.md (sha256 {ACC})\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT closed step34 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} retro={RETRO}")
