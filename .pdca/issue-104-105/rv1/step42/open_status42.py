#!/usr/bin/env python3
"""Fresh sole writer Step 42: open N=42/r=1/n=1 against primary-attested
boundary pair sha256 bf1c63d5... (transition N=41->42). Preserves history."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step42-boundary.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA="bf1c63d58d796f902950cce7dd72739bd6ff478ddd2a12d10e6a1a770f7b4177"
PLAN_SHA="928d3f0ca77eaf76c87c7d5062d837918dab96d7af1abfd397d14b7a9ac3ff74"
HEAD="8cc7b6dfe1a1123c13efe2c9a5d2a8970ca766fd"
OUTGOING="ses_d465775e2ffeTGLOODuGL709ev"
MT="2026-12-28 03:59:14 +0500 / 03:59:19 +0500"
SIZE=1989480
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_") and SES!=OUTGOING, SES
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
st=subprocess.run(["git","status","--porcelain=v1"],cwd=WT,capture_output=True,text=True).stdout
assert top==WT and br=="experiment/104-105-native-async" and head==HEAD, (top,br,head)
bad=[ln for ln in st.splitlines() if ln.strip() and ".pdca/status/issue-104-105.md" not in ln and "step42/" not in ln]
assert not bad, bad
t=open(STATUS,encoding="utf-8").read()
assert "### Step 41\n" in t and "### Step 42\n" not in t
assert "Step 41 closed N=41/r=1/n=2/3" in t
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:240])
    t=t.replace(old,new,cnt)
rep("credited: pending (authorized NOT opened; критерии 105-GC-PROGRESS-1..3 по plan-step42-boundary.md sha256 "+PLAN_SHA+";",
    f"credited: pending (opened N=42/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 63c388fd… pair); критерии 105-GC-PROGRESS-1..3 по plan-step42-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step42/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step42/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 42 (authorized, NOT opened by outgoing Step 41 writer "+OUTGOING+"; boundary ACT record advances N=41→42 before fresh-executor opening;",
    f"Current step: 42 (opened N=42/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 41 writer {OUTGOING} idle/manual, no live handles; boundary ACT advance N=41→42 recorded by outgoing Step 41 writer before opening;")
rep("   Phase: DO   Cycle: 41   Plan revision: r1   Attempt: 2/3 (Step 41 corrective DO at n=2 started",
    f"   Phase: DO   Cycle: 42   Plan revision: r1   Attempt: 1/3 (Step 42 opened at n=1 by fresh sole writer {SES} under N=42/r=1/n=1/3, manual; Step 41 corrective DO at n=2 started")
assert t.count("шаг 42 authorized NOT opened;")>=1
t=t.replace("шаг 42 authorized NOT opened;", f"шаг 42 opened N=42/r=1/n=1/3 by fresh sole writer {SES};",1)
section=f"""### Step 42

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=42` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=41→42 записан outgoing writer'ом шага 41 до открытия; Step 41 closed N=41/r=1/n=2/3 принят только как ordinary P/Invoke vs native-only baseline без принудительной GC — batch0 +5.943 нс/вызов как разность путей с неразделимыми компонентами обвязки, batches 16/256/4096 INCONCLUSIVE, эквивалентность ядер подтверждена телом IlKernel в сохранённом measured host.dll; прогресс внутри паузы шага 41 не измерялся; #105 целиком не принят; Steps 1–41 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 42 — одна парная серия 105-S2: сколько работы native kernel выполняет внутри подтверждённой managed-паузы forced blocking GC, против сопоставимого контроля без принудительной GC; эквивалентные allocation-free IL/native kernels, одинаковая проверяемая нагрузка над заранее выделенным storage, сопоставимые progress marks внутри ядра; native-вход — ordinary P/Invoke без SuppressGCTransition (105-GC-PROGRESS-1); в forced-серии подтверждены фактическая blocking collection и перекрытие managed-паузы с исполнением native batch, marks соотнесены с подтверждённым интервалом паузы на общей шкале либо с проверенной погрешностью, время вызова/возврата GC-запроса само по себе не окно паузы, marks только до/после окна прогресс внутри него не доказывают (105-GC-PROGRESS-2); для подтверждённых окон длительность в нс и наблюдённый прогресс в итерациях на паузу (нижние оценки обозначены), контроль без forced GC показывает прогресс в явно сопоставленных интервалах работы с той же обвязкой (105-GC-PROGRESS-3); повторные серии после прогрева, одинаковые входы/нагрузка/границы учёта, проверенные результаты; компиляция/startup/подготовка storage/сверка вне замера; влияние обвязки и естественные сборки в контроле указаны, без forced GC не выдаётся за отсутствие GC; порога ускорения нет; отдельная оценка transition overhead, callback/re-entry delay, batch crossover, lend/lend mutable, отказные пути, безопасность конкурентного teardown под GC и ABA не засчитываются; только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; #105 не завершён` · status path: `.pdca/status/issue-104-105.md`
- goal: One paired 105-S2 series measuring native-kernel work inside a confirmed managed forced-blocking-GC pause versus a comparable no-forced-GC control, with allocation-free IL/native kernels, comparable in-kernel progress marks, verified pause windows on a common timeline (105-GC-PROGRESS-1..3; вердикт принадлежит CHECK, DO его не предрешает)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 42 DO, fresh sole writer {SES}; outgoing writer шага 41 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step42-boundary.md` (sha256 {PLAN_SHA}; критерии 105-GC-PROGRESS-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 41 @{HEAD}, PRIMARY ATTESTATION step-42 boundary checkpoint pair (transition N=41→N=42) sha256 {BA} (uncommitted source /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md, external /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md; identical on both copies, primary-computed; cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 63c388fd… pair; git HEAD 8cc7b6dfe step 41 ACT closed, local-only, ahead 11 of origin/experiment/104-105-native-async; ls-remote = 2b7842d99 step 30 — steps 31–41 unpushed; push needs fresh user show+approve)
- criteria: `105-GC-PROGRESS-1`, `105-GC-PROGRESS-2`, `105-GC-PROGRESS-3` — точный текст в boundary PLAN шага 42, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 42)

.pdca/issue-104-105/rv1/plan-step42-boundary.md — полный дословный оригинал PLAN шага 42 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-GC-PROGRESS-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 42: N=42/r=1/n=1/3 (advance N=41→42 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step42/).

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

- .pdca/status/issue-104-105.md → открытие шага 42 (память/координаты/Checkpoint/Step 42 record/Progress log); история шагов 1–41, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 42 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 41; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 42, cycle 42, r1, attempt 1).

"""
marker="\n## Campaign outcome\n"
assert marker in t and "### Step 42\n" not in t
t=t.replace(marker,"\n"+section+"## Campaign outcome\n",1)
row=f"{NOW} | DO | r1 | n=1 | DO started: Step 42 opened as fresh sole writer {SES} (N=42/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 42 boundary PLAN, criteria 105-GC-PROGRESS-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 63c388fd… pair); outgoing Step 41 writer {OUTGOING} idle/manual, no live handles; Step 41 closed N=41/r=1/n=2/3 preserved (accepted only the ordinary P/Invoke vs native-only timing baseline without forced GC — batch0 +5.943 ns/call as path difference incl. inseparable plumbing/caller-loop components with no isolated CLR-transition price claimed, batches 16/256/4096 INCONCLUSIVE, kernel equivalence confirmed by actual IlKernel body in saved measured host.dll matching native IR; neither proves forced-GC pause progress; #105 whole NOT accepted, campaign NOT done); paired path: one 105-S2 series measuring how much work the native kernel performs inside a confirmed managed forced-blocking-GC pause versus a comparable no-forced-GC control; equivalent allocation-free IL/native kernels over preallocated storage with comparable in-kernel progress marks, native entry ordinary P/Invoke without SuppressGCTransition, differences from #62 methodology stated; forced series confirms an actual blocking collection and overlap of the managed pause with native batch execution, progress marks correlated to the confirmed pause interval on a common timeline or with verified matching error, GC-request call/return elapsed time alone not the pause window and marks only before/after the window not proof of progress inside it; confirmed windows report duration in ns and observed progress in iterations per pause (lower bounds labeled), no-forced-GC control shows progress in explicitly comparable work intervals with the same plumbing; repeated post-warmup series with identical inputs/load/accounting boundaries and verified results, compilation/startup/storage preparation/result verification excluded; instrumentation impact and observed natural collections in the control reported, no-forced-GC not presented as no GC occurred; no speedup threshold; no claim for separate transition overhead, callback/re-entry delay, batch crossover, lend/lend mutable, failure paths, concurrent teardown safety under GC, or ABA; accepted #104 and Steps 26-41 artifacts preserved; pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, existing .NET 10, no provisioning/downloads/sudo; no commit before acceptance, no push/PR/fetch/tracking changes/publication | .pdca/status/issue-104-105.md (§Step 42); plan-step42-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t+="\n"
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"opened step42 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
