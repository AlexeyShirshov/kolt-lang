#!/usr/bin/env python3
"""Step 32 ACT closure (after retrospective pinned): fill ACT record +
Lessons learned + closure log event + record completed in ONE update.
Candidate unchanged; local autocommit immediately after this write by
commit_local32.py with a narrow explicit manifest (no post-commit edit)."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step32"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="531a2aa4e2dee710e9e758b7106fb40aabcd8e94"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
RETRO=sha(STEP+"/retrospective-step32.md")
RETRO_READY="98e02225884c6358951f96e0e9e3712f5116f223476270490c244510cf475c59"
ACC=sha(STEP+"/check-report-step32-accepted.md")
OBS="fce278d48691f1b9d28662a9b1121c1ab112e18a7eacba185e03e7388aa87e8c"
assert SES.startswith("ses_"), SES
assert ACC=="f7068e607a0ca6ee0e2c9b3a5a9a12a01e9f6d26294668a30a2a2700ba378437", ACC
assert sha(STEP+"/host/Program.cs")=="057431c84a4a9185304793270f59ff6d8e1bc67ee36c3f9942dfbd2e28c12ca9"
assert sha(STEP+"/observation-step32.md")==OBS
assert sha(STEP+"/retrospective-step32-ready.md")==RETRO_READY
assert sha(STEP+"/compiler/kolt_cancel_native.py")=="0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232"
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
suf=f"Step 32 candidate FROZEN pending attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify 132/132 PASS; compat PASS))"
n=t.count(suf); assert n>=1, n
t=t.replace(suf, f"Step 32 candidate FROZEN pending attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify 132/132 PASS; compat PASS); CHECK accepted (ses_d46f5bdcaffee1LYJfloBhs0wq; 105-CANCEL-1..3 met; DT_TEXTREL non-blocking); ACT closed accepted (completed; retrospective pinned))")
chk="шаг 33 не открыт и не выбран."
assert t.count(chk)>=1, t.count(chk)
t=t.replace(chk, chk+f" Ретроспектива шага 32 припинована дословно (retrospective-step32.md sha256 {RETRO}; сигнал: ретроспектива завершена) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно); далее авторизованный локальный автокоммит принятого шага 32 выполняется сразу после closure-записи узким манифестом (status, plan, observation/do-report, компилятор/мост/хост/fixture-completed/fixture-pending/fixture-fault/fixture-cancel/host/host-completed/host-fault/host-cancel/inspector исходники, образцы, canonical IR/objects/descriptor/capability, cancel/faultreg/after/regression свидетельства и скрипты, логи, пакеты/receipts, accepted verdict и независимость, retrospective ready+pinned — не status в одиночку; transient executables/shared libraries/caches/duplicates исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты шагов 1–31 только hash-checked; хеш коммита — в отчёте исполнителя, послекоммитная правка этого файла не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=32/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет.",1)
marker="### Step 32\n"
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
Outcome (шаг 32): ACCEPTED по независимому CHECK (ses_d46f5bdcaffee1LYJfloBhs0wq при n=1/3, первый CHECK; подтверждённых дефектов кандидата по критериям нет). Принят только сценарий ack→cancel, не #105 целиком: 105-CANCEL-1 met (4 cancel-запуска exit 0; await вернул управление при pending, loop выполнил три независимые операции до запроса отмены, после подтверждения yield тот же Task перешёл в Canceled, continuation напрямую вызвала native trampoline, та же frame возобновилась один раз), 105-CANCEL-2 met (все 4 запуска: один терминальный исход kind=3/code=32031 через native ABI, trampoline вернулся штатно, Task.Result не читался, stderr пуст; на той же native-библиотеке fault дал kind=2/code=31031, success — kind=0 и значения 42/35; отмена различима от fault и success), 105-CANCEL-3 met (до запроса отмены освобождений не было; handle освобождён ровно один раз после чтения терминального Canceled; обе frame уничтожены по одному на владельце loop после возврата trampoline, затем token освобождён один раз; повторный resume и обе retired-пробы отклонены; команды/версии/target/exit codes сохранены). Подтверждённое неблокирующее DT_TEXTREL (link exit 0) сохранено как ACT metadata: библиотека работает на проверенном target x86_64-pc-linux-gnu, переносимость на окружения, запрещающие TEXTREL, не установлена. Миграция при отмене, другие порядки, гонки (completion/cancellation/release/destroy), поздние callback, ABA, GC-стресс, метрики и смешанный прототип остаются открытыми требованиями #105 и не засчитаны; ранее принятые fault/handoff пути сохранены и перепроверены регрессиями на том же lib. Ретроспектива припинована дословно (step32/retrospective-step32.md, sha256 {RETRO}; сигнал: ретроспектива завершена) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 32 выполняется сразу после closure-записи узким манифестом, включающим этот status, plan-step32-boundary.md, boundary/freeze checkpoint логи, observation/do-report, компилятор, мост, хост, .kolt-образцы, fixture-completed/fixture-pending/fixture-fault/fixture-cancel/host/host-completed/host-fault/host-cancel/inspector исходники, canonical IR/objects/descriptor/capability, cancel/faultreg/after/fastcompleted/obtain/sensitivity/regression свидетельства, скрипты, логи, пакеты/receipts, accepted verdict, independence, retrospective ready+pinned — не status в одиночку; временные исполняемые файлы, shared-библиотеки, dotnet build-кэши (obj/bin/out, build/*-out), дубликаты sensitivity/work, __pycache__/core/секреты исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты шагов 1–31 только hash-check'ятся и повторно не добавляются как новые (хеш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=32/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет (refresh — на следующей границе по свежей аттестации).
""")
sec=sec[:i_act]+"\n#### ACT record\n"+outcome+sec[i_less:]
i_less=sec.index("\n#### Lessons learned\n")
i_rev=sec.index("\n#### Revision history\n", i_less)
lessons=(f"""
Ретроспектива: step32/retrospective-step32.md (дословный оригинал ses_d46f5bdcaffee1LYJfloBhs0wq — сессия CHECK в retrospective mode; пакет: retrospective-step32-ready.md sha256 {RETRO_READY}). Что сработало: один управляемый порядок событий позволил отличить запрос отмены от её доставки: loop продолжал работу при pending Task, после подтверждённого yield тот же Task перешёл в Canceled, а та же frame возобновилась один раз; трасса связала чтение терминального состояния с последующим освобождением handle; контроли success и fault на той же native-библиотеке показали, что отмена не маскируется под значение или ошибку. Что не сработало: первый проход verifier завершился с 131/132 — он ожидал снимок собственного запуска до того, как тот был сохранён; после сохранения снимка повторная проверка неизменного кандидата дала 132/132. Уроки: (1) асинхронный ABI — раздельно отмечать запрос, терминальное состояние, доставку и освобождение ресурсов, связывая их идентификаторами Task, token и frame, сохранять контроли на общей native-библиотеке; (2) сбор свидетельств — записывать вывод и exit code каждого прохода вне verifier и проверять сохранность записи после её создания, чтобы сбой упаковки не выглядел как сбой кандидата. Категории: асинхронный ABI, сбор свидетельств. Пределы: четыре прогона повторили один порядок «подтверждённый yield → отмена»; не доказывают миграцию при отмене, безопасность гонок, поздних callback, ABA или GC-стресса, а также переносимость библиотеки в среды, запрещающие DT_TEXTREL; новых проверок не было. Сигнал: ретроспектива завершена.
""")
sec=sec[:i_less]+"\n#### Lessons learned\n"+lessons+sec[i_rev:]
cf_anchor="- .pdca/issue-104-105/rv1/step32/{retrospective-step32-ready.md, build_retro_packet32.py, make_retro32_transform.py, make_ready32.py, make_ready32_transform.py, open_act_status32.py}"
assert cf_anchor in sec
i2=sec.index(cf_anchor); j2=sec.index("\n", i2)
add=(f"\n- .pdca/issue-104-105/rv1/step32/{{retrospective-step32.md, close_act_status32.py, commit_local32.py}} → припиненная дословно ретроспектива шага 32 (ses_d46f5bdcaffee1LYJfloBhs0wq; сигнал: ретроспектива завершена; sha256 {RETRO}) + closure-запись ACT + локальный автокоммит принятого шага 32 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)")
sec=sec[:j2]+add+sec[j2:]
gi=sec.index("#### Git state")
tail=sec[gi:]
old_tail="шаг 33 не открыт."
assert old_tail in tail
tail=tail.replace(old_tail, "шаг 33 не открыт. ACT closed accepted этой записью (completed+Lessons+closure одновременно); согласованный локальный автокоммит принятого шага 32 выполняется сразу после этой closure-записи узким манифестом (хеш — в отчёте исполнителя, послекоммитная правка этого файла не вносится); внешнего refresh в этом диспетче нет.",1)
sec=sec[:gi]+tail
t=head_sec+sec
row=f"{NOW} | ACT | r1 | n=1 | retrospective pinned verbatim (ses_d46f5bdcaffee1LYJfloBhs0wq; signal: ретроспектива завершена); Step 32 ACT CLOSED accepted cancellation scope only (105-CANCEL-1..3 met at first CHECK n=1; only the ack->cancel ordering accepted: same Task Pending->Canceled after proven yield acknowledgement with the cancellation request alone not credited, generated frame resumed exactly once, one terminal canceled outcome kind=3/code=32031 distinct from fault kind=2/code=31031 and success kind=0, no Task.Result access and no managed exception unwinding through the C ABI, process exit 0; fault regression and success controls on the same library; migration-under-cancellation/other orderings/races/late callbacks/ABA/GC-stress uncredited; DT_TEXTREL confirmed non-blocking ACT metadata, portability not established); record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate unchanged; outgoing counters N=32/r=1/n=1/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 32 authorized and executed immediately after this write with narrow explicit manifest incl. status + plan/checkpoint refs + observation/do-report/compiler/bridge/host/fixtures/inspector/canonical IR+objects+descriptor+capability/samples/cancel-faultreg-after+regression evidence/scripts/logs/packets/receipts/accepted verdict+independence/retrospective (temporary executables, shared libraries, dotnet build caches, sensitivity/work duplicates, __pycache__/core/secrets excluded, reproducible sources/scripts/logs/IR/objects persist; status in commit = this snapshot; earlier accepted artifacts hash-checked only, not re-added; no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests) | step32/retrospective-step32.md (sha256 {RETRO}); step32/check-report-step32-accepted.md (sha256 {ACC})\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT closed step32 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} retro={RETRO}")
