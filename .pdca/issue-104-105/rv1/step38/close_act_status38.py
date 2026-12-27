#!/usr/bin/env python3
"""Step 38 ACT closure (after retrospective pinned): fill ACT record +
Lessons learned + closure log event + record completed in ONE update.
Candidate unchanged; local autocommit immediately after this write by
commit_local38.py with a narrow explicit manifest (no post-commit edit)."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step38"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="3d3f70aeffffb5a791ba7bd175c7a718d532781f"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
RETRO=sha(STEP+"/retrospective-step38.md")
RETRO_READY="04565973d5512549ae4c25abbd5bd8f69d344fed33e4a630863aac842da1dba5"
ACC=sha(STEP+"/check-report-step38-accepted.md")
OBS="bc794f6779746c5fed8b38cb7c0cde41fac6a302992b7b367c8bcd14db3c4d18"
assert SES.startswith("ses_"), SES
assert ACC=="f582da854b140bcc6409f5fb3e0ecfe02cd990fc63fa5a88141f023f6fbb2db4", ACC
assert RETRO=="9189a8216ebbaa5ef4acced3f4a29ef30922626fca2dbc579f136ac3aa5a1c59", RETRO
assert sha(STEP+"/host/Program.cs")=="00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0"
assert sha(STEP+"/costhost/Program.cs")=="5889fd4a49f8e722c22de65e47de177e21c0131e0a41e6bbcc98dff302998fb9"
assert sha(STEP+"/bridge/bridge.c")=="b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490"
assert sha(STEP+"/observation-step38.md")==OBS
assert sha(STEP+"/retrospective-step38-ready.md")==RETRO_READY
assert sha(STEP+"/compiler/kolt_cost_native.py")=="7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d"
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
pre=sha(STATUS)
assert pre=="059eae1c9da987fa70f0ce73d8d832257022fd1800a5f5009daa222e2eff39ab", pre
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, old[:220]
    t=t.replace(old,new,cnt)
rep("ACT opened accepted, record OPEN pending retrospective; overlay pdca-dotnet)",
    "ACT closed accepted (completed; retrospective pinned); overlay pdca-dotnet)")
marker="### Step 38\n"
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
Outcome (шаг 38): ACCEPTED по независимому финальному CHECK (ses_d4699acb6ffeKV3uBieiqQOv9K при n=3/3 после двух report-only corrective rounds; source/IR/raw измерения не менялись). Принят только await-cost срез, не #105 целиком: 105-AWAIT-COST-1 met (оба канонических запуска exit 0 с результатом 42; completed без приостановки, pending с подтверждённым yield/ack и одним прямым CLR → native resume; logs/run-fastcompleted-001.log, logs/run-after-seed7.log), 105-AWAIT-COST-2 met (по 200/200 успешных операций в каждой из четырёх серий; managed-медианы 120/392 Б против obtain-only баз 120/144 Б, добавленные разницы 0/+248 Б; по 160 запрошенных native байт на await; §3 явно оставляет аллокации отдельных callback’ов неизвестными, а не нулевыми), 105-AWAIT-COST-3 met (на обоих путях создан и освобождён 1 rooted handle, пик 1, после cleanup 0; токен учтён отдельно; ABI-входы native→managed 4/7, managed→native 1/2 на generated-пути и 7/9 в протоколе хоста), 105-E3 met (§9 связывает измерения с осуществимостью обоих путей на стенде и оставшейся работой над жизненным циклом токена, completed-путём и регистрацией продолжения; не выдаётся за доказательство производительности или многократной работы в одном процессе). Оба замечания закрыты (step38-e3-feasibility-and-remaining-work при recheck n=2; step38-await-cost-2/pending-callback-zero-attribution при финальном recheck; ни одно не рецидив); verifier по сохранённым данным 83/83 PASS; сравнения с HEAD и task-start baseline exit 0, изменения ограничены .pdca/. Предел доказательства — высокая уверенность в числах только для данного стенда (одна операция на свежий процесс, принятый предел моста один token-цикл на процесс); скорость, безопасность повторного использования токена, перекрытие с forced GC, ABA, конкурентные операции и смешанный синхронный прототип не подтверждаются и не засчитываются; ранее принятые пути сохранены на той же библиотеке. Ретроспектива припинована дословно (step38/retrospective-step38.md, sha256 {RETRO}; сигнал: `retrospective: complete`) и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 38 выполняется сразу после closure-записи узким манифестом, включающим этот status, plan-step38-boundary.md, boundary/freeze checkpoint логи, observation/do-report (+ n=1/n=2 снимки), компилятор, мост, canonical+cost хосты, .kolt-образцы, fixture-completed/fixture-pending/fixture-cancel/host/host-completed/host-cancel/costhost/host-cost-completed/host-cost-pending/inspector исходники, canonical IR/objects/descriptor/capability, canonical/cost-runs/first-failed-loop/first-failed свидетельства, скрипты, логи, пакеты/receipts всех попыток, CHECK r1/r2/accepted + transport blocker + independence, retrospective ready+pinned — не status в одиночку; временные исполняемые файлы, shared-библиотеки, dotnet build-кэши (obj/bin/out, build/*-out), дубликаты, __pycache__/core/секреты исключены при сохранённых reproducible исходниках/скриптах/логах/IR/objects; принятые артефакты шагов 1–37 только hash-check'ятся и повторно не добавляются как новые (хеш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится); planner boundary затем отдельным решением выбирает следующий шаг (executor в этом диспетче следующий шаг не открывает и не выбирает, #105 целиком не принят, кампания не помечена done; исходящие счётчики N=38/r=1/n=3/3 сохранены). Внешнего refresh в этом closure-диспетче нет.
""")
sec=sec[:i_act]+"\n#### ACT record\n"+outcome+sec[i_less:]
i_less=sec.index("\n#### Lessons learned\n")
i_rev=sec.index("\n#### Revision history\n", i_less)
lessons=(f"""
Ретроспектива: step38/retrospective-step38.md (дословный оригинал ses_d4699acb6ffeKV3uBieiqQOv9K — сессия CHECK в retrospective mode; пакет: retrospective-step38-ready.md sha256 {RETRO_READY}). Что сработало: одна измеренная операция на свежий процесс после прогрева позволила сравнить completed и pending в пределах прототипа — по 200 подтверждённых операций в каждой из четырёх серий с отдельной obtain-only базой для каждого режима; сохранённые трассы и сырые данные позволили дважды исправить отчёт без изменения кода и повторных замеров (observation-step38.md §§1–5, logs/cost-summary.log). Что не сработало: первый цикл повторов внутри процесса вышел за пределы жизненного цикла токена; в отчёте сначала не хватало вывода об осуществимости и оставшейся работе, затем из общей разницы медиан был сделан необоснованный вывод о нулевых аллокациях отдельных callback’ов; отдельно упаковка повторного CHECK смешала номера попыток и результаты verifier, задержав проверку без изменения кандидата (logs/first-failed-loop/, check-report-step38-r1.md, check-report-step38-r2.md, check-blocker-recheck38-transport.md). Уроки: (1) методика — выбирать единицу повтора с учётом жизненного цикла ресурса; повторы в свежих процессах дают сравнение одиночных операций, но ничего не говорят об устойчивости повторов в одном процессе; (2) отчётность — сразу связывать каждую метрику с границей учёта и инженерным выводом; медианная разница 0/+248 Б характеризует серии целиком, а не отдельные callback’и; (3) передача — брать номер текущей попытки из status, результат verifier — из лога этой попытки, исторические результаты маркировать отдельно. Категории: методика, отчётность, передача. Пределы: выводы относятся к одиночным успешным операциям на данном стенде; скорость, безопасность переиспользования токенов и перекрытие с forced GC не установлены; новых проверок не проводилось. Сигнал: `retrospective: complete`.
""")
sec=sec[:i_less]+"\n#### Lessons learned\n"+lessons+sec[i_rev:]
cf_anchor="- .pdca/issue-104-105/rv1/step38/{retrospective-step38-ready.md, build_retro_packet38.py, open_act_status38.py}"
assert cf_anchor in sec
i2=sec.index(cf_anchor); j2=sec.index("\n", i2)
add=(f"\n- .pdca/issue-104-105/rv1/step38/{{retrospective-step38.md, close_act_status38.py, commit_local38.py}} → припиненная дословно ретроспектива шага 38 (ses_d4699acb6ffeKV3uBieiqQOv9K; сигнал: `retrospective: complete`; sha256 {RETRO}) + closure-запись ACT + локальный автокоммит принятого шага 38 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)")
sec=sec[:j2]+add+sec[j2:]
gi=sec.index("#### Git state")
tail=sec[gi:]
old_tail="шаг 39 не открыт и не выбран."
assert old_tail in tail
tail=tail.replace(old_tail, "шаг 39 не открыт. ACT closed accepted этой записью (completed+Lessons+closure одновременно); согласованный локальный автокоммит принятого шага 38 выполняется сразу после этой closure-записи узким манифестом (хеш — в отчёте исполнителя, послекоммитная правка этого файла не вносится); внешнего refresh в этом диспетче нет.",1)
sec=sec[:gi]+tail
t=head_sec+sec
row=f"{NOW} | ACT | r1 | n=3 | retrospective pinned verbatim (ses_d4699acb6ffeKV3uBieiqQOv9K; signal: `retrospective: complete`); Step 38 ACT CLOSED accepted await-cost scope only (105-AWAIT-COST-1..3 + 105-E3 met at n=3/3 after two report-only corrective rounds — accepted only the cost comparison on the already accepted completed vs pending paths with identical computation/result: managed-median differences 0/+248 B vs obtain-only, 160 requested native B per await, 1 rooted handle peak 1 with opaque token counted separately, ABI entries 4/7 native->managed and 1/2 generated-path managed->native plus 7/9 host protocol, measured over 200 processes/series on this stand; corrected §3 does NOT attribute zero allocations to pending callbacks (process counter does not isolate the post-resume group is_canceled/is_faulted/result/release; unobserved contribution not zero); both report defects closed, neither a recurrence; speed, token-reuse safety, repeated in-process token cycles, ABA, forced-GC overlap, migration as property and mixed prototype remain uncredited/open; frozen candidate unchanged); record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate unchanged; outgoing counters N=38/r=1/n=3/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 38 authorized and executed immediately after this write with narrow explicit manifest incl. status + plan/checkpoint refs + observation/do-report (+n1/n2 snapshots)/compiler/bridge/hosts incl. costhost/fixtures/inspector/canonical IR+objects+descriptor+capability/samples/canonical+cost-runs+first-failed evidence/scripts/logs/packets+receipts all attempts/CHECK r1+r2+accepted+transport blocker+independence/retrospective (temporary executables, shared libraries, dotnet build caches, duplicates, __pycache__/core/secrets excluded, reproducible sources/scripts/logs/IR/objects persist; status in commit = this snapshot; earlier accepted artifacts hash-checked only, not re-added; no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests) | step38/retrospective-step38.md (sha256 {RETRO}); step38/check-report-step38-accepted.md (sha256 {ACC})\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT closed step38 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} retro={RETRO}")
