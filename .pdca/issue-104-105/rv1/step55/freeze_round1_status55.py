#!/usr/bin/env python3
"""Step 55 evidence-round-1 sole-writer freeze: record CHECK r1 (not accepted,
evidence-only) + round-1 preservation evidence + recheck packet binding in
status. Candidate code/library/counters unchanged. After this write:
external checkpoint copy only, then status unchanged."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
S55 = WT + "/.pdca/issue-104-105/rv1/step55"
EV = S55 + "/evidence-round1"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD = "340ee364e5071c4224edfe8a66e776a3b8b6746d"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
CHK = sha(S55 + "/check-report-step55-r1.md")
EVID = sha(S55 + "/evidence-round1-step55.md")
DO = sha(S55 + "/do-report-step55.md")
PKT0 = sha(S55 + "/check-packet-step55-pending-attestation.md")
PKT = sha(S55 + "/check-packet-step55-recheck-pending-attestation.md")
VER1 = sha(EV + "/logs/verify-round1-step55.log")
LIB = sha(S55 + "/build/libasyncoutcome.so")
BA0 = "87b9dc9d277ea3e8511bfdaa67a1e068be399adc56234286eafc6ffda57d502e"
top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=WT, capture_output=True, text=True).stdout.strip()
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=WT, capture_output=True, text=True).stdout.strip()
assert top == WT and head == HEAD and SES.startswith("ses_"), (top, head, SES)
pre_status = sha(STATUS)
assert pre_status == BA0, pre_status
t = open(STATUS, encoding="utf-8").read()
assert "### Step 55\n" in t

# 1) append round-1 paragraph to Step 55 DO result (before its CHECK record heading)
anchor = "Кандидат заморожен pending primary attestation + CHECK: .pdca/issue-104-105/rv1/step55/observation-step55.md"
ai = t.find(anchor)
assert ai >= 0
ci = t.find("\n\n#### CHECK record", ai)
assert ci > ai
round1_do = (f"\n\nEvidence round 1 (evidence-only `CHECK → DO`, счётчики N=55/r=1/n=1/3 без изменений, кандидат/библиотека не менялись и не пересобирались): "
 f"CHECK r1 `not accepted` (`check-report-step55-r1.md` sha256 {CHK}: 105-ASYNC-OUTCOME-1..3 met; не подтверждён только п.17 PLAN — сохранение принятых handoff-вариантов `before`/`inline` шага 30 на новом ABI; неблокирующая неточность порядка claim в сводке DO). "
 f"Два целевых preservation-прогона против неизменной библиотеки `build/libasyncoutcome.so` sha256 {LIB} через evidence-only harness (копия принятого host шага 30, адаптирована только к двухканальному ABI и 9 callbacks; пины в evidence-round1/logs/candidate-binding*.log, совпадение до/после): "
 "`step55-handoff-before-preservation` (exit 0, payload 42): публикация до ack — stage=4 deferred (outcome=1/dummy 0, claim/resume=0) без resume/extract до ack, затем ack origin=2 ровно один claim/resume, stage=2 result=42; "
 "`step55-handoff-inline-preservation` (exit 0, payload 42): gate внутри registration callback на A, inline continuation stage=4 deferred до suspend, затем ack origin=2 ровно один раз; в обоих cleanup ровно один раз, retired outcome=2. "
 f"Verify round1 54/54 PASS (`evidence-round1/logs/verify-round1-step55.log` sha256 {VER1}); отчёт `evidence-round1-step55.md` sha256 {EVID}; пакет recheck pending `check-packet-step55-recheck-pending-attestation.md` sha256 {PKT} (оригинальные пины перепроверены живо). "
 "Формулировка порядка claim в do-report исправлена только в этой фразе (новый sha256 " + DO + "); исходный do-report/packet/receipt/status сохранены в `n1-snapshots/` (manifest.log). Целевые extreme/fault/missing прогоны не повторялись. Кандидат FROZEN pending primary attestation round-1 pair; recheck CHECK не запускался в этом диспетче.")
t = t[:ci] + round1_do + t[ci:]

# 2) CHECK record for Step 55
old_check = "not run: DO not finished (candidate freeze pending)"
n = t.count(old_check)
# Step 55 section occurrence: find after Step 55 heading
s55i = t.find("### Step 55\n")
pos = t.find(old_check, s55i)
assert pos >= 0, n
new_check = (f"CHECK r1 (ses_d458401ccffeaOyNce8STRQeGC) `not accepted` при n=1/3, маршрут `CHECK → DO` только сбор свидетельств раунд 1: "
 f"105-ASYNC-OUTCOME-1 met, 105-ASYNC-OUTCOME-2 met, 105-ASYNC-OUTCOME-3 met (двухканальный ABI, sentinel-значения как успешные payload, deferred/retired разделены); "
 "п.17 boundary PLAN (сохранение принятых путей) `unverified` — `before`/`inline` шага 30 не покрыты раундом 0; дефект реализации не установлен; неблокирующая неточность claim-order в сводке DO. "
 f"Источник дословно припинован: `check-report-step55-r1.md` sha256 {CHK}. Evidence round 1 выполнен на неизменном кандидате (evidence-round1-step55.md sha256 {EVID}; verify 54/54 PASS); recheck CHECK pending после аттестации round-1 freeze pair. ACT не открыт.")
t = t[:pos] + new_check + t[pos + len(old_check):]

# 3) Changed files bullet
add = ("\n- .pdca/issue-104-105/rv1/step55/evidence-round1/ + evidence-round1-step55.md + check-report-step55-r1.md + n1-snapshots/ → evidence-only round 1: literal CHECK r1, harness (Step 30 host, адаптирован только к новому ABI/9 callbacks), два preservation-прогона (before/inline) против неизменной библиотеки, verify 54/54; кандидат/библиотека/счётчики не менялись; do-report claim-order фраза исправлена, оригинал в n1-snapshots/")
# step55 changed-files bullet ends with the step55 logs parenthetical; append after it via unique step55 tail
tail55 = "inspector/nm/objdump/verify/compat/predecessor-pins/first-failed/first-failed-runner-order)"
assert t.count(tail55) == 1, t.count(tail55)
t = t.replace(tail55, tail55 + add, 1)

row_chk = (f"{NOW} | CHECK | r1 | n=1 | CHECK report received (recording-time row; literal source pinned verbatim): first CHECK `not accepted` at N=55/r=1/n=1/3 (ses_d458401ccffeaOyNce8STRQeGC) on attested freeze pair sha256 {BA0} — 105-ASYNC-OUTCOME-1..3 met (separate outcome/payload channels on ack/resume entrances, former sentinels delivered outcome=0 trampoline payloads, deferred outcome=1, retired outcome=2 via generation resolution, exactly-once cleanup in round-0 traces); PLAN:17 preservation requirement `unverified` (fastcompleted/after/fault/cancel/obtain pass but accepted Step 30 `before` and `inline` handoff variants not covered on the changed ABI); implementation defect not established; nonblocking DO summary claim-order wording inaccuracy (stage=6 claim precedes Task-result extraction in traces); route `CHECK → DO` evidence-only round 1, counters unchanged, no commit before recheck, #105 remains open | step55/check-report-step55-r1.md (sha256 {CHK})\n")
row_ev = (f"{NOW} | DO | r1 | n=1 | source-dependent evidence recorded (recording-time row; per-log UTC inside logs): evidence round 1 executed by sole writer {SES} on the unchanged Step 55 candidate (library build/libasyncoutcome.so sha256 {LIB} hash-pinned before/after, compiler/host/observation unchanged; n=55/r=1/n=1/3 preserved, no target extreme reruns): separate evidence-only harness (accepted Step 30 host adapted only to the two-channel ABI and 9-callback registration, ordering logic unchanged; harness/fix scripts and first-failed build logs preserved under evidence-round1/) ran step55-handoff-before-preservation (exit 0: gate before ack, stage=4 deferred outcome=1 dummy payload with claim/resume=0 and no extract before ack, then ack origin=2 exactly one claim/resume, TASK_RESULT_EXTRACT 35 inside resume segment, stage=2 result=42 ack_payload=42 outcome=0, probe_after on A, cleanup exactly once, retired probes outcome=2) and step55-handoff-inline-preservation (exit 0: gate inside still-unreturned registration callback on A, ExecuteSynchronously continuation inline before CONTINUATION_REGISTERED and before coro.suspend stage=4 deferred outcome=1 dummy, yield observed Completed/outcome=1/acked=0, ack origin=2 exactly one claim/resume payload 42 outcome=0, cleanup exactly once, retired outcome=2); verify round1 54/54 PASS (logs/verify-round1-step55.log sha256 {VER1}); do-report claim-order sentence corrected only (stage=6 claim precedes extraction), original do-report/packet/receipt/status preserved in n1-snapshots/ with manifest; recheck packet built {PKT} with original pins re-verified live ({ 'original packet '+PKT0+' preserved as snapshot' }); no candidate behavior change, no commit/push/PR/fetch/provisioning | step55/evidence-round1-step55.md; step55/evidence-round1/logs/run-step55-handoff-before-preservation.log; run-step55-handoff-inline-preservation.log; verify-round1-step55.log; candidate-binding.log; candidate-binding-after.log\n")
row_fr = (f"{NOW} | DO | r1 | n=1 | Step 55 evidence round 1 candidate FROZEN pending primary attestation (evidence report sha256 {EVID}; recheck packet sha256 {PKT} — PENDING recheck attestation, not a ready receipt; CHECK r1 not accepted evidence-only with 105-ASYNC-OUTCOME-1..3 met and before/inline preservation now evidenced on unchanged candidate, verify round1 54/54 PASS, library/candidate/counters unchanged, original snapshots in n1-snapshots/); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; no ready receipt before attestation; recheck CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/GitHub-status | step55/evidence-round1-step55.md; step55/check-packet-step55-recheck-pending-attestation.md; step55/evidence-round1/logs/external-checkpoint-copy-round1-step55.log (written at copy)\n")
if not t.endswith("\n"):
    t += "\n"
t = t + row_chk + row_ev + row_fr
open(STATUS, "w", encoding="utf-8").write(t)
print(f"froze step55 round1 utc={NOW} evid={EVID} pkt={PKT} chk={CHK} pre_sha={pre_status} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
