#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step42"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="8cc7b6dfe1a1123c13efe2c9a5d2a8970ca766fd"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
ACC=sha(STEP+"/check-report-step42-accepted.md"); IND=sha(STEP+"/check-independence-actual-runs-step42.md"); PKT=sha(STEP+"/retrospective-step42-ready.md")
assert PKT=="f3871a8b2eedc0259d1168e1f073f96eaae241a37a216ac1dbaab8146d485851", PKT
pre=sha(STATUS)
assert pre=="affc35771ac13e2e539ba2694e85eaf00b1bf6bee68d272e27989592a646a6d7", pre
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
i=t.index("\n### Step 42\n"); j=t.index("\n#### Changed files", i)
seg=t[i:j]
old_phase="- phase: `DO` · record: `open` · outcome: `pending`"
assert seg.count(old_phase)==1, seg.count(old_phase)
seg=seg.replace(old_phase, "- phase: `ACT` · record: `open` · outcome: `accepted`",1)
anchor_act="\n#### ACT record\n"
assert seg.count(anchor_act)==1
accepted_text=("\nCHECK финальный (recheck corrective n=2) выполнен (ses_d463e4ee1ffeebyftAf1It4Gxw; припинен accepted verdict: .pdca/issue-104-105/rv1/step42/check-report-step42-accepted.md, sha256 "+ACC+"): вердикт `accepted` при N=42/r=1/n=2/3 — принят только парный forced-GC срез 105-S2, 105-S2 целиком и #105 не приняты; 105-GC-PROGRESS-1 met (ядра/серия не изменились; verify 9/9 exit 0; IL+метаданные: метки внутри ядра, ordinary P/Invoke без SuppressGCTransition; аллокаций измеряющего потока 0), 105-GC-PROGRESS-2 met (трассы+Gen2 подтверждают blocking; окна по SuspendEEStop→RestartEEStart, не по времени вызова GC; 51206 строго внутренних меток в 425/444 native-окон, 0 в 449 managed; ширина привязки native-forced 1449 нс / часы 40 нс), 105-GC-PROGRESS-3 met (verify42_n2 49/49 exit 0; медиана длительностей 493454 нс, медиана строгих нижних границ 27392 итерации/паузу — не точное число; контроль D-интервалы 1458/1446 меток; естественных сборок в измеренных спанах не наблюдалось; stamp-влияние +5.1%/+4.6% отдельно; ключи n=1 закрыты для n=2: no-mark ноль доказан только внутри гарантированного окна, endpoints раунд 1 закрыл пробел, numeric consistency сверена с пересчётом); точные числа итераций и работа в неопределённых краях пауз не установлены; маршрут CHECK→ACT. Независимость actual-run (отдельно, literal primary attestation из host DB): step42/check-independence-actual-runs-step42.md (sha256 "+IND+").\n")
seg=seg.replace(anchor_act, accepted_text+anchor_act,1)
old_act="\n#### ACT record\n\npending\n"
assert seg.count(old_act)==1, seg.count(old_act)
seg=seg.replace(old_act, "\n#### ACT record\n\nACT открыт принятым вердиктом этой записью, record остаётся OPEN до ретроспективы; коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 43 не открыт.\n",1)
t=t[:i]+seg+t[j:]
row=f"{NOW} | ACT | r1 | n=2 | ACT opened for Step 42 (accepted forced-GC progress scope recorded: 105-GC-PROGRESS-1..3 met at n=2/3 on recheck after one corrective attempt for keys step42-no-mark-classification + step42-report-numeric-consistency (confirmed at n=1) and step42-iteration-bound-endpoints (unverified at n=1, evidence round 1), all closed for n=2 — 51206 strictly-internal marks in 425/444 windows, median strict lower bound corrected to 27392 iterations per pause (prior 27393 withdrawn), mark-less windows classified only within proven inner-window scope, numeric consistency restored, no re-measurement; separate transition overhead, callback/re-entry delay, batch crossover, lend/lend mutable, failure paths, concurrent teardown safety under GC and ABA remain uncredited/open, 105-S2 whole and #105 remain open); frozen candidate unchanged; record stays OPEN pending retrospective; Step 42 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md Retrospective section verbatim + exact Step 42 scope inputs; no check.md/overlay; end marker last line verified); candidate/counters/history preserved, frozen candidate unchanged, no product change, Step 43 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/sources/host/inspector/stamp/IR/logs/runs incl. n1 snapshots, endpoint proof + corrected summaries, packets/receipts incl. recheck rounds, CHECK r1+accepted reports, independence+retrospective verdict, plan/checkpoint refs, not status alone; temporary executables/shared libraries/dotnet build caches/obj/bin/out trees/build artifacts and raw traces handling per prior step practice to be decided at closure manifest), no external checkpoint refresh this dispatch | step42/retrospective-step42-ready.md (sha256 {PKT}); step42/check-report-step42-accepted.md (sha256 {ACC}); step42/check-independence-actual-runs-step42.md (sha256 {IND}); .pdca/status/issue-104-105.md (§Step 42)\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT opened step42 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} pkt={PKT} acc={ACC} ind={IND}")
