#!/usr/bin/env python3
"""Step 38 corrective DO open (report-only, n=1 -> n=2).

CHECK (ses_d4699acb6ffeKV3uBieiqQOv9K, pinned check-report-step38-r1.md):
not accepted; 105-AWAIT-COST-1..3 met, mandatory 105-E3 feasibility /
remaining-work conclusion unmet. Stable defect key
step38-e3-feasibility-and-remaining-work, first occurrence at
N=38/r=1/n=1, no prior fixes (verified: no prior key in status).
This script advances attempt to n=2 at the start of the substantive
report correction, records CHECK + defect history, and marks the
Step 38 DO result as corrective in progress. It does not change
N/r, candidate source/IR, raw measurements or product files.
"""
import datetime, hashlib, os, re
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step38"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
CHK_SHA=hashlib.sha256(open(STEP+"/check-report-step38-r1.md","rb").read()).hexdigest()
HEAD="3d3f70aeffffb5a791ba7bd175c7a718d532781f"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
assert sha(STATUS)=="5a6bb238261c9f7fd3ca83d3c34c82ccb2395674db72de4489f2f71e15838c4b", sha(STATUS)
t=open(STATUS,encoding="utf-8").read()
assert "step38-e3-feasibility-and-remaining-work" not in t
# --- campaign-level updates ---
old_form=f"шаг 38 opened N=38/r=1/n=1/3 by fresh sole writer {SES}; Step 38 candidate FROZEN pending attestation (observation sha256 3348b17d…2f0bf3ab; verify 71/71 PASS; compat PASS);"
assert t.count(old_form)==1, t.count(old_form)
t=t.replace(old_form, old_form+" corrective DO at n=2 (report-only, CHECK key step38-e3-feasibility-and-remaining-work, first occurrence, no prior fix) started, candidate FROZEN n=1 snapshots preserved;",1)
old_phase=f"Attempt: 1/3 (Step 38 opened at n=1 by fresh sole writer {SES} under N=38/r=1/n=1/3, manual;"
assert t.count(old_phase)==1, t.count(old_phase)
t=t.replace(old_phase, f"Attempt: 2/3 (Step 38 corrective DO at n=2 started (report-only, CHECK key step38-e3-feasibility-and-remaining-work, first occurrence, no prior fix); Step 38 opened at n=1 by fresh sole writer {SES} under N=38/r=1/n=1/3, manual;",1)
# Steps-index evidence line -> corrective in progress
pat=re.compile(r"→ evidence: \.pdca/issue-104-105/rv1/step38/ \(candidate FROZEN pending primary attestation \(observation-step38\.md sha256 [0-9a-f]+; do-report-step38\.md sha256 [0-9a-f]+; check-packet-step38-pending-attestation\.md sha256 [0-9a-f]+, PENDING attestation, not a ready receipt; verify 71/71 PASS, compat PASS, cost series 200/mode confirmed\); overlay pdca-dotnet\)")
assert pat.search(t), "evidence line anchor"
t=pat.sub("→ evidence: .pdca/issue-104-105/rv1/step38/ (corrective candidate in progress at n=2 (report-only E3 conclusion; n=1 observation/do-report/packet/receipt snapshots preserved as observation-step38-n1.md/do-report-step38-n1.md/check-packet-step38-pending-attestation-n1.md/check-receipt-step38-ready-n1.md); overlay pdca-dotnet)", t, count=1)
# --- Step 38 slice updates ---
i=t.index("### Step 38\n"); j=t.index("\n## Campaign outcome\n", i)
seg=t[i:j]
assert seg.count("attempt: `n=1`")==1
seg=seg.replace("attempt: `n=1`",
    "attempt: `n=2` (corrective DO started at n=2 after CHECK `not accepted` (ses_d4699acb6ffeKV3uBieiqQOv9K) on key step38-e3-feasibility-and-remaining-work, first occurrence at n=1, no prior fixes; report-only correction of the mandatory 105-E3 conclusion, frozen candidate inputs/source/IR/raw measurements unchanged, no reruns)",1)
# CHECK record
old_check="not run: DO not finished (candidate freeze pending)"
assert old_check in seg
seg=seg.replace(old_check,
    f"CHECK выполнен (ses_d4699acb6ffeKV3uBieiqQOv9K; припинован дословно: step38/check-report-step38-r1.md sha256 {CHK_SHA}): вердикт `not accepted` при N=38/r=1/n=1/3 — 105-AWAIT-COST-1..3 met (замеры подтверждены по 200/200 в каждой серии), обязательный вывод 105-E3 (осуществимость + оставшаяся compiler/runtime-работа) unmet; стабильный ключ step38-e3-feasibility-and-remaining-work, первое подтверждение при n=1, предыдущих исправлений нет; дефект отчёта, не отсутствие лога и не дефект измеренного пути; маршрут CHECK → DO только коррекция обязательного вывода при n=2, без повторных прогонов; коммит — только после повторного независимого CHECK; пределы CHECK сохранены в припинованном отчёте (+248 Б — разница процессных медиан, не отдельный замер continuation/resume-callback’ов; медианная разница 0 Б на completed не доказывает нулевые аллокации отдельных callback’ов). Независимость actual-run для recheck — драйверу подтвердить отдельно.",1)
# Defect history
old_def="#### Defect history\n\nnone"
assert old_def in seg
seg=seg.replace(old_def,
    "#### Defect history\n\nstep38-e3-feasibility-and-remaining-work | observed N=38/r=1/n=1 (CHECK ses_d4699acb6ffeKV3uBieiqQOv9K, check-report-step38-r1.md sha256 "+CHK_SHA+") | fixes applied: 0 at CHECK; corrective DO started at n=2 (fix 1, report-only) | evidence: step38/check-report-step38-r1.md; observation-step38.md §§3–5,8 (n=1 snapshot observation-step38-n1.md sha256 3348b17da85a731d94c47af4825eb8177958ecb0e7dc12d594a57af72f0bf3ab) | last recurrence: none (first occurrence, no prior fix, no escalation)",1)
# DO result prefix note
old_do="Кандидат заморожен pending primary attestation + CHECK:"
assert old_do in seg
seg=seg.replace(old_do,
    "Corrective DO at n=2 (report-only; CHECK→DO key step38-e3-feasibility-and-remaining-work): ниже — замороженный DO result снимка n=1 до коррекции (observation/do-report сохранены как *-n1.md); коррекция добавляет только обязательный вывод 105-E3 об осуществимости и оставшейся compiler/runtime-работе в observation §9 и do-report, с сохранением пределов (+248 Б — разница процессных медиан, не отдельный замер continuation или resume-callback’ов; медианная разница 0 Б на completed не доказывает нулевые аллокации отдельных callback’ов на pending); замороженные входы кандидата (source/IR/bridge/host/fixture), сырые замеры и счётчики N/r не меняются, новых прогонов нет. Кандидат заморожен pending primary attestation + CHECK:",1)
t=t[:i]+seg+t[j:]
row=f"{NOW} | DO | r1 | n=2 | DO started (corrective, report-only): Step 38 n=1->2/3 at start of substantive correction (N/r unchanged); CHECK ses_d4699acb6ffeKV3uBieiqQOv9K pinned verbatim as step38/check-report-step38-r1.md sha256 {CHK_SHA} (verdict not accepted at N=38/r=1/n=1/3: 105-AWAIT-COST-1..3 met, mandatory 105-E3 feasibility conclusion unmet); defect key step38-e3-feasibility-and-remaining-work first occurrence, no prior fix/recurrence in history (verified in status before start); n=1 snapshots preserved (observation-step38-n1.md sha256 3348b17d…2f0bf3ab, do-report-step38-n1.md sha256 e4e84e93…898295cf, packet-n1, receipt-n1, status-n1-frozen.md = attested pair 5a6bb238…15838c4b); scope of correction: ONLY the comparative report (observation + do-report E3 conclusion and necessary bindings), frozen candidate inputs/source/IR/raw measurements unchanged, no new product runs; limits preserved (+248 B is a process-median difference, not an isolated continuation or resume-callback measurement; completed median 0 does not prove individual callbacks allocate zero); HEAD {HEAD} unchanged, no commit before recheck acceptance, no push/PR/fetch/provisioning/publication | step38/check-report-step38-r1.md; .pdca/status/issue-104-105.md (§Step 38)\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"corrective opened n=2 ses={SES} utc={NOW} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} chk_sha={CHK_SHA}")
