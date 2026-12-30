#!/usr/bin/env python3
"""Step 38 corrective freeze (n=2, report-only): freeze corrected
candidate/status for primary attestation before recheck. Source/IR/raw
measurements unchanged; only observation/do-report/verifier bindings
and status bookkeeping were corrected."""
import datetime, hashlib, os, re, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step38"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="3d3f70aeffffb5a791ba7bd175c7a718d532781f"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
OBS=sha(STEP+"/observation-step38.md"); DO=sha(STEP+"/do-report-step38.md"); PKT=sha(STEP+"/check-packet-step38-pending-attestation.md")
VER=sha(STEP+"/logs/verify-step38.log"); CHK=sha(STEP+"/check-report-step38-r1.md"); CHK2=sha(STEP+"/check-report-step38-r2.md")
vm=re.search(r"RESULT=PASS ((\d+)/(\d+))", open(STEP+"/logs/verify-step38.log",encoding="utf-8").read())
assert vm, "verify RESULT line"
VCOUNT=vm.group(1)
COMPILER=sha(STEP+"/compiler/kolt_cost_native.py"); BRIDGE=sha(STEP+"/bridge/bridge.c"); HOST=sha(STEP+"/host/Program.cs"); COSTHOST=sha(STEP+"/costhost/Program.cs")
assert COMPILER=="7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d", COMPILER
assert BRIDGE=="b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490", BRIDGE
assert HOST=="00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0", HOST
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
assert "corrective DO at n=2 (report-only, CHECK key step38-e3-feasibility-and-remaining-work, first occurrence, no prior fix) started" in t
# evidence line (Steps index): corrective in progress -> FROZEN corrective
old_ev="→ evidence: .pdca/issue-104-105/rv1/step38/ (corrective candidate in progress at n=3 (report-only §3 attribution; n=1/n=2 snapshots preserved as *-n1.md/*-n2.md); overlay pdca-dotnet)"
assert t.count(old_ev)==1, t.count(old_ev)
t=t.replace(old_ev, f"→ evidence: .pdca/issue-104-105/rv1/step38/ (corrective candidate FROZEN pending primary attestation (observation-step38.md sha256 {OBS}; do-report-step38.md sha256 {DO}; check-report-step38-r1.md sha256 {CHK}; check-report-step38-r2.md sha256 {CHK2}; check-packet-step38-pending-attestation.md sha256 {PKT}, PENDING attestation, not a ready receipt; verify {VCOUNT} PASS, compat PASS; n=1/n=2 snapshots preserved); overlay pdca-dotnet)",1)
# Form line: started -> frozen corrective
old_form="recheck CHECK not accepted at n=2 on new key step38-await-cost-2/pending-callback-zero-attribution (not a recurrence; prior E3 key closed); corrective DO at n=3 (report-only §3 attribution) started, n=2 snapshots preserved;"
assert t.count(old_form)==1
t=t.replace(old_form, old_form+f" Step 38 corrective candidate FROZEN pending attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify {VCOUNT} PASS; compat PASS);",1)
# Git state segment (n=1 freeze text) -> corrective freeze text
pat=re.compile(r"status path: \.pdca/status/issue-104-105\.md — modified this dispatch \(Step 38 opening \+ corrective freeze at n=2;.*?до свежей аттестации\.", re.S)
m=pat.search(t)
assert m, "git state anchor"
new_git=(f"status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 38 opening + corrective freezes at n=2 and n=3; "
         f"n=2 freeze pair attested sha256 cc9170fa…cc35c8, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 37; "
         f"Step 38 corrective candidate FROZEN pending attestation (observation-step38.md sha256 {OBS}; do-report-step38.md sha256 {DO}; check-report-step38-r1.md sha256 {CHK}; check-report-step38-r2.md sha256 {CHK2}; check-packet-step38-pending-attestation.md sha256 {PKT}, PENDING attestation); "
         f"freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step38.log; "
         f"аттестация пары PENDING primary, до неё reliance нет, ready receipt не выпускается; status после копии не изменяется до свежей аттестации.")
t=t[:m.start()]+new_git+t[m.end():]
# Step 38 slice: DO result whole replace + defect fix count + changed files append
i=t.index("### Step 38\n"); j=t.index("\n## Campaign outcome\n", i)
seg=t[i:j]
do_new=(f"Кандидат (corrective round 2, n=3) заморожен pending primary attestation + final recheck CHECK: .pdca/issue-104-105/rv1/step38/observation-step38.md (sha256 {OBS}, включая §9 — вывод 105-E3 (без изменений) и исправленный §3); do-report-step38.md (sha256 {DO}, разделы Corrective n=2 и n=3); check-report-step38-r1.md (sha256 {CHK}, CHECK not accepted ses_d4699acb6ffeKV3uBieiqQOv9K дословно); check-report-step38-r2.md (sha256 {CHK2}, recheck CHECK not accepted при n=2 дословно, новый ключ step38-await-cost-2/pending-callback-zero-attribution); check-packet-step38-pending-attestation.md (sha256 {PKT}, PENDING attestation, не ready receipt). Коррекции только отчётные: fix 1 при n=2 по ключу step38-e3-feasibility-and-remaining-work (добавлен вывод §9, ключ закрыт recheck при n=2) и fix 1 для нового ключа при n=3 (только §3: pending resume-группа is_canceled/is_faulted/result/release после resume при is_completed до yield процессным счётчиком не выделяется, ненаблюдаемый вклад не ноль и не выводится из completed-медианы 0; прежняя формулировка снимка n=2 отозвана), с сохранением пределов CHECK — +248 Б есть разница процессных медиан, а не отдельный замер continuation или resume-callback’ов; медианная разница 0 Б на completed не доказывает нулевые аллокации отдельных callback’ов на pending; новых продуктных прогонов нет, source/IR/raw измерения (800 cost-процессов, canonical трассы) не менялись, снимки n=1 и n=2 сохранены (observation-step38-n1.md sha256 3348b17d…2f0bf3ab, do-report-step38-n1.md sha256 e4e84e93…898295cf, observation-step38-n2.md sha256 d22f57e1…56b7ab7d, do-report-step38-n2.md, packet/receipt/status-n1/n2). Неизменное ядро кандидата n=1: компилятор compiler/kolt_cost_native.py (sha256 {COMPILER}) и мост bridge/bridge.c (sha256 {BRIDGE}) байт-в-байт принятого шага 37, канонический host host/Program.cs (sha256 {HOST}) байт-в-байт, библиотека build/libcostawait.so sha256 6397c896…ebb32; тихий cost-хост costhost/Program.cs (sha256 {COSTHOST}). Цифры без изменений: managed медианы await-completed 120 / obtain-completed 120 / await-pending 392 / obtain-pending 144 Б (средние 120.000/123.480/392.920/146.080; добавленный вклад completed медиана 0, pending медиана 248); native 160 запрошенных байт/операцию в await против 0 в obtain; rooted handles 1/операцию, пик 1; opaque token 1/операцию в await, 0 в obtain; ABI native→managed 4/7/1 и managed→native generated-путь 1/2/1 (completed/pending/obtain) плюс протокол хоста 7/9/0. Вывод §9: оба пути осуществимы на стенде с малыми добавленными затратами; оставшаяся работа — жизненный цикл токена при повторных операциях в процессе, лёгкая completed-форма без token/frame’ов, сегментарно обоснованное удешевление регистрации продолжения, один статусный запрос в resume вместо is_canceled+is_faulted, снятие протокольных пересечений хоста; время/конкурентность/GC-overlap/ABA/migration/mixed не заявляются. Verifier {VCOUNT} PASS exit 0 (logs/verify-step38.log sha256 {VER}; corrective-проходы verifier 77/78 и 81/83 — только verifier-якоря (line-wrapped поиск фразы; цитата отозванной формулировки и регистр), снимки logs/first-failed/verify-step38-corrective-firstpass.log и verify-step38-corrective2-firstpass.log, кандидат не менялся); compat + task-start PASS. Вердикт принадлежит финальному recheck CHECK.")
seg2=re.sub(r"#### DO result\n\n.*?(?=\n\n#### CHECK record)", "#### DO result\n\n"+do_new, seg, count=1, flags=re.S)
assert seg2!=seg
seg=seg2
old_defline="fixes applied: 1 at n=2 (report-only E3 conclusion in observation §9 + do-report corrective section; verifier corrective-firstpass 77/78 was verifier-only phrase lookup, fixed in verifier)"
assert old_defline in seg
seg=seg.replace(old_defline, "fixes applied: 2 (fix 1 at n=2 report-only E3 conclusion in observation §9 + do-report corrective section, key closed by recheck; fix 1 for new key at n=3 report-only §3 attribution correction; verifier corrective passes 77/78 and 81/83 were verifier-only phrase anchors, fixed in verifier)",1)
cf_anchor="external-checkpoint copy log)"
assert cf_anchor in seg
seg=seg.replace(cf_anchor, cf_anchor+f"""
- .pdca/issue-104-105/rv1/step38/{{check-report-step38-r2.md, observation-step38-n2.md, do-report-step38-n2.md, check-packet-step38-pending-attestation-n2.md, check-receipt-step38-recheck-ready-n2.md, status-n2-frozen.md}} → corrective round 2 n=3: дословно припинованный recheck CHECK not accepted (n=2), сохранённые снимки n=2 (attested pair cc9170fa…cc35c8)
- .pdca/issue-104-105/rv1/step38/{{corrective_open3_38.py, freeze_round3_38.py, make_ready_recheck38.py, patch_ready_recheck38.py, patch_freeze38_round3.py}} → bookkeeping-скрипты corrective-цикла n=3 (n=2→3 только в corrective_open3, заморозка round 2)""",1)
t=t[:i]+seg+t[j:]
PINN=len(re.findall(r"^  - (.+) sha256=([0-9a-f]{64})$", open(STEP+"/check-packet-step38-pending-attestation.md",encoding="utf-8").read(), re.M))
row1=f"{NOW} | DO | r1 | n=3 | source-dependent evidence recorded (recording-time row; corrective round 2 report-only): recheck CHECK ses_d4699acb6ffeKV3uBieiqQOv9K pinned verbatim (step38/check-report-step38-r2.md sha256 {CHK2}); prior key step38-e3-feasibility-and-remaining-work CLOSED by that recheck (105-E3 met); new defect step38-await-cost-2/pending-callback-zero-attribution first occurrence at n=2, not a recurrence — fix 1 for this key applied at n=3 ONLY to §3 attribution in the final comparative report: pending post-resume group is_canceled/is_faulted/result/release (is_completed before yield, logs/cost-runs/cost-await-pending-000.log) is a different call group from the completed trio, the process-wide precise counter does not isolate its allocations, its contribution remains unobserved inside the 248 B segment and is NOT recorded as zero, completed median 0 does not prove zero allocations of individual pending callbacks (n=2 §3 wording withdrawn; §9 E3 conclusion preserved unchanged); do-report Corrective n=3 section added; frozen candidate inputs/source/IR/raw measurements unchanged, no new product runs (800 cost processes/canonical traces reused as-is; n=1/n=2 report snapshots preserved); verifier updated only with §3 attribution checks (first corrective2 pass 81/83 failed only quoted-withdrawn-phrase and case anchors in the verifier, snapshot logs/first-failed/verify-step38-corrective2-firstpass.log, candidate unchanged), final verify {VCOUNT} PASS exit 0 (logs/verify-step38.log sha256 {VER}); compat + task-start-compat PASS re-collected (git-only checks, no product runs); packet rebuilt by build_packet38 ({PINN} pins, full check.md + coder/dotnet sections + PLAN verbatim + end marker, exit 0); candidate identity unchanged (compiler sha256 {COMPILER[:8]}…{COMPILER[-8:]}, bridge sha256 {BRIDGE[:8]}…{BRIDGE[-8:]}, canonical host sha256 {HOST[:8]}…{HOST[-8:]}, libcostawait.so sha256 6397c896…ebb32); no claim for time, ABA, GC overlap, migration as property, mixed prototype, early/inline completion or concurrent operations; #105 whole preserved | step38/observation-step38.md (§3, §9 unchanged); do-report-step38.md (Corrective n=3); check-report-step38-r2.md; verify-step38.log; compat-step38.log; task-start-compat-step38.log; check-packet-step38-pending-attestation.md\n"
row2=f"{NOW} | DO | r1 | n=3 | Step 38 corrective candidate FROZEN pending attestation (observation sha256 {OBS}; do-report sha256 {DO}; check-reports sha256 {CHK}/{CHK2}; check-packet sha256 {PKT} — PENDING, not a ready receipt; verify {VCOUNT} PASS, compat PASS); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; no ready receipt before attestation; final recheck CHECK not run yet; no commit/push/PR/fetch/provisioning/GitHub-status | step38/do-report-step38.md; step38/check-packet-step38-pending-attestation.md; logs/external-checkpoint-copy-freeze-step38.log (written at copy)\n"
assert t.endswith("\n")
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"frozen corrective step38 ses={SES} utc={NOW} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} obs={OBS} do={DO} chk={CHK} pkt={PKT} ver={VER} vcount={VCOUNT}")
