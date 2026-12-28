#!/usr/bin/env python3
"""Close accepted ACT for Step 27 in ONE status update: ACT record +
Lessons learned (exact retrospective ref) + closure progress event +
record completed. Retrospective pinned verbatim before this write.
Only the already-completed fast-path slice accepted; #105 whole NOT
accepted, campaign NOT done. Frozen candidate unchanged. No Step 28
opening/external refresh."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step27"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="2c85404bc951ca82ec533f4cf0a05393524f8ac624b7ea70298a15d1b5adaf14", sha(STATUS)
assert sha(STEP+"/observation-step27.md")=="eef2d7e527e42122b3db63b607af73b9ae510fcc3b01faa6ebb75ab2ef5dc058"
assert sha(STEP+"/compiler/kolt_fastawait_native.py")=="b9c73f7735be6a0478af42b86a192ab2efeb908f842e310b4c5215985f43a8d1"
retro=sha(STEP+"/retrospective-step27.md"); acc=sha(STEP+"/check-report-step27-accepted.md"); pkt=sha(STEP+"/retrospective-step27-ready.md")
assert retro=="4c81851af1c2366b46659dea2be6ecf082fc18a59536adb01a0b6aa299735e7c", retro
assert acc=="6486bc2871c07cc1733c94c9cb4812b127ec8ac614433f6aa0b0c4030c02854f", acc
assert "ретроспектива шага 27 завершена" in open(STEP+"/retrospective-step27.md",encoding="utf-8").read()
t=open(STATUS,encoding="utf-8").read()
i=t.index("27 → basis:")
j=t.index("→ evidence: .pdca/issue-104-105/rv1/step27/", i)
seg=t[i:j]
old_v="→ verdict: pending "
assert old_v in seg
seg=seg.replace(old_v,"→ verdict: accepted (CHECK ses_d474ffc30ffeCh41rBzeV3U1I2 at N=27/r=1/n=1/3, first CHECK; 105-FAST-AWAIT-1..3 met on unchanged candidate; no confirmed defects, sensitivity caveat recorded) ",1)
t=t[:i]+seg+t[j:]
li=t.index("Current step: 27 (opened"); lj=t.index("\n",li); line=t[li:lj]
assert line.rstrip().endswith(")")
line=line.rstrip()[:-1]+"; Step 27 closed N=27/r=1/n=1/3 (ACT completed); accepted fast-path slice only (static capability judged separately from runtime), #105 whole not accepted, campaign not done)"
t=t[:li]+line+t[lj:]
si=t.index("### Step 27\n"); ei=t.index("## Campaign outcome",si); sec=t[si:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
srep("- phase: `ACT` · record: `open` · outcome: `accepted`","- phase: `ACT` · record: `completed` · outcome: `accepted`")
ai=sec.index("#### ACT record\n")+len("#### ACT record\n")
aj=sec.index("#### Lessons learned",ai)
sec=sec[:ai]+f"""
Outcome (шаг 27): ACCEPTED по независимому CHECK (ses_d474ffc30ffeCh41rBzeV3U1I2 при n=1/3, первый CHECK; дефект реализации не подтверждён). Принят только fast path await уже завершённого CLR Task<int> шага 27, не #105 целиком: 105-FAST-AWAIT-1 met (статическая возможность suspension выведена из await у readValue и распространена на прямого вызывающего caller без suspend-маркера в исходнике; Task-only obtainTask не-суспендирующая; без await тот же caller получает false; компиляция Kolt/opt verify/llc exit 0; Task-only запуск вернул handle без запроса статуса и извлечения), 105-FAST-AWAIT-2 met (fixture вернула RanToCompletion до входа в await; один запрос статуса и одно извлечение по тому же handle/taskId; сгенерированный путь вернулся обычным вызовом без регистрации continuation, приостановки, синхронного ожидания, polling или принудительной смены потока; pending-контроль на той же библиотеке завершился ожидаемым exit 87 без извлечения и возврата из caller), 105-FAST-AWAIT-3 met (IR и дизассемблирование связывают входной seed со значением 35 того же Task; пять запусков exit 0: 7→42×3, 0→35, 10→45; сильный opaque handle удерживался до извлечения, generated-release ровно один, повторное освобождение не изменило счётчик; команды/версии/target зафиксированы). Оговорка CHECK: сравнение с вариантом без await подтверждает чувствительность компиляции к исходнику, но не является runtime-контролем с единственной переменной (режим хоста различался fastawait/fastawait-nocall) — вывод об исполнении опирается на основные трассы, IR и дизассемблирование; focused verifier 90/90 не full gate. Статический вывод capability и фактическое fast-path исполнение засчитываются раздельно: canSuspend=true не проявился как фактическая приостановка в прогонах. Pending lowering и миграция этим шагом НЕ приняты: реальная приостановка, сохранение/перенос frame, межпоточное возобновление, оба порядка handoff, гонки, ошибки, отмена, измерения и смешанный прототип остаются открытыми требованиями #105 и не засчитаны. Ретроспектива припинована дословно (step27/retrospective-step27.md, sha256 {retro}; сигнал: ретроспектива шага 27 завершена) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 27 выполняется сразу после closure-записи узким манифестом, включающим этот status, plan-step27-boundary.md, boundary/freeze checkpoint логи, observation/do-report, компилятор, мост, .kolt-образцы, fixture-completed/fixture-pending/host/host-completed/host-pending/inspector исходники, canonical IR/objects/hosts/descriptor/capability, скрипты, логи свидетельств, пакеты/receipts, accepted verdict, независимость и retrospective — не status в одиночку; временные исполняемые файлы, shared-библиотеки, dotnet build-кэши (obj/bin/out, build/*-out), дубликаты sensitivity/work, __pycache__/core/секреты исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты #104 и исходный замороженный кандидат только hash-check'ятся и повторно не добавляются как новые (хеш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=27/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет (refresh — на следующей границе по свежей аттестации).

"""+sec[aj:]
li2=sec.index("#### Lessons learned\n")+len("#### Lessons learned\n")
lj2=sec.index("#### Revision history",li2)
sec=sec[:li2]+f"""
Ретроспектива: step27/retrospective-step27.md (дословный оригинал ses_d474ffc30ffeCh41rBzeV3U1I2 — сессия CHECK в retrospective mode; пакет: retrospective-step27-ready.md sha256 {pkt}). Уроки: (1) Доказательство поведения — отдельно фиксировать вывод компилятора и наблюдаемое исполнение; связывать события по идентификатору операции, а не только по итоговому числу; (2) Дизайн эксперимента — для однофакторного runtime-сравнения сохранять не только бинарник хоста и пути, но и режим запуска; если режим различается, явно ограничивать вывод; (3) Надёжность проверок — проверять наличие конкретных именованных событий и равенство их thread ID, а не число строк в трассе; сохранять первый сбой, чтобы отличать дефект проверки от дефекта кандидата. Категории: доказательство поведения, дизайн эксперимента, надёжность проверок. Пределы: один цикл handle на процесс и успешный fast path; сохранение frame при реальной приостановке, межпоточное возобновление, гонки/отмена/конкурентный GC не установлены. Сигнал: ретроспектива шага 27 завершена.
"""+sec[lj2:]
gi=sec.index("#### Git state")
sec=sec[:gi]+f"""- .pdca/issue-104-105/rv1/step27/retrospective-step27.md → припиненная дословно ретроспектива шага 27 (ses_d474ffc30ffeCh41rBzeV3U1I2; сигнал: ретроспектива шага 27 завершена; sha256 {retro})
- .pdca/issue-104-105/rv1/step27/{{close_act_status27.py, commit_local27.py}} → closure-запись ACT + локальный автокоммит принятого шага 27 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)
"""+sec[gi:]
old_git="ready receipt до неё не выпускается."
pos=sec.rfind(old_git)
assert pos>=0
sec=sec[:pos]+old_git+" ACT closure: ретроспектива припинована дословно, record закрыт принятым этой closure-записью (completed + Lessons learned + closure-событие одновременно); авторизованный локальный автокоммит принятого шага 27 выполняется сразу после closure-записи узким явным манифестом (политика auto; хэш — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve). В коммит force-add'ятся только: этот status + plan-step27-boundary.md + boundary/freeze checkpoint логи из rv1/logs + принятые step27/пути (observation, do-report, компилятор, мост, .kolt-образцы, fixture-completed/fixture-pending/host/host-completed/host-pending/inspector исходники, canonical IR/objects/hosts/descriptor/capability, скрипты, логи свидетельств и preserved снимки чувствительности без .so, пакеты/receipts, accepted verdict, независимость, retrospective) несмотря на /.pdca/* в .gitignore; временные исполняемые файлы (build/native-*, libfastawait.so, preserved libfastawait.so), dotnet build-кэши (obj/bin/out, build/host-*-out|fixture-*-out|inspector-out), дубликаты sensitivity/work, __pycache__/core/секреты исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты #104 только hash-check'ятся и повторно не добавляются. Внешнего refresh в этом диспетче нет, следующий шаг/PLAN-решение executor не открывает."+sec[pos+len(old_git):]
sec=sec.rstrip()+" ACT closure этого диспетча: ретроспектива припинована дословно и record закрыт принятым этой closure-записью (completed + Lessons learned + closure-событие одновременно); авторизованный локальный автокоммит принятого шага 27 выполняется сразу после closure-записи узким явным манифестом (политика auto; хэш — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve). Внешнего refresh в этом диспетче нет.\n\n"
t=t[:si]+sec+t[ei:]
row=f"{NOW} | ACT | r1 | n=1 | retrospective pinned verbatim (ses_d474ffc30ffeCh41rBzeV3U1I2; signal: ретроспектива шага 27 завершена); Step 27 ACT CLOSED accepted fast-path scope only (105-FAST-AWAIT-1..3 met, static capability judged separately from runtime; #105 whole NOT accepted, pending lowering/real suspension/cross-thread migration/races remain open, pending control refused without extraction); record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate unchanged; outgoing counters N=27/r=1/n=1/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 27 authorized and executed immediately after this write with narrow explicit manifest incl. status + plan/checkpoint refs + observation/do-report/compiler/bridge/.kolt samples/fixture-completed+fixture-pending+host+host-completed+host-pending+inspector sources/canonical IR+objects+hosts+descriptor+capability/scripts/logs/packets/receipts/check verdict/independence/retrospective (temporary executables, shared libraries, dotnet build caches, sensitivity/work duplicates, __pycache__/core/secrets excluded, reproducible sources/scripts/logs/IR/objects persist; status in commit = this snapshot; earlier accepted artifacts hash-checked only, not re-added; no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests) | step27/retrospective-step27.md (sha256 {retro}); step27/check-report-step27-accepted.md (sha256 {acc})\n"
assert t.endswith("\n"); t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT closed step27 utc={NOW} retro={retro} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
