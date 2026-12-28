#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step43"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="e1cf6e623dc50ece767aa1bbcdbf2d21eb3cf46a"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
ACC=sha(STEP+"/check-report-step43-accepted.md"); IND=sha(STEP+"/check-independence-actual-runs-step43.md"); PKT=sha(STEP+"/retrospective-step43-ready.md")
assert PKT=="563cb4b0b0d6f6fd0063eb7a14a2edd6893308033fadd0a6534cdef6a3dc1f90", PKT
pre=sha(STATUS)
assert pre=="2e05842bd081bf341cd71083aa9b2450dc0aaf62ee7797814587bcca042b4d52", pre
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
i=t.index("\n### Step 43\n"); j=t.index("\n#### Changed files", i)
seg=t[i:j]
old_phase="- phase: `DO` · record: `open` · outcome: `pending`"
assert seg.count(old_phase)==1, seg.count(old_phase)
seg=seg.replace(old_phase, "- phase: `ACT` · record: `open` · outcome: `accepted`",1)
anchor_act="\n#### ACT record\n"
assert seg.count(anchor_act)==1
accepted_text=("\nCHECK финальный выполнен (ses_d4626c70bffearEgvi1qs7e2Tp; припинен accepted verdict: .pdca/issue-104-105/rv1/step43/check-report-step43-accepted.md, sha256 "+ACC+"): вердикт `accepted` при N=43/r=1/n=1/3 — принята только парная серия 105-S2 по задержке входа в callback, 105-S2 целиком и #105 не приняты; 105-CALLBACK-TIME-1 met (исполнявшаяся сборка: сгенерированный ordinary Cdecl P/Invoke без SuppressGCTransition, реальный reverse P/Invoke, Stopwatch первым действием callback; host-verify exit 0 стадии 1,10,11,2,3 результаты 7→49/1000→6007; одна сборка/нагрузка/прогрев в обеих сериях; отличия от #62 в observation §2), 105-CALLBACK-TIME-2 met (881 пара SuspendEEStop→RestartEEStart, gen-дельты==forced collections per-run; пересчёт подтвердил 229 попыток в 153 окнах строго внутри гарантированных пауз, 16 пограничных исключены; границы GC.Collect не использовались), 105-CALLBACK-TIME-3 met (analysis summary: подтверждённые p50 16847124 нс n=229, контрольная baseline-выборка p50 128 нс n=58735 из 58648617, хвост сохранён отдельно; часы ≤40 нс, события ≤1577 нс, метки ~23–24 нс/оп; verify43 54/54 exit 0, все 10 трасс exit 0); неблокирующие замечания CHECK (заголовки run.log workers=16 при фактических 32 по отчётам процесса и IL; IL показывает аллокацию массива после измеряемого интервала — отсутствия аллокаций во всей обвязке не доказано); причинная оценка эффекта GC для произвольного вызова не установлена (forced-подвыборка отобрана по попаданию в паузу, значительная часть задержки после RestartEEStart; разница 120/128 нс не установлена как эффект); маршрут CHECK→ACT. Независимость actual-run (отдельно, literal primary attestation из host DB): step43/check-independence-actual-runs-step43.md (sha256 "+IND+").\n")
seg=seg.replace(anchor_act, accepted_text+anchor_act,1)
old_act="\n#### ACT record\n\npending\n"
assert seg.count(old_act)==1, seg.count(old_act)
seg=seg.replace(old_act, "\n#### ACT record\n\nACT открыт принятым вердиктом этой записью, record остаётся OPEN до ретроспективы; коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 44 не открыт.\n",1)
t=t[:i]+seg+t[j:]
row=f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 43 (accepted callback-entry-delay scope recorded: 105-CALLBACK-TIME-1..3 met at n=1/3 on first CHECK, no corrective attempts — 229 attempts strictly inside guaranteed forced-GC pause windows across 153 windows (16 edge-uncertain excluded), confirmed-in-pause entry delay p50 16847124ns, control baseline sample p50 128ns with denominators/clock limits stated, entry-after-restart dominance and no causal GC-effect claim preserved, non-blocking remarks recorded (run.log workers header stale at 16 vs actual 32; pair-store allocation after interval not excluded); separate transition overhead, batch crossover, lend/lend mutable, eligibility, failure-path containment, concurrent cleanup safety under GC and ABA remain uncredited/open, 105-S2 whole and #105 remain open); frozen candidate unchanged; record stays OPEN pending retrospective; Step 43 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md Retrospective section verbatim + exact Step 43 scope inputs; no check.md/overlay; end marker last line verified); candidate/counters/history preserved, frozen candidate unchanged, no product change, Step 44 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/compiler/samples/generated sources/bridge/host+fixture/inspector/IR+descriptor/logs incl. first-failed constructions, packets/receipts of all rounds, CHECK accepted report, independence+retrospective verdict, plan/checkpoint refs, not status alone; temporary executables/shared libraries/dotnet build caches/obj/bin/out trees/build artifacts and raw traces handling per prior step practice to be decided at closure manifest), no external checkpoint refresh this dispatch | step43/retrospective-step43-ready.md (sha256 {PKT}); step43/check-report-step43-accepted.md (sha256 {ACC}); step43/check-independence-actual-runs-step43.md (sha256 {IND}); .pdca/status/issue-104-105.md (§Step 43)\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT opened step43 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} pkt={PKT} acc={ACC} ind={IND}")
