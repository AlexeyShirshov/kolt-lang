import pathlib, hashlib, datetime, sys
root=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105')
s68=root/'.pdca/issue-104-105/rv1/step68'
status=root/'.pdca/status/issue-104-105.md'
text=status.read_text(encoding='utf-8'); orig=text
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
NOW=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
rep_sha=sha(s68/'final-report-105.md'); obs_sha=sha(s68/'observation-step68-n2.md'); do_sha=sha(s68/'do-report-step68-n2.md')
pkt_sha=sha(s68/'check-packet-step68-n2-pending-attestation.md'); vlog_sha=sha(s68/'logs/verify-step68-n2.log')
wg_sha=sha(s68/'logs/wg104-preserved-step68.log'); chk_sha=sha(s68/'check-report-step68-r1.md')
print(f"now={NOW} rep={rep_sha} obs={obs_sha} do={do_sha} pkt={pkt_sha} vlog={vlog_sha} wg={wg_sha} chk={chk_sha}")
# --- locate Step 68 section slice ---
i68=text.index("\n### Step 68\n")
i_end=text.index("\n## Campaign outcome\n", i68)
sec=text[i68:i_end]
def sec_repl(old,new,label):
    global sec
    c=sec.count(old); print(f"{label}: {c}")
    if c!=1: print("ABORT"); sys.exit(1)
    sec=sec.replace(old,new,1)

new_do=(f"Corrective кандидат заморожен при n=2 pending primary attestation + recheck CHECK: .pdca/issue-104-105/rv1/step68/final-report-105.md (sha256 {rep_sha}); "
f"observation-step68-n2.md (sha256 {obs_sha}); do-report-step68-n2.md (sha256 {do_sha}); check-packet-step68-n2-pending-attestation.md (sha256 {pkt_sha}, PENDING attestation, не ready receipt). "
f"Фикс дефекта step68-native-progress-window-classification (CHECK r1 pinned step68/check-report-step68-r1.md sha256 {chk_sha}, первое подтверждение при n=1, фиксов до n=2: 0; снимки n=1 в n1-snapshots/manifest.log sha256 8fe9cad6…): §4 теперь называет 425/444 окнами со строго засчитанными метками (одно окно — одна строго засчитанная метка, строгая нижняя граница 0 итераций; положительное число итераций не доказано для каждого marked-окна), медианы 27392 по всем 444 окнам и 30208 по подмножеству из 425 окон с метками сохранены с верными подписями по step42 corrected summary/check; §8 ссылается на фактический logs/verify-step68.log. Остальной отчёт n=1 не менялся. "
f"Evidence-only wg104-preserved-since-step23 раунд 1 (logs/wg104-preserved-step68.log sha256 {wg_sha}): scope = дерево коммита закрытия шага 23 65a4c180e… под rv1/ (1001 путь; исчерпывающего манифеста в отчёте шага 23 нет — 19 hash-пинов, предел заявлен; живой status исключён); blob-сравнение с HEAD 1001 compared, 0 divergences, diff только A:8611; #104 не перезапускался. "
f"verify68_n2 51 PASS exit 0 (logs/verify-step68-n2.log sha256 {vlog_sha}; первый запуск exit 1 NameError адаптера сохранён logs/first-failed/, кандидат между проходами не менялся; n=1 лог восстановлен из снимка e9a6a354…). Compat cumulative a35..HEAD 9613 путей и working-diff только .pdca/. Whole-goal 105-D2 остаётся unverified (G1 → PLAN по CHECK r1), production/ABA/static/containment не заявляются. Вердикт принадлежит recheck CHECK.")
# replace DO result paragraph: from 'Corrective DO at n=2 in progress' up to blank line before #### CHECK record
start=sec.index("Corrective DO at n=2 in progress")
end=sec.index("\n\n#### CHECK record", start)
print(f"do-paragraph slice chars {end-start}")
sec=sec[:start]+new_do+sec[end:]
sec_repl("`not run: candidate frozen pending primary attestation (Step 68)`",
         f"CHECK r1 выполнен при n=1 (ses_d44c7aed9ffe7kyut357TCOXyT; припинен дословно step68/check-report-step68-r1.md sha256 {chk_sha}): шаг 68 `not accepted` (105-FINAL-RESULT-1 unmet по ключу step68-native-progress-window-classification; 105-FINAL-RESULT-2 met), whole-goal отдельно `not accepted` (STOP/done не достигнут; #104 gate met, сохранность #104 unverified→evidence-only раунд 1 выполнен в n=2, 105-D2 unverified/G1→PLAN). Recheck при n=2 не запускался (кандидат frozen pending attestation).",
         "check-record")
sec_repl("#### Defect history\n\nnone\n",
         "#### Defect history\n\n- step68-native-progress-window-classification | observed N=68/r=1/n=1 (CHECK r1 confirmed, first occurrence); fixes applied: 1 (corrective DO n=2, report/status bindings only, no rerun; observation-step68-n2.md) | evidence: step68/check-report-step68-r1.md; step68/logs/verify-step68-n2.log; step42/logs/analysis42-corrected-summary.log:2 | last recurrence/escalation: none (first fix, recheck pending)\n",
         "defect-history")
# changed files: append n2 bullets before Git state heading inside Step 68 slice
sec_repl("#### Git state",
         "- .pdca/issue-104-105/rv1/step68/{check-report-step68-r1.md, observation-step68-n2.md, do-report-step68-n2.md, wg104-preserved-manifest-step68.json} → припиненный CHECK r1, corrective observation/do-report n=2, wg104-манифест\n- .pdca/issue-104-105/rv1/step68/{preserve_n1_68.py, open_corrective68.py, fix_report68.py, collect_wg104_preserved68.py, adapt_verify68_n2.py, verify68_n2.py, build_packet68_n2.py, freeze_status68_n2.py, copy_checkpoint_freeze68_n2.py} → corrective-скрипты n=2\n- .pdca/issue-104-105/rv1/step68/{n1-snapshots/, logs/verify-step68-n2.log, logs/wg104-preserved-step68.log, logs/first-failed/verify68-n2-firstpass.log, logs/external-checkpoint-copy-freeze-step68-n2.log} → снимки n=1, свидетельства n=2\n\n#### Git state",
         "changed-append")
text=text[:i68]+sec+text[i_end:]
# Steps line freeze segment (outside section)
def repl(old,new,label):
    global text
    c=text.count(old); print(f"{label}: {c}")
    if c!=1: print("ABORT"); sys.exit(1)
    text=text.replace(old,new,1)
repl("(corrective DO at n=2 started, n=1 snapshots preserved (n1-snapshots/manifest.log sha256 8fe9cad6…); CHECK r1 not accepted (105-FINAL-RESULT-1 unmet, key step68-native-progress-window-classification); overlay none)",
     f"(corrective candidate FROZEN pending attestation at n=2; final-report-105.md sha256 {rep_sha}; verify 51 PASS; wg104-preserved 1001 compared/0 divergences; overlay none)", "steps-line-n2")
rows=[]
rows.append(f"{NOW} | DO | r1 | n=2 | source-dependent evidence recorded (corrective; recording-time row): CHECK r1 key step68-native-progress-window-classification fixed in final-report-105.md §4 only from preserved Step 42 recomputation — 425/444 now windows with strictly counted marks (one-mark window strict LB 0, positive iteration progress not proven for every marked window; step42/logs/analysis42-corrected-summary.log:2 + step42/check-report-step42-accepted.md), medians preserved labelled 27392 over all 444 windows / 30208 over the 425 marked-window subset; §8 log path fixed logs/verify68-summary.log -> logs/verify-step68.log; evidence-only wg104-preserved-since-step23 round 1: scope=all 1001 paths at Step 23 closure commit 65a4c180e8251d6e7321ae925b1e27329a9c28de under .pdca/issue-104-105/rv1/ (no exhaustive manifest in step23 report — 19 distinct hash pins, limit stated; living status excluded), method git ls-tree + per-path rev-parse blob step23-vs-HEAD exit 0, compared=1001 divergences=0 missing=0, cross diff --name-status kinds A=8611 only, key hashes bound in log (final-report-104 d3b0bb45…, step23 accepted 8e9958e3…); verify68_n2 51 PASS exit 0 (logs/verify-step68-n2.log sha256 {vlog_sha}; first n2 verifier run exit 1 NameError adapter preserved logs/first-failed/verify68-n2-firstpass.log, candidate unchanged between passes; n=1 verify log restored from snapshot e9a6a354…); compat cumulative a35..HEAD 9613 paths confined .pdca/; no prototype/code/product reruns, #104 not rerun; whole-goal 105-D2/G1 remains unverified -> PLAN per CHECK r1, not closed by this correction | step68/final-report-105.md; step68/observation-step68-n2.md; step68/logs/wg104-preserved-step68.log; step68/logs/verify-step68-n2.log")
rows.append(f"{NOW} | DO | r1 | n=2 | Step 68 corrective candidate FROZEN pending attestation (final-report-105 sha256 {rep_sha}; observation-n2 sha256 {obs_sha}; do-report-n2 sha256 {do_sha}; check-packet-n2 sha256 {pkt_sha} — PENDING, not a ready receipt; verify 51 PASS, compat PASS, wg104 1001/0); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; no ready receipt before attestation; recheck CHECK not run in this dispatch; no commit/push/PR/fetch/tracking changes/publication | step68/do-report-step68-n2.md; step68/check-packet-step68-n2-pending-attestation.md; step68/logs/external-checkpoint-copy-freeze-step68-n2.log (written at copy)")
if not text.endswith("\n"): text+="\n"
text+="\n".join(rows)+"\n"
status.write_text(text,encoding='utf-8')
print(f"wrote status {len(orig)}->{len(text)} now={NOW}")
