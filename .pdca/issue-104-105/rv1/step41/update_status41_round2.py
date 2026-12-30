#!/usr/bin/env python3
"""Step 41 evidence-only round 2 status bindings: CHECK recheck record,
DO result round-2 paragraph, defect-history outcome, changed files,
progress rows. Candidate/counters/raw evidence unchanged (n stays 2/3;
evidence round consumes no attempt)."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
S41=WT+"/.pdca/issue-104-105/rv1/step41"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="e0cf3fa41cb100cb7d3f924757c9a78bc2aa1139"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(STATUS)=="a06c57d93002e964fe8c088cacd48c5732f0a79270d9f9ac19763cdf4fd6b5d3", sha(STATUS)
top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert top==WT and head==HEAD and SES.startswith("ses_"), (top,head,SES)
RECHK=sha(S41+"/check-recheck-step41-n2.md")
R2OBS=sha(S41+"/step41-kernel-equivalence-allocation-round2-observation.md")
ILLOG=sha(S41+"/logs/il-inspect-round2.log")
VER2=sha(S41+"/logs/verify-step41-round2.log")
PKT=sha(S41+"/check-packet-step41-n2r2-pending-attestation.md")
DLL=sha(S41+"/build/host-out/host.dll")
t=open(STATUS,encoding="utf-8").read()
i=t.index("### Step 41\n")
j=t.index("## Campaign outcome", i)
pre, seg, post = t[:i], t[i:j], t[j:]
def rep(old,new):
    global seg
    assert old in seg, old[:180]
    seg=seg.replace(old,new,1)
rep("Дефект закрыт в кандидате на уровне отчёта; вердикт — recheck CHECK.",
    "Дефект закрыт в кандидате на уровне отчёта; вердикт — recheck CHECK. "
    f"Evidence-only раунд 2 `step41-kernel-equivalence-allocation` (CHECK recheck ses_d4652d135ffe7dQfk0611pVAvL, припинен дословно `check-recheck-step41-n2.md` sha256 `{RECHK}`: BASE-2 met, BASE-3 met, BASE-1 unverified — тело IlKernel не наблюдалось; маршрут — только сбор свидетельств, кандидат и счётчики неизменны): тело `Program::IlKernel` в сохранённом измеренном `build/host-out/host.dll` (sha256 `{DLL}`, 8192 байт; тот же DLL, что запускался `run_step41.py`) прочитано существующим тулзом ilspycmd 9.1.0.7988 (`-il`, roll-forward на runtime 10.0.12; все exits 0; `logs/il-inspect-round2.log` sha256 `{ILLOG}`): RVA 0x2050, loop head `i<n` (batch0 сразу возвращает x), тело `j=i&4095`, `ldelem.u4`, xor, `*1664525`, `+1013904223`, `stelem.i4`, `i++`, `ret x` — те же операции/константы/семантика batch, что в проверенном native IR; C#-исходник телом не подменялся. Verifier раунда 2 40/40 PASS (logs/verify-step41-round2.log sha256 `{VER2}`); перемеров/пересборок нет, счётчики n=2/3 сохранены (evidence-раунд попытку не расходует).")
rep("Коммит — только после повторного независимого CHECK.",
    "Коммит — только после повторного независимого CHECK. "
    f"RECHECK выполнен (тот же CHECK ses_d4652d135ffe7dQfk0611pVAvL; привязан к attested паре a06c57d9…cdf4fd6b5d3; припинен дословно: step41/check-recheck-step41-n2.md sha256 {RECHK}): вердикт `not accepted` при N=41/r=1/n=2/3 — 105-SYNC-BASE-2 met (ключ step41-baseline-overhead-attribution устранён), 105-SYNC-BASE-3 met, 105-SYNC-BASE-1 unverified (тело IlKernel в измеренном host.dll не наблюдалось; scout сравнивал IR с C#-исходником); маршрут CHECK→DO только сбор свидетельств: evidence-only раунд 2 `step41-kernel-equivalence-allocation` (тело IlKernel из того же host.dll, привязанное к сохранённым запускам); кандидат и счётчики неизменны, новый дефект реализации не установлен; коммит — только после принятия на recheck.")
rep("last recurrence/escalation: pending recheck at n=2",
    "last recurrence/escalation: closed for n=2 candidate (recheck BASE-2 met at n=2; BASE-1 evidence-only round 2 pending recheck)")
rep("- .pdca/issue-104-105/rv1/step41/n1-snapshots/",
    f"- .pdca/issue-104-105/rv1/step41/ → evidence-only раунд 2: check-recheck-step41-n2.md (припинен recheck CHECK); step41-kernel-equivalence-allocation-round2-observation.md; logs/il-inspect-round2.log; logs/verify-step41-round2.log; inspect_il41.py/verify_step41_round2.py/build_packet41_round2.py/update_status41_round2.py; check-packet-step41-n2r2-pending-attestation.md\n- .pdca/issue-104-105/rv1/step41/n1-snapshots/")
t=pre+seg+post
row1=(f"{NOW} | CHECK | r1 | n=2 | recheck report recorded (ses_d4652d135ffe7dQfk0611pVAvL; pinned verbatim step41/check-recheck-step41-n2.md sha256 {RECHK}): verdict not accepted at N=41/r=1/n=2/3 bound to attested pair a06c57d93002e964fe8c088cacd48c5732f0a79270d9f9ac19763cdf4fd6b5d3 — 105-SYNC-BASE-2 met (key step41-baseline-overhead-attribution fixed), 105-SYNC-BASE-3 met, 105-SYNC-BASE-1 unverified (IlKernel body in measured host.dll not observed; scout compared native IR to C# source); route CHECK->DO evidence-only round 2 step41-kernel-equivalence-allocation; candidate/counters unchanged, no new implementation defect; verify_step41_n2 38/38 noted by CHECK | step41/check-recheck-step41-n2.md; .pdca/status/issue-104-105.md (§Step 41)\n")
row2=(f"{NOW} | DO | r1 | n=2 | evidence-only round 2 completed (recording-time row; candidate/counters/raw timing evidence unchanged, no timing/product reruns, no rebuild, n stays 2/3): inspected actual IlKernel body in preserved measured build/host-out/host.dll sha256 {DLL} (8192 bytes, same DLL that run_step41.py executed) with existing ilspycmd 9.1.0.7988 read-only (-il and decompile, DOTNET_ROLL_FORWARD=LatestMajor onto runtime 10.0.12, all exits 0; logs/il-inspect-round2.log sha256 {ILLOG} binds DLL hash + build/timing provenance hashes); body RVA 0x2050 code-size 45 confirms loop head i<n (batch0 returns x unchanged), j=i&4095, ldelem.u4 load, xor, mul 1664525, add 1013904223, stelem.i4 store, i++, ret x — same operations/constants/batch semantics as verified native IR; C# source not substituted for assembled IL body; verifier round2 40/40 PASS exit 0 (logs/verify-step41-round2.log sha256 {VER2}; first v1 run preserved in first-failed/); packet step41/check-packet-step41-n2r2-pending-attestation.md sha256 {PKT} PENDING attestation; no ready recheck receipt before attestation; no commit/push/PR/fetch/provisioning | step41/step41-kernel-equivalence-allocation-round2-observation.md; step41/logs/il-inspect-round2.log; step41/logs/verify-step41-round2.log; step41/check-packet-step41-n2r2-pending-attestation.md\n")
if not t.endswith("\n"): t+="\n"
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"round2 bindings utc={NOW} rechk={RECHK} r2obs={R2OBS} illog={ILLOG} ver2={VER2} pkt={PKT} dll={DLL} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
