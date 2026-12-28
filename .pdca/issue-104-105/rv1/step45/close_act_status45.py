#!/usr/bin/env python3
"""Step 45 sole writer ACT closure: pin literal retrospective, fill ACT record
+ Lessons learned + Git state + closure progress row in ONE status update.
No candidate edits, no next-step opening, no external refresh."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
STEP = WT + "/.pdca/issue-104-105/rv1/step45"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD = "b0e56ada0a60f536feee31d1c1eaeedc534a9bf2"
RETRO = "4cb0d063c285d1a77232dec68e827407b1600311c7e7aa20427fa39f2c671cf3"
ACC = "a98cb165260aeb94329755b1eef8804719e9905048d4a4e4383df64411e6d965"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
assert sha(STEP + "/retrospective-step45.md") == RETRO
assert sha(STEP + "/check-report-step45-accepted.md") == ACC
pre = sha(STATUS)
assert pre == "0c2b30b4f3156821b4cde33ba659497bc4038ce0064d4d7b85c2a40600ddd0a5", pre
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=WT, capture_output=True, text=True).stdout.strip()
assert head == HEAD, head
t = open(STATUS, encoding="utf-8").read()
i = t.index("\n### Step 45\n"); j = t.index("\n#### Changed files", i); k = t.index("\n## Campaign outcome", i)
seg = t[i:j]
old_act = "\n#### ACT record\n\nACT открыт принятым вердиктом этой записью, record остаётся OPEN до ретроспективы; коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 46 не открыт.\n"
assert seg.count(old_act) == 1, seg.count(old_act)
seg = seg.replace(old_act, "\n#### ACT record\n\n`record: completed` · outcome: `accepted`\n\nOutcome (шаг 45): ACCEPTED по независимому CHECK на первом CHECK (ses_d46034f82ffe83QMOURp78lfFm при n=1/3; corrective rounds не было). Принят только результат batch crossover с сохранённым отрицательным итогом: точка смены преимущества не установлена ни с принудительной blocking GC, ни без неё; 105-CROSSOVER-1 met (verify exit 0 IL/native==модель, контрольные точки совпадают; ordinary P/Invoke без SuppressGCTransition по метаданным обеих сборок; alloc-дельта 0 в 2928 интервалах серии A, вызовов в теле native нет; отличия от #62 задокументированы), 105-CROSSOVER-2 met (A forced 3298/3306 пар == forcedCalls; B 60 трасс по интервалам batch vs inner/outer окон, uncertain не наблюдалось при ≤1752 нс/≤41 нс; control без подтверждённых окон внутри интервалов — не утверждение об отсутствии обычной GC), 105-CROSSOVER-3 met (verify45 35/35 exit 0 по всем 12 сочетаниям размер×режим; batch0 +6.197 [+6.053,+6.300] без forced GC и +8.010 [+7.698,+8.339] нс/batch с forced GC разрешены; все десять ненулевых первичных интервалов включают ноль — неубедительны, границы не ноль; batch0 контроль вызова; интерполяции нет; неблокирующее подтверждённое замечание paired/bootstrap: forced paired-квартиль различает минус только на 65536, bootstrap начиная с 4096 — чувствительность к методу, первичный вывод верен), backward-compatible met (diffs vs HEAD/task-start exit 0 только .pdca/, baseline 32 passed не full gate). Verifier 35/35 PASS; compat PASS. Предел доказательства — первичная квартильная граница на этом хосте/runtime/сборке: серия A меряет полные пути, не эффект отдельной паузы; серия B классифицирует перекрытия stamped-ядрами и не подменяет основной замер; отсутствие crossover не доказано; полная 105-S2 с forced-GC условиями, lend/lend mutable, eligibility, containment на отказных путях, concurrent ABA и cleanup под forced GC не подтверждаются и не засчитываются; 105-S2 за пределами среза и #105 в целом остаются открыты. Ретроспектива припинована дословно (step45/retrospective-step45.md, sha256 " + RETRO + ").\n", 1)
old_less = "pending: retrospective not yet conducted"
assert seg.count(old_less) == 1
seg = seg.replace(old_less, "Ретроспектива: step45/retrospective-step45.md (дословный оригинал ses_d46034f82ffe83QMOURp78lfFm — сессия CHECK в retrospective mode; пакет: retrospective-step45-ready.md sha256 bcce8d96dc35c54fda624c38d2b8ef9e740041553daec2d5e4347d8e5dda5f26). Что сработало: основной замер без меток и отдельная серия с метками ответили на разные вопросы (стоимость завершённого batch vs пересечение паузы GC); разделение существенным — метки ×1.85 на batch16 и ×1.05 на крупных batch; CHECK опирался на трассы, сверку с моделью и пересчёт всех 12 сочетаний размера и режима. Что не сработало: ошибки сборки, имени DLL и разбора футера журнала в первых попытках (сохранены в logs/first-failed/, сырые замеры исправлением анализатора не тронуты); сводка paired/bootstrap скрыла различие методов (при forced GC парная квартильная оценка различила минус только на 65536, bootstrap уже на 4096), затруднив чтение. Уроки: (1) инструментирование с заметной стоимостью измерять отдельно и не переносить диагностические длительности в основной результат; (2) разводить по строкам основной критерий различимости, парную оценку и bootstrap с явными размерами различимого знака; (3) перед длинной серией коротким прогоном проверять сборку, запуск фактической DLL и разбор полного журнала включая футер, неудачные прогоны отдельно от выборки. Категории: измерения, отчётность, воспроизводимость. Пределы: на хосте/сборке различим только batch0-контроль; не доказывает отсутствие crossover или общий причинный эффект GC; не распространяется на весь 105-S2/#105. Сигнал: ретроспектива шага 45 завершена.", 1)
t = t[:i] + seg + t[j:]
i2 = t.index("\n### Step 45\n"); k2 = t.index("\n## Campaign outcome", i2)
seg2 = t[i2:k2]
a = seg2.index("status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 45 opening;")
b = seg2.index("не выполнялись.", a) + len("не выполнялись.")
new_git = (f"status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 45 opening, freeze, ACT accepted+closure; "
           f"attested pairs e4acb13e…/adfa6574…, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 44; ACT CLOSED accepted этой записью (completed+Lessons+closure одновременно); согласованный локальный автокоммит принятого шага 45 выполняется сразу после этой closure-записи узким манифестом (хеш — в отчёте исполнителя, послекоммитная правка этого файла не внесена); внешнего refresh в этом диспетче нет; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.")
seg2 = seg2[:a] + new_git + seg2[b:]
anchor_cf = "- .pdca/issue-104-105/rv1/step45/ → кандидат шага 45:"
assert seg2.count(anchor_cf) == 1
seg2 = seg2.replace(anchor_cf, f"- .pdca/issue-104-105/rv1/step45/{{retrospective-step45.md, retrospective-step45-ready.md, check-report-step45-accepted.md, check-independence-actual-runs-step45.md, make_ready45.py, build_retro_packet45.py, open_act_status45.py, close_act_status45.py, commit_local45.py}} → припиненные CHECK accepted, independence, ретроспектива шага 45, ACT-open/closure и локальный автокоммит (bookkeeping only)\n" + anchor_cf, 1)
t = t[:i2] + seg2 + t[k2:]
row = f"{NOW} | ACT | r1 | n=1 | retrospective pinned verbatim (ses_d46034f82ffe83QMOURp78lfFm; сигнал: ретроспектива шага 45 завершена); Step 45 ACT CLOSED accepted batch-crossover scope only (105-CROSSOVER-1..3 met at n=1/3 on first CHECK, no corrective rounds, one non-blocking confirmed remark on paired/bootstrap wording — crossover point NOT established with or without forced blocking GC, distinguishable sign only at control batch0 (+6.197ns/batch [+6.053,+6.300] control, +8.010 [+7.698,+8.339] forced), all ten non-zero primary intervals include zero/inconclusive-not-zero, batch0 call control, no interpolation, paired quartile forced resolves only 65536 vs bootstrap from 4096 as method sensitivity not claimed; full 105-S2 incl. forced-GC conditions, lend/lend mutable, eligibility, failure-path containment, concurrent ABA and cleanup under forced GC remain uncredited/open, absence of crossover not proven, #105 remains open; frozen candidate unchanged); record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate unchanged; outgoing counters N=45/r=1/n=1/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 45 authorized and executed immediately after this write with narrow explicit manifest incl. status + plan/boundary refs + observation/do-report/sources (timing+classify hosts, kernels+stamp, inspector, calibrator)/canonical kernel.o+kernel_classify.o/scripts/logs incl. runsA/runsB text logs and first-failed constructions, pending packet + ready receipt, CHECK accepted report, independence+retrospective pinned+ready (transient executables, shared libraries, dotnet build caches/obj/bin/out trees, build *-out executables/caches, *.opt.bc/*.bin/*.nettrace, __pycache__/core/secrets excluded except canonical .o objects, reproducible sources/scripts/text evidence persist; status in commit = this snapshot; earlier accepted artifacts hash-checked only, not re-added; no candidate edits, no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests) | step45/retrospective-step45.md (sha256 {RETRO}); step45/check-report-step45-accepted.md (sha256 {ACC})\n"
assert t.endswith("\n")
t = t + row
open(STATUS, "w", encoding="utf-8").write(t)
print(f"ACT closed step45 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} retro={RETRO}")
