#!/usr/bin/env python3
import datetime, hashlib, os, re, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step40"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="df7a33ec421ab4e999a5d5b9a81466f342266e24"
RETRO="8ce6de6f9cd5e43ee2ebb3e21db2d30d28b58c8543e5c9c4bd50a08e584603a3"
ACC="a7bd8d16cf8b1df5a7c19337c964cc2e22160f4ef423ba15cb488666eee81b54"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
assert sha(STEP+"/retrospective-step40.md")==RETRO
assert sha(STEP+"/check-report-step40-accepted.md")==ACC
pre=sha(STATUS)
assert pre=="77d1408ecbf6a12b3bddd510dc2e730df2709ea1e5dd77652b7810af1fd5ecbe", pre
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
i=t.index("\n### Step 40\n"); j=t.index("\n#### Changed files", i)
seg=t[i:j]
old_act="\n#### ACT record\n\nACT открыт принятым вердиктом этой записью, record остаётся OPEN до ретроспективы; коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 41 не открыт.\n"
assert seg.count(old_act)==1
seg=seg.replace(old_act, "\n#### ACT record\n\n`record: completed` · outcome: `accepted`\n\nOutcome (шаг 40): ACCEPTED по независимому recheck CHECK (ses_d4662ab24ffeZGNDLtN5awMylG при n=2/3 после corrective attempt по двум ключам n=1: 105-mixed-sync-managed-caller-not-from-kolt и 105-mixed-sync-boundary-dllimport-mismatch; оба закрыты для n=2, снимком n=1 IL сохранён как comparable regression). Принят только mixed-sync срез, не #105 целиком: 105-MIXED-SYNC-1 met (Kolt-образец генерирует обе стороны — managed caller MixedGenerated.ManagedCaller.managedCaller с IL Main→generated caller→Native_kernel и native kernel со stub/setter; у хоста нет собственного P/Invoke ядра), 105-MIXED-SYNC-2 met (seed7 7→22→49, seed1000 1000→3001→6007 через сгенерированный caller; один синхронный вызов/один OS-поток; ordinary P/Invoke CallConvCdecl без подавления; native continuation использовал результат callback), 105-MIXED-SYNC-3 met (описание региона/адаптера точно по исполненным метаданным, без применения отсутствующего аргумента DllImport; рецепт с командами/версиями/target/exit codes). Verifier 150/150 PASS; сравнения с baseline без изменений production/штатной сборки/существующих тестов. Предел доказательства — высокая уверенность только для двух наблюдавшихся вызовов на данном рантайме; #62 timing, lend, eligibility, исключения на отказных путях, конкурентный ABA и cleanup под forced GC не подтверждаются и не засчитываются; ранее принятые результаты сохранены. Ретроспектива припинована дословно (step40/retrospective-step40.md, sha256 "+RETRO+").\n",1)
old_less="pending: retrospective not yet conducted"
assert seg.count(old_less)==1
seg=seg.replace(old_less, "Ретроспектива: step40/retrospective-step40.md (дословный оригинал ses_d4662ab24ffeZGNDLtN5awMylG — сессия CHECK в retrospective mode; пакет: retrospective-step40-ready.md sha256 659a14e394fb5860f28984f6c4f0c4d2d0d453d6213c554444c3580278116c1a). Что сработало: снимки n=1 позволили сравнить путь вызова до/после исправления; IL второй попытки показал, что C#-хост только запускает сгенерированный из Kolt caller и регистрирует адаптер; две трассы подтвердили использование результата callback нативным ядром (7→22→49, 1000→3001→6007). Что не сработало: в n=1 правильные числа и 113/113 не отличали рукописный managed caller от сгенерированного; описание приписывало DllImport отсутствующий аргумент; первый запуск n=2 остановился на NETSDK1022 (шаблон дважды включал один исходник). Уроки: (1) происхождение кода проверять отдельно от результата исполнения (исходная функция ↔ IL ↔ трасса; отсутствие прямого вызова ядра в хосте); (2) ABI-документацию описывать по метаданным собранного артефакта (текстовое совпадение не подтверждает существование/исполнение объявления); (3) при появлении .csproj сначала собирать минимальный сгенерированный проект отдельно. Категории: происхождение кода, документация ABI, сборка. Пределы: только два синхронных вызова на одном рантайме; #62, lend, отказные пути, миграция потоков, concurrent ABA, forced GC не установлены. Сигнал: retrospective complete.",1)
t=t[:i]+seg+t[j:]
pat=re.compile(r"status path: \.pdca/status/issue-104-105\.md — modified this dispatch \(Step 40 opening \+ corrective n=2 \+ freeze;.*?status после копии не изменяется до свежей аттестации\.", re.S)
m=pat.search(t)
assert m, "git state anchor not found"
new_git=(f"status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 40 opening, corrective n=2, ACT accepted+closure; "
         f"attested pairs 1c60c0e6…/10e278df…/3f8095b0…, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 39; ACT CLOSED accepted этой записью (completed+Lessons+closure одновременно); согласованный локальный автокоммит принятого шага 40 выполняется сразу после этой closure-записи узким манифестом (хеш — в отчёте исполнителя, послекоммитная правка этого файла не внесена); внешнего refresh в этом диспетче нет; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.")
t=t[:m.start()]+new_git+t[m.end():]
anchor_cf="- .pdca/issue-104-105/rv1/step40/logs/*"
assert t.count(anchor_cf)==1, t.count(anchor_cf)
t=t.replace(anchor_cf, f"- .pdca/issue-104-105/rv1/step40/{{retrospective-step40.md, check-report-step40-accepted.md, check-independence-actual-runs-step40.md, open_act_status40.py, close_act_status40.py, commit_local40.py}} → припиненные accepted вердикт + independence + ретроспектива шага 40, ACT-open/closure и локальный автокоммит (bookkeeping only)\n"+anchor_cf,1)
row=f"{NOW} | ACT | r1 | n=2 | retrospective pinned verbatim (ses_d4662ab24ffeZGNDLtN5awMylG; сигнал: retrospective complete); Step 40 ACT CLOSED accepted mixed-sync scope only (105-MIXED-SYNC-1..3 met on recheck at n=2/3 after one corrective attempt for keys 105-mixed-sync-managed-caller-not-from-kolt and 105-mixed-sync-boundary-dllimport-mismatch, both first confirmed at n=1 and closed for n=2 — Kolt sample generates BOTH the initial managed caller (MixedGenerated IL: Main->generated managedCaller->Native_kernel ordinary P/Invoke Cdecl no suppress) and the native kernel (generated stub/setter, reverse callback, native continuation using mid), host loader/adapter only; values seed7 7->22->49 and seed1000 1000->3001->6007 in one synchronous call on one OS thread each; transition description corrected to exact executed metadata with no absent DllImport claim; verifier 150/150 PASS; #62 timing, lend, eligibility, failure-path exceptions, concurrent ABA, forced-GC cleanup and thread migration remain uncredited/open; frozen candidate unchanged); record completed with ACT record + Lessons learned + this closure event in one update; frozen candidate unchanged; outgoing counters N=40/r=1/n=2/3 kept, no next step opened/chosen in this dispatch; local autocommit of accepted Step 40 authorized and executed immediately after this write with narrow explicit manifest incl. status + plan/checkpoint refs + observation/do-report/compiler2+samples/generated sources/bridge/hostloader/fixture/inspector/IR+descriptor/logs incl. n1 snapshots and first-failed evidence/all CHECK reports+accepted+independence/retrospective+packets/receipts (temporary executables, shared libraries libmixedsync.so in build and snapshot copies, dotnet build caches/obj/bin/out trees, __pycache__/core/secrets excluded, reproducible sources/scripts/logs/IR/objects persist; status in commit = this snapshot; earlier accepted artifacts hash-checked only, not re-added; no candidate edits, no post-commit edit, no external refresh this dispatch, no push/PR/fetch/provisioning/tests) | step40/retrospective-step40.md (sha256 {RETRO}); step40/check-report-step40-accepted.md (sha256 {ACC})\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT closed step40 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} retro={RETRO}")
