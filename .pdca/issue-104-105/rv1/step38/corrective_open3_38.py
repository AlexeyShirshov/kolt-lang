#!/usr/bin/env python3
"""Step 38 corrective DO open round 2 (report-only, n=2 -> n=3).

Recheck CHECK (ses_d4699acb6ffeKV3uBieiqQOv9K, pinned
check-report-step38-r2.md): not accepted at N=38/r=1/n=2/3;
105-AWAIT-COST-1/3 + 105-E3 met, 105-AWAIT-COST-2 unmet solely for
the §3 zero-attribution of pending resume callbacks. New stable
key step38-await-cost-2/pending-callback-zero-attribution, first
occurrence at n=2, not a recurrence; prior key
step38-e3-feasibility-and-remaining-work is closed.
Advances attempt to n=3/3 at correction start; N/r unchanged.
Report-only: source/IR/raw measurements/behavior unchanged.
"""
import datetime, hashlib, os, re
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step38"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
CHK2=hashlib.sha256(open(STEP+"/check-report-step38-r2.md","rb").read()).hexdigest()
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
assert sha(STATUS)=="cc9170fa849906f70f3d8cb3f5b1e02c8a248874fa696f6025dda428e4cc35c8", sha(STATUS)
t=open(STATUS,encoding="utf-8").read()
assert "step38-await-cost-2/pending-callback-zero-attribution" not in t
# Form line: append corrective n=3 note
old_form="Step 38 corrective candidate FROZEN pending attestation (observation sha256 d22f57e1…56b7ab7d; verify 78/78 PASS; compat PASS);"
assert t.count(old_form)==1, t.count(old_form)
t=t.replace(old_form, old_form+" recheck CHECK not accepted at n=2 on new key step38-await-cost-2/pending-callback-zero-attribution (not a recurrence; prior E3 key closed); corrective DO at n=3 (report-only §3 attribution) started, n=2 snapshots preserved;",1)
# Phase line attempt 2/3 -> 3/3 for step38 (first occurrence with Step 38 corrective)
old_phase="Attempt: 2/3 (Step 38 corrective DO at n=2 started (report-only, CHECK key step38-e3-feasibility-and-remaining-work, first occurrence, no prior fix); Step 38 opened at n=1 by fresh sole writer "+SES+" under N=38/r=1/n=1/3, manual;"
assert t.count(old_phase)==1, t.count(old_phase)
t=t.replace(old_phase, "Attempt: 3/3 (Step 38 corrective DO round 2 at n=3 started (report-only §3 attribution, new key step38-await-cost-2/pending-callback-zero-attribution, first occurrence at n=2, not a recurrence); Step 38 corrective DO at n=2 was report-only on key step38-e3-feasibility-and-remaining-work (first occurrence, no prior fix, closed by recheck); Step 38 opened at n=1 by fresh sole writer "+SES+" under N=38/r=1/n=1/3, manual;",1)
# Steps evidence line -> corrective in progress n=3
pat=re.compile(r"→ evidence: \.pdca/issue-104-105/rv1/step38/ \(corrective candidate FROZEN pending primary attestation \(observation-step38\.md sha256 [0-9a-f]+; do-report-step38\.md sha256 [0-9a-f]+; check-report-step38-r1\.md sha256 [0-9a-f]+; check-packet-step38-pending-attestation\.md sha256 [0-9a-f]+, PENDING attestation, not a ready receipt; verify 78/78 PASS, compat PASS; n=1 snapshots preserved\); overlay pdca-dotnet\)")
assert pat.search(t), "evidence anchor"
t=pat.sub("→ evidence: .pdca/issue-104-105/rv1/step38/ (corrective candidate in progress at n=3 (report-only §3 attribution; n=1/n=2 snapshots preserved as *-n1.md/*-n2.md); overlay pdca-dotnet)", t, count=1)
# Slice updates
i=t.index("### Step 38\n"); j=t.index("\n## Campaign outcome\n", i)
seg=t[i:j]
assert seg.count("attempt: `n=2`")==1
seg=seg.replace("attempt: `n=2`",
    "attempt: `n=3` (corrective DO round 2 started at n=3 after recheck CHECK `not accepted` (ses_d4699acb6ffeKV3uBieiqQOv9K) on new key step38-await-cost-2/pending-callback-zero-attribution, first occurrence at n=2, not a recurrence; prior key step38-e3-feasibility-and-remaining-work closed by that recheck (105-E3 met); report-only §3 attribution correction, §9/measurements/source/IR unchanged, no reruns)",1)
# CHECK record append
anchor="Независимость actual-run для recheck — драйверу подтвердить отдельно."
assert anchor in seg
seg=seg.replace(anchor, anchor+f"\n\nRECHECK (тот же CHECK ses_d4699acb6ffeKV3uBieiqQOv9K; припинован дословно: step38/check-report-step38-r2.md sha256 {CHK2}): вердикт `not accepted` при N=38/r=1/n=2/3 — 105-AWAIT-COST-1 met, 105-AWAIT-COST-3 met, 105-E3 met (предыдущее замечание step38-e3-feasibility-and-remaining-work закрыто), 105-AWAIT-COST-2 unmet только по атрибуции: observation §3 (строки 191–199 снимка n=2) называет pending resume-callback’и «аллокационно бесплатными» на основании completed-серии, хотя в pending-трассе is_completed — до yield, а после resume идут is_canceled/is_faulted/result/release (logs/cost-runs/cost-await-pending-000.log:77–95), и процессный счётчик её аллокации не выделяет; новое стабильное замечание step38-await-cost-2/pending-callback-zero-attribution подтверждено при n=2, не рецидив; маршрут CHECK → DO, коррекция только §3 итогового отчёта при n=3, сохранённых данных достаточно, новых прогонов не требуется. Независимость actual-run для финального recheck — драйверу подтвердить отдельно.",1)
# Defect history append row
anchor2="observation-step38.md §§3–5,8 (n=1 snapshot observation-step38-n1.md sha256 3348b17da85a731d94c47af4825eb8177958ecb0e7dc12d594a57af72f0bf3ab) | last recurrence: none (first occurrence, no prior fix, no escalation)"
assert anchor2 in seg, "defect anchor"
seg=seg.replace(anchor2, anchor2+f"\nstep38-await-cost-2/pending-callback-zero-attribution | observed N=38/r=1/n=2 (recheck CHECK ses_d4699acb6ffeKV3uBieiqQOv9K, check-report-step38-r2.md sha256 {CHK2}; prior E3 key closed, not a recurrence) | fixes applied: 0 at CHECK; corrective DO round 2 started at n=3 (fix 1 for this key, report-only §3 attribution) | evidence: step38/check-report-step38-r2.md; observation-step38-n2.md §3 lines 191-199 (sha256 d22f57e16553c13a688894ea9fb8b309be177211a7d1bd4ac29b967456b7ab7d); logs/cost-runs/cost-await-pending-000.log:77-95 | last recurrence: none (first occurrence for this key, no escalation)",1)
# DO result prefix note
old_do="Кандидат (corrective, n=2) заморожен pending primary attestation + recheck CHECK:"
assert old_do in seg
seg=seg.replace(old_do, "Corrective DO round 2 at n=3 (report-only §3 attribution; recheck key step38-await-cost-2/pending-callback-zero-attribution, first occurrence, not a recurrence; prior E3 key closed): ниже — замороженный DO result снимка n=2; коррекция только §3 observation (и do-report привязка): pending resume-группа is_canceled/is_faulted/result/release после resume (is_completed — до yield) процессным счётчиком не выделяется, её ненаблюдаемый вклад не записывается нулём и не выводится из completed-медианы 0; §9/E3-вывод, source/IR/сырые замеры не меняются, новых прогонов нет. Кандидат (corrective, n=2) заморожен pending primary attestation + recheck CHECK:",1)
t=t[:i]+seg+t[j:]
row=f"{NOW} | DO | r1 | n=3 | DO started (corrective round 2, report-only): Step 38 n=2->3/3 at start of substantive correction (N/r unchanged); recheck CHECK ses_d4699acb6ffeKV3uBieiqQOv9K pinned verbatim as step38/check-report-step38-r2.md sha256 {CHK2} (verdict not accepted at N=38/r=1/n=2/3: 105-AWAIT-COST-1 met, 105-AWAIT-COST-3 met, 105-E3 met / prior key step38-e3-feasibility-and-remaining-work closed, 105-AWAIT-COST-2 unmet only for §3 zero attribution of pending resume callbacks); new defect key step38-await-cost-2/pending-callback-zero-attribution first occurrence at n=2, not a recurrence, no prior fix for this key; n=2 snapshots preserved (observation-step38-n2.md sha256 d22f57e1…b309be17, do-report-step38-n2.md, check-packet/check-receipt-recheck n=2 snapshots, status-n2-frozen.md = attested pair cc9170fa…cc35c8); scope: ONLY §3 attribution correction in the final comparative report (+ verifier attribution checks if needed) — pending post-resume group is_canceled/is_faulted/result/release (is_completed before yield) is not isolated by the process-wide counter and its unobserved contribution must not be recorded as zero nor inferred from the completed series; §9 E3 conclusion, source/IR/raw measurements and candidate behavior unchanged, no product/measurement reruns (verifier may rerun only against saved artifacts); HEAD 3d3f70aeffffb5a791ba7bd175c7a718d532781f unchanged, no commit before acceptance, no push/PR/fetch/provisioning/publication | step38/check-report-step38-r2.md; .pdca/status/issue-104-105.md (§Step 38)\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"corrective round2 opened n=3 ses={SES} utc={NOW} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} chk2_sha={CHK2}")
