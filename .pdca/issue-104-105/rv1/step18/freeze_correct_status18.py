#!/usr/bin/env python3
"""Step 18 corrective freeze: record corrected candidate (report-only fix 1),
update defect history, changed files, checkpoint sentence and progress.
Verifies product hashes unchanged before writing."""
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step18"
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
PINS={
 STEP+"/src/host.cpp":"8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9",
 WT+"/.pdca/issue-104-105/rv1/step17/ir/post-lowering.ll":"8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551",
 STEP+"/build/run-001/o0.ll":"7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88",
 STEP+"/build/run-001/o2.ll":"6a9f22d5bf7aaebba456e279ec154029124105936c8f05331404897a44d7494b",
 STEP+"/build/run-001/o0.o":"f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0",
 STEP+"/build/run-001/o2.o":"63145f9361d6d7e90052e724b8ce8d878ffb824fde2c33943249c063a877c925",
 STEP+"/build/run-001/host-o0":"f654e9da2007e0fc8e9de0bfbdef1b8cdccff043dfe0fb94ab5833ebdb72d23f",
 STEP+"/build/run-001/host-o2":"f36ebd965a6e83378fc5cc1bd0cb9f2346a795901c5610922ea1c34eab1e9380",
 STEP+"/logs/run-step18-run-001.log":"862da960eb8d7a77bafcf89ec646cd25c4be6b6c72571b7f398382b78ecd8dd8",
 STEP+"/logs/run-step18-run-002.log":"1fc24d096202aea29d3900351bb0e03d933ed367d51cde79d92c08d93aaa0b91",
 STEP+"/logs/run-step18-run-003.log":"84e106984f53aac76d6e83f2b2eeb493cc019c70d6d734002eb4de14ccd3a73b",
 STEP+"/logs/verify-step18.log":"0489d99488f2b0359b1b89ce7c7ad938723fc68b10aaedebea6f77431a55e410",
 STEP+"/check-packet-step18-pending-attestation.md":"6d8cb588dbe9c42d2761932e311a1d5af98d9c4c3d4d240eb8aa517dab3a78d1",
 STEP+"/check-receipt-step18-ready.md":"b32153f7df4218d8ba2ee1e386f1678f201d8a5bf0e9bf73726ccde3d7ca1d0c",
}
bad=[p for p,h in PINS.items() if sha(p)!=h]
assert not bad, bad
obs=sha(STEP+"/observation-step18.md"); dorep=sha(STEP+"/do-report-step18.md"); chk=sha(STEP+"/check-report-step18-r1.md")
obs_n1=sha(STEP+"/observation-step18-n1-superseded.md"); dorep_n1=sha(STEP+"/do-report-step18-n1-superseded.md")
builder1=sha(STEP+"/build_packet18.py"); builder2=sha(STEP+"/build_ready_receipt18.py")
t=open(STATUS).read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
rep("corrective DO opened at n=2 report-only, no counter reset; Step 18 candidate FROZEN pending attestation;",
    f"corrective DO opened at n=2 report-only, no counter reset; corrected candidate FROZEN pending fresh attestation (observation sha256 {obs});")
si=t.index("### Step 18\n"); ei=t.index("## Campaign outcome",si)
sec=t[si:ei]
def srep(old,new):
    global sec
    assert old in sec, old[:140]
    sec=sec.replace(old,new,1)
di=sec.index("#### DO result\n")+len("#### DO result\n")
ci=sec.index("#### CHECK record",di)
sec=sec[:di]+f"\nИсправленный кандидат заморожен при n=2 (pending fresh attestation + recheck): .pdca/issue-104-105/rv1/step18/do-report-step18.md (sha256 {dorep}); наблюдение step18/observation-step18.md (sha256 {obs}). Исходный кандидат n=1 (observation sha256 {obs_n1}, do-report sha256 {dorep_n1}) отклонён первым CHECK только по сравнительному отчёту (ISO-TIME-3); продукт (host/IR/объекты/executables/сырые логи) неизменен, новых экспериментальных прогонов нет, хеши перепроверены при corrective freeze. Corrective fix 1: только observation/do-report — все 24 сохранённых распределения пересчитаны из сырых TIMING-строк (logs/corrective-stats-step18.log); утверждения «direct/indirect ≤11 нс во всех прогонах», «p10–p90 почти полностью перекрываются», «O0/O2 без устойчивого знака» отозваны и заменены описательными наблюдениями без причинной атрибуции (direct/indirect 0–66 нс, 2 непересекающихся интервала из 12; O0≥O2 во всех 12 сравнениях, 0–55 нс, 2 непересекающихся; фиксированный порядок O0→O2/direct→indirect и межпроцессные эпизоды без установленной причины раскрыты; медиана O2/direct/small run-003 65→64,0 нс). Build-скрипты пакетов (build_packet18.py sha256 {builder1}; build_ready_receipt18.py sha256 {builder2}, attestation-literal n=1 не тронут) выровнены по той же атрибуции для будущего recheck-пакета; сами n=1 pending-пакет и ready receipt сохранены без изменений. Остальные числа/evidence без изменений (190/190 ×3, verify 278/278, wrong-seed 15/15, compat PASS; ISO-TIME-1/2 доказательства первого CHECK сохранены). Вердикт принадлежит новому CHECK.\n\n"+sec[ci:]
srep("last recurrence: pending recheck at n=2;","last recurrence: pending recheck at n=2 — fix 1 applied on corrected docs, recurrence to be judged by recheck;")
anchor="- .pdca/issue-104-105/rv1/step18/logs/* → свидетельства (runs 001–003 PASS 190/190, verify 278/278 + first-failed 277/278, probe 15/15, compat/task-start PASS, aggregate)"
assert anchor in sec
sec=sec.replace(anchor,anchor+f"""
- .pdca/issue-104-105/rv1/step18/observation-step18.md → исправлен корректирующим DO n=2 (только сравнительные выводы по всем 24 распределениям; sha256 {obs}); observation-step18-n1-superseded.md → сохранённый снимок n=1 (sha256 {obs_n1}, без изменений)
- .pdca/issue-104-105/rv1/step18/do-report-step18.md → привязка + раздел корректирующего DO n=2 (sha256 {dorep}); do-report-step18-n1-superseded.md → снимок n=1 (sha256 {dorep_n1})
- .pdca/issue-104-105/rv1/step18/check-report-step18-r1.md → припиненный дословно первый CHECK (sha256 {chk}; ses_d4819ec69ffeUUn6CI8ftBGKqp)
- .pdca/issue-104-105/rv1/step18/{{advance_status18.py, freeze_correct_status18.py, copy_checkpoint_correct18.py, corrective_stats18.py, build_packet18.py, build_ready_receipt18.py}} → corrective advance/freeze/checkpoint-скрипты + пересчёт статистики из сохранённых строк + выровненные builder'ы (bookkeeping only; пакеты/receipt n=1 не переиздавались)""",1)
t=t[:si]+sec+t[ei:]
rep("Corrective freeze шага 18 (n=2): исправленный кандидат (observation/do-report, ключ 104-ISO-TIME-3/report-vs-run-logs, fix 1) будет заморожен после corrective-записи;",
    f"Corrective freeze шага 18 (n=2): исправленный кандидат (observation sha256 {obs}, ключ 104-ISO-TIME-3/report-vs-run-logs, fix 1) заморожен после corrective-записи;")
row=f"{NOW} | DO | r1 | n=2 | first fix applied for 104-ISO-TIME-3/report-vs-run-logs (corrective DO, no new experimental runs): all 24 saved distributions recomputed from raw TIMING lines (logs/corrective-stats-step18.log exit 0); retracted claims replaced by observed ranges without causal attribution — direct-vs-indirect pair-median differences 0-66 ns (<=11 ns in 10/12; run-003 O0/large 152 vs 86 disjoint [130,195.1]/[75,88], O2/large 97 vs 76; intervals disjoint 2/12), O0-vs-O2 O0>=O2 in all 12 (0-55 ns, disjoint 2/12), fixed order (O0 before O2, direct before indirect every series) and unexplained whole-process episodes disclosed; O2/direct/small run-003 median corrected 65->64.0 ns (mean 65.3); build_packet18/build_ready_receipt18 briefs aligned for future recheck packet (n=1 attestation literal untouched; n=1 packet/receipt preserved unchanged); previous snapshots preserved unchanged (observation n1 sha256 {obs_n1}, do-report n1 sha256 {dorep_n1}); host/IR/objects/executables/raw logs hash-unchanged (host 8f073ba8..., o0.o f47d59bb..., o2.o 63145f93..., run logs 862da960.../1fc24d09.../84e10698...); corrected candidate FROZEN pending fresh primary attestation of corrective freeze pair; status unchanged after copy until attestation; recheck pending, no final ready receipt before attestation, no commit/push/PR | step18/observation-step18.md (sha256 {obs}); step18/do-report-step18.md (sha256 {dorep}); step18/check-report-step18-r1.md (sha256 {chk}); logs/external-checkpoint-copy-corrective-step18.log (written at copy)\n"
assert t.endswith("\n"); t=t+row
open(STATUS,"w").write(t)
print(f"corrective frozen utc={NOW} obs={obs} dorep={dorep} chk={chk} builders={builder1}/{builder2} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
