import pathlib, hashlib, datetime, sys
root=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105')
s68=root/'.pdca/issue-104-105/rv1/step68'
status=root/'.pdca/status/issue-104-105.md'
text=status.read_text(encoding='utf-8'); orig=text
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
NOW=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
retro_sha=sha(s68/'retrospective-step68.md'); chk_sha=sha(s68/'check-report-step68-accepted.md')
print(f"now={NOW} retro={retro_sha} chk={chk_sha}")
i68=text.index("\n### Step 68\n"); i_end=text.index("\n## Campaign outcome\n", i68)
sec=text[i68:i_end]
def sec_repl(old,new,label):
    global sec
    c=sec.count(old); print(f"{label}: {c}")
    if c!=1: print("ABORT"); sys.exit(1)
    sec=sec.replace(old,new,1)
sec_repl("- phase: `ACT` · record: `open` · outcome: `accepted`",
         "- phase: `ACT` · record: `completed` · outcome: `accepted`", "phase-record")
# ACT record slice replace (opened text -> closed)
as_=sec.index("#### ACT record\n\n")+len("#### ACT record\n\n")
ae=sec.index("\n\n#### Lessons learned", as_)
new_act=(f"`record: completed` · outcome: `accepted` (local Step 68 scope only)\n\n"
f"Outcome (шаг 68): ACCEPTED локально по recheck CHECK (ses_d44c7aed9ffe7kyut357TCOXyT при n=2/3; исправленный кандидат из check-receipt-step68-n2-ready.md sha256 68698da7…55d6, привязан к live аттестованной паре 99a2fe88…6d46d3e). Приняты только критерии локального шага: 105-FINAL-RESULT-1 met (исправленная граница выборки native progress: 425/444 окон со строго засчитанными метками, one-mark строгая нижняя граница 0, медианы 27392 по всем 444 и 30208 по подмножеству с метками; ключ step68-native-progress-window-classification — recurrence refuted, fix 1 подтверждён; §8 на фактический logs/verify-step68.log), 105-FINAL-RESULT-2 met (миграция только в after, ранняя доставка без зачёта, наблюдённые race/GC-порядки, последовательный retired-refusal, runtime lend; G1–G7 явны). Whole-goal отдельно НЕ принят: STOP/done не достигнут; gate #104 met, сохранность #104 met на wg104 раунде 1 (1001 путь commit-tree шага 23, 0 расхождений, в заявленном scope), остальные 105-* met в проверенных границах, 105-D2 unverified (G1 конкурентное переиспользование слота) → граница PLAN, без нового номера ради whole-goal CHECK. verify68_n2 51/51 exit 0 (привязки/формулировки/compat, не новый прогон). Замороженный кандидат неизменен. Ретроспектива припинована дословно (step68/retrospective-step68.md, sha256 {retro_sha}).")
sec=sec[:as_]+new_act+sec[ae:]
# Lessons learned slice replace
ls=sec.index("#### Lessons learned\n\n")+len("#### Lessons learned\n\n")
le=sec.index("\n\n#### Revision history", ls)
new_lessons=(f"Ретроспектива: step68/retrospective-step68.md (sha256 {retro_sha}; дословный оригинал ses_d44c7aed9ffe7kyut357TCOXyT — сессия CHECK в retrospective mode; пакет: retrospective-step68-ready.md sha256 08ba7091287c78a3b31b521dea94eba097d01e1b10610ac5659515434a650f47). "
f"Что сработало: независимый CHECK обнаружил смысловую ошибку при зелёном верификаторе 42/42; сохранённый пересчёт шага 42 позволил исправить отчёт без повторного замера; отдельная сверка дерева закрытия #104 подтвердила сохранность всех 1001 пути без повторного запуска #104. "
f"Что не сработало: при переносе окна с метками стали «окнами с прогрессом» при LB 0 для одного; проверка confined-to-.pdca не отвечала на сохранность внутри области; первый запуск исправленного верификатора дал NameError и временно перезаписал старый лог (снимок восстановил без потери истории). "
f"Уроки: (1) интерпретация замеров — переносить число с определением выборки, единицей и границей вывода, проверять значение, а не только совпадение числа; (2) сохранность результата — использовать дерево закрытия/принятый манифест с явным исключением обновляемого статуса; (3) история попыток — отдельный путь журнала новой попытке до первого запуска. "
f"Пределы: разбор только шага 68, исходы не меняет; последовательный retired-refusal не отвечает на конкурентный вопрос 105-D2, пробел не устанавливает дефект реализации. Сигнал завершения: Ретроспектива завершена.")
sec=sec[:ls]+new_lessons+sec[le:]
# Git state phrase inside slice
if "локальный автокоммит только после независимого принятия шага 68" in sec:
    sec_repl("локальный автокоммит только после независимого принятия шага 68",
             "ACT CLOSED accepted этой записью (completed+Lessons+closure одновременно); согласованный локальный автокоммит принятого шага 68 выполняется сразу после этой closure-записи узким явным манифестом (хеш — в отчёте исполнителя, послекоммитная правка этого файла не внесена); внешнего refresh в этом диспетче нет; push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполняются", "git-state")
else:
    print("git-state phrase not found in slice (acceptable, will note)")
    # append note before Progress log heading in slice
    sec_repl("#### Progress log",
             "ACT CLOSED accepted этой записью (completed+Lessons+closure одновременно); согласованный локальный автокоммит принятого шага 68 выполняется сразу после этой closure-записи узким явным манифестом (хеш — в отчёте исполнителя, послекоммитная правка этого файла не внесена); внешнего refresh в этом диспетче нет; push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполняются.\n\n#### Progress log",
             "git-state-append")
text=text[:i68]+sec+text[i_end:]
def repl(old,new,label):
    global text
    c=text.count(old); print(f"{label}: {c}")
    if c!=1: print("ABORT"); sys.exit(1)
    text=text.replace(old,new,1)
repl("(ACT opened at n=2/3: local Step 68 accepted (105-FINAL-RESULT-1..2 met, recurrence refuted), whole-goal not accepted (105-D2→PLAN), record open pending retrospective; overlay none)",
     "(ACT closed accepted local scope at n=2/3 (completed; retrospective pinned verbatim); whole-goal not accepted: 105-D2→PLAN boundary, campaign not done; overlay none)", "steps-line-close")
row=(f"{NOW} | ACT | r1 | n=2 | retrospective pinned verbatim (ses_d44c7aed9ffe7kyut357TCOXyT; сигнал: Ретроспектива завершена); Step 68 ACT CLOSED accepted local report scope only (105-FINAL-RESULT-1..2 met at n=2/3 on recheck, key step68-native-progress-window-classification fix 1 confirmed recurrence refuted — §4 distinguishes 425 strictly-counted-mark windows from proven positive LB (one-mark LB 0), medians 27392 all-444 / 30208 marked-subset preserved labelled, §8 real log path; verify68_n2 51/51 exit 0; wg104-preserved-since-step23 round 1 in stated commit-tree scope 1001 compared/0 divergences accepted by CHECK as preservation met within that scope); whole-goal separately NOT accepted (STOP/done not reached: #104 gate+preservation met in stated scope, other 105-* met in checked bounds, 105-D2 unverified G1 concurrent slot reuse -> PLAN boundary per plan-step68-boundary.md:22, G2-G7 limits preserved, no done declaration); record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate unchanged; outgoing counters N=68/r=1/n=2/3 kept, no next step opened/chosen in this dispatch (planner boundary decision for step 69 105-D2 is subsequent, not here); local autocommit of accepted Step 68 authorized and executed immediately after this write with narrow explicit manifest incl. status + plan-step68-boundary + final report/observation-n2/do-report-n2 + sources/scripts (open/fix/collect/adapt/verify/build_packet/freeze/copy/make_ready/build_retro/open_act/close_act/commit_local + preserve/open_corrective) + logs incl. verify/wg104/first-failed/freeze-copy logs + n1-snapshots + packets/receipts + CHECK r1/accepted + independence + retrospective pinned/ready (transient executables/shared libraries/caches/core/secrets excluded — none present in step68 text evidence; status in commit = this snapshot; earlier accepted artifacts preserved via wg104 commit-tree comparison, not re-added; no candidate edits, no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests) | step68/retrospective-step68.md (sha256 {retro_sha}); step68/check-report-step68-accepted.md (sha256 {chk_sha})")
if not text.endswith("\n"): text+="\n"
text+=row+"\n"
status.write_text(text,encoding='utf-8')
print(f"wrote status {len(orig)}->{len(text)} now={NOW}")
