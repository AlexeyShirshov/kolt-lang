#!/usr/bin/env python3
"""Step 47 sole writer ACT closure: pin literal retrospective, fill ACT record
+ Lessons learned + Git state + closure progress row in ONE status update.
No candidate edits, no next-step opening, no external refresh."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
STEP = WT + "/.pdca/issue-104-105/rv1/step47"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD = "00642baf0b5dedd0f98350fd99bdc1575273cd77"
RETRO = "1b011a3688a369e28fd1734057f63d3dd87dccb4cf0c5ed1b0e64499f8c4650a"
ACC = "38bc8be403bd64b9a19c5a68144ceecc34651c1e50d299d22c62a7c41c134b4d"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
assert sha(STEP + "/retrospective-step47.md") == RETRO
assert sha(STEP + "/check-report-step47-accepted.md") == ACC
pre = sha(STATUS)
assert pre == "52f9a6a2d1efb0897c778149ec153b8b01320131f46b2a2dbdeea1c1086a8459", pre
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=WT, capture_output=True, text=True).stdout.strip()
assert head == HEAD, head
t = open(STATUS, encoding="utf-8").read()
i = t.index("\n### Step 47\n"); j = t.index("\n#### Changed files", i); k = t.index("\n## Campaign outcome", i)
seg = t[i:j]
old_act = "\n#### ACT record\n\nACT открыт принятым вердиктом этой записью, record остаётся OPEN до ретроспективы; коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 48 не открыт.\n"
assert seg.count(old_act) == 1, seg.count(old_act)
seg = seg.replace(old_act, "\n#### ACT record\n\n`record: completed` · outcome: `accepted`\n\nOutcome (шаг 47): ACCEPTED по независимому CHECK на первом CHECK (ses_d45e69971fferHHDEk5f3zH9vk при n=1/3; corrective rounds не было). Принят один воспроизводимый сценарий: 105-SYNC-FAULT-1 met (компиляция exit 0; IL/дизассемблирование связывают generated caller, Cdecl P/Invoke, native kernel и косвенный вызов зарегистрированного callback; fault-трасса — реальный InvalidOperationException invocation=1 arg=13), 105-SYNC-FAULT-2 met (THROW→CATCH→native12→native13→LINK5 error→один MixedFaultException; код -2147483647 на всём пути; ветвь ошибки возвращается до арифметики без стадий 11/2/3; продолжение native после CATCH доказывает отсутствие unwinding через C ABI для этого вызова; stderr пуст), 105-SYNC-FAULT-3 met (IL хоста GCHandle.Alloc/Free + setter; корень до регистрации, очистка после последнего использования, освобождение ровно один раз до выхода; тот же порядок в двух успешных запусках; scoped lend не используется), backward-compatible met (успехи 7→49, 1000→6007 exit 0; verify47 67/67 exit 0; HEAD/task-start без изменений production/штатной сборки/существующих тестов; пины шага 46 совпали; 32 passed не новый прогон/full gate). Блокирующих дефектов нет; альтернативы «callback отсутствовал»/«ошибку подставил хост»/«native прошёл успешную ветвь» для seed 13 опровергнуты; уверенность высокая для этого вызова на зафиксированной сборке. Не подтверждаются и не засчитываются: containment других исключений, отсутствие коллизии ABI-сентинеля на всём Int, missing-callback/acquire-denied, полная eligibility, static ownership, concurrent ABA, cleanup под forced GC, movable CLR/GC #34, crossover и полная 105-S2; освобождение runtime-thunk не доказывается. #105 в целом и кампания остаются открыты; шаг 48 этим диспетчем не выбран и не открыт. Ретроспектива припинована дословно (step47/retrospective-step47.md, sha256 " + RETRO + ").\n", 1)
old_less = "pending: retrospective not yet conducted"
assert seg.count(old_less) == 1
seg = seg.replace(old_less, "Ретроспектива: step47/retrospective-step47.md (дословный оригинал ses_d45e69971fferHHDEk5f3zH9vk — сессия CHECK в retrospective mode; пакет: retrospective-step47-ready.md sha256 618e69d96115156a055444b0c5dc0ea443e4c113ae2199dab178784e4ad036c0). Что сработало: одна сквозная трасса связала реальный throw, перехват в managed-адаптере, продолжение native-кода, один отказ у вызывающего и освобождение handle после последнего использования; два успешных запуска на той же сборке показали сохранность штатной ветви; урок — для межъязыковых проб сохранять идентификатор вызова и порядок событий по обе стороны ABI, один exit code не отличает корректную обработку от подмены. Что не сработало: первый запуск runner остановился до сценария (копирование либы в не созданный host-out); первый verifier дал ложное срабатывание (имя исключения в комментарии хоста принято за обработчик) — урок: явно создавать выходные каталоги до первого использования и привязывать проверку перехвата к конструкции обработчика/метаданным, а путь подтверждать трассой. Категории: доказательство поведения, воспроизводимость, точность проверки. Пределы: один контролируемый InvalidOperationException на зафиксированной сборке; не распространяется на другие исключения, коллизии сентинеля на всём Int, конкурентное выполнение или cleanup при forced GC; освобождение GCHandle/очистка регистрации не доказывают освобождение runtime-thunk; новых проверок не проводилось. Сигнал завершения: `retrospective: complete`.", 1)
t = t[:i] + seg + t[j:]
i2 = t.index("\n### Step 47\n"); k2 = t.index("\n## Campaign outcome", i2)
seg2 = t[i2:k2]
a = seg2.index("status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 47 opening;")
b = seg2.index("не выполнялись.", a) + len("не выполнялись.")
new_git = (f"status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 47 opening, freeze, ACT accepted+closure; "
           f"attested pairs 28005ad8…/123a0acb…, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 46; ACT CLOSED accepted этой записью (completed+Lessons+closure одновременно); согласованный локальный автокоммит принятого шага 47 выполняется сразу после этой closure-записи узким манифестом (хеш — в отчёте исполнителя, послекоммитная правка этого файла не внесена); внешнего refresh в этом диспетче нет; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.")
seg2 = seg2[:a] + new_git + seg2[b:]
anchor_cf = "- .pdca/issue-104-105/rv1/step47/ → кандидат шага 47:"
assert seg2.count(anchor_cf) == 1
seg2 = seg2.replace(anchor_cf, f"- .pdca/issue-104-105/rv1/step47/{{retrospective-step47.md, retrospective-step47-ready.md, check-report-step47-accepted.md, check-independence-actual-runs-step47.md, make_ready47.py, build_retro_packet47.py, open_act_status47.py, close_act_status47.py, commit_local47.py}} → припиненные CHECK accepted, independence, ретроспектива шага 47, ACT-open/closure и локальный автокоммит (bookkeeping only)\n" + anchor_cf, 1)
t = t[:i2] + seg2 + t[k2:]
row = f"{NOW} | ACT | r1 | n=1 | retrospective pinned verbatim (ses_d45e69971fferHHDEk5f3zH9vk; сигнал: retrospective: complete); Step 47 ACT CLOSED accepted fault scope only (105-SYNC-FAULT-1..3 met at n=1/3 on first CHECK, no corrective rounds, no blocking candidate defects — one reproducible failure path: fixture callback really throws controlled InvalidOperationException invocation=1 arg=13, generated adapter catches it on the managed side and returns ABI sentinel -2147483647, generated stub stage12/kernel stage13 return it before consuming arithmetic with no stages 11/2/3 and would-be 85 not delivered, generated caller throws exactly one MixedFaultException after native return, post-CATCH native continuation proves no unwinding through the C ABI for this call, stderr empty; rooted handle acquired before registration, cleared after last use, freed exactly once before exit, same order in both success runs; scoped lend not used in this slice; backward-compatible met, successes 7->49 and 1000->6007 exit 0, verify47 67/67 exit 0, step-46 pins match; containment of other exceptions, whole-Int sentinel collision-freedom, missing-callback/acquire-denied, full eligibility, static ownership, concurrent ABA, forced-GC cleanup, movable-CLR/#34 claims and runtime-thunk release remain uncredited/open, #105 remains open; frozen candidate unchanged); record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate unchanged; outgoing counters N=47/r=1/n=1/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 47 authorized and executed immediately after this write with narrow explicit manifest incl. status + plan/boundary refs + observation/do-report/sources (compiler, samples incl. probes, fixture, bridge, host, inspector)/canonical faultsync.o+generated sources/scripts/logs incl. run logs and first-failed constructions, pending packet + ready receipt, CHECK accepted report, independence+retrospective pinned+ready (transient executables, shared libraries, dotnet build caches/obj/bin/out trees, build *-out executables/caches, *.bc intermediates, __pycache__/core/secrets excluded except canonical faultsync.o, reproducible sources/scripts/text evidence persist; status in commit = this snapshot; earlier accepted artifacts hash-checked only, not re-added; no candidate edits, no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests) | step47/retrospective-step47.md (sha256 {RETRO}); step47/check-report-step47-accepted.md (sha256 {ACC})\n"
assert t.endswith("\n")
t = t + row
open(STATUS, "w", encoding="utf-8").write(t)
print(f"ACT closed step47 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} retro={RETRO}")
