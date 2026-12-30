import pathlib, hashlib, datetime, sys
root=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105')
s68=root/'.pdca/issue-104-105/rv1/step68'
status=root/'.pdca/status/issue-104-105.md'
text=status.read_text(encoding='utf-8'); orig=text
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
NOW=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
chk_sha=sha(s68/'check-report-step68-accepted.md'); ind_sha=sha(s68/'check-independence-actual-runs-step68.md'); retro_sha=sha(s68/'retrospective-step68-ready.md')
print(f"now={NOW} chk={chk_sha} ind={ind_sha} retro={retro_sha}")
i68=text.index("\n### Step 68\n"); i_end=text.index("\n## Campaign outcome\n", i68)
sec=text[i68:i_end]
def sec_repl(old,new,label):
    global sec
    c=sec.count(old); print(f"{label}: {c}")
    if c!=1: print("ABORT"); sys.exit(1)
    sec=sec.replace(old,new,1)
sec_repl("- phase: `DO` · record: `open` · outcome: `pending`",
         "- phase: `ACT` · record: `open` · outcome: `accepted`", "phase")
# CHECK record slice replace
cs=sec.index("#### CHECK record\n\n")+len("#### CHECK record\n\n")
ce=sec.index("\n\n#### ACT record", cs)
new_check=(f"CHECK recheck выполнен при n=2 (ses_d44c7aed9ffe7kyut357TCOXyT; припинен дословно: .pdca/issue-104-105/rv1/step68/check-report-step68-accepted.md (sha256 {chk_sha}): вердикт шага 68 `accepted` при N=68/r=1/n=2/3 на исправленном кандидате из check-receipt-step68-n2-ready.md sha256 68698da7…55d6, привязанном к аттестованной live freeze-паре 99a2fe88…6d46d3e (64 hex, оба экземпляра идентичны, cmp exit 0) — 105-FINAL-RESULT-1 met (§4 различает 425 из 444 окон со строго засчитанными метками и доказанную положительную нижнюю границу; one-mark граница 0; медианы 27392/30208 совпадают с step42 corrected summary; §8 на существующий лог), 105-FINAL-RESULT-2 met (границы доказательств сохранены, G1–G7 явны); ключ step68-native-progress-window-classification: повторение `refuted` на n=2/3, исправление №1 подтверждено, новых блокирующих дефектов нет; verify68_n2 51/51 exit 0 — проверка привязок/формулировок/compat, не новый прогон прототипа. "
f"Отдельный whole-goal вердикт того же CHECK: `not accepted` (STOP/done не достигнут) — gate #104 met (матрица шага 23 §B), сохранность #104 met на wg104 раунде 1 (1001 путь от коммита закрытия шага 23 до HEAD, 0 расхождений, только добавления; status исключён обоснованно), остальные 105-* met в проверенных границах, кроме 105-D2 `unverified` (G1: конкурентное переиспользование слота не показано ни шагами 34/55/39; пробел доказательства, не подтверждённый дефект) → маршрут на границу PLAN по plan-step68-boundary.md:22, без нового нумерованного шага ради whole-goal CHECK и без объявления кампании завершённой. "
f"Независимость actual-run (отдельно): step68/check-independence-actual-runs-step68.md (sha256 {ind_sha}; Executor ses_d44cc4e7effeVK5mqLooi7F3HB opencode-go/muse-ember-1.1#max 111 записей 0 ошибок vs CHECK ses_d44c7aed9ffe7kyut357TCOXyT openai/gpt-6.2-sol#high 18 записей 0 ошибок, live host DB read-only; разные модели на фактических прогонах, без alternate/failover). Счётчики N=68/r=1/n=2/3 неизменны")
sec=sec[:cs]+new_check+sec[ce:]
sec_repl("#### ACT record\n\n`pending`",
         f"#### ACT record\n\n`record: open` · outcome: `accepted` (local Step 68 scope only)\n\nACT открыт принятым локальным вердиктом шага 68 при n=2/3 (105-FINAL-RESULT-1..2 met на исправленном кандидате f95b7693…606b, привязанном к live freeze-паре 99a2fe88…6d46d3e; ключ step68-native-progress-window-classification закрыт fix 1, recurrence refuted). Whole-goal отдельно `not accepted`: кампания НЕ done, остаток 105-D2/G1 (конкурентное переиспользование слота retired token) возвращается на границу PLAN; сохранность #104 принята CHECK по wg104 раунду 1 в заявленном scope (1001 путь commit-tree rv1/, 0 расхождений). Замороженный кандидат неизменен; record остаётся OPEN pending retrospective; Step 68 phase field выровнен DO→ACT на фактическом переходе; retrospective-ready пакет подготовлен (только act.md §Retrospective verbatim + точные входы шага 68; без check.md/overlay; последняя строка — end marker): step68/retrospective-step68-ready.md (sha256 {retro_sha}). Step 69 не открыт/не выбран этим диспетчем, кампания не marked done, коммита ещё нет (поздний локальный автокоммит после retrospective closure — узким явным манифестом, не только status), внешнего refresh в этом диспетче нет.",
         "act-record")
sec_repl("#### Git state",
         f"- .pdca/issue-104-105/rv1/step68/{{check-report-step68-accepted.md, check-independence-actual-runs-step68.md, retrospective-step68-ready.md, build_retro_packet68.py, open_act_status68.py}} → припиненные CHECK accepted (split local/whole-goal), independence actual-runs, retrospective-ready пакет и ACT-open bookkeeping (без check.md/overlay)\n\n#### Git state",
         "changed-append")
text=text[:i68]+sec+text[i_end:]
def repl(old,new,label):
    global text
    c=text.count(old); print(f"{label}: {c}")
    if c!=1: print("ABORT"); sys.exit(1)
    text=text.replace(old,new,1)
repl("(corrective candidate FROZEN pending attestation at n=2; final-report-105.md sha256 f95b7693fddaa086ee178342596776ad581d4260fd511cf017670b1f681a606b; verify 51 PASS; wg104-preserved 1001 compared/0 divergences; overlay none)",
     "(ACT opened at n=2/3: local Step 68 accepted (105-FINAL-RESULT-1..2 met, recurrence refuted), whole-goal not accepted (105-D2→PLAN), record open pending retrospective; overlay none)", "steps-line-act")
rows=[f"{NOW} | ACT | r1 | n=2 | ACT opened for Step 68 (accepted local scope recorded at n=2/3: 105-FINAL-RESULT-1..2 met on corrected frozen candidate bound to live attested pair 99a2fe88…6d46d3e — §4 distinguishes 425 windows with strictly counted marks from proven positive lower bound (one-mark LB 0), medians 27392 all-444 / 30208 marked-subset per step42 corrected summary, §8 real log path; key step68-native-progress-window-classification recurrence refuted, fix 1 confirmed, no new blocking defects; verify68_n2 51/51 exit 0 bindings/wording/compat only); whole-goal separately not accepted (STOP/done not reached: #104 gate met, #104 preservation met on wg104 round 1 scope 1001 paths/0 divergences, 105-D2 unverified G1 -> PLAN boundary, other 105-* met in checked bounds, G2-G7 no mandatory extra coverage); actual-run independence pinned separately (DO ses_d44cc4e7effeVK5mqLooi7F3HB muse-ember-1.1#max 111 records vs CHECK ses_d44c7aed9ffe7kyut357TCOXyT gpt-6.2-sol#high 18 records, live host DB read-only, 0 errors); frozen candidate unchanged; record stays OPEN pending retrospective; Step 68 phase field aligned DO->ACT at actual transition; retrospective-ready packet prepared (only act.md Retrospective section verbatim + exact Step 68 scope inputs incl. pinned split verdict and independence attestation; no check contract/overlay; last line end marker verified); candidate/counters/history preserved, no product change, Step 69 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include corrected final-report + observation-n2 + do-report-n2 + verify/wg104 scripts and logs + n1-snapshots + builders (open/fix/collect/adapt/build_packet/freeze/copy/make_ready/build_retro/open_act) + packets/receipts (pending n1/n2 + ready n1/n2) + CHECK r1 + accepted report + independence pinned + retrospective pinned/ready, plan/checkpoint refs, not status alone), no external checkpoint refresh this dispatch | step68/retrospective-step68-ready.md (sha256 {retro_sha}); step68/check-report-step68-accepted.md (sha256 {chk_sha}); step68/check-independence-actual-runs-step68.md (sha256 {ind_sha}); .pdca/status/issue-104-105.md (§Step 68)"]
if not text.endswith("\n"): text+="\n"
text+="\n".join(rows)+"\n"
status.write_text(text,encoding='utf-8')
print(f"wrote status {len(orig)}->{len(text)} now={NOW}")
