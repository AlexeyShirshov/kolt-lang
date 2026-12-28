#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step41"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="e0cf3fa41cb100cb7d3f924757c9a78bc2aa1139"
RETRO="3af2a23ebdcb6d56be9c33466ae9ce8296525d2fbf04c6c9b51244e263632726"
ACC="80faf96c2dc44f797bd5304c80d26dfe088e603064a7254b4da1fbc809645cf0"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
assert sha(STEP+"/retrospective-step41.md")==RETRO
assert sha(STEP+"/check-report-step41-accepted.md")==ACC
pre=sha(STATUS)
assert pre=="c8c19f2b96eda79bb7e6a7afcc32364b992758ee19cf28545e046ae0d0c692de", pre
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
i=t.index("\n### Step 41\n"); j=t.index("\n#### Changed files", i); k=t.index("\n## Campaign outcome", i)
seg=t[i:j]
old_act="\n#### ACT record\n\nACT открыт принятым вердиктом этой записью, record остаётся OPEN до ретроспективы; коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 42 не открыт.\n"
assert seg.count(old_act)==1
seg=seg.replace(old_act, "\n#### ACT record\n\n`record: completed` · outcome: `accepted`\n\nOutcome (шаг 41): ACCEPTED по независимому recheck CHECK (ses_d4652d135ffe7dQfk0611pVAvL при n=2/3 после corrective attempt по ключу step41-baseline-overhead-attribution и двух evidence-only раундов; ключ закрыт для n=2, 105-SYNC-BASE-2 met на recheck). Принят только sync-baseline срез, не 105-S2 и не #105 целиком: 105-SYNC-BASE-1 met (allocation-free IL и LLVM/native kernels выполняют одну нагрузку над заранее выделенным storage с одинаковыми проверяемыми результатами; тело IlKernel прочитано в том же сохранённом измеренном host.dll и совпадает с native IR; ordinary P/Invoke без SuppressGCTransition по исполненным метаданным; нуль managed-аллокаций в измеряемых интервалах, native — по инспекции тела), 105-SYNC-BASE-2 met (batch0 +5.943 нс/вызов — разность медиан P/Invoke и native-only на одном kernel.o с явно включёнными обвязкой и различиями вызывающих циклов; изолированная стоимость CLR-перехода не установлена и не заявляется), 105-SYNC-BASE-3 met (сырые таймстампы/контрольные точки/знаменатели; batch0 [+5.822,+6.077]; 16/256/4096 INCONCLUSIVE; отсутствие forced GC не выдано за отсутствие обычной GC). Verifiers 46/46 + 38/38 + 40/40 PASS; compat vs a35bd10c… PASS. Предел доказательства — измеренные пути на этом данном хосте; forced-GC серия, native progress при паузе, callback/re-entry delay, batch crossover, lend/lend mutable, failure-path containment, остальные eligibility, конкурентный ABA и cleanup при перекрытии с forced GC не подтверждаются и не засчитываются; 105-S2 и #105 в целом остаются открыты. Ретроспектива припинована дословно (step41/retrospective-step41.md, sha256 "+RETRO+").\n",1)
old_less="pending: retrospective not yet conducted"
assert seg.count(old_less)==1
seg=seg.replace(old_less, "Ретроспектива: step41/retrospective-step41.md (дословный оригинал ses_d4652d135ffe7dQfk0611pVAvL — сессия CHECK в retrospective mode; пакет: retrospective-step41-ready.md sha256 d95eeb8ce755a822de03df063c22734a35c5eca6ed37a334aa67a0a4de5b090b). Что сработало: один kernel.o в P/Invoke и native-only контроле дал сопоставимую основу; сохранённые тайминги и измеренный host.dll позволили уточнить отчёт и проверить тело IlKernel без пересборки; два evidence-раунда не израсходовали попытку. Что не сработало: первый отчёт не отделял разность путей от изолированной цены перехода; сводка называла повторы вызовами на повтор; сравнение исходника с IR не показывало собранную сборку — потребовался второй раунд свидетельств, а не исправление ядер. Уроки: (1) методика измерений — до замера задать формулу, знаменатель и границы интерпретации; P/Invoke−native-only включает обвязку и различия циклов, остаток не называть изолированной ценой перехода; повторы и вызовы хранить под разными именами; (2) воспроизводимость — вместе с таймингами сохранять привязку к точным бинарникам; наблюдение тела собранного метода включать в первый пакет, исходник/метаданные не заменяют IL. Категории: методика измерений, воспроизводимость. Пределы: +5.943 нс/вызов характеризует два пути на этом хосте, непустые batch различимой разницы не дали; нуль managed-аллокаций не измеряет native, инспекция ядра не охватывает весь runtime-путь; forced-GC серия не проводилась. Сигнал: ретроспектива шага 41 завершена.",1)
t=t[:i]+seg+t[j:]
# git-state line within Step 41 demoted record (i..k region of new t)
i2=t.index("\n### Step 41\n"); k2=t.index("\n## Campaign outcome", i2)
seg2=t[i2:k2]
a=seg2.index("status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 41 opening;")
b=seg2.index("не выполнялись.", a)+len("не выполнялись.")
new_git=(f"status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 41 opening, corrective n=2, evidence round 2, ACT accepted+closure; "
         f"attested pairs f5c9d41b…/451ae165…/a06c57d9…/63c388fd…, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 40; ACT CLOSED accepted этой записью (completed+Lessons+closure одновременно); согласованный локальный автокоммит принятого шага 41 выполняется сразу после этой closure-записи узким манифестом (хеш — в отчёте исполнителя, послекоммитная правка этого файла не внесена); внешнего refresh в этом диспетче нет; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.")
seg2=seg2[:a]+new_git+seg2[b:]
anchor_cf="- .pdca/issue-104-105/rv1/step41/ → evidence-only раунд 2:"
assert seg2.count(anchor_cf)==1
seg2=seg2.replace(anchor_cf, f"- .pdca/issue-104-105/rv1/step41/{{retrospective-step41.md, retrospective-step41-ready.md, check-report-step41-accepted.md, check-independence-actual-runs-step41.md, open_act_status41.py, close_act_status41.py, commit_local41.py}} → припиненные accepted вердикт + independence + ретроспектива шага 41, ACT-open/closure и локальный автокоммит (bookkeeping only)\n"+anchor_cf,1)
t=t[:i2]+seg2+t[k2:]
row=f"{NOW} | ACT | r1 | n=2 | retrospective pinned verbatim (ses_d4652d135ffe7dQfk0611pVAvL; сигнал: ретроспектива шага 41 завершена); Step 41 ACT CLOSED accepted sync-baseline scope only (105-SYNC-BASE-1..3 met at n=2/3 after one corrective attempt for key step41-baseline-overhead-attribution, first confirmed at n=1 and closed for n=2, plus evidence-only rounds 1-2 for BASE-1 without spending attempts — allocation-free IL/native kernels over preallocated storage with identical verified results, IlKernel body read in the same saved measured host.dll matching native IR, ordinary P/Invoke without SuppressGCTransition, measured section separated from any reverse callback (none in this step); batch0 +5.943 ns/call is the P/Invoke-vs-native-only median difference incl. inseparable plumbing/caller-loop components with no isolated CLR-transition price claimed, batches 16/256/4096 INCONCLUSIVE; exact allocation boundary preserved (managed thread counters zero in measured intervals, native interval only batch call loop, no runtime native counter); denominators clarified; verifiers 46/46+38/38+40/40 PASS; forced-GC series, pause progress, callback delay, batch crossover, lend, failure-path containment, remaining eligibility, concurrent ABA and forced-GC-overlap cleanup remain uncredited/open, 105-S2 and #105 whole remain open; frozen candidate unchanged); record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate unchanged; outgoing counters N=41/r=1/n=2/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 41 authorized and executed immediately after this write with narrow explicit manifest incl. status + plan/checkpoint refs + observation/do-report/sources/host/inspector/control/IR/logs incl. n1 snapshots, inspection + corrected summary, packets/receipts of all rounds, CHECK r1+recheck+accepted reports, independence+retrospective verdict (temporary executables, shared libraries in build and snapshot copies, dotnet build caches/obj/bin/out trees incl. measured host-out, __pycache__/core/secrets excluded, reproducible sources/scripts/logs/IR/objects persist; status in commit = this snapshot; earlier accepted artifacts hash-checked only, not re-added; no candidate edits, no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests) | step41/retrospective-step41.md (sha256 {RETRO}); step41/check-report-step41-accepted.md (sha256 {ACC})\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT closed step41 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} retro={RETRO}")
