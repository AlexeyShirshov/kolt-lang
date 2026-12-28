#!/usr/bin/env python3
"""Fresh sole writer Step 44: open N=44/r=1/n=1 against primary-attested
boundary pair sha256 d0a79c60... (transition N=43->44). Preserves history."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step44-boundary.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA="d0a79c604048eaf90b7ca502313ccc121d9b56b0ac7fe2abeac51d69bc35619e"
PLAN_SHA="05392a891dd36113d6e50aa88fc1a56dca487027b2ef36220fc132eaec070839"
HEAD="2977177ad358008b5e2314969513d8b53ce834cb"
OUTGOING="ses_d462f9d77ffeoZ7pZMCW7OhLrW"
MT="2026-12-28 04:41:10 +0500 / 04:41:12 +0500"
SIZE=2086812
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
bad=[ln for ln in st.splitlines() if ln.strip() and ".pdca/status/issue-104-105.md" not in ln and "step44/" not in ln]
assert not bad, bad
t=open(STATUS,encoding="utf-8").read()
assert "### Step 43\n" in t and "### Step 44\n" not in t
assert "Step 43 closed N=43/r=1/n=1/3" in t
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:240])
    t=t.replace(old,new,cnt)
rep("credited: pending (authorized NOT opened; критерии 105-TRANSITION-1..3 по plan-step44-boundary.md sha256 "+PLAN_SHA+";",
    f"credited: pending (opened N=44/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 2e05842b… pair); критерии 105-TRANSITION-1..3 по plan-step44-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step44/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step44/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 44 (authorized, NOT opened by outgoing Step 43 writer "+OUTGOING+"; boundary ACT record advances N=43→44 before fresh-executor opening;",
    f"Current step: 44 (opened N=44/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 43 writer {OUTGOING} idle/manual, no live handles; boundary ACT record advances N=43→44 before fresh-executor opening;")
rep("   Phase: DO   Cycle: 43   Plan revision: r1   Attempt: 1/3 (Step 43 opened at n=1 by fresh sole writer ses_d462f9d77ffeoZ7pZMCW7OhLrW under N=43/r=1/n=1/3, manual; Step 42 corrective DO at n=2 started",
    f"   Phase: DO   Cycle: 44   Plan revision: r1   Attempt: 1/3 (Step 44 opened at n=1 by fresh sole writer {SES} under N=44/r=1/n=1/3, manual; Step 43 opened at n=1 by fresh sole writer ses_d462f9d77ffeoZ7pZMCW7OhLrW under N=43/r=1/n=1/3, manual; Step 42 corrective DO at n=2 started")
assert t.count("шаг 44 authorized NOT opened;")>=1
t=t.replace("шаг 44 authorized NOT opened;", f"шаг 44 opened N=44/r=1/n=1/3 by fresh sole writer {SES};",1)
# cosmetic trailing marker added by outgoing boundary writer at end of Current step line
if "; Step 44 authorized NOT opened)" in t:
    t=t.replace("; Step 44 authorized NOT opened)", f"; Step 44 opened N=44/r=1/n=1 by fresh sole writer {SES})",1)
section=f"""### Step 44

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=44` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=43→44 записан outgoing writer'ом шага 43 до открытия; Step 43 closed N=43/r=1/n=1/3 принят только как парная серия callback-entry-delay — 229 попыток строго внутри гарантированных окон в 153 паузах forced GC, медиана задержки входа 16847124 нс, контрольный baseline p50 128 нс; причинная оценка эффекта GC для произвольного вызова не установлена, отдельная стоимость перехода не выделена: шаг 41 дал +5.943 нс/вызов на batch 0, но не отделил переход от обвязки и различий циклов вызывающего; #105 целиком не принят, кампания не done; Steps 1–43 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 44 — одна воспроизводимая оценка добавленной стоимости обычного перехода managed → native → managed без принудительной GC, отдельно от работы ядра, цикла вызывающего и reverse callback (105-TRANSITION-1..3); отдельный срез 105-S2, не повтор сравнения полных путей шага 41; измеряемый вызов проходит через ordinary P/Invoke без SuppressGCTransition и возвращается обычным путём, контроль — то же сгенерированное native-ядро и эквивалентная работа без managed/native перехода, настройка, выделение storage и reverse callback вне измеряемого участка, ядро в нём не выделяет память (105-TRANSITION-1); добавка в нс на один завершённый вызов через границу и обратно, вклад работы ядра, цикла вызывающего и измерительной обвязки отделён либо ограничен настолько, чтобы было ясно, какую часть результата можно отнести к переходу, неотделимый вклад stub/wrapper назван явно, разность полных длительностей с несопоставимыми циклами не засчитывается как изолированная стоимость перехода (105-TRANSITION-2); повторные наблюдения после прогрева при сопоставимых условиях, сырые интервалы, фактические числа пересечений границы, знаменатели, разброс и предел различимости, неотделимый в пределах точности результат — обоснованные границы или неубедительно, а не ноль, без forced GC не означает отсутствия обычной GC (105-TRANSITION-3); порога ускорения нет; batch crossover и полная приёмка 105-S2 включая применимые условия forced GC, lend/lend mutable, eligibility, containment исключений на отказных путях, concurrent ABA и cleanup под forced GC не засчитываются; только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; #105 не завершён` · status path: `.pdca/status/issue-104-105.md`
- goal: One reproducible estimate of the added cost of an ordinary managed→native→managed round-trip transition without forced GC, separated from kernel work, caller loop and measurement glue, with the same generated native kernel as control, expressed in ns per one completed boundary round-trip call (105-TRANSITION-1..3; вердикт принадлежит CHECK, DO его не предрешает)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 44 DO, fresh sole writer {SES}; outgoing writer шага 43 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step44-boundary.md` (sha256 {PLAN_SHA}; критерии 105-TRANSITION-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 43 @{HEAD}, PRIMARY ATTESTATION step-44 boundary checkpoint pair (transition N=43→N=44) sha256 {BA} (uncommitted source /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md, external /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md; identical on both copies, primary-computed; cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 2e05842b… pair; git HEAD 2977177ad step 43 ACT closed, local-only, ahead 13 of origin/experiment/104-105-native-async; ls-remote = 2b7842d99 step 30 — steps 31–43 unpushed; push needs fresh user show+approve)
- criteria: `105-TRANSITION-1`, `105-TRANSITION-2`, `105-TRANSITION-3` — точный текст в boundary PLAN шага 44, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 44)

.pdca/issue-104-105/rv1/plan-step44-boundary.md — полный дословный оригинал PLAN шага 44 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-TRANSITION-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 44: N=44/r=1/n=1/3 (advance N=43→44 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step44/).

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

- .pdca/status/issue-104-105.md → открытие шага 44 (память/координаты/Checkpoint/Step 44 record/Progress log); история шагов 1–43, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 44 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 43; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 44, cycle 44, r1, attempt 1).

"""
marker="\n## Campaign outcome\n"
assert marker in t and "### Step 44\n" not in t
t=t.replace(marker,"\n"+section+"## Campaign outcome\n",1)
row=f"{NOW} | DO | r1 | n=1 | DO started: Step 44 opened as fresh sole writer {SES} (N=44/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 44 boundary PLAN, criteria 105-TRANSITION-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 2e05842b… pair); outgoing Step 43 writer {OUTGOING} idle/manual, no live handles; Step 43 closed N=43/r=1/n=1/3 preserved (accepted only the paired callback-entry-delay series — 229 attempts strictly inside guaranteed windows across 153 pauses, median entry delay 16847124 ns, control baseline sample median 128 ns; no causal GC-effect estimate for an arbitrary call established and separate transition price not isolated: Step 41 +5.943 ns/call did not separate transition from plumbing/caller-loop; #105 whole not accepted, campaign not done); transition path: one reproducible estimate of the added cost of an ordinary managed → native → managed round-trip without forced GC, separated from kernel work, caller loop and measurement glue; measured call ordinary P/Invoke without SuppressGCTransition returning by the normal path, control the same generated native kernel with equivalent work and no managed/native transition, setup/storage allocation/reverse callback outside the measured section, kernel allocating nothing inside it; addition in ns per one completed boundary round-trip call, kernel/caller-loop/glue contributions separated or bounded, inseparable stub/wrapper contribution named explicitly, no presentation of a difference of full durations with incomparable loops as isolated transition cost; repeated post-warmup observations under comparable conditions with raw intervals, actual boundary-crossing counts, denominators, spread and resolvability limit, inseparable result given as justified bounds or inconclusive rather than zero, no-forced-GC not presented as no ordinary GC with observed GC activity noted where measurable, no speedup threshold; no claim for batch crossover, full 105-S2 including forced-GC conditions, lend/lend mutable, eligibility, failure-path exception containment, concurrent ABA, or cleanup under forced GC; Context7 consulted (/dotnet/runtime: ordinary P/Invoke GC transition vs suppression, Stopwatch.GetTimestamp/Frequency) before new/changed timing/P/Invoke API use, codegraph semantic search consulted for C# (new isolated code not in index; semantics by compiler+inspector+execution); pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, existing .NET/CPU environment recorded exactly, no provisioning/downloads/sudo; accepted #104 and Steps 26–43 artifacts preserved; no commit before acceptance, no push/PR/fetch/tracking changes/publication | .pdca/status/issue-104-105.md (§Step 44); plan-step44-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t+="\n"
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"opened step44 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
