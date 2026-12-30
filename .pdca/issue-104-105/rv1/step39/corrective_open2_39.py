#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step39"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="d6c0b47909e047f61903e8e554a44ae569c56eae"
CHK3=sha_chk="6a4abefda133bc22f8cc4e5eb373c5b07af925a39ed7c660be81028ea9c1d343"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
assert sha(STEP+"/check-report-step39-r3.md")==CHK3
assert sha(STEP+"/n2-snapshots/manifest.log")=="b4077a40113b39eb9ac07b97e25a492effc6292b1632ea60c1edbdae80d04d63"
pre=sha(STATUS)
assert pre=="a9bff48b0f8a409470ff722d7c664b26f892da9d66e6f14fda05e92eba1514b7", pre
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
rep("attempt: `n=2` (corrective DO started at n=2 after recheck CHECK `not accepted`",
    "attempt: `n=3` (corrective fix 2 DO started at n=3 after recheck CHECK `not accepted` (ses_d4681baf1ffeGIixtb8FD6g7nT, check-report-step39-r3.md sha256 "+CHK3+") on recurrence of key 105-repeat3-stale-token-alias-on-natural-reuse (fix 1 at n=2 removed state-changing interference but generation query still disclosed current generation 9 for stale handle 0x8); corrective DO started at n=2 after recheck CHECK `not accepted`")
rep("""   Phase: DO   Cycle: 39   Plan revision: r1   Attempt: 2/3 (Step 39 corrective DO at n=2 started""",
    f"""   Phase: DO   Cycle: 39   Plan revision: r1   Attempt: 3/3 (Step 39 corrective fix 2 at n=3 started (read/query generation refusal, same key 105-repeat3-stale-token-alias-on-natural-reuse, recurrence confirmed at n=2 recheck, fix 1 failed-fix binding); Step 39 corrective DO at n=2 started""")
old_form="corrective candidate FROZEN pending attestation (observation sha256 04f10dff…7816522e; verify 157/157 PASS; compat PASS);"
assert t.count(old_form)==1, t.count(old_form)
t=t.replace(old_form, old_form+" corrective fix 2 at n=3 started (same defect key, recurrence at n=2; n=2 snapshots preserved, n2-snapshots/manifest.log sha256 b4077a40…);",1)
i=t.index("\n### Step 39\n"); j=t.index("\n#### Changed files", i)
seg=t[i:j]
old_fix="fixes applied: 1 at n=2 (fix 1: generation-aware handle (generation<<3)|slot, resolve-before-access stage13 in generated resume/ack, generation validation in host bridge entries release/getters/retired/ownership; verifier confinement anchor fixes not counted)"
assert seg.count(old_fix)==1
seg=seg.replace(old_fix, old_fix+"; recurrence confirmed at n=2 recheck (check-report-step39-r3.md sha256 "+CHK3+": generation query returned current generation 9 for stale handle 0x8 — fix 1 incomplete on read paths); corrective fix 2 started at n=3 (generation/is_retired query refusal -1 on stale generation, stale-refusal traces no longer print record generation)",1)
old_last="last recurrence: none (fix 1 applied at n=2 pending recheck; first occurrence at n=1, no prior fix, no escalation)"
assert seg.count(old_last)==1
seg=seg.replace(old_last, "last recurrence: n=2 recheck (check-report-step39-r3.md, ses_d4681baf1ffeGIixtb8FD6g7nT; fix 1 failed on read/query disclosure of current generation; corrective fix 2 at n=3 pending recheck, no escalation)",1)
anchor_act="\n#### ACT record\n"
assert seg.count(anchor_act)==1
recheck_text=("\nRECHECK 2 (тот же CHECK ses_d4681baf1ffeGIixtb8FD6g7nT; припинен дословно: step39/check-report-step39-r3.md sha256 "+CHK3+"): вердикт `not accepted` при N=39/r=1/n=2/3 на кандидате librepeat.so 7c117c06… — 105-REPEAT-1 met, 105-REPEAT-2 met, 105-REPEAT-3 unmet рекурренсом того же ключа: fix 1 устранил state-changing вмешательство (resume/ack/release/close stale-пробы post-fix без мутаций, новая операция завершается нормально), но query-пробы stale handle 0x8 возвращают поколение 9 новой живой операции вместо отказа — доступ на чтение при естественной повторной выдаче слота не закрыт; ключ 105-repeat3-stale-token-alias-on-natural-reuse подтверждён как failed-fix/recurrence binding (fix 1 при n=2 не засчитан закрывающим); маршрут CHECK→DO fix 2 при n=3: comparable исполняемая read-регрессия (n=2 трейсы savedGenObserved=9 сохранены, post-fix stale query обязан отказать без раскрытия текущего поколения/состояния при штатном завершении живой операции); коммит только после повторного независимого CHECK.\n")
seg=seg.replace(anchor_act, recheck_text+anchor_act,1)
tail="Вердикт принадлежит recheck CHECK."
assert seg.count(tail)==1, seg.count(tail)
seg=seg.replace(tail, tail+"""

Corrective fix 2 (n=3, тот же ключ, рекурренс после fix 1): generation query и эквивалентные read/query записи обязаны отказывать stale handle до возврата любого текущего состояния. Снимки n=2 сохранены до правок (`n2-snapshots/manifest.log` sha256 `b4077a40…`, включая observation/do-report/packet-n2/receipt-n2/bridge/compiler/hosts/librepeast.so 7c117c06…/status a9bff48b…). Исправление только мостовое: `kolt_token_generation_of` для handle-формы возвращает поколение только при exact совпадении с записью слота (live/retired/ownership), иначе -1 без раскрытия текущего поколения; `token_is_retired` handle-формы при несовпадении поколений возвращает -1; stale-refusal трейсы ownership больше не печатают record generation. Comparable read-регрессия: сохранённые n=2 query-трейсы (`logs/round1-n2/` savedGenObserved=9 для stale 0x8) против post-fix targeted проб (stale query = -1 без раскрытия, без изменения состояния, штатное завершение живой операции). State-changing защиты fix 1 и прямой resume/>128 циклов сохраняются.""".replace("librepeast.so","librepeat.so"),1)
t=t[:i]+seg+t[j:]
row=f"{NOW} | DO | r1 | n=3 | DO started (corrective fix 2): Step 39 n=2->3/3 at start of substantive correction (N/r unchanged); recheck CHECK ses_d4681baf1ffeGIixtb8FD6g7nT pinned verbatim as step39/check-report-step39-r3.md sha256 {CHK3} (verdict not accepted at N=39/r=1/n=2/3 on corrected library librepeat.so 7c117c06…7666: 105-REPEAT-1/2 met, 105-REPEAT-3 unmet as recurrence of key 105-repeat3-stale-token-alias-on-natural-reuse — fix 1 removed state-changing interference but generation query returned current generation 9 for stale handle 0x8, read disclosure remained); defect history verified before editing (key confirmed at n=1, fix 1 applied at n=2, recurrence binding at n=2 recheck, no escalation); n=2 snapshots preserved before substantive edits (n2-snapshots/manifest.log sha256 b4077a40…, status-n2-frozen.md = attested pair a9bff48b…); scope of fix 2: complete generation-aware boundary on read/query paths (generation query and equivalent supported accessors exercised by probes refuse stale generation before returning any current generation/state; state-changing protections and direct resume/>128-cycle behavior preserved; comparable executable read regression: preserved n=2 traces show savedGenObserved=9 disclosure, post-fix probes must show stale query refusal -1 with no disclosure, no state change, normal live completion); HEAD {HEAD} unchanged, no commit before recheck acceptance, no push/PR/fetch/provisioning/publication | step39/check-report-step39-r3.md; .pdca/status/issue-104-105.md (§Step 39)\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"corrective fix2 opened step39 n=3 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
