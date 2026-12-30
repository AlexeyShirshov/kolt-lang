#!/usr/bin/env python3
"""Step 29 ACT closure (after retrospective pinned): fill ACT record +
Lessons learned + closure log event + record completed in ONE update.
Candidate unchanged; local autocommit immediately after this write by
commit_local29.py with a narrow explicit manifest (no post-commit edit)."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step29"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="59a5adef58e6a7efcd758b50e7c4bd2e05c5dd04"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
RETRO=sha(STEP+"/retrospective-step29.md")
RETRO_READY=sha(STEP+"/retrospective-step29-ready.md")
ACC=sha(STEP+"/check-report-step29-accepted.md")
OBS="68de16d3b3630f9adb297d44208ed319a309eaad66d34bc33015897510876875"
assert SES.startswith("ses_"), SES
assert sha(STEP+"/host/Program.cs")=="a204f24e839eaaefeb652c1c876f1b4867d2f69860ed7499b79942fa918eddb2"
assert sha(STEP+"/observation-step29.md")==OBS
assert sha(STEP+"/retrospective-step29-ready.md")=="0bd67bd9ad728c73400d2d183bbacdc63a9f1fe79f8327455d8a015c1d8d5191"
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
pre=sha(STATUS)
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, old[:220]
    t=t.replace(old,new,cnt)
# Steps index
rep("ACT opened accepted, record OPEN pending retrospective; overlay pdca-dotnet)",
    "ACT closed accepted (completed; retrospective pinned); overlay pdca-dotnet)")
# Current-step/seed suffixes (both summary occurrences from freeze)
suf=f"Step 29 candidate FROZEN pending attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify 149/149 PASS; compat PASS))"
assert t.count(suf)==2, t.count(suf)
t=t.replace(suf, f"Step 29 candidate FROZEN pending attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify 149/149 PASS; compat PASS); CHECK accepted (ses_d4721e832ffeL09Ax3jrHFVmek; 105-MIGRATION-1..4 met; DT_TEXTREL non-blocking); ACT closed accepted (completed; retrospective pinned))")
# Checkpoint append
chk="шаг 30 не открыт и не выбран."
assert t.count(chk)>=1, t.count(chk)
t=t.replace(chk, chk+f" Ретроспектива шага 29 припинована дословно (retrospective-step29.md sha256 {RETRO}; сигнал: ретроспектива завершена) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно); далее авторизованный локальный автокоммит принятого шага 29 выполняется сразу после closure-записи узким манифестом (status, plan, observation/do-report, компилятор/мост/хост/fixture/inspector исходники, образцы, canonical IR/objects/descriptor/capability, migration/regression свидетельства и скрипты, логи, пакеты/receipts, accepted verdict и независимость, retrospective ready+pinned — не status в одиночку; transient executables/shared libraries/caches/duplicates исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты шагов 1–28 только hash-checked; хеш коммита — в отчёте исполнителя, послекоммитная правка этого файла не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=29/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет.",1)
# Step 29 scoped edits
marker="### Step 29\n"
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
closure=(f"""
Outcome (шаг 29): ACCEPTED по независимому CHECK (ses_d4721e832ffeL09Ax3jrHFVmek при n=1/3, первый CHECK; дефектов кандидата по критериям не подтверждено). Принята только одна принудительная успешная миграция #105 в проверенном порядке completion после yield, не #105 целиком: 105-MIGRATION-1 met (реальный CLR Task pending при входе в await на OS-потоке A и после возврата из корутины; на A yield acknowledgement и три выполненные операции цикла при pending, только затем gate; после возобновления на B нативная проба зафиксировала живой A), 105-MIGRATION-2 met (внутри той же сгенерированной корутины непосредственно до suspend и при входе в resume сняты фактические OS TID 384023→384024 с теми же token и адресом frame, расположение проб и сохранение после lowering подтверждены IR; во всех пяти прогонах одна пара проб, разные TID, живой A; shortcut по результату 42 или TID одного callback явно refuted — completed/Task-only контролы тем же предикатом отклонены), 105-MIGRATION-3 met (handle 1/taskId 1 от регистрации до единственного извлечения 35 на B; сохранённый seed=7 привязан к вычислению в сгенерированном продолжении; результат дошёл до нативного вызывающего: seed 7×3 → 42, seed 0/10 → 35/45), 105-MIGRATION-4 met (gate только после подтверждённого yield; CLR worker вызывает C ABI trampoline напрямую тем же opaque token без libuv wakeup/выделенного ожидающего потока/Kolt scheduler для этого await; один claim/resume, повтор отклонён, сигнал после trampoline до destroy на A; обе frame, token и Task handle освобождены по одному разу; loop-affine операции на владельце A; сохранённое состояние исключает указатели в стек A и loop-affine ресурсы, ожидание сигнала после gate resume не доставляет). Подтверждённое неблокирующее DT_TEXTREL (link exit 0) сохранено как ACT metadata: библиотека работает на проверенном target x86_64-pc-linux-gnu, переносимость на окружения, запрещающие такие релокации, не установлена. Completed fast path и Task-only формы миграцию не удовлетворяют и кредита не получают; раннее/inline completion, конкурентные гонки, ошибки, отмена, GC-стресс, измерения и смешанный синхронный сценарий остаются открытыми требованиями #105 и не засчитаны. Ретроспектива припинована дословно (step29/retrospective-step29.md, sha256 {RETRO}; сигнал: ретроспектива завершена) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 29 выполняется сразу после closure-записи узким манифестом, включающим этот status, plan-step29-boundary.md, boundary/freeze checkpoint логи, observation/do-report, компилятор, мост, хост, .kolt-образцы, fixture-completed/fixture-pending/inspector исходники, canonical IR/objects/descriptor/capability, migration/fastcompleted/obtain/sensitivity/regression свидетельства, скрипты, логи, пакеты/receipts, accepted verdict, independence, retrospective ready+pinned — не status в одиночку; временные исполняемые файлы, shared-библиотеки, dotnet build-кэши (obj/bin/out, build/*-out), дубликаты sensitivity/work, __pycache__/core/секреты исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты шагов 1–28 только hash-check'ятся и повторно не добавляются как новые (хеш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=29/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет (refresh — на следующей границе по свежей аттестации).
""")
sec=sec[:i_act]+closure+sec[i_less:]
i_less=sec.index("\n#### Lessons learned\n")
i_rev=sec.index("\n#### Revision history\n", i_less)
lessons=(f"""
Ретроспектива: step29/retrospective-step29.md (дословный оригинал ses_d4721e832ffeL09Ax3jrHFVmek — сессия CHECK в retrospective mode; пакет: retrospective-step29-ready.md sha256 {RETRO_READY}). Уроки: (1) Дизайн эксперимента — наблюдать саму корутину, а не её callback: заранее определить, где измеряется событие и каким идентификатором связываются записи до и после него (gate после подтверждённого yield + две пробы внутри сгенерированной корутины связали разные OS TID с одной frame и одним token; A жив в момент resume на B во всех пяти прогонах). (2) Контроль — проверять предикат на правдоподобном ложном успехе: неизменённый предикат отклонил completed fast path трассу с тем же результатом 42 из-за отсутствия проб внутри корутины; одного правильного числа недостаточно. (3) Инструменты проверки — отделять сбой анализатора от сбоя программы: первый runner вернул 1 из-за порядка двух маркеров при всех программах exit 0, первый verifier остановился на NameError; полезно сначала прогнать анализатор на одной сохранённой трассе и сверить ожидаемый порядок событий. Категории: дизайн эксперимента/наблюдаемость, контроль/ложные успехи, инструменты проверки. Пределы: уроки относятся к управляемому completion после yield и не обосновывают безопасность раннего completion, отмены, гонок или GC-стресса; DT_TEXTREL наблюдался при успешной линковке и запуске на проверенной платформе, переносимость не установлена; новых проверок в ретроспективе не было. Сигнал: ретроспектива завершена.
""")
sec=sec[:i_less]+lessons+sec[i_rev:]
cf_anchor="- .pdca/issue-104-105/rv1/step29/{retrospective-step29-ready.md, build_retro_packet29.py, make_ready29.py, open_act_status29.py}"
assert cf_anchor in sec
i2=sec.index(cf_anchor); j2=sec.index("\n", i2)
add=(f"\n- .pdca/issue-104-105/rv1/step29/{{retrospective-step29.md, close_act_status29.py, commit_local29.py}} → припиненная дословно ретроспектива шага 29 (ses_d4721e832ffeL09Ax3jrHFVmek; сигнал: ретроспектива завершена; sha256 {RETRO}) + closure-запись ACT + локальный автокоммит принятого шага 29 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)")
sec=sec[:j2]+add+sec[j2:]
# Git state scoped append (search only after Git state heading)
gi=sec.index("#### Git state")
tail=sec[gi:]
old_tail="шаг 30 не открыт."
assert old_tail in tail
tail=tail.replace(old_tail, "шаг 30 не открыт. ACT closed accepted этой записью (completed+Lessons+closure одновременно); согласованный локальный автокоммит принятого шага 29 выполняется сразу после этой closure-записи узким манифестом (хеш — в отчёте исполнителя, послекоммитная правка этого файла не вносится); внешнего refresh в этом диспетче нет.",1)
sec=sec[:gi]+tail
t=head_sec+sec
row=f"{NOW} | ACT | r1 | n=1 | retrospective pinned verbatim (ses_d4721e832ffeL09Ax3jrHFVmek; signal: Ретроспектива завершена); Step 29 ACT CLOSED accepted forced-migration scope only (105-MIGRATION-1..4 met at first CHECK n=1; OS TIDs 384023->384024 inside the same coroutine before/after await, A alive during resume on B, 7+35=42 on B; completed/Task-only controls earn no migration credit and are rejected by the same predicate; DT_TEXTREL confirmed non-blocking ACT metadata, portability not established); record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate unchanged; outgoing counters N=29/r=1/n=1/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 29 authorized and executed immediately after this write with narrow explicit manifest incl. status + plan/checkpoint refs + observation/do-report/compiler/bridge/host/fixtures/inspector/canonical IR+objects+descriptor+capability/samples/migration+regression evidence/scripts/logs/packets/receipts/accepted verdict+independence/retrospective (temporary executables, shared libraries, dotnet build caches, sensitivity/work duplicates, __pycache__/core/secrets excluded, reproducible sources/scripts/logs/IR/objects persist; status in commit = this snapshot; earlier accepted artifacts hash-checked only, not re-added; no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests) | step29/retrospective-step29.md (sha256 {RETRO}); step29/check-report-step29-accepted.md (sha256 {ACC})\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT closed step29 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} retro={RETRO}")
