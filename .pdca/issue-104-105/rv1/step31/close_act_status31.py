#!/usr/bin/env python3
"""Step 31 ACT closure (after retrospective pinned): fill ACT record +
Lessons learned + closure log event + record completed in ONE update.
Candidate unchanged; local autocommit immediately after this write by
commit_local31.py with a narrow explicit manifest (no post-commit edit)."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step31"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="2b7842d99d3b11150af07331fc7fc73db97de8f4"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
RETRO=sha(STEP+"/retrospective-step31.md")
RETRO_READY="72ca7e63da1686f8d920245b83d7015e90ae8685e3c91b3422731f42b8d9593d"
ACC=sha(STEP+"/check-report-step31-accepted.md")
OBS="d82fffcc539cd3c98f79cb77d073e8601bf343dde8450145afecc8052a3bf2d8"
assert SES.startswith("ses_"), SES
assert sha(STEP+"/host/Program.cs")=="042488811dc31d5d9499db5a8a614389f1d49cd46aee36a2317430900beb6c4a"
assert sha(STEP+"/observation-step31.md")==OBS
assert sha(STEP+"/retrospective-step31-ready.md")==RETRO_READY
assert sha(STEP+"/compiler/kolt_fault_native.py")=="0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0"
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
pre=sha(STATUS)
t=open(STATUS,encoding="utf-8").read()
assert "kind: Step 31 candidate freeze, READY receipt" not in t
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, old[:220]
    t=t.replace(old,new,cnt)
rep("ACT opened accepted, record OPEN pending retrospective; overlay pdca-dotnet)",
    "ACT closed accepted (completed; retrospective pinned); overlay pdca-dotnet)")
suf=f"Step 31 candidate FROZEN pending attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify 91/91 PASS; compat PASS))"
n=t.count(suf); assert n>=1, n
t=t.replace(suf, f"Step 31 candidate FROZEN pending attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify 91/91 PASS; compat PASS); CHECK accepted (ses_d4705134cffe50hk8cHQKwnrtW; 105-FAULT-1..3 met; DT_TEXTREL non-blocking); ACT closed accepted (completed; retrospective pinned))")
chk="шаг 32 не открыт и не выбран."
assert t.count(chk)>=1, t.count(chk)
t=t.replace(chk, chk+f" Ретроспектива шага 31 припинована дословно (retrospective-step31.md sha256 {RETRO}; сигнал: ретроспектива завершена) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно); далее авторизованный локальный автокоммит принятого шага 31 выполняется сразу после closure-записи узким манифестом (status, plan, observation/do-report, компилятор/мост/хост/fixture-completed/fixture-pending/fixture-fault/host/host-completed/host-fault/inspector исходники, образцы, canonical IR/objects/descriptor/capability, fault/after/regression свидетельства и скрипты, логи, пакеты/receipts, accepted verdict и независимость, retrospective ready+pinned — не status в одиночку; transient executables/shared libraries/caches/duplicates исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты шагов 1–30 только hash-checked; хеш коммита — в отчёте исполнителя, послекоммитная правка этого файла не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=31/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет.",1)
marker="### Step 31\n"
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
Outcome (шаг 31): ACCEPTED по независимому CHECK (ses_d4705134cffe50hk8cHQKwnrtW при n=1/3, первый CHECK; подтверждённых дефектов кандидата по критериям нет). Принят только сценарий ack→fault, не #105 целиком: 105-FAULT-1 met (4 fault-запуска exit 0; await вернул управление при pending, loop выполнил три независимые операции, после подтверждения yield тот же Task перешёл в Faulted, continuation напрямую вызвала native trampoline, та же frame возобновилась один раз), 105-FAULT-2 met (все 4 запуска: код 31031 связан с сохранённым InvalidOperationException fixture, один исход faultKind=2, trampoline вернулся штатно, Task.Result не читался, stderr пуст; success-контроли того же бинаря дали 42/35 faultKind=0; antecedent Faulted + конкретное исключение исключают отмену как источник наблюдаемого исхода, Canceled не проверялась), 105-FAULT-3 met (handle/token/обе frame связаны трассой: данные ошибки извлечены до единственного освобождения handle, child/parent уничтожены по одному на владельце loop после возврата trampoline, повторный вход frame не возобновил, обе retired-пробы отклонены; команды/версии/target/exit codes сохранены). Подтверждённое неблокирующее DT_TEXTREL (link exit 0) сохранено как ACT metadata: библиотека работает на проверенном target x86_64-pc-linux-gnu, переносимость на окружения, запрещающие TEXTREL, не установлена. Отмена, другие порядки fault, миграция на fault-пути, гонки, ABA, GC-стресс, метрики и смешанный прототип остаются открытыми требованиями #105 и не засчитаны; ранее принятые before/inline сохранены в артефактах шага 30, но не перепроверены на новом fault-бинарнике. Ретроспектива припинована дословно (step31/retrospective-step31.md, sha256 {RETRO}; сигнал: ретроспектива завершена) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 31 выполняется сразу после closure-записи узким манифестом, включающим этот status, plan-step31-boundary.md, boundary/freeze checkpoint логи, observation/do-report, компилятор, мост, хост, .kolt-образцы, fixture-completed/fixture-pending/fixture-fault/host/host-completed/host-fault/inspector исходники, canonical IR/objects/descriptor/capability, fault/after/fastcompleted/obtain/sensitivity/regression свидетельства, скрипты, логи, пакеты/receipts, accepted verdict, independence, retrospective ready+pinned — не status в одиночку; временные исполняемые файлы, shared-библиотеки, dotnet build-кэши (obj/bin/out, build/*-out), дубликаты sensitivity/work, __pycache__/core/секреты исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты шагов 1–30 только hash-check'ятся и повторно не добавляются как новые (хеш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=31/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет (refresh — на следующей границе по свежей аттестации).
""")
sec=sec[:i_act]+"\n#### ACT record\n"+outcome+sec[i_less:]
i_less=sec.index("\n#### Lessons learned\n")
i_rev=sec.index("\n#### Revision history\n", i_less)
lessons=(f"""
Ретроспектива: step31/retrospective-step31.md (дословный оригинал ses_d4705134cffe50hk8cHQKwnrtW — сессия CHECK в retrospective mode; пакет: retrospective-step31-ready.md sha256 {RETRO_READY}). Что сработало: (1) тест-дизайн — fixture переводила тот же Task в Faulted только после явного подтверждения yield; идентификаторы Task, token и frame связали возврат в loop, три операции при pending и единственный resume в одну трассу; для похожих проверок сохранять явные точки синхронизации и сквозные идентификаторы. (2) ABI — отделять исход операции от исхода прогона: и fault, и success завершили процесс с exit 0; различие показали поля нативного исхода, привязка к конкретному исключению и success-контроль на том же бинарнике; для следующих межъязыковых сценариев проверять исход на границе ABI, а код завершения процесса использовать отдельно. Что не сработало: (3) инструменты проверки — два первых прогона verifier дали 89/91 и 90/91: селектор попадал в объявления делегатов или обрезал тело callback; после исправления селектора — 91/91 без изменения кандидата; для подобных проверок выбирать определение метода по сигнатуре и явно диагностировать неверные границы тела. Категории: тест-дизайн/синхронизация, ABI-граница, инструменты проверки. Пределы: выводы ограничены порядком ack→fault; не распространяются на отмену, другие порядки, миграцию на fault-пути, гонки, ABA, GC-стресс или переносимость DT_TEXTREL; новых проверок не было. Сигнал: ретроспектива завершена.
""")
sec=sec[:i_less]+"\n#### Lessons learned\n"+lessons+sec[i_rev:]
cf_anchor="- .pdca/issue-104-105/rv1/step31/{retrospective-step31-ready.md, build_retro_packet31.py, make_ready31.py, make_ready31_transform.py, open_act_status31.py}"
assert cf_anchor in sec
i2=sec.index(cf_anchor); j2=sec.index("\n", i2)
add=(f"\n- .pdca/issue-104-105/rv1/step31/{{retrospective-step31.md, close_act_status31.py, commit_local31.py}} → припиненная дословно ретроспектива шага 31 (ses_d4705134cffe50hk8cHQKwnrtW; сигнал: ретроспектива завершена; sha256 {RETRO}) + closure-запись ACT + локальный автокоммит принятого шага 31 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)")
sec=sec[:j2]+add+sec[j2:]
gi=sec.index("#### Git state")
tail=sec[gi:]
old_tail="шаг 32 не открыт."
assert old_tail in tail
tail=tail.replace(old_tail, "шаг 32 не открыт. ACT closed accepted этой записью (completed+Lessons+closure одновременно); согласованный локальный автокоммит принятого шага 31 выполняется сразу после этой closure-записи узким манифестом (хеш — в отчёте исполнителя, послекоммитная правка этого файла не вносится); внешнего refresh в этом диспетче нет.",1)
sec=sec[:gi]+tail
t=head_sec+sec
row=f"{NOW} | ACT | r1 | n=1 | retrospective pinned verbatim (ses_d4705134cffe50hk8cHQKwnrtW; signal: ретроспектива завершена); Step 31 ACT CLOSED accepted fault scope only (105-FAULT-1..3 met at first CHECK n=1; only the ack->fault ordering accepted: same Task Pending->Faulted after proven yield acknowledgement, generated frame resumed exactly once, one terminal fault code 31031 bound to the fixture InvalidOperationException, no Task.Result access and no managed exception unwinding through the C ABI, process exit 0; success controls 42/35 faultKind=0 on same binary; cancellation/other fault orderings/migration on fault path/races/ABA/GC-stress uncredited; DT_TEXTREL confirmed non-blocking ACT metadata, portability not established); record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate unchanged; outgoing counters N=31/r=1/n=1/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 31 authorized and executed immediately after this write with narrow explicit manifest incl. status + plan/checkpoint refs + observation/do-report/compiler/bridge/host/fixtures/inspector/canonical IR+objects+descriptor+capability/samples/fault-after+regression evidence/scripts/logs/packets/receipts/accepted verdict+independence/retrospective (temporary executables, shared libraries, dotnet build caches, sensitivity/work duplicates, __pycache__/core/secrets excluded, reproducible sources/scripts/logs/IR/objects persist; status in commit = this snapshot; earlier accepted artifacts hash-checked only, not re-added; no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests) | step31/retrospective-step31.md (sha256 {RETRO}); step31/check-report-step31-accepted.md (sha256 {ACC})\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT closed step31 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} retro={RETRO}")
