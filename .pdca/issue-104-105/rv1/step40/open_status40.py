#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step40-boundary.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA="1c60c0e6196da734ae78899338b3e2cf8cc7b2a45b320473c4ef0f92d0da48d3"
PLAN_SHA="a4031e147c4c5ec7e850cc1e8c214cc670852c266ff270d2ea8ec9d0145c6cca"
HEAD="df7a33ec421ab4e999a5d5b9a81466f342266e24"
OUTGOING="ses_d468acdbdffeJOTrvQ3m9pcJ2C"
MT="2026-12-28 03:20:45 +0500 / 03:20:52 +0500"
SIZE=1873216
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
assert SES!=OUTGOING, SES
pre=sha(STATUS); plan=sha(PLAN); ext=sha(EXT)
assert pre==BA, pre
assert plan==PLAN_SHA, plan
assert ext==BA, ext
assert os.path.getsize(STATUS)==SIZE and os.path.getsize(EXT)==SIZE
cmp_rc=subprocess.run(["cmp",STATUS,EXT]).returncode
assert cmp_rc==0, cmp_rc
top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert top==WT and br=="experiment/104-105-native-async" and head==HEAD, (top,br,head)
t=open(STATUS,encoding="utf-8").read()
assert "### Step 39\n" in t and "### Step 40\n" not in t
assert "Step 39 closed N=39/r=1/n=3/3" in t
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:240])
    t=t.replace(old,new,cnt)
rep("credited: pending (authorized NOT opened; критерии 105-MIXED-SYNC-1..3 по plan-step40-boundary.md sha256 a4031e147c4c5ec7e850cc1e8c214cc670852c266ff270d2ea8ec9d0145c6cca;",
    f"credited: pending (opened N=40/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 0a9bf1a2… pair); критерии 105-MIXED-SYNC-1..3 по plan-step40-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step40/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step40/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 40 (authorized, NOT opened by outgoing Step 39 writer ses_d468acdbdffeJOTrvQ3m9pcJ2C; boundary ACT record advances N=39→40 before fresh-executor opening;",
    f"Current step: 40 (opened N=40/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 39 writer {OUTGOING} idle/manual, no live handles; boundary ACT advance N=39→40 recorded by outgoing Step 39 writer before opening;")
rep("   Phase: DO   Cycle: 39   Plan revision: r1   Attempt: 3/3 (Step 39 corrective fix 2 at n=3 started",
    f"   Phase: DO   Cycle: 40   Plan revision: r1   Attempt: 1/3 (Step 40 opened at n=1 by fresh sole writer {SES} under N=40/r=1/n=1/3, manual; Step 39 closed N=39/r=1/n=3/3 (ACT completed); Step 39 corrective fix 2 at n=3 started")
assert t.count("шаг 40 authorized NOT opened;")>=1
t=t.replace("шаг 40 authorized NOT opened;", f"шаг 40 opened N=40/r=1/n=1/3 by fresh sole writer {SES};",1)
section=f"""### Step 40

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=40` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=39→40 записан outgoing writer'ом шага 39 до открытия; Step 39 closed N=39/r=1/n=3/3 принят только как repeat-cycles срез: 340 последовательных pending-циклов в одном процессе с per-cycle cleanup до нуля live/active и отказ устаревшего handle при естественном reuse слота без раскрытия текущего поколения и без изменения состояния (дефект 105-repeat3-stale-token-alias-on-natural-reuse закрыт в последовательном сценарии после fix 1 при n=2 (state-changing) и fix 2 при n=3 (read/query)); это не доказывает конкурентный ABA или безопасность перекрытия с forced GC; #105 целиком не принят; Steps 1–39 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 40 — смешанная синхронная цепочка #105 из фактического Kolt-исходника: один исполняемый образец, демонстрирующий в одном синхронном вызове managed → native → managed → native → managed с правильным результатом; изолированный прототип компилирует фактический Kolt-образец и показывает generated IL для managed caller, LLVM IR для синхронного native kernel и сгенерированные transition stubs для данного сценария, рукописная fixture/host может предоставлять среду исполнения, но не заменяет Kolt-ядро или сгенерированную связку (105-MIXED-SYNC-1); все пять звеньев фактически наблюдаются в одном синхронном вызове, вход managed→native — ordinary P/Invoke без SuppressGCTransition, вызов native→managed — через reverse P/Invoke, после callback нативное продолжение использует его результат и итоговое значение наблюдается у исходного managed caller (105-MIXED-SYNC-2); для образца явно описана граница допустимого native-региона и то, какие managed операции доступны только через явный adapter, рецепт воспроизводит генерацию и запуск с фактическими командами/версиями/target/exit codes, это подтверждает выбранную границу образца, а не общий автоматический partitioner (105-MIXED-SYNC-3); временные сравнения по #62 с forced blocking GC и без него, lend/lend mutable, полная проверка eligibility, containment исключений на отказных путях, конкурентный ABA и cleanup-безопасность под forced GC не засчитываются и не заявляются; только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; #105 не завершён` · status path: `.pdca/status/issue-104-105.md`
- goal: One executable sample compiled from actual Kolt source demonstrating, in a single synchronous call, managed → native → managed → native → managed with the correct final result, with generated IL/LLVM IR/transition stubs linking both sides of the boundary to the Kolt program and runtime events linking all five links and the passed/returned values to the same call (105-MIXED-SYNC-1..3; вердикт принадлежит CHECK, DO его не предрешает)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 40 DO, fresh sole writer {SES}; outgoing writer шага 39 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step40-boundary.md` (sha256 {PLAN_SHA}; критерии 105-MIXED-SYNC-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 39 @{HEAD}, PRIMARY ATTESTATION step-40 boundary checkpoint pair (transition N=39→N=40) sha256 {BA} (uncommitted source /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md, external /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md; identical on both copies, primary-computed; cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 0a9bf1a2… pair; git HEAD df7a33ec4 step 39 ACT closed, local-only, ahead 9 of origin/experiment/104-105-native-async; ls-remote 2b7842d99 step 30 — steps 31–39 unpushed; push needs fresh user show+approve)
- criteria: `105-MIXED-SYNC-1`, `105-MIXED-SYNC-2`, `105-MIXED-SYNC-3` — точный текст в boundary PLAN шага 40, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 40)

.pdca/issue-104-105/rv1/plan-step40-boundary.md — полный дословный оригинал PLAN шага 40 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-MIXED-SYNC-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 40: N=40/r=1/n=1/3 (advance N=39→40 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений production compiler/frontend/backend/stdlib, штатной сборки, существующих тестовых контрактов и принятых артефактов #104/#105; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step40/).

#### CHECK record

not run: DO not finished (candidate freeze pending)

#### ACT record

pending

#### Lessons learned

pending: retrospective not yet conducted

#### Revision history

none

#### Defect history

none

#### Changed files

- .pdca/status/issue-104-105.md → открытие шага 40 (память/координаты/Checkpoint/Step 40 record/Progress log); история шагов 1–39, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 40 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 39; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 40, cycle 40, r1, attempt 1).

"""
marker="\n## Campaign outcome\n"
assert marker in t and "### Step 40\n" not in t
t=t.replace(marker,"\n"+section+"## Campaign outcome\n",1)
row=f"{NOW} | DO | r1 | n=1 | DO started: Step 40 opened as fresh sole writer {SES} (N=40/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 40 boundary PLAN, criteria 105-MIXED-SYNC-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 0a9bf1a2… pair); outgoing Step 39 writer {OUTGOING} idle/manual, no live handles; Step 39 closed N=39/r=1/n=3/3 preserved (accepted only repeated pending cycles in one process — 340 sequential cycles with per-cycle cleanup to zero live/active and former-token rejection after natural slot reuse without disclosing the current generation or changing state, defect 105-repeat3-stale-token-alias-on-natural-reuse closed in the sequential scenario after fix 1 (n=2 state-changing) and fix 2 (n=3 read/query); neither proves concurrent ABA safety or forced-GC overlap safety, #105 whole NOT accepted, campaign NOT done); mixed-sync path: one executable sample from actual Kolt source demonstrating in a single synchronous call managed → native → managed → native → managed with the correct final result; the isolated prototype compiles the actual Kolt sample and shows generated IL for the managed caller, LLVM IR for the synchronous native kernel and generated transition stubs for this scenario, a handwritten fixture/host provides only the execution environment and does not replace the Kolt kernel or generated linkage; runtime events link all five links and the passed/returned values to the same call; managed→native entry uses ordinary P/Invoke without SuppressGCTransition, native→managed uses reverse P/Invoke, after the callback the native continuation demonstrably uses its result before returning to the original managed caller; admissible native-region boundary and adapter-only managed operations described explicitly, proving the sample boundary not a general automatic partitioner; no claim for #62 timing comparisons with/without forced blocking GC, lend/lend mutable, full eligibility checking, exception containment on failure paths, concurrent ABA, or cleanup safety under forced GC; accepted #104 and Steps 26–39 artifacts preserved; pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, existing .NET 10, no provisioning/downloads/sudo; no commit before acceptance, no push/PR/fetch/tracking changes/publication | .pdca/status/issue-104-105.md (§Step 40); plan-step40-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t+="\n"
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"opened step40 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
