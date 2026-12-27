#!/usr/bin/env python3
"""Step 18 corrective freeze #2 (fix 2, report-only): record corrected
candidate, fixes applied 1->2, expert release consumed. Verifies product
hashes unchanged before writing."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step18"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="6b413ebfcbea6bf21360c64fd7b865b1880789b3c9b2048af08ececde058adab", sha(STATUS)
PINS={
 STEP+"/src/host.cpp":"8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9",
 WT+"/.pdca/issue-104-105/rv1/step17/ir/post-lowering.ll":"8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551",
 STEP+"/build/run-001/o0.o":"f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0",
 STEP+"/build/run-001/o2.o":"63145f9361d6d7e90052e724b8ce8d878ffb824fde2c33943249c063a877c925",
 STEP+"/logs/run-step18-run-001.log":"862da960eb8d7a77bafcf89ec646cd25c4be6b6c72571b7f398382b78ecd8dd8",
 STEP+"/logs/run-step18-run-002.log":"1fc24d096202aea29d3900351bb0e03d933ed367d51cde79d92c08d93aaa0b91",
 STEP+"/logs/run-step18-run-003.log":"84e106984f53aac76d6e83f2b2eeb493cc019c70d6d734002eb4de14ccd3a73b",
 STEP+"/logs/verify-step18.log":"0489d99488f2b0359b1b89ce7c7ad938723fc68b10aaedebea6f77431a55e410",
 STEP+"/logs/corrective-stats-step18.log":"5cff385905eb7911c264292f764c76510b51214f23570b2a5ba8110eb4f5cff5",
 STEP+"/check-packet-step18-pending-attestation.md":"6d8cb588dbe9c42d2761932e311a1d5af98d9c4c3d4d240eb8aa517dab3a78d1",
 STEP+"/check-receipt-step18-ready.md":"b32153f7df4218d8ba2ee1e386f1678f201d8a5bf0e9bf73726ccde3d7ca1d0c",
 STEP+"/check-receipt-step18-recheck-ready.md":"7285a15573e42abc0097b562b01fb04655cd130e593b95cc84fa4d9049a8afbc",
 STEP+"/observation-step18-n1-superseded.md":"aee8d2291856a070a48947960e325ae40b9381e2efc784800050d22258c23ed8",
 STEP+"/observation-step18-n2-superseded.md":"b4d1f8a7bfe38128de203c81bc9616e2212b10bf7847ab3cb911787c50a054b4",
 STEP+"/do-report-step18-n1-superseded.md":"a3f7793696ae51e4f429a1898f76d77dab2cabad27268eaf7909da20f96a29a5",
 STEP+"/do-report-step18-n2-superseded.md":"b2e0cf69423bef2fcb6c33ff30fc5a5a96b1a22517e6fdbf86d027d1c8a29407",
}
bad=[p for p,h in PINS.items() if sha(p)!=h]
assert not bad, bad
obs=sha(STEP+"/observation-step18.md"); dorep=sha(STEP+"/do-report-step18.md")
chk2=sha(STEP+"/check-report-step18-recheck-r1.md"); exp=sha(STEP+"/check-expert-conclusion-step18.md")
claims=sha(STEP+"/logs/corrective-claims-check-step18.log")
b1=sha(STEP+"/build_packet18.py"); b2=sha(STEP+"/build_ready_receipt18.py"); b3=sha(STEP+"/build_recheck_receipt18.py")
t=open(STATUS).read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
rep("second corrective DO opened at n=3/3 by fresh sole writer ses_d481fa8eeffecjHp6uiqWj3o46 under expert release, report-only, no new runs;",
    f"second corrective DO opened at n=3/3 by fresh sole writer ses_d481fa8eeffecjHp6uiqWj3o46 under expert release, report-only, no new runs; twice-corrected candidate FROZEN pending fresh attestation (observation sha256 {obs});")
rep("logs/external-checkpoint-copy-corrective2-step18.log, аттестация PENDING primary, status после копии не изменяется.",
    f"logs/external-checkpoint-copy-corrective2-step18.log, аттестация PENDING primary, status после копии не изменяется. Corrective freeze #2 (fix 2 применён): observation sha256 {obs} заморожен этой записью; копия финального status в designated external path выполняется сразу после записи.")
i=t.index("\n### Step 18\n"); ei=t.index("## Campaign outcome",i)
sec=t[i:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
di=sec.index("#### DO result\n")+len("#### DO result\n")
ci=sec.index("#### CHECK record",di)
sec=sec[:di]+f"\nДважды исправленный кандидат заморожен при n=3 (pending fresh attestation + recheck #2): .pdca/issue-104-105/rv1/step18/do-report-step18.md (sha256 {dorep}); наблюдение step18/observation-step18.md (sha256 {obs}). Хронология: кандидат n=1 отклонён первым CHECK (ISO-TIME-3/report-vs-run-logs, первое возникновение); fix 1 при n=2 исправлен по всем 24 распределениям, но recheck при n=2 подтвердил тот же ключ на новых утверждениях (fix 1 не закрыл ключ; причина пропуска по expert — corrective_stats считал только entry small→large); fix 2 при n=3 по pinned expert conclusion (ses_d48108c5cffeJj5srqduPLI94C, sha256 {exp}) исправляет оставшиеся утверждения только по сохранённым строкам: resume small→large отдельно от entry (small-медианы resume 32 нс во всех 12 ячейках; разности 0×1/+1×4/+11×5/+32×1/+44×1 → ≤11 нс в 10/12), точный порядок без смежности сопоставляемых direct/indirect, калибровка всех 24 процессов (min 21, медианы {{22,32}}, p90 {{33}}), эпизоды по интервалам, касание p10–p90 = пересечение (пересчёт logs/corrective-claims-check-step18.log sha256 {claims}). Снимки n=1/n=2 сохранены; pending/receipt n=1 и recheck receipt n=2 не менялись; builder'ы выровнены для будущего пакета. Продукт (host/IR/объекты/executables/сырые логи) неизменен, новых экспериментов нет; ISO-TIME-1/2 доказательства сохранены. Вердикт принадлежит новому CHECK.\n\n"+sec[ci:]
srep("fixes applied: 1 (n=2 corrective DO: observation/do-report comparative conclusions corrected against all 24 saved distributions + builders brief aligned; n=1 snapshots preserved)",
     "fixes applied: 2 (fix 1 n=2: observation/do-report corrected against all 24 saved distributions + builders aligned; fix 2 n=3 per expert release ses_d48108c5cffeJj5srqduPLI94C: remaining assertions corrected from saved logs — resume separately from entry, exact order/no adjacency, calibration/episodes/aggregates re-verified; n=1+n=2 snapshots preserved)")
srep("(this release is consumed by that single corrective DO; a further recurrence after fix 2 would require a new expert conclusion for that later fix)",
     "(this release is consumed by that single corrective DO; fix 2 applied at n=3, recurrence pending recheck #2 — this expert conclusion is consumed and must not be reused for a later fix; a further recurrence after fix 2 would require a new expert conclusion for that later fix)")
anchor="- .pdca/issue-104-105/rv1/step18/{advance_status18.py, freeze_correct_status18.py, copy_checkpoint_correct18.py, corrective_stats18.py, build_packet18.py, build_ready_receipt18.py} → corrective advance/freeze/checkpoint-скрипты + пересчёт статистики из сохранённых строк + выровненные builder'ы (bookkeeping only; пакеты/receipt n=1 не переиздавались)"
assert anchor in sec
sec=sec.replace(anchor,anchor+f"""
- .pdca/issue-104-105/rv1/step18/observation-step18.md → исправлен corrective DO #2 при n=3 (fix 2: resume отдельно, точный порядок, калибровка/эпизоды/агрегаты по сохранённым строкам; sha256 {obs}); observation-step18-n2-superseded.md → сохранённый снимок n=2 (sha256 b4d1f8a7…, без изменений)
- .pdca/issue-104-105/rv1/step18/do-report-step18.md → привязка + раздел corrective DO #2 (sha256 {dorep}); do-report-step18-n2-superseded.md → снимок n=2 (sha256 b2e0cf69…, без изменений)
- .pdca/issue-104-105/rv1/step18/{{check-report-step18-recheck-r1.md, check-expert-conclusion-step18.md}} → припиненные дословно recheck (sha256 {chk2}) и expert conclusion по повтору (sha256 {exp})
- .pdca/issue-104-105/rv1/step18/{{pin_recurrence18.py, advance3_status18.py, freeze2_status18.py, copy_checkpoint_correct2_18.py, verify_claims18.py, build_recheck_receipt18.py}} → recurrence-bookkeeping/fix2 advance/freeze/checkpoint-скрипты + пересчёт утверждений из сохранённых строк + recheck builder (bookkeeping only; receipt n=1/n=2 не переиздавались)""",1)
t=t[:i]+sec+t[ei:]
row=f"{NOW} | DO | r1 | n=3 | second fix applied for recurrence of 104-ISO-TIME-3/report-vs-run-logs (corrective DO #2 under pinned expert release ses_d48108c5cffeJj5srqduPLI94C, no new experimental runs): remaining assertions corrected from saved TIMING/calibration lines only (logs/corrective-claims-check-step18.log sha256 {claims}) — resume small->large separately from entry (small resume medians 32ns in all 12 cells, large-small diffs 0x1/+1x4/+11x5/+32x1/+44x1 so <=11ns 10/12; entry also 10/12 with different exceptions +44/+22, not conflated), exact sequential order with no direct/indirect adjacency (direct/small->direct/large->indirect/small->indirect/large per variant), calibration over all 24 processes (min 21, medians {{22,32}}, p90 exactly 33), episode descriptions per interval (run-002 O0/indirect/large resume-concentrated), p10-p90 touching counts as overlap (no touching cases); builders aligned (packet sha256 {b1}, ready sha256 {b2}, recheck sha256 {b3}); n=1+n=2 snapshots and n=1/n=2 packets+receipts preserved unchanged; host/IR/objects/raw logs hash-unchanged; expert release consumed by this single fix (must not be reused for a later fix); twice-corrected candidate FROZEN pending fresh primary attestation of corrective2 freeze pair; status unchanged after copy until attestation; recheck #2 pending, no final ready receipt before attestation, no commit/push/PR, n=4 not authorized | step18/observation-step18.md (sha256 {obs}); step18/do-report-step18.md (sha256 {dorep}); step18/check-report-step18-recheck-r1.md (sha256 {chk2}); step18/check-expert-conclusion-step18.md (sha256 {exp}); logs/external-checkpoint-copy-corrective2-step18.log (written at copy)\n"
assert t.endswith("\n"); t=t+row
open(STATUS,"w").write(t)
print(f"freeze2 utc={NOW} obs={obs} dorep={dorep} claims={claims} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
