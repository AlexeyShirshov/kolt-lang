#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step39"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="d6c0b47909e047f61903e8e554a44ae569c56eae"
CHK2="c1761eff7c4b0fe2811fd1cb5b8ef1b0b30087db467bae14252ffeaca605cc02"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
assert sha(STEP+"/check-report-step39-r2.md")==CHK2
assert sha(STEP+"/n1-snapshots/manifest.log")=="c51a5644f5a6842682315bc469532efd00bb9cd0d70f1d29b15e3cf11d7a710f"
pre=sha(STATUS)
assert pre=="af3fb6a3c3cd8c3101fa02075bd681de8b777403dc56e443829fc7c658ffce78", pre
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
rep("attempt: `n=1` (ACT-boundary advance N=38→39 записан outgoing writer'ом шага 38 до открытия;",
    "attempt: `n=2` (corrective DO started at n=2 after recheck CHECK `not accepted` (ses_d4681baf1ffeGIixtb8FD6g7nT, check-report-step39-r2.md sha256 "+CHK2+") on confirmed key 105-repeat3-stale-token-alias-on-natural-reuse, first occurrence at n=1, no prior fix; evidence round 1 did not spend an attempt (round1-probehost kept separate, snapshots n1-snapshots/ preserved before substantive edits); ACT-boundary advance N=38→39 записан outgoing writer'ом шага 38 до открытия;")
rep("""   Phase: DO   Cycle: 39   Plan revision: r1   Attempt: 1/3 (Step 39 opened at n=1 by fresh sole writer """,
    f"""   Phase: DO   Cycle: 39   Plan revision: r1   Attempt: 2/3 (Step 39 corrective DO at n=2 started (generation-aware opaque-token boundary fix 1, key 105-repeat3-stale-token-alias-on-natural-reuse, first occurrence at n=1, no prior fix); Step 39 opened at n=1 by fresh sole writer """)
old_form="evidence round 1 frozen pending recheck attestation (probe summary sha256 f48efebd…6e801dac);"
assert t.count(old_form)>=1
t=t.replace(old_form, old_form+" corrective DO at n=2 started, n=1 snapshots preserved (n1-snapshots/manifest.log sha256 c51a5644…);",1)
EV=sha(STEP+"/repeat-stale-token-natural-reuse-round1.md"); SUM=sha(STEP+"/logs/round1/round1-summary.log")
i=t.index("\n### Step 39\n"); j=t.index("\n#### Changed files", i)
seg=t[i:j]
old_dh="#### Defect history\n\nnone\n"
assert seg.count(old_dh)==1
seg=seg.replace(old_dh, "#### Defect history\n\n105-repeat3-stale-token-alias-on-natural-reuse | observed N=39/r=1/n=1 (initial CHECK ses_d4681baf1ffeGIixtb8FD6g7nT check-report-step39-r1.md: 105-REPEAT-3 unverified; recheck CHECK same session check-report-step39-r2.md sha256 "+CHK2+": 105-REPEAT-3 unmet confirmed) | fixes applied: 0 at CHECK; corrective DO round started at n=2 (fix 1, generation-aware supported opaque-token boundary) | evidence: check-report-step39-r1.md; check-report-step39-r2.md; repeat-stale-token-natural-reuse-round1.md; logs/round1/run-stale-resume-seed7.log:506-542; logs/round1/run-stale-release-seed7.log:506-517; logs/round1/run-stale-close-seed7.log:506-517; logs/round1/round1-summary.log:13-29 | last recurrence: none (first occurrence, no prior fix, no escalation)\n",1)
anchor_act="\n#### ACT record\n"
assert seg.count(anchor_act)==1
recheck_text=("\nRECHECK (тот же CHECK ses_d4681baf1ffeGIixtb8FD6g7nT; припинен дословно: step39/check-report-step39-r2.md sha256 "+CHK2+"): вердикт `not accepted` при N=39/r=1/n=1/3 на неизменённом кандидате (librepeat.so e6e04e0b…5cd3) — 105-REPEAT-1 met, 105-REPEAT-2 met, 105-REPEAT-3 unmet: при естественной повторной выдаче слота сохранённый токен цикла 1 воздействовал на живой цикл 9 (resume выставил outcome до завершения Task и ack преждевременно возобновил frame с результатом −2147483633 вместо 50; ack выставил acked; release и close сорвали завершение корутины); подтверждённый стабильный ключ 105-repeat3-stale-token-alias-on-natural-reuse, первое подтверждение при n=1, предыдущих исправлений нет; маршрут CHECK→DO corrective fix 1 при n=2, сопоставимая исполняемая регрессия обязательна (n=1 трейсы вмешательства сохранены, post-fix пробы должны показать отказ без изменения состояния и штатное завершение); коммит только после повторного независимого CHECK. Раунд сбора свидетельств попытку не израсходовал.\n")
seg=seg.replace(anchor_act, recheck_text+anchor_act,1)
tail="logs/first-failed-round1/ (ожидания хоста, кандидат не тронут)."
assert seg.count(tail)==1, seg.count(tail)
seg=seg.replace(tail, tail+"""

#### Corrective n=2: generation-aware opaque-token граница

Recheck CHECK `not accepted` (ses_d4681baf1ffeGIixtb8FD6g7nT; `check-report-step39-r2.md` sha256 """+CHK2+""") подтвердил дефект `105-repeat3-stale-token-alias-on-natural-reuse` при n=1 (105-REPEAT-3 unmet; первое подтверждение, исправлений ранее не было; evidence round 1 попытку не потратил). Снимки n=1 сохранены до правок (`n1-snapshots/manifest.log` sha256 `c51a5644…`, включая observation/do-report/packet/receipts/bridge/compiler/hosts/librepeat.so/status af3fb6a3…). Коррекция при n=2: поддерживаемая граница становится generation-aware — host-предъявляемый opaque token несёт поколение (`generation<<3 | slot`), generated resume/ack записи разрешают его только при совпадении поколения с живой записью и отказывают stale до ownership/доступа к frame (stage 13), а мостовые host-записи (release/getters/retired-claim/is_retired/ownership close-wait-state) применяют ту же проверку поколения по значению до разыменования. Прямой CLR→native resume, >128 циклов в процессе и per-cycle cleanup сохраняются; comparable regression — сохранённые n=1 stale-пробы вмешательства против post-fix targeted natural-reuse проб отказа без изменения состояния со штатным завершением цикла 9.""",1)
t=t[:i]+seg+t[j:]
row=f"{NOW} | DO | r1 | n=2 | DO started (corrective): Step 39 n=1->2/3 at start of substantive correction (N/r unchanged); recheck CHECK ses_d4681baf1ffeGIixtb8FD6g7nT pinned verbatim as step39/check-report-step39-r2.md sha256 {CHK2} (verdict not accepted at N=39/r=1/n=1/3 on unchanged candidate librepeat.so e6e04e0b…5cd3: 105-REPEAT-1/2 met, 105-REPEAT-3 unmet); confirmed defect key 105-repeat3-stale-token-alias-on-natural-reuse first occurrence at n=1, no prior fix (verified in status/history before start; evidence round 1 did not spend an attempt); n=1 snapshots preserved before substantive edits (n1-snapshots/manifest.log sha256 c51a5644…, status-n1-frozen.md = attested pair af3fb6a3…); scope of correction: generation-aware supported opaque-token boundary in the isolated Step 39 prototype covering resume/ack/release/close and equivalent supported entry points exercised by the stale-token probes, rejecting stale generation before state access/mutation, preserving direct CLR->native resume, one-process >128 pending cycles, per-cycle cleanup and prior accepted artifacts/production code; comparable executable regression preserved (n=1 traces show interference on the old candidate; post-fix targeted natural-reuse probes must show refusal with no state change and normal completion of the new operation); HEAD {HEAD} unchanged, no commit before recheck acceptance, no push/PR/fetch/provisioning/publication | step39/check-report-step39-r2.md; .pdca/status/issue-104-105.md (§Step 39)\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"corrective opened step39 n=2 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
