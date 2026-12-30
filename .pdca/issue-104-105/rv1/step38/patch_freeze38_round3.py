#!/usr/bin/env python3
import re
P="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step38/freeze_round3_38.py"
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert old in t, old[:120]
    t=t.replace(old,new,cnt)
# CHK2 var
rep('VER=sha(STEP+"/logs/verify-step38.log"); CHK=sha(STEP+"/check-report-step38-r1.md")',
    'VER=sha(STEP+"/logs/verify-step38.log"); CHK=sha(STEP+"/check-report-step38-r1.md"); CHK2=sha(STEP+"/check-report-step38-r2.md")')
# evidence anchor
old_ev_line=[ln for ln in t.splitlines() if ln.startswith('old_ev=')][0]
new_ev='old_ev="→ evidence: .pdca/issue-104-105/rv1/step38/ (corrective candidate in progress at n=3 (report-only §3 attribution; n=1/n=2 snapshots preserved as *-n1.md/*-n2.md); overlay pdca-dotnet)"'
t=t.replace(old_ev_line,new_ev,1)
# evidence replacement text
rep('observation-step38.md sha256 {OBS}; do-report-step38.md sha256 {DO}; check-report-step38-r1.md sha256 {CHK}; check-packet-step38-pending-attestation.md sha256 {PKT}, PENDING attestation, not a ready receipt; verify {VCOUNT} PASS, compat PASS; n=1 snapshots preserved',
    'observation-step38.md sha256 {OBS}; do-report-step38.md sha256 {DO}; check-report-step38-r1.md sha256 {CHK}; check-report-step38-r2.md sha256 {CHK2}; check-packet-step38-pending-attestation.md sha256 {PKT}, PENDING attestation, not a ready receipt; verify {VCOUNT} PASS, compat PASS; n=1/n=2 snapshots preserved')
# form anchor: find old_form line
m=re.search(r'old_form=".*?"\n', t)
assert m, "old_form line"
t=t[:m.start()]+'old_form="recheck CHECK not accepted at n=2 on new key step38-await-cost-2/pending-callback-zero-attribution (not a recurrence; prior E3 key closed); corrective DO at n=3 (report-only §3 attribution) started, n=2 snapshots preserved;"\n'+t[m.end():]
# git regex pattern
rep(r'pat=re.compile(r"status path: \.pdca/status/issue-104-105\.md — modified this dispatch \(Step 38 opening \+ freeze;.*?до свежей аттестации\.", re.S)',
    r'pat=re.compile(r"status path: \.pdca/status/issue-104-105\.md — modified this dispatch \(Step 38 opening \+ corrective freeze at n=2;.*?до свежей аттестации\.", re.S)')
# git new text bits
rep('(Step 38 opening + corrective freeze at n=2; "', '(Step 38 opening + corrective freezes at n=2 and n=3; "')
rep('f"n=1 freeze pair attested sha256 5a6bb238…15838c4b, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 37; "',
    'f"n=2 freeze pair attested sha256 cc9170fa…cc35c8, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 37; "')
rep('check-report-step38-r1.md sha256 {CHK}; check-packet-step38-pending-attestation.md',
    'check-report-step38-r1.md sha256 {CHK}; check-report-step38-r2.md sha256 {CHK2}; check-packet-step38-pending-attestation.md')
# do_new substrings
rep('Кандидат (corrective, n=2) заморожен pending primary attestation + recheck CHECK:',
    'Кандидат (corrective round 2, n=3) заморожен pending primary attestation + final recheck CHECK:')
rep('включая новый §9 — вывод 105-E3', 'включая §9 — вывод 105-E3 (без изменений) и исправленный §3')
rep('раздел Corrective n=2', 'разделы Corrective n=2 и n=3')
rep('check-report-step38-r1.md (sha256 {CHK}, CHECK not accepted ses_d4699acb6ffeKV3uBieiqQOv9K дословно);',
    'check-report-step38-r1.md (sha256 {CHK}, CHECK not accepted ses_d4699acb6ffeKV3uBieiqQOv9K дословно); check-report-step38-r2.md (sha256 {CHK2}, recheck CHECK not accepted при n=2 дословно, новый ключ step38-await-cost-2/pending-callback-zero-attribution);')
rep('Коррекция только отчётная по ключу step38-e3-feasibility-and-remaining-work (fix 1 при n=2, первое исправление): добавлен обязательный вывод об осуществимости и оставшейся compiler/runtime-работе (observation §9) с сохранением пределов CHECK —',
    'Коррекции только отчётные: fix 1 при n=2 по ключу step38-e3-feasibility-and-remaining-work (добавлен вывод §9, ключ закрыт recheck при n=2) и fix 1 для нового ключа при n=3 (только §3: pending resume-группа is_canceled/is_faulted/result/release после resume при is_completed до yield процессным счётчиком не выделяется, ненаблюдаемый вклад не ноль и не выводится из completed-медианы 0; прежняя формулировка снимка n=2 отозвана), с сохранением пределов CHECK —')
rep('снимки n=1 сохранены (observation-step38-n1.md sha256 3348b17d…2f0bf3ab, do-report-step38-n1.md sha256 e4e84e93…898295cf, packet/receipt/status-n1)',
    'снимки n=1 и n=2 сохранены (observation-step38-n1.md sha256 3348b17d…2f0bf3ab, do-report-step38-n1.md sha256 e4e84e93…898295cf, observation-step38-n2.md sha256 d22f57e1…56b7ab7d, do-report-step38-n2.md, packet/receipt/status-n1/n2)')
rep('первый corrective-проход 77/78 — только line-wrapped поиск фразы в verifier, снимок logs/first-failed/verify-step38-corrective-firstpass.log, кандидат не менялся',
    'corrective-проходы verifier 77/78 и 81/83 — только verifier-якоря (line-wrapped поиск фразы; цитата отозванной формулировки и регистр), снимки logs/first-failed/verify-step38-corrective-firstpass.log и verify-step38-corrective2-firstpass.log, кандидат не менялся')
rep('compat + task-start PASS. Вердикт принадлежит recheck CHECK.',
    'compat + task-start PASS. Вердикт принадлежит финальному recheck CHECK.')
# defect line replacement value
rep('"fixes applied: 1 at n=2 (report-only E3 conclusion in observation §9 + do-report corrective section; verifier corrective-firstpass 77/78 was verifier-only phrase lookup, fixed in verifier)"',
    '"fixes applied: 2 (fix 1 at n=2 report-only E3 conclusion in observation §9 + do-report corrective section, key closed by recheck; fix 1 for new key at n=3 report-only §3 attribution correction; verifier corrective passes 77/78 and 81/83 were verifier-only phrase anchors, fixed in verifier)"')
# changed-files appended block
start=t.index('seg=seg.replace(cf_anchor,')
end=t.index('\nt=t[:i]+seg+t[j:]', start)
newblock='''seg=seg.replace(cf_anchor, cf_anchor+f"""
- .pdca/issue-104-105/rv1/step38/{{check-report-step38-r2.md, observation-step38-n2.md, do-report-step38-n2.md, check-packet-step38-pending-attestation-n2.md, check-receipt-step38-recheck-ready-n2.md, status-n2-frozen.md}} → corrective round 2 n=3: дословно припинованный recheck CHECK not accepted (n=2), сохранённые снимки n=2 (attested pair cc9170fa…cc35c8)
- .pdca/issue-104-105/rv1/step38/{{corrective_open3_38.py, freeze_round3_38.py, make_ready_recheck38.py, patch_ready_recheck38.py, patch_freeze38_round3.py}} → bookkeeping-скрипты corrective-цикла n=3 (n=2→3 только в corrective_open3, заморозка round 2)""",1)'''
t=t[:start]+newblock+t[end:]
# row1/row2 replace
start=t.index('row1=f"')
end=t.index('assert t.endswith')
newrows='''PINN=len(re.findall(r"^  - (.+) sha256=([0-9a-f]{64})$", open(STEP+"/check-packet-step38-pending-attestation.md",encoding="utf-8").read(), re.M))
row1=f"{NOW} | DO | r1 | n=3 | source-dependent evidence recorded (recording-time row; corrective round 2 report-only): recheck CHECK ses_d4699acb6ffeKV3uBieiqQOv9K pinned verbatim (step38/check-report-step38-r2.md sha256 {CHK2}); prior key step38-e3-feasibility-and-remaining-work CLOSED by that recheck (105-E3 met); new defect step38-await-cost-2/pending-callback-zero-attribution first occurrence at n=2, not a recurrence — fix 1 for this key applied at n=3 ONLY to §3 attribution in the final comparative report: pending post-resume group is_canceled/is_faulted/result/release (is_completed before yield, logs/cost-runs/cost-await-pending-000.log) is a different call group from the completed trio, the process-wide precise counter does not isolate its allocations, its contribution remains unobserved inside the 248 B segment and is NOT recorded as zero, completed median 0 does not prove zero allocations of individual pending callbacks (n=2 §3 wording withdrawn; §9 E3 conclusion preserved unchanged); do-report Corrective n=3 section added; frozen candidate inputs/source/IR/raw measurements unchanged, no new product runs (800 cost processes/canonical traces reused as-is; n=1/n=2 report snapshots preserved); verifier updated only with §3 attribution checks (first corrective2 pass 81/83 failed only quoted-withdrawn-phrase and case anchors in the verifier, snapshot logs/first-failed/verify-step38-corrective2-firstpass.log, candidate unchanged), final verify {VCOUNT} PASS exit 0 (logs/verify-step38.log sha256 {VER}); compat + task-start-compat PASS re-collected (git-only checks, no product runs); packet rebuilt by build_packet38 ({PINN} pins, full check.md + coder/dotnet sections + PLAN verbatim + end marker, exit 0); candidate identity unchanged (compiler sha256 {COMPILER[:8]}…{COMPILER[-8:]}, bridge sha256 {BRIDGE[:8]}…{BRIDGE[-8:]}, canonical host sha256 {HOST[:8]}…{HOST[-8:]}, libcostawait.so sha256 6397c896…ebb32); no claim for time, ABA, GC overlap, migration as property, mixed prototype, early/inline completion or concurrent operations; #105 whole preserved | step38/observation-step38.md (§3, §9 unchanged); do-report-step38.md (Corrective n=3); check-report-step38-r2.md; verify-step38.log; compat-step38.log; task-start-compat-step38.log; check-packet-step38-pending-attestation.md\\n"
row2=f"{NOW} | DO | r1 | n=3 | Step 38 corrective candidate FROZEN pending attestation (observation sha256 {OBS}; do-report sha256 {DO}; check-reports sha256 {CHK}/{CHK2}; check-packet sha256 {PKT} — PENDING, not a ready receipt; verify {VCOUNT} PASS, compat PASS); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; no ready receipt before attestation; final recheck CHECK not run yet; no commit/push/PR/fetch/provisioning/GitHub-status | step38/do-report-step38.md; step38/check-packet-step38-pending-attestation.md; logs/external-checkpoint-copy-freeze-step38.log (written at copy)\\n"
'''
t=t[:start]+newrows+t[end:]
open(P,"w",encoding="utf-8").write(t)
print("patched freeze_round3")
