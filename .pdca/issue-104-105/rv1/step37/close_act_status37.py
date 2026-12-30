#!/usr/bin/env python3
"""Step 37 ACT closure (after retrospective pinned): fill ACT record +
Lessons learned + closure log event + record completed in ONE update.
Candidate unchanged; local autocommit immediately after this write by
commit_local37.py with a narrow explicit manifest (no post-commit edit)."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step37"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="5a43431cae97dc75780af9811b8f491644aee68b"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
RETRO=sha(STEP+"/retrospective-step37.md")
RETRO_READY="1b7fc66884a4c516c0f677b80dab0653c09865773394d2931f19feccc37ef666"
ACC=sha(STEP+"/check-report-step37-accepted.md")
OBS="eee86eea580b9b5dd3b9982bede0d541026dacc489d59636492f4c38ee1a7b40"
assert SES.startswith("ses_"), SES
assert ACC=="44b87f713d52ac538bd75cc4bcfa0ea40ad16819d3303478ef9bd4b6c768cf78", ACC
assert RETRO=="26bf9706fe37c0c518566195aa49f658f1cba4dfbc9c312390a74b580b0a0e17", RETRO
assert sha(STEP+"/host/Program.cs")=="00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0"
assert sha(STEP+"/bridge/bridge.c")=="b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490"
assert sha(STEP+"/observation-step37.md")==OBS
assert sha(STEP+"/retrospective-step37-ready.md")==RETRO_READY
assert sha(STEP+"/compiler/kolt_multi_native.py")=="7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d"
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
pre=sha(STATUS)
assert pre=="832d68a9bdcd75aefd534d946048a5eccefca573ec9209f8e7c038bbc1dc9a77", pre
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, old[:220]
    t=t.replace(old,new,cnt)
rep("ACT opened accepted, record OPEN pending retrospective; overlay pdca-dotnet)",
    "ACT closed accepted (completed; retrospective pinned); overlay pdca-dotnet)")
marker="### Step 37\n"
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
Outcome (шаг 37): ACCEPTED по независимому CHECK (ses_d46a96409ffeoEcH3hLhISJesn при n=1/3, без evidence rounds и corrective attempts). Принят только multi-complete срез, не #105 целиком: 105-MULTI-COMPLETE-1 met (в каждом прогоне две разные Task<int> оставались pending на общем адаптере после обоих подтверждений yield, пока владелец цикла выполнил три dispatch; на двух разных OS-потоках обе доставки вошли в свои frame и получили ownership до первого извлечения результата и возврата из trampoline — последовательная доставка исключена), 105-MULTI-COMPLETE-2 met (каждая Task связана со своим token, frame, claim и resume; каждая извлекла своё значение 111/222 и вернула свой результат — 118/1122 при seed 7 и 111/1115 при seed 0; у каждой один claim и один resume, повторные вызовы вернули прежний результат без второго resume), 105-MULTI-COMPLETE-3 met (каждый rooted handle освобождён после своего последнего извлечения, итого два освобождения и ноль живых корней; после возврата обеих доставок владелец цикла уничтожил четыре frame ровно по одному разу; cleanup первой операции не изменил наблюдаемое состояние второй; оба token release дали 1/0 при повторе, все четыре обращения с retired token получили отказ; команды/версии/target/exit codes сохранены). Прямой путь CLR continuation → C ABI trampoline подтверждён; ожидания стенда управляют перекрытием и наблюдением, а не доставляют результат; loop-affine операции остались на владельце цикла. Блокирующих дефектов в срезе нет; верификатор 316/316, совместимость с HEAD и task-start baseline exit 0, изменения ограничены .pdca/. Предел доказательства — высокая уверенность для двух наблюдённых управляемых прогонов успешных завершений; одновременное исполнение внутренних CAS за Task-источники не заявляется (решения сериализует bridge mutex, resume-сегменты — детерминированный in-frame hold), общая потокобезопасность реестра, ABA, перекрытие при forced GC, миграция по TIDs, замеры и смешанный синхронный прототип не засчитываются; ранее принятые own/gc/late/race/cancel/fault пути сохранены и перепроверены регрессиями на том же libmultiawait.so. Ретроспектива припинована дословно (step37/retrospective-step37.md, sha256 {RETRO}; сигнал: ретроспектива шага 37 завершена) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 37 выполняется сразу после closure-записи узким манифестом, включающим этот status, plan-step37-boundary.md, boundary/freeze checkpoint логи, observation/do-report, компилятор, мост, хост, .kolt-образцы, fixture-completed/fixture-pending/fixture-fault/fixture-cancel/fixture-race/fixture-multi/host/host-completed/host-fault/host-cancel/host-race/host-multi/inspector исходники, canonical IR/objects/descriptor/capability, multi/own/gc/late/sequential-cancel/faultreg/after/race/fastcompleted/obtain/sensitivity/regression свидетельства, скрипты, логи, пакеты/receipts, accepted verdict, independence, retrospective ready+pinned — не status в одиночку; временные исполняемые файлы, shared-библиотеки, dotnet build-кэши (obj/bin/out, build/*-out), дубликаты sensitivity/work, __pycache__/core/секреты исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты шагов 1–36 только hash-check'ятся и повторно не добавляются как новые (хеш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=37/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет.
""")
sec=sec[:i_act]+"\n#### ACT record\n"+outcome+sec[i_less:]
i_less=sec.index("\n#### Lessons learned\n")
i_rev=sec.index("\n#### Revision history\n", i_less)
lessons=(f"""
Ретроспектива: step37/retrospective-step37.md (дословный оригинал ses_d46a96409ffeoEcH3hLhISJesn — сессия CHECK в retrospective mode; пакет: retrospective-step37-ready.md sha256 {RETRO_READY}). Что сработало: компилятор и мост остались неизменными относительно шага 36, новый стенд изолировал вопрос о двух одновременно живых операциях; управляемые барьеры позволили наблюдать вход обеих доставок в свои frame до первого извлечения результата; разные входы и значения Task сделали перестановку результатов заметной, а снимок второй операции после освобождения первой показал, что её наблюдаемое состояние сохранилось (logs/run-multi-seed{{7,0}}.log, check-report-step37-accepted.md). Что не сработало: первый запуск не дошёл до кандидата — каталог для перенаправления вывода ещё не существовал; неоднозначные маркеры потребовали правок в предикате и верификаторе; первый проход верификатора дал 314/316, после сохранения исходного лога и исправления поиска итог составил 316/316 без изменения кандидата (observation-step37.md §5, logs/first-failed/verify-step37-firstpass.log, logs/verify-step37.log). Уроки: (1) конкурентные сценарии — заранее определить пару событий, порядок которых исключает последовательную доставку, связывать их идентификаторами операций и выбирать входы так, чтобы перепутанные результаты были заметны; разные TID сами по себе перекрытия не доказывают; (2) проверка трасс — сопоставлять точный тип события, режим и идентификатор операции вместо глобального поиска по префиксу, перед формальным прогоном проверять предикат на уже имеющихся трассах соседних режимов; (3) сохранение свидетельств — создавать каталог логов до перенаправления и сохранять первый результат независимо от его кода выхода, отделять сбой запуска или верификатора от дефекта кандидата. Категории: конкурентные сценарии, проверка трасс, сохранение свидетельств. Пределы: наблюдения относятся к двум управляемым прогонам успешных завершений; не устанавливают общую потокобезопасность, ABA-безопасность, перекрытие при forced GC или переносимость за пределами проверенной среды; новых проверок не проводилось. Сигнал: ретроспектива шага 37 завершена.
""")
sec=sec[:i_less]+"\n#### Lessons learned\n"+lessons+sec[i_rev:]
cf_anchor="- .pdca/issue-104-105/rv1/step37/{retrospective-step37-ready.md, build_retro_packet37.py, adapt_retro37.py, open_act_status37.py}"
assert cf_anchor in sec
i2=sec.index(cf_anchor); j2=sec.index("\n", i2)
add=(f"\n- .pdca/issue-104-105/rv1/step37/{{retrospective-step37.md, close_act_status37.py, commit_local37.py, adapt_close37.py}} → припиненная дословно ретроспектива шага 37 (ses_d46a96409ffeoEcH3hLhISJesn; сигнал: ретроспектива шага 37 завершена; sha256 {RETRO}) + closure-запись ACT + локальный автокоммит принятого шага 37 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)")
sec=sec[:j2]+add+sec[j2:]
gi=sec.index("#### Git state")
tail=sec[gi:]
old_tail="шаг 38 не открыт и не выбран."
assert old_tail in tail
tail=tail.replace(old_tail, "шаг 38 не открыт. ACT closed accepted этой записью (completed+Lessons+closure одновременно); согласованный локальный автокоммит принятого шага 37 выполняется сразу после этой closure-записи узким манифестом (хеш — в отчёте исполнителя, послекоммитная правка этого файла не вносится); внешнего refresh в этом диспетче нет.",1)
sec=sec[:gi]+tail
t=head_sec+sec
row=f"{NOW} | ACT | r1 | n=1 | retrospective pinned verbatim (ses_d46a96409ffeoEcH3hLhISJesn; signal: ретроспектива шага 37 завершена); Step 37 ACT CLOSED accepted multi-complete scope only (105-MULTI-COMPLETE-1..3 met at n=1; only two simultaneously live operations on one shared adapter with genuinely overlapping successful deliveries on distinct OS threads accepted — both yielded+acked before any gate, second ownership acquire and second in-frame entry strictly before first extract/return, protected-section serialization by deterministic in-frame hold and bridge mutex with no simultaneous internal-CAS claim; each operation only its own result (seed7 118/1122, seed0 111/1115), exactly one claim/resume and exactly-once cleanup per operation, op2 state unchanged after op1 cleanup, retired probes refused, loop-affine work on owner; general registry safety, ABA, forced-GC overlap, TID-migration proof and measurements uncredited, high confidence only for the two observed runs on the tested configuration; frozen candidate unchanged); record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate unchanged; outgoing counters N=37/r=1/n=1/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 37 authorized and executed immediately after this write with narrow explicit manifest incl. status + plan/checkpoint refs + observation/do-report/compiler/bridge/host/fixtures incl. fixture-multi/hosts incl. host-multi/inspector/canonical IR+objects+descriptor+capability/samples/multi-own-gc-late-sequential-cancel-faultreg-after-race+regression evidence/scripts/logs/packets/receipts/accepted verdict+independence/retrospective (temporary executables, shared libraries, dotnet build caches, sensitivity/work duplicates, __pycache__/core/secrets excluded, reproducible sources/scripts/logs/IR/objects persist; status in commit = this snapshot; earlier accepted artifacts hash-checked only, not re-added; no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests) | step37/retrospective-step37.md (sha256 {RETRO}); step37/check-report-step37-accepted.md (sha256 {ACC})\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT closed step37 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} retro={RETRO}")
