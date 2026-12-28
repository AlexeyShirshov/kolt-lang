#!/usr/bin/env python3
"""Step 41 corrective freeze at n=2: DO result corrective paragraph +
Changed files + progress rows. After this write: external checkpoint
copy only, then status unchanged until fresh primary attestation."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
S41=WT+"/.pdca/issue-104-105/rv1/step41"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="e0cf3fa41cb100cb7d3f924757c9a78bc2aa1139"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
OBS=sha(S41+"/observation-step41.md"); DO=sha(S41+"/do-report-step41.md")
PKT=sha(S41+"/check-packet-step41-n2-pending-attestation.md")
VER2=sha(S41+"/logs/verify-step41-n2.log")
top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert top==WT and head==HEAD and SES.startswith("ses_"), (top,head,SES)
t=open(STATUS,encoding="utf-8").read()
i=t.index("### Step 41\n")
j=t.index("#### CHECK record", i)
seg=t[i:j]
assert seg.count("Вердикт принадлежит CHECK.")>=1
add=(" Corrective n=2: CHECK `not accepted` (ses_d4652d135ffe7dQfk0611pVAvL; `check-report-step41-r1.md` sha256 `ad78364af64f01e3996f4ed2ec1712bdd8fcb77d94960528729d1e595f5e935b`) подтвердил дефект при n=1 (первое подтверждение, исправлений ранее не было): "
 "ключ step41-baseline-overhead-attribution (105-SYNC-BASE-2 unmet — весь остаток назван оценкой перехода без разделения обвязки P/Invoke и различий вызывающих циклов); 105-SYNC-BASE-1 unverified (не подтверждённый дефект) — evidence-only раунд 1 `step41-kernel-equivalence-allocation` (scout ses_d4650f191ffesVc3DAwTGVrEpt; припинен дословно `step41-kernel-equivalence-allocation-observation.md` sha256 `95e46b3fa1afb601b28eb1a9d44e2bab1c14339d72ef55e6901d9881a2618180`); 105-SYNC-BASE-3 met сохранён. "
 "Снимки n=1 сохранены до правок (`n1-snapshots/manifest.log` sha256 `795ee358ef4479bc877da68d9a3a9d56b0f44b4a6c81f4a7f2b5c6dadd925435`, включая status-пару 451ae165…). "
 "Коррекция только отчёта/сводки/verifier-привязок (ядра, артефакты, тайминги и сырые логи не изменены — hash-пины; перемеров нет): (1) атрибуция batch0 — `+5.943 нс/вызов` есть разность медиан ordinary P/Invoke пути (7.413) и native-only контроля (1.470); остаток включает обвязку P/Invoke и различия вызывающих циклов, компоненты не разделены и не разделимы в этом дизайне, остаток не является изолированной стоимостью CLR-перехода; batches 16/256/4096 остаются INCONCLUSIVE; (2) точная граница аллокаций, привязанная к сохранённым артефактам (`logs/inspection-n2.log`: пересчёт хешей, `nm -u kernel.o` пуст, `nm -D libsyncbase.so` экспортирует batch, в IR нет инструкций call): managed-счётчики текущего потока нулевые во всех измеренных интервалах и native-аллокации не видят; native-измеряемый интервал — только цикл вызовов `batch`; runtime-счётчика native-аллокаций и полного наблюдения native-пути в сохранённых свидетельствах нет — вывод ограничен этой границей; (3) метки знаменателей уточнены (`iters` = вызовы на повтор 200000/50000/8000/300; n=31 managed и 62 native-only — количества повторов; `logs/analysis41-corrected-summary.log`, исходный analysis сохранён без изменений). "
 "Verifier n=2 38/38 PASS exit 0 (logs/verify-step41-n2.log sha256 "+VER2+"); compat PASS. Дефект закрыт в кандидате на уровне отчёта; вердикт — recheck CHECK.")
seg=seg.replace("Вердикт принадлежит CHECK.", "Вердикт принадлежит CHECK."+add, 1)
t=t[:i]+seg+t[j:]
old_cf="- .pdca/issue-104-105/rv1/step41/ → кандидат шага 41:"
assert old_cf in t
t=t.replace(old_cf, "- .pdca/issue-104-105/rv1/step41/n1-snapshots/ → снимки n=1 до corrective-правок (manifest.log) + check-report-step41-r1.md + step41-kernel-equivalence-allocation-observation.md (припиненные оригиналы CHECK/scout); corrective-скрипты preserve_n1_41.py/corrective_open41_n2.py/correct_report41_n2.py/verify_step41_n2.py/build_packet41_n2.py/freeze_status41_n2.py/copy_checkpoint_freeze41_n2.py; logs/inspection-n2.log + logs/analysis41-corrected-summary.log + logs/verify-step41-n2.log\n"+old_cf,1)
row1=(f"{NOW} | DO | r1 | n=2 | source-dependent evidence recorded (corrective n=2; recording-time row; per-log UTC inside logs): opened corrective n=2 against attested n=1 freeze pair sha256 451ae165c828e2bb715cf6251184be0c53691adbffb6c4f99bf257f9b8f077a0 (cmp exit 0, 1951245/1951245); n=1 snapshots preserved before substantive edits (n1-snapshots/manifest.log sha256 795ee358ef4479bc877da68d9a3a9d56b0f44b4a6c81f4a7f2b5c6dadd925435); report-only correction for confirmed key step41-baseline-overhead-attribution (first confirmed at n=1, no prior fix): batch0 +5.943 ns/call explicitly the difference of ordinary P/Invoke-path and native-only-control medians, residual includes P/Invoke plumbing and caller-loop differences inseparable in this comparison, not isolated CLR transition cost, batches 16/256/4096 stay INCONCLUSIVE; evidence-only round 1 step41-kernel-equivalence-allocation bound to frozen artifacts by hash recomputation + saved-artifact inspection (logs/inspection-n2.log sha256 b4b3c32fdd48fa3c905ff94796bb67bf7a1c0d6516ca91148d22856998b16e3c: nm -u kernel.o empty, nm -D batch exported, no IR call instructions; exact boundary: managed current-thread counters zero in measured intervals, native interval only the batch call loop, no runtime native allocation counter/full native-path observation in preserved evidence); denominator labels clarified (iters=calls per repeat 200000/50000/8000/300, n=31 managed reps / 62 native-only rows are repetition counts; logs/analysis41-corrected-summary.log sha256 1834dd5d80b23382db29489e372df94e9679d73ba2302842e8cc56a6885a8674, original analysis41.json preserved); measured kernels/artifacts/timing results/raw logs hash-pinned unchanged, no timing reruns; verifier n2 38/38 PASS exit 0 (logs/verify-step41-n2.log sha256 {VER2}; original 46/46 preserved, first n2 verifier run preserved in first-failed/); compat PASS confined to .pdca/; no claim change for forced-GC comparison, pause progress, callback delay, batch crossover, lend, failure-path containment, remaining eligibility, concurrent ABA, cleanup overlapping forced GC; 105-S2 still open | step41/observation-step41.md; step41/do-report-step41.md; step41/logs/inspection-n2.log; step41/logs/analysis41-corrected-summary.log; step41/logs/verify-step41-n2.log; step41/check-report-step41-r1.md; step41/step41-kernel-equivalence-allocation-observation.md; step41/n1-snapshots/manifest.log\n")
row2=(f"{NOW} | DO | r1 | n=2 | Step 41 corrective candidate FROZEN pending recheck attestation (observation sha256 {OBS}; do-report sha256 {DO}; check-packet-n2 sha256 {PKT} — PENDING, not a ready receipt; verify n2 38/38 PASS, compat PASS, batch0 attribution corrected, batches 16/256/4096 INCONCLUSIVE); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; no ready recheck receipt before attestation; recheck CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/GitHub-status | step41/do-report-step41.md; step41/check-packet-step41-n2-pending-attestation.md; logs/external-checkpoint-copy-freeze-step41-n2.log (written at copy)\n")
if not t.endswith("\n"): t+="\n"
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"froze n2 utc={NOW} obs={OBS} do={DO} pkt={PKT} ver2={VER2} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
