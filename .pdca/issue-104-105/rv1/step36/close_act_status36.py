#!/usr/bin/env python3
"""Step 36 ACT closure (after retrospective pinned): fill ACT record +
Lessons learned + closure log event + record completed in ONE update.
Candidate unchanged; local autocommit immediately after this write by
commit_local36.py with a narrow explicit manifest (no post-commit edit)."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step36"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="1bfac8f95ab788ebdbb5db333193346bb4626e38"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
RETRO=sha(STEP+"/retrospective-step36.md")
RETRO_READY="9060843cc375a4120307d6749481741fa09cd497230809d812410a191c953bfd"
ACC=sha(STEP+"/check-report-step36-accepted.md")
OBS="3057135b36ba94ba9de5bb2c25c4a12269780fe77008887f942e700c65c32b73"
assert SES.startswith("ses_"), SES
assert ACC=="1d776da63771c1b71bdcd35e9b2b583e12bdf973d88efb07e59648094dc976b6", ACC
assert RETRO=="38098a2a38a287a19f3a3a5ea8ef5aa863ba6b20b569a02b71254af00783430e", RETRO
assert sha(STEP+"/host/Program.cs")=="1a3722641b6abee57d82dbdf1191d6e1c7782435bf031d225fe68ca50c6a5ba7"
assert sha(STEP+"/bridge/bridge.c")=="b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490"
assert sha(STEP+"/observation-step36.md")==OBS
assert sha(STEP+"/retrospective-step36-ready.md")==RETRO_READY
assert sha(STEP+"/compiler/kolt_own_native.py")=="7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d"
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
pre=sha(STATUS)
assert pre=="ba8f03ea65210a2d2399f8cf36bcca0e64ed3cb02b0cd3d4e39158f1e807aff8", pre
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, old[:220]
    t=t.replace(old,new,cnt)
rep("ACT opened accepted, record OPEN pending retrospective; overlay pdca-dotnet)",
    "ACT closed accepted (completed; retrospective pinned); overlay pdca-dotnet)")
chk="шаг 37 не открыт и не выбран."
assert t.count(chk)>=1, t.count(chk)
t=t.replace(chk, chk+f" Ретроспектива шага 36 припинована дословно (retrospective-step36.md sha256 {RETRO}; сигнал: ретроспектива готова к сохранению в Lessons learned) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно); далее авторизованный локальный автокоммит принятого шага 36 выполняется сразу после closure-записи узким манифестом (status, plan, observation/do-report, компилятор/мост/хост/fixture-completed/fixture-pending/fixture-fault/fixture-cancel/fixture-race/host/host-completed/host-fault/host-cancel/host-race/inspector исходники, образцы, canonical IR/objects/descriptor/capability, own/gc/late/sequential-cancel/faultreg/after/race/regression свидетельства и скрипты, логи, пакеты/receipts, CHECK r1+accepted verdict, scout+evidence round1, независимость, retrospective ready+pinned — не status в одиночку; transient executables/shared libraries/caches/duplicates исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты шагов 1–35 только hash-checked; хеш коммита — в отчёте исполнителя, послекоммитная правка этого файла не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=36/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет.",1)
marker="### Step 36\n"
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
Outcome (шаг 36): ACCEPTED по независимому CHECK на recheck (ses_d46bb17eeffekpW2znXS7KP72q при n=1/3 после evidence round 1; первый CHECK r1 `not accepted` evidence-only по 105-TEARDOWN-RACE-3, дефектов кандидата не подтверждено). Принят только teardown-race срез в обоих порядках, не #105 целиком: 105-TEARDOWN-RACE-1 met (после подтверждённого yield реальный CLR continuation и teardown перекрылись на разных OS-потоках для того же Task/token/frame; оба порядка CancelHost own-resume/own-teardown seed 7 и 0 — 4/4 exit 0; в own-teardown callback входит до закрытия права на resume), 105-TEARDOWN-RACE-2 met (callback-win: та же frame напрямую ровно один раз с результатом 42/35, teardown дождался освобождения права до уничтожения; teardown-win: trampoline отказал до разыменования token — stage 12, claim=0, resume_count=0; порядок входа в gate и ветки отказа проверены статикой), 105-TEARDOWN-RACE-3 met после раунда 1 (scout установил: сохраняемая ownership-запись содержит только значение указателя и состояние в статическом массиве, отдельно для операции не выделяется и её ресурсы не удерживает; в обоих режимах однократное освобождение GCHandle и token, уничтожение каждой из двух frames на loop owner и отказ по retired token до выхода). Находка r1 закрыта, дефект реализации не подтверждён; верификатор 293/293, совместимость с HEAD и task-start baseline exit 0, изменения ограничены .pdca/. Подтверждённое неблокирующее: DT_TEXTREL (link exit 0; библиотека работает на проверенном target x86_64-pc-linux-gnu, переносимость на окружения, запрещающие TEXTREL, не установлена) — ACT metadata, не дефект кандидата. Предел доказательства — высокая уверенность для двух проверенных порядков одной операции; это не общий аудит утечек/реестра и не доказательство безопасности при ABA либо при перекрытии с forced GC, миграция/concurrent completions/замеры/смешанный прототип не засчитываются; ранее принятые gc/late/race/cancel/fault/handoff пути сохранены и перепроверены регрессиями на том же lib. Ретроспектива припинована дословно (step36/retrospective-step36.md, sha256 {RETRO}; сигнал: ретроспектива готова к сохранению в Lessons learned) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 36 выполняется сразу после closure-записи узким манифестом, включающим этот status, plan-step36-boundary.md, boundary/freeze/round1 checkpoint логи, observation/do-report, компилятор, мост, хост, .kolt-образцы, fixture-completed/fixture-pending/fixture-fault/fixture-cancel/fixture-race/host/host-completed/host-fault/host-cancel/host-race/inspector исходники, canonical IR/objects/descriptor/capability, own/gc/late/sequential-cancel/faultreg/after/race/fastcompleted/obtain/sensitivity/regression свидетельства, скрипты, логи, пакеты/receipts, CHECK r1, scout+evidence round1, accepted verdict, independence, retrospective ready+pinned — не status в одиночку; временные исполняемые файлы, shared-библиотеки, dotnet build-кэши (obj/bin/out, build/*-out), дубликаты sensitivity/work, __pycache__/core/секреты исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты шагов 1–35 только hash-check'ятся и повторно не добавляются как новые (хеш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=36/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет.
""")
sec=sec[:i_act]+"\n#### ACT record\n"+outcome+sec[i_less:]
i_less=sec.index("\n#### Lessons learned\n")
i_rev=sec.index("\n#### Revision history\n", i_less)
lessons=(f"""
Ретроспектива: step36/retrospective-step36.md (дословный оригинал ses_d46bb17eeffekpW2znXS7KP72q — сессия CHECK в retrospective mode; пакет: retrospective-step36-ready.md sha256 {RETRO_READY}). Что сработало: гейты внутри реальных попыток показали оба исхода гонки на одной приостановленной операции — teardown дождался завершения resume либо уже вошедший CLR callback получил отказ до доступа к освобождённому token; набор наблюдений «входы обеих попыток → решение о владении → фактическое освобождение ресурсов» оказался достаточным доказательством перекрытия (свидетельства: logs/run-own-*.log). Что не сработало: первый CHECK не мог отличить статическую отметку о закрытии от оставшегося ресурса операции, хотя исходные трассы уже фиксировали освобождение GCHandle, token и frames, — адресное scout-наблюдение и binding закрыли пробел без изменения кандидата, повторных прогонов или расхода попытки; первый предикат ожидал новый номер при возврате из ожидания, хотя WAIT_RETURNED несёт номер входа, а общий маркер исхода смешивал два режима (свидетельства: check-report-step36-r1.md, step36-ownership-record-lifetime-round1.md, logs/round1-binding-step36.log, observation-step36.md §6, logs/first-failed/, logs/regression-own-summary.log). Уроки: (1) эксперимент — управлять порядком внутри реальных попыток и сохранять входы обеих попыток, решение о владении и фактическое освобождение ресурсов: одних разных TID или итоговых счётчиков для доказательства перекрытия недостаточно; (2) свидетельства — описывать владение до freeze: заранее прикладывать карту «ресурс → владелец → последнее использование → событие освобождения» и отдельно обозначать служебные записи, чтобы не платить evidence-раунд за неописанную статическую отметку; (3) инструментарий — заранее фиксировать смысл полей трассы (номер события vs порядок событий), сохранять идентификаторы до освобождения handle и проверять, что предикат отвергает трассы соседних режимов. Категории: эксперимент, свидетельства, инструментарий. Пределы: выводы относятся только к двум управляемым порядкам одной операции; не заменяют проверку ABA, перекрытия с forced GC, общей потокобезопасности реестра или переносимости. Сигнал: ретроспектива готова к сохранению в Lessons learned.
""")
sec=sec[:i_less]+"\n#### Lessons learned\n"+lessons+sec[i_rev:]
cf_anchor="- .pdca/issue-104-105/rv1/step36/{retrospective-step36-ready.md, build_retro_packet36.py, open_act_status36.py}"
assert cf_anchor in sec
i2=sec.index(cf_anchor); j2=sec.index("\n", i2)
add=(f"\n- .pdca/issue-104-105/rv1/step36/{{retrospective-step36.md, close_act_status36.py, commit_local36.py}} → припиненная дословно ретроспектива шага 36 (ses_d46bb17eeffekpW2znXS7KP72q; сигнал: ретроспектива готова к сохранению в Lessons learned; sha256 {RETRO}) + closure-запись ACT + локальный автокоммит принятого шага 36 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)")
sec=sec[:j2]+add+sec[j2:]
gi=sec.index("#### Git state")
tail=sec[gi:]
old_tail="шаг 37 не открыт и не выбран."
assert old_tail in tail
tail=tail.replace(old_tail, "шаг 37 не открыт. ACT closed accepted этой записью (completed+Lessons+closure одновременно); согласованный локальный автокоммит принятого шага 36 выполняется сразу после этой closure-записи узким манифестом (хеш — в отчёте исполнителя, послекоммитная правка этого файла не вносится); внешнего refresh в этом диспетче нет.",1)
sec=sec[:gi]+tail
t=head_sec+sec
row=f"{NOW} | ACT | r1 | n=1 | retrospective pinned verbatim (ses_d46bb17eeffekpW2znXS7KP72q; signal: ретроспектива готова к сохранению в Lessons learned); Step 36 ACT CLOSED accepted teardown-race scope only (105-TEARDOWN-RACE-1..3 met on recheck after evidence round 1 at n=1; only the verified concurrent callback-vs-teardown ownership race accepted in BOTH orders after confirmed yield with overlapping attempts: callback-win resumes the same frame exactly once with seed+35 while teardown waits on the bridge condition and destroys nothing in use; teardown-win closes the resume right first and the same actual CLR continuation is refused stage12 before any freed-state access with no resume/second outcome/repeat destroy; static ownership record is scalar pointer+state accounting in preallocated storage holding no operation resource; separately acquired GCHandle/token/frames released exactly once in both modes before exit; loop-affine destroys on the owner; ABA, forced-GC overlap, general registry safety, migration, concurrent independent completions and measurements uncredited, high confidence only for the two verified orders on the tested configuration; DT_TEXTREL confirmed non-blocking ACT metadata only, frozen candidate unchanged); record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate unchanged; outgoing counters N=36/r=1/n=1/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 36 authorized and executed immediately after this write with narrow explicit manifest incl. status + plan/checkpoint refs + observation/do-report/compiler/bridge/host/fixtures/inspector/canonical IR+objects+descriptor+capability/samples/own-gc-late-sequential-cancel-faultreg-after-race+regression evidence/scripts/logs/packets/receipts/CHECK r1+accepted verdict+scout+evidence round1+independence/retrospective (temporary executables, shared libraries, dotnet build caches, sensitivity/work duplicates, __pycache__/core/secrets excluded, reproducible sources/scripts/logs/IR/objects persist; status in commit = this snapshot; earlier accepted artifacts hash-checked only, not re-added; no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests) | step36/retrospective-step36.md (sha256 {RETRO}); step36/check-report-step36-accepted.md (sha256 {ACC})\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT closed step36 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} retro={RETRO}")
