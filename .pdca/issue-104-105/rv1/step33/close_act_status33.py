#!/usr/bin/env python3
"""Step 33 ACT closure (after retrospective pinned): fill ACT record +
Lessons learned + closure log event + record completed in ONE update.
Candidate unchanged; local autocommit immediately after this write by
commit_local33.py with a narrow explicit manifest (no post-commit edit)."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step33"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="fd42fd405389a8f172eee8d33a83ee6b0423d242"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
RETRO=sha(STEP+"/retrospective-step33.md")
RETRO_READY="fa7d2fe52beebfd4afbf5c3ccf03b2a74ff0eb6222c406eeb56079b8e27693bf"
ACC=sha(STEP+"/check-report-step33-accepted.md")
OBS="ff30909513389df870f85c2eb20460f6da7cf726b99b93c4e63148d896c53f83"
assert SES.startswith("ses_"), SES
assert ACC=="683661456db1d743cecbe13df59358771b8763f7d23f86e6bdd90bc9ecac30ef", ACC
assert sha(STEP+"/host/Program.cs")=="750640f61915b296b0318524321fee406a5e3e8cd26ee7731ec443a51a644873"
assert sha(STEP+"/observation-step33.md")==OBS
assert sha(STEP+"/retrospective-step33-ready.md")==RETRO_READY
assert sha(STEP+"/compiler/kolt_race_native.py")=="0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232"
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
chk="шаг 34 не открыт и не выбран."
assert t.count(chk)>=1, t.count(chk)
t=t.replace(chk, chk+f" Ретроспектива шага 33 припинована дословно (retrospective-step33.md sha256 {RETRO}; сигнал: ретроспектива готова к сохранению в Lessons learned) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно); далее авторизованный локальный автокоммит принятого шага 33 выполняется сразу после closure-записи узким манифестом (status, plan, observation/do-report, компилятор/мост/хост/fixture-completed/fixture-pending/fixture-fault/fixture-cancel/fixture-race/host/host-completed/host-fault/host-cancel/host-race/inspector исходники, образцы, canonical IR/objects/descriptor/capability, race/sequential-cancel/faultreg/after/regression свидетельства и скрипты, логи, пакеты/receipts, accepted verdict и независимость, retrospective ready+pinned — не status в одиночку; transient executables/shared libraries/caches/duplicates исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты шагов 1–32 только hash-checked; хеш коммита — в отчёте исполнителя, послекоммитная правка этого файла не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=33/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет.",1)
marker="### Step 33\n"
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
Outcome (шаг 33): ACCEPTED по независимому CHECK (ses_d46e732dcffe6Nw4LU9hHIrxvM при n=1/3, первый CHECK; подтверждённых дефектов кандидата по критериям нет). Принят только срез гонки success/cancellation одного Task после подтверждённого yield, не #105 целиком: 105-CANCEL-RACE-1 met (во всех четырёх race-прогонах после подтверждённого yield обе попытки вошли на разных OS-потоках, пока тот же Task был WaitingForActivation; гейт победителя зависел от входа проигравшего до терминального перехода — success-режим: отмена уже внутри callback Cancel(), cancel-режим: success-попытка уже вошла в свой метод; победитель true, проигравший false, статус не изменился; последовательный второй вызов после завершения Task исключён), 105-CANCEL-RACE-2 met (в каждом прогоне CLR continuation передал тот же opaque token напрямую в C ABI trampoline: один claim, один resume той же frame, один терминальный исход; success 42/35; cancellation kind=3/code=32031 без извлечения результата или fault; повторный trampoline не возобновил frame; три диспетчеризации на loop owner при pending Task, тестовые ожидания resume не доставляли; один cmpxchg до и после lowering), 105-CANCEL-RACE-3 met (единственный release Task handle следует за извлечением исхода; после возврата trampoline loop owner уничтожил child и parent по одному разу и освободил token; обе retired-пробы отклонены; все четыре RaceHost-прогона exit 0, argv/версии/target x86_64-pc-linux-gnu/LLVM 14.0.0/.NET 10.0.401/GCC 11.4.0 сохранены). Перекрытие интервалов попыток доказано; одновременное внутреннее исполнение CAS в TaskCompletionSource явно НЕ заявляется. Подтверждённое неблокирующее DT_TEXTREL (link exit 0) сохранено как ACT metadata: библиотека работает на проверенном target x86_64-pc-linux-gnu, переносимость на окружения, запрещающие TEXTREL, не установлена. Гонки с cancellation/release/destroy, ABA, GC-стресс, метрики и смешанный прототип остаются открытыми требованиями #105 и не засчитаны; миграционный зачёт шага 29 на гонку не переносится; ранее принятые последовательная отмена/fault/handoff пути сохранены и перепроверены регрессиями на том же lib. Ретроспектива припинована дословно (step33/retrospective-step33.md, sha256 {RETRO}; сигнал: ретроспектива готова к сохранению в Lessons learned) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 33 выполняется сразу после closure-записи узким манифестом, включающим этот status, plan-step33-boundary.md, boundary/freeze checkpoint логи, observation/do-report, компилятор, мост, хост, .kolt-образцы, fixture-completed/fixture-pending/fixture-fault/fixture-cancel/fixture-race/host/host-completed/host-fault/host-cancel/host-race/inspector исходники, canonical IR/objects/descriptor/capability, race/sequential-cancel/faultreg/after/fastcompleted/obtain/sensitivity/regression свидетельства, скрипты, логи, пакеты/receipts, accepted verdict, independence, retrospective ready+pinned — не status в одиночку; временные исполняемые файлы, shared-библиотеки, dotnet build-кэши (obj/bin/out, build/*-out), дубликаты sensitivity/work, __pycache__/core/секреты исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты шагов 1–32 только hash-check'ятся и повторно не добавляются как новые (хеш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=33/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет (refresh — на следующей границе по свежей аттестации).
""")
sec=sec[:i_act]+"\n#### ACT record\n"+outcome+sec[i_less:]
i_less=sec.index("\n#### Lessons learned\n")
i_rev=sec.index("\n#### Revision history\n", i_less)
lessons=(f"""
Ретроспектива: step33/retrospective-step33.md (дословный оригинал ses_d46e732dcffe6Nw4LU9hHIrxvM — сессия CHECK в retrospective mode; пакет: retrospective-step33-ready.md sha256 {RETRO_READY}). Что сработало: гейты внутри проигрывающей попытки позволили воспроизводимо получить обоих победителей без изменения компилятора или моста; трассы связали подтверждённый yield, две попытки на разных OS-потоках и ровно одно возобновление той же корутины; последовательные контроли сохранили ценность как регрессии, но не получили зачёт как гонка. Что не сработало: первый проход verifier дал 166/167, проверяя наличие снимка собственного прогона до сохранения снимка; повторная проверка без изменения кандидата дала 167/167; до прогона также падали текстовые адаптеры runner/verifier из-за хрупких якорей замены. Уроки: (1) конкурентные тесты — заранее определить, какой интервал должен перекрываться, связать разрешение терминального перехода с наблюдаемым входом второго участника и проследить исход по идентификатору операции; одних разных TID и конечных кодов недостаточно; (2) сбор свидетельств — сохранять сырой отчёт и код выхода до проверки полноты пакета, а при переносе проверок между шагами проверять якоря адаптации отдельно, чтобы сбой подготовки не выглядел как сбой кандидата. Категории: конкурентные тесты, сбор свидетельств. Пределы: выводы относятся к четырём управляемым прогонам, а не к одновременному исполнению внутренних CAS, гонкам с уничтожением, поздним callback, ABA или forced GC; переносимость при запрете DT_TEXTREL не установлена; новых проверок не было. Сигнал: ретроспектива готова к сохранению в Lessons learned.
""")
sec=sec[:i_less]+"\n#### Lessons learned\n"+lessons+sec[i_rev:]
cf_anchor="- .pdca/issue-104-105/rv1/step33/{retrospective-step33-ready.md, build_retro_packet33.py, make_ready33.py, open_act_status33.py}"
assert cf_anchor in sec
i2=sec.index(cf_anchor); j2=sec.index("\n", i2)
add=(f"\n- .pdca/issue-104-105/rv1/step33/{{retrospective-step33.md, close_act_status33.py, commit_local33.py}} → припиненная дословно ретроспектива шага 33 (ses_d46e732dcffe6Nw4LU9hHIrxvM; сигнал: ретроспектива готова к сохранению в Lessons learned; sha256 {RETRO}) + closure-запись ACT + локальный автокоммит принятого шага 33 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)")
sec=sec[:j2]+add+sec[j2:]
gi=sec.index("#### Git state")
tail=sec[gi:]
old_tail="шаг 34 не открыт."
assert old_tail in tail
tail=tail.replace(old_tail, "шаг 34 не открыт. ACT closed accepted этой записью (completed+Lessons+closure одновременно); согласованный локальный автокоммит принятого шага 33 выполняется сразу после этой closure-записи узким манифестом (хеш — в отчёте исполнителя, послекоммитная правка этого файла не вносится); внешнего refresh в этом диспетче нет.",1)
sec=sec[:gi]+tail
t=head_sec+sec
row=f"{NOW} | ACT | r1 | n=1 | retrospective pinned verbatim (ses_d46e732dcffe6Nw4LU9hHIrxvM; signal: ретроспектива готова к сохранению в Lessons learned); Step 33 ACT CLOSED accepted race scope only (105-CANCEL-RACE-1..3 met at first CHECK n=1; only the controlled success/cancellation race after confirmed yield accepted: distinct OS-thread attempts entered while the same Task was pending, winner gate dependent on loser entry before the terminal transition, exactly one TrySet won, same generated frame resumed exactly once after the single synchronized claim, one terminal outcome per run — success seed+35 (42/35) or pure canceled kind=3/code=32031 distinct from fault, no second outcome/re-entry/lost wakeup, resources valid to last use with exactly-once cleanup in the tested scenarios; overlapping attempt intervals proven, simultaneous internal TaskCompletionSource CAS explicitly NOT claimed; cancellation/release/destroy races/ABA/GC-stress/metrics/mixed prototype and Step-29 migration transfer uncredited; DT_TEXTREL confirmed non-blocking ACT metadata, portability not established); record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate unchanged; outgoing counters N=33/r=1/n=1/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 33 authorized and executed immediately after this write with narrow explicit manifest incl. status + plan/checkpoint refs + observation/do-report/compiler/bridge/host/fixtures/inspector/canonical IR+objects+descriptor+capability/samples/race-sequential-cancel-faultreg-after+regression evidence/scripts/logs/packets/receipts/accepted verdict+independence/retrospective (temporary executables, shared libraries, dotnet build caches, sensitivity/work duplicates, __pycache__/core/secrets excluded, reproducible sources/scripts/logs/IR/objects persist; status in commit = this snapshot; earlier accepted artifacts hash-checked only, not re-added; no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests) | step33/retrospective-step33.md (sha256 {RETRO}); step33/check-report-step33-accepted.md (sha256 {ACC})\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT closed step33 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} retro={RETRO}")
