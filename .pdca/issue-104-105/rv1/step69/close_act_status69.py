import pathlib, hashlib, datetime, sys
root=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105')
s69=root/'.pdca/issue-104-105/rv1/step69'
status=root/'.pdca/status/issue-104-105.md'
text=status.read_text(encoding='utf-8'); orig=text
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
NOW=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
retro_sha=sha(s69/'retrospective-step69.md'); chk_sha=sha(s69/'check-report-step69-accepted.md')
print(f"now={NOW} retro={retro_sha} chk={chk_sha}")
i69=text.index("\n### Step 69\n"); i_end=text.index("\n## Campaign outcome\n", i69)
sec=text[i69:i_end]
def sec_repl(old,new,label):
    global sec
    c=sec.count(old); print(f"{label}: {c}")
    if c!=1: print("ABORT"); sys.exit(1)
    sec=sec.replace(old,new,1)
sec_repl("- phase: `ACT` · record: `open` · outcome: `accepted`",
         "- phase: `ACT` · record: `completed` · outcome: `accepted`", "phase-record")
as_=sec.index("#### ACT record\n\n")+len("#### ACT record\n\n")
ae=sec.index("\n\n#### Lessons learned", as_)
new_act=(f"`record: completed` · outcome: `accepted` (local Step 69 + whole-goal separately)\n\n"
f"Outcome (шаг 69): ACCEPTED локально по CHECK (ses_d44b45518ffenTfqcBVn6sd3gy при n=1/3; замороженный кандидат из check-receipt-step69-ready.md sha256 7f4e1ea5…3c8c0, привязан к attested паре c5344024…c4e18fa4). Приняты критерии локального шага: 105-G1-1 met (тот же физический слот 0, gen1 закрыт/gen9 жив; current допущен, старый получает NULL и отказ resume/ack до владения/кадра), 105-G1-2 met (300 отказов ×12 входов вторым потоком при pending без изменения состояния/владения; current повторно допущен; пост-комплишн stale не закрывает/не освобождает; вывод о недоступности — по ветке отказа того же исполняемого протокола), 105-G1-3 met (один claim/resume/extract, исходы 50/1043, cleanup ровно один раз). Блокирующих дефектов нет; verify69 86/86 exit 0 — репарсинг сохранённых свидетельств, не новый прогон; backward-compatible подтверждён vs HEAD и a35bd10c. Whole-goal отдельно ACCEPTED тем же CHECK: вся исходная цель #104/#105 принята (B1–B4 и gate #104 met в исходных границах; сохранность #104 met на wg104 scope шага 68 — 1001/1001, 0 расхождений, переиспользование обосновано в вердикте; остальные 105-* met в проверенных границах; 105-D2 met через закрытие G1 на исполняемой линии повторного использования слота; G2–G7 — сохранённые пределы, не расширения требований). Условие whole-goal PASS для STOP/done выполнено; отдельный CHECK и новый номер шага не нужны. Замороженный кандидат неизменен. Ретроспектива припинована дословно (step69/retrospective-step69.md, sha256 {retro_sha}). STOP/done фиксируется оркестратором только после этой ACT-closure и локального коммита; этим диспетчем done не объявляется.")
sec=sec[:as_]+new_act+sec[ae:]
ls=sec.index("#### Lessons learned\n\n")+len("#### Lessons learned\n\n")
le=sec.index("\n\n#### Revision history", ls)
new_lessons=(f"Ретроспектива: step69/retrospective-step69.md (sha256 {retro_sha}; дословный оригинал ses_d44b45518ffenTfqcBVn6sd3gy — сессия CHECK в retrospective mode; пакет: retrospective-step69-ready.md sha256 07490d7b7ca668fa55648bcef3cb2bbf4ec538ed1c7ea4c2d740c46f27bdc19a). "
f"Что сработало: библиотека побайтно та же, что на шаге 39, изменился только проверочный хост; одна трасса на процесс связала повторную выдачу слота, отказ старой идентичности при живой новой операции, единственный исход и однократное освобождение; проверка ветки отказа в сгенерированном коде объяснила недоступность новой операции старому входу; 86/86 — сверка сохранённых свидетельств, не дополнительный запуск. "
f"Что не сработало: первый запуск остановился до исполнения — сравнение сырых metadata blob приняло разные локальные индексы TypeRef за разные типы; вторая итерация — процессы exit 0, но runner ошибочно ждал ownershipActive=1 после исхода (токен жив, право на resume закрыто). "
f"Уроки: (1) эксперимент — связывать допуск, отказ, исход и cleanup одной идентичностью в одной трассе; отдельный успешный прогон не показывает отсутствие влияния отказа; (2) метаданные — между сборками сравнивать разрешённую идентичность типа, сырые blob сохранять для диагностики; (3) проверочный хост — отдельные ожидания для жизни токена и права на resume. "
f"Пределы: вывод ограничен проверенным перекрытием (второй поток предъявлял старый handle при pending новой операции); гонка release/create с успешным resolve и произвольные порядки GC не исследовались; исходы не меняет. Сигнал завершения: Ретроспектива шага 69 завершена.")
sec=sec[:ls]+new_lessons+sec[le:]
sec_repl("локальный автокоммит только после независимого принятия шага 69",
         "ACT CLOSED accepted этой записью (completed+Lessons+closure одновременно, split-вердикт припинен); согласованный локальный автокоммит принятого шага 69 выполняется сразу после этой closure-записи узким явным манифестом (хеш — в отчёте исполнителя, послекоммитная правка этого файла не внесена); внешнего refresh в этом диспетче нет; STOP/done объявляет оркестратор после closure+коммита; push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполняются", "git-state")
sec_repl("#### Git state",
         f"- .pdca/issue-104-105/rv1/step69/{{retrospective-step69.md, close_act_status69.py, commit_local69.py}} → припиненная дословно ретроспектива, ACT-closure bookkeeping и скрипт локального коммита (узкий манифест)\n\n#### Git state",
         "changed-append")
text=text[:i69]+sec+text[i_end:]
def repl(old,new,label):
    global text
    c=text.count(old); print(f"{label}: {c}")
    if c!=1: print("ABORT"); sys.exit(1)
    text=text.replace(old,new,1)
repl("ACT opened at n=1/3: Step 69 accepted (105-G1-1..3 met) and whole-goal separately accepted (105-D2 met via G1 closure); record open pending retrospective; STOP/done after retrospective + local commit",
     "(ACT closed accepted at n=1/3 (completed; retrospective pinned verbatim); Step 69 accepted and whole-goal separately accepted (105-D2 met via G1 closure); STOP/done recorded by orchestrator after this closure + local commit)", "steps-line-close")
row=(f"{NOW} | ACT | r1 | n=1 | retrospective pinned verbatim (ses_d44b45518ffenTfqcBVn6sd3gy; сигнал: Ретроспектива шага 69 завершена); Step 69 ACT CLOSED accepted (local 105-G1-1..3 met at n=1/3 — same physical slot0 gen1-closed/gen9-live, current admitted vs stale refused before ownership/frame access, second-thread hammer 300x12 refusals with live op untouched, exactly one outcome 50/1043 + exactly-once cleanup, no-access conclusion per refusal branch of same executable protocol; verify 86/86 exit 0 re-parse only; backward-compatible vs HEAD/a35bd10c); whole-goal separately ACCEPTED in same CHECK (105-D2 met via G1 closure on executable slot-reuse line; #104 gate met, #104 preservation met on wg104 scope 1001/1001 paths 0 divergences with reuse basis stated in verdict; other 105-* met in checked bounds; G2-G7 preserved limits not expanding requirements; STOP/done condition satisfied, separate CHECK/new step number not needed, remote CI not claimed); record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate unchanged; counters N=69/r=1/n=1/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 69 executed immediately after this write with narrow explicit manifest incl. status + plan-step69-boundary + observation/do-report + proto sources (compiler/bridge/sample/fixture/inspector/host69) + scripts (open/scaffold/patch/run/compat/verify/build_packet/freeze/copy/make_ready/build_retro/open_act/close_act/commit_local) + logs incl. run/verify/compat/first-failed/freeze-copy logs + build text artifacts (IR/descriptor/capability) + packets/receipts (pending+ready) + CHECK accepted + independence + retrospective pinned/ready (transient executables/shared libraries/caches/obj/bin/core/secrets excluded; status in commit = this snapshot; earlier accepted artifacts preserved, not re-added; no candidate edits, no post-commit edit, no external refresh this dispatch, no fetch/push/PR/provisioning/tests; done NOT declared here — orchestrator records STOP/done only after this closure+commit) | step69/retrospective-step69.md (sha256 {retro_sha}); step69/check-report-step69-accepted.md (sha256 {chk_sha})")
if not text.endswith("\n"): text+="\n"
text+=row+"\n"
status.write_text(text,encoding='utf-8')
print(f"wrote status {len(orig)}->{len(text)} now={NOW}")
