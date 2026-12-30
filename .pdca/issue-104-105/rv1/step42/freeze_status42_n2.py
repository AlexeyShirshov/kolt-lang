#!/usr/bin/env python3
"""Step 42 corrective freeze at n=2: correct the Step 42 DO-result numerics
in status (managed/clock/LB/stampcost), record corrected candidate pins,
append progress rows. After this write: external checkpoint copy only."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
S42=WT+"/.pdca/issue-104-105/rv1/step42"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="8cc7b6dfe1a1123c13efe2c9a5d2a8970ca766fd"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
OBS=sha(S42+"/observation-step42.md"); DO=sha(S42+"/do-report-step42.md")
PKT=sha(S42+"/check-packet-step42-n2-pending-attestation.md")
VER=sha(S42+"/logs/verify-step42-n2.log"); EPA=sha(S42+"/logs/endpoint-proof-step42.csv")
COR=sha(S42+"/logs/analysis42-corrected-summary.log")
top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert top==WT and head==HEAD and SES.startswith("ses_"), (top,head,SES)
t=open(STATUS,encoding="utf-8").read()
i=t.index("### Step 42\n")
pre, seg = t[:i], t[i:]
def rep(old,new):
    global seg
    assert old in seg, old[:200]
    seg=seg.replace(old,new,1)
rep("Кандидат заморожен pending primary attestation + CHECK:",
    f"Кандидат n=1 был заморожен pending primary attestation + CHECK (принят не был: CHECK r1 `not accepted` при n=1, corrective DO при n=2 ниже); corrective кандидат n=2 заморожен pending recheck attestation + CHECK:")
rep("34ed7738b087af5310e87a2ad880751189c24bb002d1c867bf79d77e56e4edee", OBS)
rep("851ce99d2e31a894a285034bad98616194a462a73c346039fe60e619c651ab14", DO)
rep("85c590152a1eaa316367659447703f460d78d48afd5761782fcb133e939487dc", PKT)
rep("привязка anchors шириной ≤1449 нс, native-clock калибровка ≤40 нс",
    "привязка anchors шириной ≤1455 нс общий максимум (native-forced ≤1449 нс), native-clock калибровка ≤40 нс")
rep("итерации/паузу строгая нижняя граница p50 27393 (с progress p50 30209, max 64001); managed forced негативный контроль 449 окон / 0 marks; 19 native-окон без marks — наблюдаемое отсутствие, не разрешение.",
    "итерации/паузу строгая нижняя граница p50 27392 (с progress p50 30208, max 64000; corrective n=2: арифметика n=1 27393/30209 исправлена на stamp-gap/финальную метку, единственное окно с одной меткой имеет строгую границу 0 — counted-mark evidence); managed forced негативный контроль 449 окон / 0 marks; 19 native-окон без строго засчитанных marks имеют строгую верхнюю границу 0 итераций внутри гарантированного inner-окна (по-оконное доказательство в endpoint-proof-step42.csv; формулировка n=1 об отсутствии без привязки отозвана).")
rep("~17 нс/mark.", "native +17.054 нс/mark, managed +15.585 нс/mark (по ячейкам).")
add=("- .pdca/issue-104-105/rv1/step42/n1-snapshots/ → снимки n=1 кандидата/отчёта/свидетельств до corrective-правок (manifest.log sha256 2cdcff8625f0c18aebcad938ff1d1a888a8bf5bdd0036cde67891b7defcc06db)\n"
     "- .pdca/issue-104-105/rv1/step42/ (corrective n=2) → check-report-step42-r1.md + step42-iteration-bound-endpoints-observation.md (дословные CHECK/scout); analyze42_n2.py/verify42_n2.py/corrective_open42_n2.py/preserve_n1_42.py/build_packet42_n2.py/freeze_status42_n2.py; logs/endpoint-proof-step42.csv + endpoint-summary-step42.log + analysis42-corrected-summary.log + endpoint-run-n2.log + verify-step42-n2.log; check-packet-step42-n2-pending-attestation.md. Ядра/тайминги/сырые трассы n=1 без изменений (hash-verified в verify42_n2.py)\n")
assert "#### Git state" in seg
seg=seg.replace("#### Git state", add+"#### Git state",1)
t=pre+seg
row1=(f"{NOW} | DO | r1 | n=2 | source-dependent evidence recorded (corrective n=2; recording-time row; per-log UTC inside logs): opened corrective n=2 against attested n=1 freeze pair sha256 4da599addc6be0bf70ea2b4b7b0b0afbf9c5d85fd7fed64f125a5414c4926816 (cmp exit 0, 2010359/2010359); n=1 snapshots preserved before substantive edits (n1-snapshots/manifest.log sha256 2cdcff8625f0c18aebcad938ff1d1a888a8bf5bdd0036cde67891b7defcc06db); evidence action step42-iteration-bound-endpoints round 1 recomputed from preserved traces only (analyze42_n2.py exit 0; no timing-series rerun, kernels/artifacts/raw logs unchanged by hash): all 444 affected native-forced windows enumerated in logs/endpoint-proof-step42.csv (sha256 {EPA}) with mark indices (batch:k:completed-iterations incl. final after-loop mark 65536), adjacent/straddling marks (57 windows with straddling marks), batch start/end and calibration intervals; strict bound corrected for stamp-gap semantics (completed-by-L upper = first later mark count, not count-1): median rigorous LB 27392 (with-progress 30208; n=1 27393/30209 withdrawn), single one-mark window rigorous LB 0 downgraded to counted-mark evidence; 19 no-mark windows proven rigorous upper bound 0 iterations inside guaranteed inner windows (previous final mark k256 before L + next batch start >=R per window), n=1 blanket absence wording withdrawn outside that scoped proof; numeric consistency corrected (managed-forced inner quantiles min347032/p50 472158/p99 2799119/max 37668839 ns — n=1 table had outer values; per-cell event clock maxima native-forced 1449/managed-forced 1440/native-control 1440/managed-control 1455 ns, overall 1455 not 1449; stampcost per-mark native +17.054 ns, managed +15.585 ns); corrected summaries with provenance (logs/endpoint-summary-step42.log, logs/analysis42-corrected-summary.log sha256 {COR}), original analysis42.json preserved unchanged; verifier n2 49/49 PASS exit 0 (logs/verify-step42-n2.log sha256 {VER}); compat vs a35bd10 PASS confined to .pdca/; no claim change for separate transition overhead, callback/re-entry delay, batch crossover, lend, failure paths, concurrent teardown safety under GC, or ABA; 105-S2 still open | step42/observation-step42.md; step42/logs/endpoint-proof-step42.csv; endpoint-summary-step42.log; analysis42-corrected-summary.log; endpoint-run-n2.log; verify-step42-n2.log; step42/check-report-step42-r1.md; step42/step42-iteration-bound-endpoints-observation.md; step42/n1-snapshots/manifest.log\n")
row2=(f"{NOW} | DO | r1 | n=2 | Step 42 corrective candidate FROZEN pending recheck attestation (observation sha256 {OBS}; do-report sha256 {DO}; check-packet-n2 sha256 {PKT} — PENDING, not a ready receipt; verify n2 49/49 PASS, compat PASS, rigorous LB median corrected to 27392, 19 no-mark windows upper-bound 0 inside inner windows); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; no ready recheck receipt before attestation; recheck CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/GitHub-status | step42/do-report-step42.md; step42/check-packet-step42-n2-pending-attestation.md; logs/external-checkpoint-copy-freeze-step42-n2.log (written at copy)\n")
if not t.endswith("\n"): t+="\n"
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"froze step42 n=2 utc={NOW} obs={OBS} do={DO} pkt={PKT} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
