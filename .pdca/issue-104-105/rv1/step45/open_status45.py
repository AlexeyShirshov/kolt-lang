#!/usr/bin/env python3
"""Fresh sole writer Step 45: open N=45/r=1/n=1 against primary-attested
boundary pair sha256 e4acb13e... (transition N=44->45). Preserves history."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step45-boundary.md"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA = "e4acb13e3fc56f011b1ced8b08dd7795055e7367b33b033e0c5d39fa68558bd2"
PLAN_SHA = "236480ab07b09e431c0857904a014f9f44811e673a183b7cf5df20179dfbc5c2"
HEAD = "b0e56ada0a60f536feee31d1c1eaeedc534a9bf2"
OUTGOING = "ses_d461e7536ffeOKdhfr61lILsX2"
MT = "2026-12-28 04:58:39 +0500 / 04:58:47 +0500"
SIZE = 2135462

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

assert SES.startswith("ses_") and SES != OUTGOING, SES
pre = sha(STATUS); plan = sha(PLAN); ext = sha(EXT)
assert pre == BA, pre
assert plan == PLAN_SHA, plan
assert ext == BA, ext
assert os.path.getsize(STATUS) == SIZE and os.path.getsize(EXT) == SIZE
cmp_rc = subprocess.run(["cmp", STATUS, EXT]).returncode
assert cmp_rc == 0, cmp_rc
top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=WT, capture_output=True, text=True).stdout.strip()
br = subprocess.run(["git", "branch", "--show-current"], cwd=WT, capture_output=True, text=True).stdout.strip()
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=WT, capture_output=True, text=True).stdout.strip()
st = subprocess.run(["git", "status", "--porcelain=v1"], cwd=WT, capture_output=True, text=True).stdout
assert top == WT and br == "experiment/104-105-native-async" and head == HEAD, (top, br, head)
bad = [ln for ln in st.splitlines() if ln.strip() and ".pdca/status/issue-104-105.md" not in ln and "step45/" not in ln]
assert not bad, bad
t = open(STATUS, encoding="utf-8").read()
assert "### Step 44\n" in t and "### Step 45\n" not in t
assert "Step 44 closed N=44/r=1/n=1/3" in t

def rep(old, new, cnt=1):
    global t
    assert t.count(old) >= cnt, (t.count(old), old[:240])
    t = t.replace(old, new, cnt)

rep("credited: pending (authorized NOT opened; критерии 105-CROSSOVER-1..3 по plan-step45-boundary.md sha256 " + PLAN_SHA + ";",
    f"credited: pending (opened N=45/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 40c2223d… pair); критерии 105-CROSSOVER-1..3 по plan-step45-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step45/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step45/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 45 (authorized, NOT opened by outgoing Step 44 writer " + OUTGOING + "; boundary ACT record advances N=44→45 before fresh-executor opening;",
    f"Current step: 45 (opened N=45/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 44 writer {OUTGOING} idle/manual, no live handles; boundary ACT record advances N=44→45 before fresh-executor opening;")
rep("   Phase: DO   Cycle: 44   Plan revision: r1   Attempt: 1/3 (Step 44 opened at n=1 by fresh sole writer ses_d461e7536ffeOKdhfr61lILsX2 under N=44/r=1/n=1/3, manual; Step 43 opened at n=1 by fresh sole writer ses_d462f9d77ffeoZ7pZMCW7OhLrW under N=43/r=1/n=1/3, manual; Step 42 corrective DO at n=2 started",
    f"   Phase: DO   Cycle: 45   Plan revision: r1   Attempt: 1/3 (Step 45 opened at n=1 by fresh sole writer {SES} under N=45/r=1/n=1/3, manual; Step 44 opened at n=1 by fresh sole writer ses_d461e7536ffeOKdhfr61lILsX2 under N=44/r=1/n=1/3, manual; Step 43 opened at n=1 by fresh sole writer ses_d462f9d77ffeoZ7pZMCW7OhLrW under N=43/r=1/n=1/3, manual; Step 42 corrective DO at n=2 started")
assert t.count("шаг 45 authorized NOT opened;") >= 1
t = t.replace("шаг 45 authorized NOT opened;", f"шаг 45 opened N=45/r=1/n=1/3 by fresh sole writer {SES};", 1)
if "; Step 45 authorized NOT opened)" in t:
    t = t.replace("; Step 45 authorized NOT opened)", f"; Step 45 opened N=45/r=1/n=1 by fresh sole writer {SES})", 1)
section = f"""### Step 45

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=45` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=44→45 записан outgoing writer'ом шага 44 до открытия; Step 44 closed N=44/r=1/n=1/3 принят только как отдельная оценка round-trip transition overhead без forced GC — batch0 +8.181 нс/завершённый вызов, интервал [+6.250,+10.938] resolved, batch16 +0.733, batch256 неубедителен (границы); сопоставимость caller-loop по замороженным IL/objdump с ограниченной остаточной разницей, stub/pinning/call-site внутри оценки; batch crossover, условия forced GC и полная 105-S2 не установлены; #105 целиком не принят, кампания не done; Steps 1–44 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 45 — одна парная серия 105-S2: batch crossover эквивалентной работы managed/IL и native через ordinary P/Invoke по размерам batch, отдельно с forced blocking GC и без неё (105-CROSSOVER-1..3); эквивалентные allocation-free IL/native kernels над заранее подготовленным storage с одинаковыми входами, объёмом работы и проверенными результатами, native — ordinary P/Invoke без SuppressGCTransition, отличия от методики #62 указаны (105-CROSSOVER-1); сопоставимые серии с forced blocking GC и без неё для обоих путей, фактические паузы подтверждены, временные отметки batch/прогресса различают перекрытие работы с паузой, отсутствие перекрытия и неопределённые случаи, GC вне измеряемого batch не засчитывается как воздействие паузы на него, «без forced GC» не выдаётся за отсутствие обычной GC (105-CROSSOVER-2); Δ = native через P/Invoke − managed/IL в нс на завершённый проверенный batch для каждого размера и режима с сырыми длительностями, числами завершённых batch, повторами и границами неопределённости, crossover заявляется только между измеренными размерами с различимыми противоположными знаками без интерполяции точной точки, предположения о монотонности или сравнения несопоставимых серий, устойчивый один знак ограничивает вывод проверенным диапазоном, недостаточная различимость помечается неубедительно (105-CROSSOVER-3); повторные серии после прогрева с одинаковыми границами от начала batch до возврата, компиляция/startup/подготовка storage/отдельная сверка исключены, нулевой batch если используется — контроль вызова, а не замер на итерацию, разброс/влияние обвязки/неопределённость классификации пауз указаны, порога выигрыша нет; только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; #105 не завершён` · status path: `.pdca/status/issue-104-105.md`
- goal: One paired 105-S2 series comparing equivalent managed/IL and native-via-ordinary-P/Invoke work across a stated batch-size range, separately with forced blocking GC and without it, reporting Δ = native via P/Invoke time − managed/IL time in ns per completed verified batch per size and mode, claim crossover only between measured sizes with distinguishable opposite signs, no interpolated exact point (105-CROSSOVER-1..3; вердикт принадлежит CHECK, DO его не предрешает)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 45 DO, fresh sole writer {SES}; outgoing writer шага 44 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step45-boundary.md` (sha256 {PLAN_SHA}; критерии 105-CROSSOVER-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 44 @{HEAD}, PRIMARY ATTESTATION step-45 boundary checkpoint pair (transition N=44→N=45) sha256 {BA} (uncommitted source /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md, external /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md; identical on both copies, primary-computed; cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 40c2223d… pair; git HEAD b0e56ada0 step 44 ACT closed, local-only, ahead 14 of origin/experiment/104-105-native-async; ls-remote = 2b7842d99 step 30 — steps 31–44 unpushed; push needs fresh user show+approve)
- criteria: `105-CROSSOVER-1`, `105-CROSSOVER-2`, `105-CROSSOVER-3` — точный текст в boundary PLAN шага 45, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 45)

.pdca/issue-104-105/rv1/plan-step45-boundary.md — полный дословный оригинал PLAN шага 45 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-CROSSOVER-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 45: N=45/r=1/n=1/3 (advance N=44→45 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step45/).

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

- .pdca/status/issue-104-105.md → открытие шага 45 (память/координаты/Checkpoint/Step 45 record/Progress log); история шагов 1–44, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 45 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 44; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 45, cycle 45, r1, attempt 1).

"""
marker = "\n## Campaign outcome\n"
assert marker in t and "### Step 45\n" not in t
t = t.replace(marker, "\n" + section + "## Campaign outcome\n", 1)
row = f"{NOW} | DO | r1 | n=1 | DO started: Step 45 opened as fresh sole writer {SES} (N=45/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 45 boundary PLAN, criteria 105-CROSSOVER-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 40c2223d… pair); outgoing Step 44 writer {OUTGOING} idle/manual, no live handles; Step 44 closed N=44/r=1/n=1/3 preserved (accepted only separate round-trip transition overhead at batch0 +8.181 ns/call interval [+6.250,+10.938] resolved, batch16 +0.733, batch256 inconclusive bounds; caller-loop comparability from frozen IL/objdump artifacts with residual bounded, stub/pinning/call-site inside headline; batch crossover, forced-GC conditions and full 105-S2 not established; #105 whole not accepted, campaign not done); crossover path: one paired 105-S2 series comparing equivalent allocation-free managed/IL and native-via-ordinary-P/Invoke (no SuppressGCTransition) kernels over preallocated storage with identical inputs, workload and verified results across a stated batch-size range, separately with forced blocking GC and without it, differences from #62 methodology stated; comparable forced/no-forced series for both paths, actual pauses confirmed in forced series, batch/progress timestamps distinguish work overlapping a pause, no overlap and uncertain cases, a GC outside the measured batch not counted as pause effect on that batch, no-forced-GC not presented as no ordinary GC; per size and mode Δ = native via P/Invoke time minus managed/IL time in ns per completed verified batch with raw durations, completed-batch counts, repetitions and uncertainty bounds, crossover claimed only between measured sizes with distinguishable opposite signs, stable single sign limited to the tested range, indistinguishable marked inconclusive, no interpolated exact crossover point, no monotonicity assumption, no comparison of incomparable series; repeated post-warmup series with identical boundaries from batch start to return, compilation/startup/storage preparation/separate result verification excluded, zero batch if used is a call control not a per-iteration measurement, spread/instrumentation effect/pause-classification uncertainty reported, no winning threshold; no claims redefining transition overhead, native progress or callback delay, a general causal GC effect, full 105-S2, lend/lend mutable, eligibility, failure-path exception containment, concurrent ABA, or cleanup safety under GC; Context7 consulted (/dotnet/runtime: GC.Collect forced blocking compacting, CollectionCount, Stopwatch.GetTimestamp) before new/changed GC/timing API use, codegraph semantic C# search consulted (new isolated code not in index; semantics by compiler+inspector+execution); pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, existing .NET/CPU environment recorded exactly, no provisioning/downloads/sudo; accepted #104 and Steps 26–44 artifacts preserved; no commit before acceptance, no push/PR/fetch/tracking changes/publication | .pdca/status/issue-104-105.md (§Step 45); plan-step45-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t += "\n"
t = t + row
open(STATUS, "w", encoding="utf-8").write(t)
print(f"opened step45 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
