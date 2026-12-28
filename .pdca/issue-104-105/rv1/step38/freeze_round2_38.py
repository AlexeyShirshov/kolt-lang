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
VER=sha(STEP+"/logs/verify-step38.log"); CHK=sha(STEP+"/check-report-step38-r1.md")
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
old_ev="→ evidence: .pdca/issue-104-105/rv1/step38/ (corrective candidate in progress at n=2 (report-only E3 conclusion; n=1 observation/do-report/packet/receipt snapshots preserved as observation-step38-n1.md/do-report-step38-n1.md/check-packet-step38-pending-attestation-n1.md/check-receipt-step38-ready-n1.md); overlay pdca-dotnet)"
assert t.count(old_ev)==1, t.count(old_ev)
t=t.replace(old_ev, f"→ evidence: .pdca/issue-104-105/rv1/step38/ (corrective candidate FROZEN pending primary attestation (observation-step38.md sha256 {OBS}; do-report-step38.md sha256 {DO}; check-report-step38-r1.md sha256 {CHK}; check-packet-step38-pending-attestation.md sha256 {PKT}, PENDING attestation, not a ready receipt; verify {VCOUNT} PASS, compat PASS; n=1 snapshots preserved); overlay pdca-dotnet)",1)
# Form line: started -> frozen corrective
old_form="corrective DO at n=2 (report-only, CHECK key step38-e3-feasibility-and-remaining-work, first occurrence, no prior fix) started, candidate FROZEN n=1 snapshots preserved;"
assert t.count(old_form)==1
t=t.replace(old_form, old_form+f" Step 38 corrective candidate FROZEN pending attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify {VCOUNT} PASS; compat PASS);",1)
# Git state segment (n=1 freeze text) -> corrective freeze text
pat=re.compile(r"status path: \.pdca/status/issue-104-105\.md — modified this dispatch \(Step 38 opening \+ freeze;.*?до свежей аттестации\.", re.S)
m=pat.search(t)
assert m, "git state anchor"
new_git=(f"status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 38 opening + corrective freeze at n=2; "
         f"n=1 freeze pair attested sha256 5a6bb238…15838c4b, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 37; "
         f"Step 38 corrective candidate FROZEN pending attestation (observation-step38.md sha256 {OBS}; do-report-step38.md sha256 {DO}; check-report-step38-r1.md sha256 {CHK}; check-packet-step38-pending-attestation.md sha256 {PKT}, PENDING attestation); "
         f"freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step38.log; "
         f"аттестация пары PENDING primary, до неё reliance нет, ready receipt не выпускается; status после копии не изменяется до свежей аттестации.")
t=t[:m.start()]+new_git+t[m.end():]
# Step 38 slice: DO result whole replace + defect fix count + changed files append
i=t.index("### Step 38\n"); j=t.index("\n## Campaign outcome\n", i)
seg=t[i:j]
do_new=(f"Кандидат (corrective, n=2) заморожен pending primary attestation + recheck CHECK: .pdca/issue-104-105/rv1/step38/observation-step38.md (sha256 {OBS}, включая новый §9 — вывод 105-E3); do-report-step38.md (sha256 {DO}, раздел Corrective n=2); check-report-step38-r1.md (sha256 {CHK}, CHECK not accepted ses_d4699acb6ffeKV3uBieiqQOv9K дословно); check-packet-step38-pending-attestation.md (sha256 {PKT}, PENDING attestation, не ready receipt). Коррекция только отчётная по ключу step38-e3-feasibility-and-remaining-work (fix 1 при n=2, первое исправление): добавлен обязательный вывод об осуществимости и оставшейся compiler/runtime-работе (observation §9) с сохранением пределов CHECK — +248 Б есть разница процессных медиан, а не отдельный замер continuation или resume-callback’ов; медианная разница 0 Б на completed не доказывает нулевые аллокации отдельных callback’ов на pending; новых продуктных прогонов нет, source/IR/raw измерения (800 cost-процессов, canonical трассы) не менялись, снимки n=1 сохранены (observation-step38-n1.md sha256 3348b17d…2f0bf3ab, do-report-step38-n1.md sha256 e4e84e93…898295cf, packet/receipt/status-n1). Неизменное ядро кандидата n=1: компилятор compiler/kolt_cost_native.py (sha256 {COMPILER}) и мост bridge/bridge.c (sha256 {BRIDGE}) байт-в-байт принятого шага 37, канонический host host/Program.cs (sha256 {HOST}) байт-в-байт, библиотека build/libcostawait.so sha256 6397c896…ebb32; тихий cost-хост costhost/Program.cs (sha256 {COSTHOST}). Цифры без изменений: managed медианы await-completed 120 / obtain-completed 120 / await-pending 392 / obtain-pending 144 Б (средние 120.000/123.480/392.920/146.080; добавленный вклад completed медиана 0, pending медиана 248); native 160 запрошенных байт/операцию в await против 0 в obtain; rooted handles 1/операцию, пик 1; opaque token 1/операцию в await, 0 в obtain; ABI native→managed 4/7/1 и managed→native generated-путь 1/2/1 (completed/pending/obtain) плюс протокол хоста 7/9/0. Вывод §9: оба пути осуществимы на стенде с малыми добавленными затратами; оставшаяся работа — жизненный цикл токена при повторных операциях в процессе, лёгкая completed-форма без token/frame’ов, сегментарно обоснованное удешевление регистрации продолжения, один статусный запрос в resume вместо is_canceled+is_faulted, снятие протокольных пересечений хоста; время/конкурентность/GC-overlap/ABA/migration/mixed не заявляются. Verifier {VCOUNT} PASS exit 0 (logs/verify-step38.log sha256 {VER}; первый corrective-проход 77/78 — только line-wrapped поиск фразы в verifier, снимок logs/first-failed/verify-step38-corrective-firstpass.log, кандидат не менялся); compat + task-start PASS. Вердикт принадлежит recheck CHECK.")
seg2=re.sub(r"#### DO result\n\n.*?(?=\n\n#### CHECK record)", "#### DO result\n\n"+do_new, seg, count=1, flags=re.S)
assert seg2!=seg
seg=seg2
old_defline="fixes applied: 0 at CHECK; corrective DO started at n=2 (fix 1, report-only)"
assert old_defline in seg
seg=seg.replace(old_defline, "fixes applied: 1 at n=2 (report-only E3 conclusion in observation §9 + do-report corrective section; verifier corrective-firstpass 77/78 was verifier-only phrase lookup, fixed in verifier)",1)
cf_anchor="external-checkpoint copy log)"
assert cf_anchor in seg
seg=seg.replace(cf_anchor, cf_anchor+f"""
- .pdca/issue-104-105/rv1/step38/{{check-report-step38-r1.md, observation-step38-n1.md, do-report-step38-n1.md, check-packet-step38-pending-attestation-n1.md, check-receipt-step38-ready-n1.md, status-n1-frozen.md}} → corrective n=2: дословно припинованный CHECK not accepted, сохранённые снимки n=1 (observation/do-report/packet/receipt/status attested pair 5a6bb238…15838c4b)
- .pdca/issue-104-105/rv1/step38/{{corrective_open38.py, freeze_round2_38.py, make_ready38.py}} → bookkeeping-скрипты corrective-цикла (n=1→2 только в corrective_open, заморозка corrective, ready receipt после аттестации)""",1)
t=t[:i]+seg+t[j:]
row1=f"{NOW} | DO | r1 | n=2 | source-dependent evidence recorded (recording-time row; corrective report-only): CHECK ses_d4699acb6ffeKV3uBieiqQOv9K pinned verbatim (step38/check-report-step38-r1.md sha256 {CHK}); defect step38-e3-feasibility-and-remaining-work first occurrence at n=1, no prior fix — corrective fix 1 applied at n=2 ONLY to the comparative report: observation §9 mandatory 105-E3 feasibility conclusion + remaining compiler/runtime work (token lifecycle/repeated in-process cycles, lightweight completed form without token/frames saving up to 160 native requested bytes/op and protocol crossings, segment-grounded continuation-registration cost reduction, single resume status query instead of is_canceled+is_faulted, removal of host-protocol crossings 7/9 per op, unmeasured generalization/time explicitly not claimed) and do-report Corrective n=2 section; CHECK limits preserved verbatim in substance (+248 B is a process-median difference, not an isolated continuation or resume-callback measurement; completed median 0 does not prove individual callbacks allocate zero); frozen candidate inputs/source/IR/raw measurements unchanged, no new product runs (800 cost processes/canonical traces of n=1 reused as-is; n=1 observation/do-report/packet/receipt/status snapshots preserved); verifier updated only with E3-section binding checks (first corrective pass 77/78 failed only a line-wrapped phrase lookup in the verifier, snapshot logs/first-failed/verify-step38-corrective-firstpass.log, candidate unchanged), final verify {VCOUNT} PASS exit 0 (logs/verify-step38.log sha256 {VER}); compat + task-start-compat PASS re-collected (git-only checks, no product runs); packet rebuilt by build_packet38 (914 pins, full check.md + coder/dotnet sections + PLAN verbatim + end marker, exit 0); candidate identity unchanged (compiler sha256 {COMPILER[:8]}…{COMPILER[-8:]}, bridge sha256 {BRIDGE[:8]}…{BRIDGE[-8:]}, canonical host sha256 {HOST[:8]}…{HOST[-8:]}, libcostawait.so sha256 6397c896…ebb32); no claim for time, ABA, GC overlap, migration as property, mixed prototype, early/inline completion or concurrent operations; #105 whole preserved | step38/observation-step38.md (§9); do-report-step38.md (Corrective n=2); check-report-step38-r1.md; verify-step38.log; compat-step38.log; task-start-compat-step38.log; check-packet-step38-pending-attestation.md\n"
row2=f"{NOW} | DO | r1 | n=2 | Step 38 corrective candidate FROZEN pending attestation (observation sha256 {OBS}; do-report sha256 {DO}; check-report sha256 {CHK}; check-packet sha256 {PKT} — PENDING, not a ready receipt; verify {VCOUNT} PASS, compat PASS); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; no ready receipt before attestation; recheck CHECK not run yet; no commit/push/PR/fetch/provisioning/GitHub-status | step38/do-report-step38.md; step38/check-packet-step38-pending-attestation.md; logs/external-checkpoint-copy-freeze-step38.log (written at copy)\n"
assert t.endswith("\n")
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"frozen corrective step38 ses={SES} utc={NOW} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} obs={OBS} do={DO} chk={CHK} pkt={PKT} ver={VER} vcount={VCOUNT}")
