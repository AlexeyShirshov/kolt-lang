#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step41"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="e0cf3fa41cb100cb7d3f924757c9a78bc2aa1139"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
ACC=sha(STEP+"/check-report-step41-accepted.md"); IND=sha(STEP+"/check-independence-actual-runs-step41.md"); PKT=sha(STEP+"/retrospective-step41-ready.md")
assert PKT=="d95eeb8ce755a822de03df063c22734a35c5eca6ed37a334aa67a0a4de5b090b", PKT
pre=sha(STATUS)
assert pre=="63c388fd76d1f1f3140d8edecb1bb5de4f7b488241a386a5e946203b6cd63f30", pre
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
i=t.index("\n### Step 41\n"); j=t.index("\n#### Changed files", i)
seg=t[i:j]
old_phase="- phase: `DO` · record: `open` · outcome: `pending`"
assert seg.count(old_phase)==1
seg=seg.replace(old_phase, "- phase: `ACT` · record: `open` · outcome: `accepted`",1)
anchor_act="\n#### ACT record\n"
assert seg.count(anchor_act)==1
accepted_text=("\nCHECK финальный (recheck раунда 2) выполнен (ses_d4652d135ffe7dQfk0611pVAvL; припинен accepted verdict: .pdca/issue-104-105/rv1/step41/check-report-step41-accepted.md, sha256 "+ACC+"): вердикт `accepted` при N=41/r=1/n=2/3 — принят только baseline-срез 105-S2, #105 целиком не принят; 105-SYNC-BASE-1 met (тело IlKernel в сохранённом измеренном host.dll прочитано ilspycmd -il exit 0: те же граница цикла/индексация/арифметика/запись в буфер, что в native IR, batch0 тело пропускается; запуски совпали с Python-моделью включая FNV; ordinary P/Invoke без SuppressGCTransition; дельта managed-аллокаций 0 в 248 интервалах, native-отсутствие аллокаций по инспекции тела, не глобальный runtime-счётчик), 105-SYNC-BASE-2 met (batch0 +5.943 нс/вызов — разность медиан P/Invoke и native-only на одном kernel.o; отчёт явно включает обвязку и различия вызывающих циклов, изолированная стоимость CLR-перехода не установлена; ключ step41-baseline-overhead-attribution устранён), 105-SYNC-BASE-3 met (таймстампы/контрольные точки/знаменатели сохранены; batch0 [+5.822,+6.077]; 16/256/4096 INCONCLUSIVE; обычная GC не объявлена отсутствующей); раунд 2 закрыл последний пробел без пересборки/перемеров/расхода попытки; verify round2 40/40; результат относится к измеренным путям на этом хосте — forced-GC серия, 105-S2 и #105 в целом остаются открыты; маршрут CHECK→ACT. Независимость actual-run (отдельно, literal primary attestation из host DB): step41/check-independence-actual-runs-step41.md (sha256 "+IND+").\n")
seg=seg.replace(anchor_act, accepted_text+anchor_act,1)
old_act="\n#### ACT record\n\npending\n"
assert seg.count(old_act)==1
seg=seg.replace(old_act, "\n#### ACT record\n\nACT открыт принятым вердиктом этой записью, record остаётся OPEN до ретроспективы; коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 42 не открыт.\n",1)
t=t[:i]+seg+t[j:]
row=f"{NOW} | ACT | r1 | n=2 | ACT opened for Step 41 (accepted sync-baseline scope recorded: 105-SYNC-BASE-1..3 met at n=2/3 on recheck after evidence round 2, key step41-baseline-overhead-attribution closed for n=2 (batch0 +5.943 ns/call as P/Invoke-vs-native-only path difference with inseparable plumbing/caller-loop components, no isolated CLR-transition price claimed; batches 16/256/4096 INCONCLUSIVE); frozen candidate unchanged; record stays OPEN pending retrospective; Step 41 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md Retrospective section verbatim + exact Step 41 scope inputs; no check.md/overlay; end marker last line verified); candidate/counters/history preserved, frozen candidate unchanged, no product change, Step 42 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/sources/host/inspector/control/IR/logs incl. n1 snapshots, inspection + corrected summary, packets/receipts incl. recheck rounds, CHECK r1+recheck+accepted reports, independence+retrospective verdict, plan/checkpoint refs, not status alone; temporary executables/shared libraries/dotnet build caches and generated obj/bin/host-out excluded), no external checkpoint refresh this dispatch | step41/retrospective-step41-ready.md (sha256 {PKT}); step41/check-report-step41-accepted.md (sha256 {ACC}); step41/check-independence-actual-runs-step41.md (sha256 {IND}); .pdca/status/issue-104-105.md (§Step 41)\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT opened step41 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} pkt={PKT} acc={ACC} ind={IND}")
