#!/usr/bin/env python3
"""Close accepted ACT for Step 26 in ONE status update: ACT record +
Lessons learned (exact retrospective ref) + closure progress event +
record completed. Retrospective pinned verbatim before this write.
Only the Task-only slice accepted; #105 whole NOT accepted, campaign
NOT done. Frozen candidate unchanged. No Step 27 opening/external refresh."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step26"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="7a4a4e7d7781d844e944b8531c0712dd60fb920cb677f4ae76dd9820feeaa2c0", sha(STATUS)
assert sha(STEP+"/observation-step26.md")=="688520dcc326dd60542f78cbcef317417668edd344105863bcb4e2c01cdd2bf6"
assert sha(STEP+"/compiler/kolt_task_native.py")=="0ed87be4c6bfaa38f8ff86b200965422d1c2620bcd70016763f2232a5b164537"
retro=sha(STEP+"/retrospective-step26.md"); acc=sha(STEP+"/check-report-step26-accepted.md"); pkt=sha(STEP+"/retrospective-step26-ready.md")
assert retro=="c0b70cb090655ae384809a3ab1ab7b8f2fbb2a4922f6eb74a86c5375043140a4", retro
assert acc=="6e42b8dc87b5cba7cd78ca8f8581ff3cda91591db25c2a60ebdb3f095f6aa831", acc
assert "Ретроспектива завершена" in open(STEP+"/retrospective-step26.md",encoding="utf-8").read()
t=open(STATUS,encoding="utf-8").read()
i=t.index("26 → basis:")
j=t.index("→ evidence: .pdca/issue-104-105/rv1/step26/", i)
seg=t[i:j]
old_v="→ verdict: pending "
assert old_v in seg
seg=seg.replace(old_v,"→ verdict: accepted (recheck CHECK ses_d4765c474ffeXUR43BqCyf2DrD at N=26/r=1/n=1/3; 105-TASK-ONLY-1..3 met on unchanged candidate; first CHECK not accepted evidence-only, round 1 lifecycle binding closed the sole gap) ",1)
t=t[:i]+seg+t[j:]
li=t.index("Current step: 26 (opened"); lj=t.index("\n",li); line=t[li:lj]
assert line.rstrip().endswith(")")
line=line.rstrip()[:-1]+"; Step 26 closed N=26/r=1/n=1/3 (ACT completed); accepted Task-only slice only, #105 whole not accepted, campaign not done)"
t=t[:li]+line+t[lj:]
si=t.index("### Step 26\n"); ei=t.index("## Campaign outcome",si); sec=t[si:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
srep("- phase: `ACT` · record: `open` · outcome: `accepted`","- phase: `ACT` · record: `completed` · outcome: `accepted`")
ai=sec.index("#### ACT record\n")+len("#### ACT record\n")
aj=sec.index("#### Lessons learned",ai)
sec=sec[:ai]+f"""
Outcome (шаг 26): ACCEPTED по независимому recheck CHECK (ses_d4765c474ffeXUR43BqCyf2DrD при n=1/3; первый CHECK r1 not accepted evidence-only по 105-TASK-ONLY-3/clr-root-lifecycle, раунд 1 закрыл пробел на неизменённом кандидате без расхода попытки и без правок). Принят только Task-only срез шага 26, не #105 целиком: 105-TASK-ONLY-1 met (фактический .kolt → сгенерированный LLVM IR → native объект/библиотека; opt/llc/линковка exit 0; метаданные подтвердили точную Reader.ReadAsync(): Task<int>; вариант с вызовом дал 1 вызов fixture, контрольный без вызова — 0), 105-TASK-ONLY-2 met (во всех трёх запусках generated-функция вернулась обычным call/ret, пока тот же Task был Pending, до открытия gate; в проверенном пути нет suspension/ожидания/polling/регистрации continuation), 105-TASK-ONLY-3 met (независимое наблюдение на замороженной сборке связывает opaque ID с GCHandleType.Normal именно для Task из ReadAsync(); первый release удаляет запись и вызывает Free() до успешного возврата, повторный выходит до Free(); все три трассы: один release, затем 0 и Missing; рецепт и ограничения задокументированы). Пределы принятого (по CHECK): GC-выживание само по себе не доказывает корень адаптера, Missing не доказывает освобождение — пробел закрыло сочетание привязанного наблюдения с трассами; низкоуровневой CLR-трассы нет; конкурентный release и общие GC-гарантии не проверялись; результат 35 прочитал managed-наблюдатель, не native await; await, suspension inference вызывающего, direct CLR completion, оба порядка handoff, миграция той же корутины A→B, гонки и смешанный синхронный прототип остаются открытыми требованиями #105 и не засчитаны; дефект реализации не подтверждён. Ретроспектива припинована дословно (step26/retrospective-step26.md, sha256 {retro}; сигнал: Ретроспектива завершена) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 26 выполняется сразу после closure-записи узким манифестом, включающим этот status, plan-step26-boundary.md, boundary/freeze/round1 checkpoint логи, observation/do-report, компилятор, мост, .kolt-образцы, fixture-pending/host/inspector исходники, canonical IR/objects/hosts/descriptor, скрипты, логи свидетельств (включая round1 binding/scout), пакеты/receipts, отчёты CHECK r1+accepted, независимость и retrospective — не status в одиночку; временные исполняемые файлы, shared-библиотеки, dotnet build-кэши (obj/bin/out, host-out/fixture-out/inspector-out), дубликаты sensitivity/work, __pycache__/core/секреты исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты #104 и исходный замороженный кандидат только hash-check'ятся и повторно не добавляются как новые (хеш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=26/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет (refresh — на следующей границе по свежей аттестации).

"""+sec[aj:]
li2=sec.index("#### Lessons learned\n")+len("#### Lessons learned\n")
lj2=sec.index("#### Revision history",li2)
sec=sec[:li2]+f"""
Ретроспектива: step26/retrospective-step26.md (дословный оригинал ses_d4765c474ffeXUR43BqCyf2DrD — сессия CHECK в retrospective mode; пакет: retrospective-step26-ready.md sha256 {pkt}). Уроки: (1) Interop — сравнивать разрешённые сигнатуры, а не сырые байты: первую привязку сорвало различие локальных номеров TypeRef в двух сборках при одной и той же Task<int>, при сравнении метаданных между сборками разрешать ссылки на типы до сравнения; (2) Поведение — сохранять отрицательный контроль и управлять моментом завершения: при одинаковых путях сборки тело с вызовом дало один вызов fixture, тело без вызова — ноль, а удерживаемое завершение отдельно показало возврат obtainTask при Pending; (3) Время жизни — заранее связывать события с реальным ресурсом: GC-выживание могло объясняться ссылками fixture, Missing — удалением записи без освобождения корня, в следующих проверках фиксировать связь ID с конкретным корнем и показывать, почему первый release освобождает его, а повторный не делает этого. Категории: Interop, Поведение, Время жизни. Пределы: последовательный цикл одного handle на процесс; низкоуровневой трассы CLR не было; конкурентный release, общие гарантии GC, native await и межпоточное возобновление не проверялись; 35 прочитал managed-наблюдатель. Сигнал: Ретроспектива завершена.
"""+sec[lj2:]
gi=sec.index("#### Git state")
sec=sec[:gi]+f"""- .pdca/issue-104-105/rv1/step26/retrospective-step26.md → припиненная дословно ретроспектива шага 26 (ses_d4765c474ffeXUR43BqCyf2DrD; сигнал: Ретроспектива завершена; sha256 {retro})
- .pdca/issue-104-105/rv1/step26/{{close_act_status26.py, commit_local26.py}} → closure-запись ACT + локальный автокоммит принятого шага 26 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)
"""+sec[gi:]
old_git="ready recheck receipt до неё не выпускается."
pos=sec.rfind(old_git)
assert pos>=0
sec=sec[:pos]+old_git+" ACT closure: ретроспектива припинована дословно, record закрыт принятым этой closure-записью (completed + Lessons learned + closure-событие одновременно); авторизованный локальный автокоммит принятого шага 26 выполняется сразу после closure-записи узким явным манифестом (политика auto; хэш — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve). В коммит force-add'ятся только: этот status + plan-step26-boundary.md + boundary/freeze/round1 checkpoint логи из rv1/logs + принятые step26/пути (observation, do-report, компилятор, мост, .kolt-образцы, fixture-pending/host/inspector исходники, canonical IR/objects/hosts/descriptor, скрипты, логи свидетельств включая round1 binding/scout и preserved снимки чувствительности без .so, пакеты/receipts, отчёты CHECK r1/accepted, независимость, retrospective) несмотря на /.pdca/* в .gitignore; временные исполняемые файлы (build/native-*, libtask.so, preserved libtask.so), dotnet build-кэши (obj/bin/out, build/host-out|fixture-out|inspector-out), дубликаты sensitivity/work, __pycache__/core/секреты исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты #104 только hash-check'ятся и повторно не добавляются. Внешнего refresh в этом диспетче нет, следующее шаг/PLAN-решение executor не открывает."+sec[pos+len(old_git):]
sec=sec.rstrip()+" ACT closure этого диспетча: ретроспектива припинована дословно и record закрыт принятым этой closure-записью (completed + Lessons learned + closure-событие одновременно); авторизованный локальный автокоммит принятого шага 26 выполняется сразу после closure-записи узким явным манифестом (политика auto; хэш — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve). Внешнего refresh в этом диспетче нет.\n\n"
t=t[:si]+sec+t[ei:]
row=f"{NOW} | ACT | r1 | n=1 | retrospective pinned verbatim (ses_d4765c474ffeXUR43BqCyf2DrD; signal: Ретроспектива завершена); Step 26 ACT CLOSED accepted Task-only scope only (105-TASK-ONLY-1..3 met; #105 whole NOT accepted, await/suspension-inference/migration/concurrent-release remain open, result 35 by managed observer only); record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate unchanged; outgoing counters N=26/r=1/n=1/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 26 authorized and executed immediately after this write with narrow explicit manifest incl. status + plan/checkpoint refs + observation/do-report/compiler/bridge/.kolt samples/fixture-pending+host+inspector sources/canonical IR+objects+hosts+descriptor/scripts/logs (incl. round1 binding+scout)/packets/receipts/check reports/independence/retrospective (temporary executables, shared libraries, dotnet build caches, sensitivity/work duplicates, __pycache__/core/secrets excluded, reproducible sources/scripts/logs/IR/objects persist; status in commit = this snapshot; #104 accepted inputs hash-checked only, not re-added; no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests) | step26/retrospective-step26.md (sha256 {retro}); step26/check-report-step26-accepted.md (sha256 {acc})\n"
assert t.endswith("\n"); t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT closed step26 utc={NOW} retro={retro} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
