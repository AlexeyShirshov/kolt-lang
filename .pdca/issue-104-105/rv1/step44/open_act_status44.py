#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step44"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="2977177ad358008b5e2314969513d8b53ce834cb"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
ACC=sha(STEP+"/check-report-step44-accepted.md"); IND=sha(STEP+"/check-independence-actual-runs-step44.md"); PKT=sha(STEP+"/retrospective-step44-ready.md")
assert PKT=="e2baafa7f964901d1464bd1d019a077faf69678c8c32173f25bbad393a812463", PKT
pre=sha(STATUS)
assert pre=="40c2223dc7ba42410493c5751e41ff673618c5349d014495c29af6c6251e4b4b", pre
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD and top==WT and br=="experiment/104-105-native-async", (head,top,br)
t=open(STATUS,encoding="utf-8").read()
i=t.index("\n### Step 44\n"); j=t.index("\n#### Changed files", i)
seg=t[i:j]
old_phase="- phase: `DO` · record: `open` · outcome: `pending`"
assert seg.count(old_phase)==1, seg.count(old_phase)
seg=seg.replace(old_phase, "- phase: `ACT` · record: `open` · outcome: `accepted`",1)
anchor_act="\n#### ACT record\n"
assert seg.count(anchor_act)==1
accepted_text=("\nCHECK финальный выполнен на recheck после evidence round 1 (ses_d4619925cffeA3a308aiW09sdQ; припинен accepted verdict: .pdca/issue-104-105/rv1/step44/check-report-step44-accepted.md, sha256 "+ACC+"): вердикт `accepted` при N=44/r=1/n=1/3 — принята только отдельная оценка transition overhead на batch0 (+8.181 нс/завершённый round-trip вызов, интервал [+6.250, +10.938]), 105-S2 целиком, forced-GC условия и #105 не приняты; 105-TRANSITION-1 met (inspector-host-v2 ordinary P/Invoke без suppression только у диагностического метода; оба пути на одном kernel.o; verify exit0=model; storage вне замера, callback отсутствует, ядро без аллокаций), 105-TRANSITION-2 met (ilspycmd/objdump: выбор пути до внутреннего цикла один раз на 200000 вызовов; managed вне-call совпадает на уровне IL, native машинные инструкции совпадают кроме получения адреса буфера; native-поправка batch0 −0.005 [−0.422,+0.293]; пустые контроли вычитаются в своих окружениях; glue откалибрована отдельно; finding step44-batch0-caller-loop-attribution refuted/closed — диспетчеризация на итерацию исключена инспекцией замороженных артефактов, тождество JIT машинных циклов не установлено, call-site/stub/pinning/marshaling остаются внутри оценки, квартильный диапазон — разброс, не гарантия систематической границы), 105-TRANSITION-3 met (2 runs×61, 24.4M crossings batch0, verify44 34/34 exit0, batch256 [−6.526,+9.094] отмечен неубедительным, нулевые GC-дельты не выданы за отсутствие обычной GC), backward-compatible met (diffs vs HEAD/task-start exit0 только .pdca/, baseline 32 passed не full gate); маршрут CHECK→ACT; локальный автокоммит предусмотрен планом после retrospective closure, без публикации. Независимость actual-run (отдельно, literal primary attestation из host DB): step44/check-independence-actual-runs-step44.md (sha256 "+IND+").\n")
seg=seg.replace(anchor_act, accepted_text+anchor_act,1)
old_act="\n#### ACT record\n\npending\n"
assert seg.count(old_act)==1, seg.count(old_act)
seg=seg.replace(old_act, "\n#### ACT record\n\nACT открыт принятым вердиктом этой записью, record остаётся OPEN до ретроспективы; коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 45 не открыт.\n",1)
t=t[:i]+seg+t[j:]
row=f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 44 (accepted separate transition-overhead scope recorded: 105-TRANSITION-1..3 met at n=1/3 on evidence recheck after CHECK r1 not accepted on finding step44-batch0-caller-loop-attribution — batch0 ordinary round-trip headline +8.181ns/call interval [+6.250,+10.938] resolved, batch16 +0.733, batch256 INCONCLUSIVE bounds not zero, kernel/caller-loop/glue separated with residual caller-loop difference bounded from frozen IL/objdump artifacts (selection once per repetition, per-iteration outside-call matching except callee/local pointers), stub/pinning/call-site kept inside headline, JIT machine-loop identity not established, no re-measurement; batch crossover, forced-GC conditions and full 105-S2, lend/lend mutable, eligibility, failure-path containment, concurrent ABA and cleanup under forced GC remain uncredited/open, #105 remains open); frozen candidate unchanged; record stays OPEN pending retrospective; Step 44 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md Retrospective section verbatim + exact Step 44 scope inputs; no check.md/overlay; end marker last line verified); candidate/counters/history preserved, frozen candidate unchanged, no product change, Step 45 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/sources/host+inspector+calibrator/scripts/logs incl. first-failed constructions and callerloop inspection logs, packets/receipts of all rounds, CHECK r1+accepted reports, scout+round1 observation, independence+retrospective verdict, plan/checkpoint refs, not status alone; temporary executables/shared libraries/dotnet build caches/obj/bin/out trees/build artifacts handling per prior step practice to be decided at closure manifest), no external checkpoint refresh this dispatch | step44/retrospective-step44-ready.md (sha256 {PKT}); step44/check-report-step44-accepted.md (sha256 {ACC}); step44/check-independence-actual-runs-step44.md (sha256 {IND}); .pdca/status/issue-104-105.md (§Step 44)\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT opened step44 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} pkt={PKT} acc={ACC} ind={IND}")
