#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step40"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="df7a33ec421ab4e999a5d5b9a81466f342266e24"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
ACC=sha(STEP+"/check-report-step40-accepted.md"); IND=sha(STEP+"/check-independence-actual-runs-step40.md"); PKT=sha(STEP+"/retrospective-step40-ready.md")
assert ACC=="a7bd8d16cf8b1df5a7c19337c964cc2e22160f4ef423ba15cb488666eee81b54", ACC
assert IND=="22c885506385f64222d1b22bcbf729154b3e1af44b9c5962ed954c1436dc9a2f", IND
assert PKT=="659a14e394fb5860f28984f6c4f0c4d2d0d453d6213c554444c3580278116c1a", PKT
pre=sha(STATUS)
assert pre=="3f8095b0056d68c39ef21dfe91937bbb972c7cfaaebddacfa89d6146f8cdeec7", pre
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
i=t.index("\n### Step 40\n"); j=t.index("\n#### Changed files", i)
seg=t[i:j]
old_phase="- phase: `DO` · record: `open` · outcome: `pending`"
assert seg.count(old_phase)==1
seg=seg.replace(old_phase, "- phase: `ACT` · record: `open` · outcome: `accepted`",1)
anchor_act="\n#### ACT record\n"
assert seg.count(anchor_act)==1
accepted_text=("\nCHECK финальный (recheck) выполнен (ses_d4662ab24ffeZGNDLtN5awMylG; припинен accepted verdict: .pdca/issue-104-105/rv1/step40/check-report-step40-accepted.md, sha256 "+ACC+"): вердикт `accepted` при N=40/r=1/n=2/3 — принят только mixed-sync срез #105, #105 целиком не принят; 105-MIXED-SYNC-1 met (Kolt-исходник генерирует обе стороны: IL Program.Main→MixedGenerated.ManagedCaller.managedCaller→Native_kernel, у хоста нет собственного P/Invoke ядра; MixedGenerated.dll в каталоге запуска совпадает по хешу с инспектированной), 105-MIXED-SYNC-2 met (seed7 7→22→49 и seed1000 1000→3001→6007, один синхронный вызов/один OS-поток/один reverse callback на прогон, native continuation использовал 22/3001, вход ordinary P/Invoke CallConvCdecl без подавления), 105-MIXED-SYNC-3 met (описание регионов/адаптера согласовано с исполненным кодом, DllImport EntryPoint=kernel без заявления отсутствующего аргумента; рецепт с командами/версиями/target x86_64-pc-linux-gnu/exits; 8 отказов exit1 без IR/managed-выхода); оба ключа n=1 (105-mixed-sync-managed-caller-not-from-kolt, 105-mixed-sync-boundary-dllimport-mismatch) закрыты для n=2; новых подтверждённых дефектов нет; verifier 150/150; уверенность только для двух наблюдавшихся вызовов — #62 timing, lend, eligibility, исключения, concurrent ABA и forced GC не подтверждаются; маршрут CHECK→ACT. Независимость actual-run (отдельно, literal primary attestation из host DB): step40/check-independence-actual-runs-step40.md (sha256 "+IND+").\n")
seg=seg.replace(anchor_act, accepted_text+anchor_act,1)
old_act="\n#### ACT record\n\npending\n"
assert seg.count(old_act)==1
seg=seg.replace(old_act, "\n#### ACT record\n\nACT открыт принятым вердиктом этой записью, record остаётся OPEN до ретроспективы; коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 41 не открыт.\n",1)
t=t[:i]+seg+t[j:]
row=f"{NOW} | ACT | r1 | n=2 | ACT opened for Step 40 (accepted mixed-sync scope recorded: 105-MIXED-SYNC-1..3 met at n=2/3 on recheck, both n=1 keys 105-mixed-sync-managed-caller-not-from-kolt and 105-mixed-sync-boundary-dllimport-mismatch closed for n=2 (Kolt-generated managed caller; exact transition metadata description); frozen candidate unchanged; record stays OPEN pending retrospective; Step 40 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md Retrospective section verbatim + exact Step 40 scope inputs; no check.md/overlay; end marker last line verified); candidate/counters/history preserved, frozen candidate unchanged, no product change, Step 41 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/compiler2+samples/generated sources/bridge/host/fixtures/inspector/logs incl. n1 snapshots, CHECK r1+accepted+recheck receipts, independence+retrospective verdict, plan/checkpoint refs, not status alone; temporary executables/shared libraries/dotnet build caches and generated obj/bin excluded), no external checkpoint refresh this dispatch | step40/retrospective-step40-ready.md (sha256 {PKT}); step40/check-report-step40-accepted.md (sha256 {ACC}); step40/check-independence-actual-runs-step40.md (sha256 {IND}); .pdca/status/issue-104-105.md (§Step 40)\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT opened step40 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} pkt={PKT} acc={ACC} ind={IND}")
