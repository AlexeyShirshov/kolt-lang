import pathlib, hashlib, datetime, sys
root=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105')
s69=root/'.pdca/issue-104-105/rv1/step69'
status=root/'.pdca/status/issue-104-105.md'
text=status.read_text(encoding='utf-8'); orig=text
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
NOW=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
chk_sha=sha(s69/'check-report-step69-accepted.md'); ind_sha=sha(s69/'check-independence-actual-runs-step69.md'); retro_sha=sha(s69/'retrospective-step69-ready.md')
print(f"now={NOW} chk={chk_sha} ind={ind_sha} retro={retro_sha}")
i69=text.index("\n### Step 69\n"); i_end=text.index("\n## Campaign outcome\n", i69)
sec=text[i69:i_end]
def sec_repl(old,new,label):
    global sec
    c=sec.count(old); print(f"{label}: {c}")
    if c!=1: print("ABORT"); sys.exit(1)
    sec=sec.replace(old,new,1)
sec_repl("- phase: `DO` · record: `open` · outcome: `pending`",
         "- phase: `ACT` · record: `open` · outcome: `accepted`", "phase")
cs=sec.index("#### CHECK record\n\n")+len("#### CHECK record\n\n")
ce=sec.index("\n\n#### ACT record", cs)
new_check=(f"CHECK выполнен при n=1 (ses_d44b45518ffenTfqcBVn6sd3gy; припинен дословно: .pdca/issue-104-105/rv1/step69/check-report-step69-accepted.md (sha256 {chk_sha}): вердикт шага 69 `accepted` при N=69/r=1/n=1/3 на замороженном кандидате из check-receipt-step69-ready.md sha256 7f4e1ea5…3c8c0, привязанном к аттестованной live freeze-паре c5344024…c4e18fa4 (64 hex, оба экземпляра идентичны, cmp exit 0) — 105-G1-1 met (тот же физический слот 0: gen1/0x8 закрыт+освобождён, gen9/0x48 жив; current допущен к слоту/кадру, старый получает NULL и отказ resume/ack до владения/кадра), 105-G1-2 met (второй OS-поток: 300 отказов на каждом из 12 входов при pending; состояние/владение неизменны; current повторно допущен; пост-комплишн stale не может закрыть/освободить;мост перепроверяет поколение на каждом входе, отклонённый путь указателя не получает — без прямого наблюдения за каждым обращением к памяти, вывод о недоступности по ветке отказа того же исполняемого протокола), 105-G1-3 met (тот же Task/handle/кадр цикла 9 через CLR continuation в generated Kolt-путь: один claim/resume/extract, итоги 50 и 1043; кадры, rooted handle и токен освобождены ровно один раз, активных записей не осталось); блокирующих дефектов нет; verify69 reparse 86/86 exit 0 (не новый прогон); backward-compatible vs HEAD и a35bd10c подтверждён. "
f"Отдельный whole-goal вердикт того же CHECK: вся исходная цель #104/#105 `accepted` — B1–B4 и gate #104 остаются met в исходных границах (check-report-step1-accepted.md:5–10; step23 accepted §B), остальные 105-* met в проверенных границах (step68 check r1 матрица), сохранность #104 met на wg104 scope шага 68 (1001/1001 путей, 0 расхождений/пропусков; переиспользование обосновано: после сверки коммит шага 68 ограничен его отчётом/свидетельствами, на заморозке шага 69 добавлены только изолированные материалы и status), 105-D2 met (шаг 68 покрывает outcome/ack порядки incl. inline/claim/GC-гонки в проверенных границах; шаг 69 закрывает G1 на исполняемой линии повторного использования слота; G2–G7 не расширяют исходные требования). Условие whole-goal PASS для STOP/done выполнено; отдельный CHECK/новый номер не нужны; удалённый CI не заявлен, push/PR/публикация не разрешены. "
f"Независимость actual-run (отдельно): step69/check-independence-actual-runs-step69.md (sha256 {ind_sha}; Executor ses_d44ba45a5ffe4uh19xQxC0EqeU opencode-go/muse-ember-1.1#max 83 записей 0 ошибок vs CHECK ses_d44b45518ffenTfqcBVn6sd3gy openai/gpt-6.2-sol#high 14 записей 0 ошибок, live host DB read-only; разные модели на фактических прогонах, без alternate/failover). Счётчики N=69/r=1/n=1/3 неизменны")
sec=sec[:cs]+new_check+sec[ce:]
sec_repl("#### ACT record\n\n`pending`",
         f"#### ACT record\n\n`record: open` · outcome: `accepted` (local Step 69 + whole-goal separately)\n\nACT открыт принятым split-вердиктом шага 69 при n=1/3 (список выше; замороженный кандидат observation d053bba6…11854e3d / ready receipt 7f4e1ea5…3c8c0 на attested паре c5344024…c4e18fa4). Приняты критерии локального шага: 105-G1-1..3 met (тот же слот, отказ старой идентичности до доступа при живой новой операции, ровно один исход и один cleanup). Whole-goal отдельно принят тем же CHECK: вся исходная цель #104/#105 `accepted` (105-D2 met через закрытие G1; #104 gate+сохранность met в заявленных scope; остальные 105-* met в проверенных границах; G2–G7 — явные пределы, не блокирующие расширения требований). Условие STOP/done выполнено по CHECK, но STOP/done фиксируется только после retrospective closure и локального автокоммита в последующих диспетчах — этим диспетчем done НЕ объявляется. Замороженный кандидат неизменен; record остаётся OPEN pending retrospective; Step 69 phase field выровнен DO→ACT на фактическом переходе; retrospective-ready пакет подготовлен (только act.md §Retrospective verbatim + точные входы шага 69; без check.md/overlay; последняя строка — end marker): step69/retrospective-step69-ready.md (sha256 {retro_sha}). Следующий шаг не открыт/не выбран, внешнего refresh в этом диспетче нет, коммита до retrospective нет.",
         "act-record")
sec_repl("#### Git state",
         f"- .pdca/issue-104-105/rv1/step69/{{check-report-step69-accepted.md, check-independence-actual-runs-step69.md, retrospective-step69-ready.md, build_retro_packet69.py, open_act_status69.py}} → припиненные CHECK accepted (split local/whole-goal), independence actual-runs, retrospective-ready пакет и ACT-open bookkeeping (без check.md/overlay)\n\n#### Git state",
         "changed-append")
text=text[:i69]+sec+text[i_end:]
def repl(old,new,label):
    global text
    c=text.count(old); print(f"{label}: {c}")
    if c!=1: print("ABORT"); sys.exit(1)
    text=text.replace(old,new,1)
repl("Step 69 candidate FROZEN pending attestation (observation sha256 d053bba6…11854e3d; verify 86/86 PASS; compat PASS)",
     "ACT opened at n=1/3: Step 69 accepted (105-G1-1..3 met) and whole-goal separately accepted (105-D2 met via G1 closure); record open pending retrospective; STOP/done after retrospective + local commit", "form-line-act")
rows=[f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 69 (accepted verdicts recorded at n=1/3: local 105-G1-1..3 met on frozen candidate bound to attested pair c5344024…c4e18fa4 — same physical slot0 gen1-closed/gen9-live, current admitted vs stale refused before ownership/frame access, hammer second thread 300x12 refusals with live op untouched, exactly one outcome 50/1043 + exactly-once cleanup; G1-2 no-access conclusion rests on the refusal branch of the same executable protocol per CHECK); whole-goal separately accepted in same CHECK (105-D2 met via G1 closure; #104 gate met step23 §B, #104 preservation met on wg104 round-1 scope 1001/1001 paths 0 divergences reused with stated basis; other 105-* met in checked bounds; G2-G7 preserved limits; STOP/done condition satisfied but done declaration deferred to after retrospective closure + local autocommit per dispatch instruction); actual-run independence pinned separately (Executor ses_d44ba45a5ffe4uh19xQxC0EqeU muse-ember-1.1#max 83 records vs CHECK ses_d44b45518ffenTfqcBVn6sd3gy gpt-6.2-sol#high 14 records, live host DB read-only, 0 errors, no failover); frozen candidate unchanged; record stays OPEN pending retrospective; Step 69 phase field aligned DO->ACT at actual transition; retrospective-ready packet prepared (only act.md Retrospective section verbatim + exact Step 69 scope inputs incl. pinned split verdict and independence attestation; no check contract/overlay; last line end marker verified); counters/history preserved, no product change, no next step opened/chosen, no commit yet (later autocommit after retrospective closure must include step69 proto/host/scripts/logs + packets/receipts pending+ready + CHECK accepted + independence pinned + retrospective pinned/ready + builders (open/scaffold/patch/run/compat/verify/build_packet/freeze/copy/make_ready/build_retro/open_act) + plan69 refs, not status alone), no external checkpoint refresh this dispatch | step69/retrospective-step69-ready.md (sha256 {retro_sha}); step69/check-report-step69-accepted.md (sha256 {chk_sha}); step69/check-independence-actual-runs-step69.md (sha256 {ind_sha}); .pdca/status/issue-104-105.md (§Step 69)"]
if not text.endswith("\n"): text+="\n"
text+="\n".join(rows)+"\n"
status.write_text(text,encoding='utf-8')
print(f"wrote status {len(orig)}->{len(text)} now={NOW}")
