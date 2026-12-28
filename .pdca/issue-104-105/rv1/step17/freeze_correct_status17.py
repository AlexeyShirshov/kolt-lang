#!/usr/bin/env python3
"""Step 17 corrective freeze: record corrected candidate (report-only fix 1),
update defect history fix count, changed files, checkpoint sentence and
progress. Verifies product hashes unchanged before writing."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step17"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
PINS={
 STEP+"/src/gen17.cpp":"8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638",
 STEP+"/src/host.cpp":"bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d",
 STEP+"/ir/post-lowering.ll":"8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551",
 STEP+"/build/run-001/o0.o":"f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0",
 STEP+"/build/run-001/o2.o":"63145f9361d6d7e90052e724b8ce8d878ffb824fde2c33943249c063a877c925",
 STEP+"/logs/run-step17-run-001.log":"028963f0698fc0859b4e7549672363331480889dcc4098f6a83c42fffc65cc89",
 STEP+"/check-receipt-step17-ready.md":"c190f5fd09ca166589d386985982b76b0d5f2ae8308f1c2d967deaf82a43f177",
 STEP+"/check-packet-step17-pending-attestation.md":"e98c6ca4ab3af939c0343073b4ba0909f69199b9e9e7c3079a22f59b902fc107",
}
bad=[p for p,h in PINS.items() if sha(p)!=h]
assert not bad, bad
obs=sha(STEP+"/observation-step17.md"); dorep=sha(STEP+"/do-report-step17.md"); chk=sha(STEP+"/check-report-step17-r1.md")
obs_n1=sha(STEP+"/observation-step17-n1-superseded.md"); dorep_n1=sha(STEP+"/do-report-step17-n1-superseded.md")
buildersha=sha(STEP+"/build_ready_receipt17.py")
t=open(STATUS).read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
# line20 trailing: append corrected frozen note
rep("corrective DO opened at n=2/3 report-only — summary reconciled from authoritative Step 17 record/progress (opening/freeze rows at n=1), no counter reset)",
    "corrective DO opened at n=2/3 report-only — summary reconciled from authoritative Step 17 record/progress (opening/freeze rows at n=1), no counter reset; corrected candidate FROZEN pending fresh attestation (observation sha256 "+obs+")")
si=t.index("### Step 17\n"); ei=t.index("## Campaign outcome",si)
sec=t[si:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
# DO result: replace corrective-in-progress paragraph with frozen corrected summary
di=sec.index("#### DO result\n")+len("#### DO result\n")
ci=sec.index("#### CHECK record",di)
sec=sec[:di]+f"\nИсправленный кандидат заморожен при n=2 (pending fresh attestation + recheck): .pdca/issue-104-105/rv1/step17/do-report-step17.md (sha256 {dorep}); наблюдение step17/observation-step17.md (sha256 {obs}). Исходный кандидат n=1 (observation sha256 {obs_n1}, do-report sha256 {dorep_n1}) отклонён первым CHECK только по атрибуции сохранённого состояния и языку слияния cleanup; продукт (gen17/host/IR/объекты/executable/fixture/сырые логи) неизменен, новых прогонов нет, хеши перепроверены при corrective freeze. Corrective fix 1: только observation/do-report — исходные %expected/live.acc отделены от физических полей кадра (seed; large — сырые adapter_live_word @36…64) и рематериализации производных в .resume при O0/O2 (run-step17-run-001.log:519–546,598–655,769–774,1013–1041,1625–1628,1675–1717,1795–1807,1846–1870); «слияние .cleanup» заменено наблюдаемым отсутствием отдельного тела при O2 без заявления механизма. Build-скрипт ready receipt (build_ready_receipt17.py sha256 {buildersha}) приведён к той же атрибуции для будущего recheck-пакета; сами n=1 pending-пакет и ready receipt сохранены без изменений. Остальные числа/evidence без изменений (321/321 ×3, verify 37/37, wrong-seed 15/15, compat PASS). Вердикт принадлежит новому CHECK.\n\n"+sec[ci:]
srep("fixes applied: 0 at advance (corrective DO started; fix applied on corrected comparison docs — count updated at freeze)",
     "fixes applied: 1 (n=2 corrective DO: observation/do-report attribution corrected + builder brief aligned; n=1 snapshots preserved)")
srep("last recurrence: pending recheck","last recurrence: pending recheck — fix applied at n=2, recurrence to be judged by recheck on corrected docs")
# Changed files additions inside step17 section: append after logs bullet
anchor="- .pdca/issue-104-105/rv1/step17/logs/* → свидетельства (gen run-001 + пробы gen-probe001…004/first-failed, runs 001–003 PASS 321/321 + first-failed 307/321 ×3, verify 37/37, wrongseed 15/15, compat/task-start PASS)"
assert anchor in sec
sec=sec.replace(anchor,anchor+f"""
- .pdca/issue-104-105/rv1/step17/observation-step17.md → исправлен корректирующим DO n=2 (только атрибуция сохранённого состояния + язык cleanup; sha256 {obs}); observation-step17-n1-superseded.md → сохранённый снимок n=1 (sha256 {obs_n1}, без изменений)
- .pdca/issue-104-105/rv1/step17/do-report-step17.md → привязка + раздел корректирующего DO n=2 (sha256 {dorep}); do-report-step17-n1-superseded.md → снимок n=1 (sha256 {dorep_n1})
- .pdca/issue-104-105/rv1/step17/check-report-step17-r1.md → припиненный дословно первый CHECK (sha256 {chk}; ses_d4832176cffeZZ0enJ2Z58rs0o)
- .pdca/issue-104-105/rv1/step17/{{advance_status17.py, freeze_correct_status17.py, copy_checkpoint_correct17.py, build_ready_receipt17.py}} → corrective advance/freeze/checkpoint-скрипты + выровненный по атрибуции builder (bookkeeping only; ready receipt n=1 не переиздавался)""",1)
t=t[:si]+sec+t[ei:]
# Checkpoint sentence: after freeze sentence of n=1 (unique step17 freeze phrase)
rep("до неё reliance нет и ready receipt не выпускается; status после копии не изменяется до свежей аттестации.",
    "ready receipt до неё не выпускается; status после копии не изменяется до свежей аттестации. Corrective freeze шага 17 (n=2): исправленный кандидат (observation sha256 "+obs+") заморожен после corrective-записи; копия этого финального status в тот же внешний путь выполняется сразу после записи; доказательство — logs/external-checkpoint-copy-corrective-step17.log; аттестация пары PENDING primary, до неё reliance нет и финальный ready receipt не выпускается; status после копии не изменяется.")
row=f"{NOW} | DO | r1 | n=2 | first fix applied for 104-INDIRECT-MATRIX-3/retained-state-attribution (corrective DO, no new runs): observation/do-report attribution corrected — source-IR %expected/live.acc(word+seed) vs physical frame fields (seed; large raw adapter_live_word @36..64) vs rematerialization in .resume at O0 and O2 (seed+41; word+seed), bound to preserved run-step17-run-001.log:519–546,598–655,769–774,1013–1041,1625–1628,1675–1717,1795–1807,1846–1870; unsupported .cleanup merge replaced by observed absence of a separate body at O2 (mechanism not claimed); build_ready_receipt17.py brief aligned for the future recheck packet (n=1 packet/receipt untouched); previous snapshots preserved unchanged (observation n1 sha256 {obs_n1}, do-report n1 sha256 {dorep_n1}); gen/host/IR/objects/executables/fixture/raw logs hash-unchanged (gen17 8bed5904..., host bdc19f54..., o0.o f47d59bb..., o2.o 63145f93..., run-001 log 028963f0...); corrected candidate FROZEN pending fresh primary attestation of corrective freeze pair; status unchanged after copy until attestation; new CHECK pending, no final ready receipt before attestation, no commit/push/PR | step17/observation-step17.md (sha256 {obs}); step17/do-report-step17.md (sha256 {dorep}); step17/check-report-step17-r1.md (sha256 {chk}); logs/external-checkpoint-copy-corrective-step17.log (written at copy)\n"
assert t.endswith("\n"); t=t+row
open(STATUS,"w").write(t)
print(f"corrective frozen utc={NOW} obs={obs} dorep={dorep} chk={chk} builder={buildersha} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
