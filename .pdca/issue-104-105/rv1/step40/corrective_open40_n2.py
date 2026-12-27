#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step40"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="df7a33ec421ab4e999a5d5b9a81466f342266e24"
CHK="3316eafea90f6a3f95817e34622587b699fc40c6cffd603116153a3d8272fd15"
PAIR="10e278df2d58a7ca0ceb16f2da60e996d4f362c28b7918a530a0bbbdc2a2e643"
MANIFEST="020bc7f08726a1e5975bcb416a142a9b55205c901244c3ab6f669c05856dc385"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
assert sha(STEP+"/check-report-step40-r1.md")==CHK, sha(STEP+"/check-report-step40-r1.md")
assert sha(STEP+"/n1-snapshots/manifest.log")==MANIFEST
pre=sha(STATUS)
assert pre==PAIR, pre
assert sha(EXT)==PAIR
c=subprocess.run(["cmp",STATUS,EXT]).returncode
assert c==0, c
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
assert "105-mixed-sync-managed-caller-not-from-kolt" not in t
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
rep("attempt: `n=1` (ACT-boundary advance N=39→40 записан outgoing writer'ом шага 39 до открытия;",
    "attempt: `n=2` (corrective DO started at n=2 after CHECK `not accepted` (ses_d4662ab24ffeZGNDLtN5awMylG, check-report-step40-r1.md sha256 "+CHK+") on two confirmed first-occurrence keys at n=1 with no prior CHECK fixes: 105-mixed-sync-managed-caller-not-from-kolt (105-MIXED-SYNC-1 unmet) and 105-mixed-sync-boundary-dllimport-mismatch (105-MIXED-SYNC-3 unmet; 105-MIXED-SYNC-2 met preserved); n=1 snapshots preserved before substantive edits (n1-snapshots/manifest.log sha256 "+MANIFEST+"); ACT-boundary advance N=39→40 записан outgoing writer'ом шага 39 до открытия;")
rep("   Phase: DO   Cycle: 40   Plan revision: r1   Attempt: 1/3 (Step 40 opened at n=1 by fresh sole writer ",
    f"   Phase: DO   Cycle: 40   Plan revision: r1   Attempt: 2/3 (Step 40 corrective DO at n=2 started (Kolt-generated managed caller + exact transition-metadata description, keys 105-mixed-sync-managed-caller-not-from-kolt and 105-mixed-sync-boundary-dllimport-mismatch, first occurrences at n=1, no prior CHECK fixes); Step 40 opened at n=1 by fresh sole writer ")
old_form="Step 40 candidate FROZEN pending attestation (observation sha256 64aaeab3…de56b040; verify 113/113 PASS; compat PASS);"
assert t.count(old_form)>=1
t=t.replace(old_form, old_form+" corrective DO at n=2 started, n=1 snapshots preserved (n1-snapshots/manifest.log sha256 "+MANIFEST[:8]+"…);",1)
i=t.index("\n### Step 40\n"); j=t.index("\n#### Changed files", i)
seg=t[i:j]
old_dh="#### Defect history\n\nnone\n"
assert seg.count(old_dh)==1
seg=seg.replace(old_dh,
 "#### Defect history\n\n"
 "105-mixed-sync-managed-caller-not-from-kolt | observed N=40/r=1/n=1 (CHECK ses_d4662ab24ffeZGNDLtN5awMylG check-report-step40-r1.md sha256 "+CHK+": 105-MIXED-SYNC-1 unmet — handwritten C# host Program.Main calls Program.NativeCaller; no Kolt-sample function became the managed caller) | fixes applied: 0 at CHECK; corrective DO started at n=2 (managed caller generated from actual Kolt @managed function into MixedGenerated assembly; handwritten host only loads/invokes it and provides adapter environment) | evidence: check-report-step40-r1.md; logs/il-inspector-host.log (n=1: Main->Program.NativeCaller); n1-snapshots/logs__il-inspector-host.log; n1-snapshots/logs__run-mixed-seed7.log | last recurrence: none (first occurrence, no prior fix, no escalation)\n"
 "105-mixed-sync-boundary-dllimport-mismatch | observed N=40/r=1/n=1 (CHECK ses_d4662ab24ffeZGNDLtN5awMylG check-report-step40-r1.md sha256 "+CHK+": 105-MIXED-SYNC-3 unmet — native-region-boundary.md presented SuppressGCTransition=false as a DllImport argument absent from the built artifact) | fixes applied: 0 at CHECK; corrective DO started at n=2 (transition description corrected to exact executed metadata: DllImport EntryPoint/CallingConvention + UnmanagedCallConv CallConvCdecl, no suppress argument claimed) | evidence: check-report-step40-r1.md; logs/il-inspector-host.log:10-11 (n=1); n1-snapshots/native-region-boundary.md | last recurrence: none (first occurrence, no prior fix, no escalation)\n",1)
old_chk="#### CHECK record\n\nnot run: DO not finished (candidate freeze pending)\n"
assert seg.count(old_chk)==1
seg=seg.replace(old_chk,
 "#### CHECK record\n\n"
 "CHECK выполнен (ses_d4662ab24ffeZGNDLtN5awMylG; припинен дословно: step40/check-report-step40-r1.md sha256 "+CHK+"): вердикт `not accepted` при N=40/r=1/n=1/3 — 105-MIXED-SYNC-2 met (обе цепочки seed7/seed1000 одним синхронным вызовом на один OS-поток, 7→22→49 и 1000→3001→6007, один callback и семь native-событий на прогон), 105-MIXED-SYNC-1 unmet (managed caller собран dotnet из рукописного C#-хоста Program.Main→Program.NativeCaller; ни одна функция Kolt-образца не стала managed caller; ключ 105-mixed-sync-managed-caller-not-from-kolt), 105-MIXED-SYNC-3 unmet (native-region-boundary.md представляет SuppressGCTransition=false как аргумент DllImport, которого нет в собранном артефакте; ключ 105-mixed-sync-boundary-dllimport-mismatch); оба ключа — первое подтверждение при n=1, предыдущих исправлений нет; маршрут CHECK→DO corrective при n=2; коммит только после повторного независимого CHECK.\n",1)
anchor=" Вердикт принадлежит CHECK."
assert seg.count(anchor)==1, seg.count(anchor)
seg=seg.replace(anchor, anchor+
"\n\nCorrective n=2: CHECK `not accepted` (ses_d4662ab24ffeZGNDLtN5awMylG; `check-report-step40-r1.md` sha256 `"+CHK+"`) подтвердил два дефекта при n=1 (первое подтверждение, исправлений ранее не было). Снимки n=1 сохранены до правок (`n1-snapshots/manifest.log` sha256 `"+MANIFEST+"`, включая observation/do-report/packet/ready/compiler/host/lib/IR/status 10e278df…). Коррекция при n=2: managed caller генерируется из фактической Kolt `@managed`-функции образца в сборку MixedGenerated (compiler emits ManagedCaller.cs+csproj; IL инспектора показывает Entry->P/Invoke kernel), рукописный хост только загружает/вызывает generated entry и предоставляет adapter-окружение (регистрирует reverse callback); цепочка managed→native→managed→native→managed, ordinary P/Invoke entry metadata, reverse callback, native continuation и финальный результат у исходного managed caller сохраняются, оба seed повторяются через Kolt-generated caller; описание перехода в native-region-boundary.md и связанных отчётах/verifier приводится в точное соответствие исполненным метаданным (без заявления отсутствующего DllImport-аргумента). Comparable n=1 regression: сохранённые трассы n=1 с Program.Main→Program.NativeCaller против post-fix IL/трасс через сгенерированный caller.",1)
t=t[:i]+seg+t[j:]
row=f"{NOW} | DO | r1 | n=2 | DO started (corrective): Step 40 n=1->2/3 at start of substantive correction (N/r unchanged); CHECK ses_d4662ab24ffeZGNDLtN5awMylG pinned verbatim as step40/check-report-step40-r1.md sha256 {CHK} (verdict not accepted at N=40/r=1/n=1/3 on attested freeze pair {PAIR[:8]}…{PAIR[-8:]}: 105-MIXED-SYNC-2 met, 105-MIXED-SYNC-1 and 105-MIXED-SYNC-3 unmet); two confirmed defect keys first occurrence at n=1, no prior CHECK fixes (verified absent from status/defect history before editing): 105-mixed-sync-managed-caller-not-from-kolt and 105-mixed-sync-boundary-dllimport-mismatch; n=1 snapshots preserved before substantive edits (n1-snapshots/manifest.log sha256 {MANIFEST}, status-n1-frozen.md = attested pair {PAIR}); scope of correction: initial managed caller generated from the actual Kolt sample with demonstrable provenance Kolt source -> generated managed IL/assembly -> traced invocation, handwritten host/fixture only loads/invokes the generated managed entry and provides the explicit adapter environment while preserving the one-call managed->native->managed->native->managed chain, ordinary P/Invoke entry metadata, reverse-P/Invoke callback, native continuation using the callback result and final result at the original managed caller on both seeds; native-region-boundary.md and related report/verifier bindings corrected to exactly match executed artifact metadata (no absent DllImport SuppressGCTransition argument claimed); Context7 re-consulted for the reused P/Invoke/callconv and delegate APIs; pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, existing .NET 10, no provisioning/downloads/sudo; HEAD {HEAD} unchanged, no commit before recheck acceptance, no push/PR/fetch/tracking changes/publication | step40/check-report-step40-r1.md; .pdca/status/issue-104-105.md (§Step 40)\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"corrective opened step40 n=2 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
