#!/usr/bin/env python3
"""Fresh sole writer Step 41: open N=41/r=1/n=1 against primary-attested
boundary pair sha256 f5c9d41b... (transition N=40->41). Preserves history."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step41-boundary.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA="f5c9d41b5effcf7b922150f6080afc9f171f0e797a750dfae6a1d2ad021c4eaa"
PLAN_SHA="1f61e7f76d09b7a6b24a220d59a62dd2bafd36a9e303f8c757053c3d6e551fc3"
HEAD="e0cf3fa41cb100cb7d3f924757c9a78bc2aa1139"
OUTGOING="ses_d4668071bffe5HTi7tn0p9NnBP"
MT="2026-12-28 03:38:54 +0500 / 03:38:58 +0500"
SIZE=1931600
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
bad=[ln for ln in st.splitlines() if ln.strip() and ".pdca/status/issue-104-105.md" not in ln and "step41/" not in ln]
assert not bad, bad
t=open(STATUS,encoding="utf-8").read()
assert "### Step 40\n" in t and "### Step 41\n" not in t
assert "Step 40 closed N=40/r=1/n=2/3" in t
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:240])
    t=t.replace(old,new,cnt)
rep("credited: pending (authorized NOT opened; критерии 105-SYNC-BASE-1..3 по plan-step41-boundary.md sha256 "+PLAN_SHA+";",
    f"credited: pending (opened N=41/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 3f8095b0… pair); критерии 105-SYNC-BASE-1..3 по plan-step41-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step41/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step41/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 41 (authorized, NOT opened by outgoing Step 40 writer "+OUTGOING+"; boundary ACT record advances N=40→41 before fresh-executor opening;",
    f"Current step: 41 (opened N=41/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 40 writer {OUTGOING} idle/manual, no live handles; boundary ACT advance N=40→41 recorded by outgoing Step 40 writer before opening;")
rep("   Phase: DO   Cycle: 40   Plan revision: r1   Attempt: 2/3 (Step 40 corrective DO at n=2 started",
    f"   Phase: DO   Cycle: 41   Plan revision: r1   Attempt: 1/3 (Step 41 opened at n=1 by fresh sole writer {SES} under N=41/r=1/n=1/3, manual; Step 40 corrective DO at n=2 started")
assert t.count("шаг 41 authorized NOT opened;")>=1
t=t.replace("шаг 41 authorized NOT opened;", f"шаг 41 opened N=41/r=1/n=1/3 by fresh sole writer {SES};",1)
section=f"""### Step 41

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=41` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=40→41 записан outgoing writer'ом шага 40 до открытия; Step 40 closed N=40/r=1/n=2/3 принят только как функциональная смешанная синхронная цепочка managed → native → managed → native → managed в одном вызове через фактический Kolt — Kolt-образец генерирует И исходный managed caller (MixedGenerated IL, ordinary P/Invoke Cdecl entry), И native kernel (generated stub/setter, reverse callback, native continuation, использующее результат callback), значения 7→22→49 и 1000→3001→6007; оба ключа n=1 закрыты для n=2; принята функциональная цепочка, не её стоимость; счётчики await шага 38 и native-only baseline #104 не являются измерением P/Invoke; #105 целиком не принят; Steps 1–40 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 41 — один сопоставимый контроль для 105-S2: оценка добавки обычного managed→native вызова без принудительной GC; измеряемый участок отделён от reverse callback; baseline нужен для последующего сравнения с forced blocking GC, но сам не закрывает 105-S2; сопоставимые allocation-free IL и LLVM/native kernels выполняют одну нагрузку над заранее выделенным storage и дают одинаковые проверяемые результаты, managed→native путь — ordinary P/Invoke без SuppressGCTransition (по исполненным метаданным), workload и отличия от методики #62 указаны явно (105-SYNC-BASE-1); оценка добавленной стоимости перехода в нс на завершённый межъязыковой вызов, сопоставимый native-only контроль выполняет то же нативное ядро и ту же работу без managed/native transition, разница времени IL и native kernels сама по себе не считается стоимостью перехода (105-SYNC-BASE-2); повторные наблюдения после прогрева с размерами batch, отметками времени и progress points, сопоставимыми условиями, разбросом и пределом различимости, неубедительная разница отмечена как таковая, отсутствие принудительной GC не выдаётся за доказательство отсутствия обычной GC (105-SYNC-BASE-3); отдельно по размеру batch, знаменатель — завершённые проверенные вызовы в соответствующей серии, компиляция/прогрев/подготовка storage/сверка результатов вне измеряемого участка, порога ускорения нет; сопоставимая серия с forced blocking GC, native progress при паузе, callback/re-entry delay и batch crossover, lend/lend mutable, failure-path exception containment, остальные eligibility-проверки, конкурентная ABA и cleanup при перекрытии с forced GC не засчитываются; только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; #105 не завершён` · status path: `.pdca/status/issue-104-105.md`
- goal: One comparable baseline for 105-S2: estimate of the added cost in ns per completed managed→native call for ordinary P/Invoke without SuppressGCTransition and without forced GC, measured section separated from any reverse callback, against a native-only control of the same kernel/workload; no speedup threshold (105-SYNC-BASE-1..3; вердикт принадлежит CHECK, DO его не предрешает)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 41 DO, fresh sole writer {SES}; outgoing writer шага 40 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step41-boundary.md` (sha256 {PLAN_SHA}; критерии 105-SYNC-BASE-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 40 @{HEAD}, PRIMARY ATTESTATION step-41 boundary checkpoint pair (transition N=40→N=41) sha256 {BA} (uncommitted source /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md, external /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md; identical on both copies, primary-computed; cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 3f8095b0… pair; git HEAD e0cf3fa41 step 40 ACT closed, local-only, ahead 10 of origin/experiment/104-105-native-async; ls-remote 2b7842d99 step 30 — steps 31–40 unpushed; push needs fresh user show+approve)
- criteria: `105-SYNC-BASE-1`, `105-SYNC-BASE-2`, `105-SYNC-BASE-3` — точный текст в boundary PLAN шага 41, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 41)

.pdca/issue-104-105/rv1/plan-step41-boundary.md — полный дословный оригинал PLAN шага 41 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-SYNC-BASE-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 41: N=41/r=1/n=1/3 (advance N=40→41 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step41/).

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

- .pdca/status/issue-104-105.md → открытие шага 41 (память/координаты/Checkpoint/Step 41 record/Progress log); история шагов 1–40, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 41 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 40; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 41, cycle 41, r1, attempt 1).

"""
marker="\n## Campaign outcome\n"
assert marker in t and "### Step 41\n" not in t
t=t.replace(marker,"\n"+section+"## Campaign outcome\n",1)
row=f"{NOW} | DO | r1 | n=1 | DO started: Step 41 opened as fresh sole writer {SES} (N=41/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 41 boundary PLAN, criteria 105-SYNC-BASE-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 3f8095b0… pair); outgoing Step 40 writer {OUTGOING} idle/manual, no live handles; Step 40 closed N=40/r=1/n=2/3 preserved (accepted only the mixed synchronous chain in one call through actual Kolt — the Kolt sample generates BOTH the initial managed caller and the native kernel, host only loads the generated entry and supplies the adapter, values 7->22->49 and 1000->3001->6007; both n=1 keys closed for n=2; functional chain only, not its cost; await counters of Step 38 and native-only baseline #104 are not a P/Invoke measurement; #105 whole NOT accepted, campaign NOT done); sync-baseline path: one comparable baseline for 105-S2 estimating the added cost of an ordinary managed->native call without SuppressGCTransition and without forced GC in ns per completed interop call, measured section separated from any reverse callback; comparable allocation-free IL and LLVM/native kernels perform the same workload over preallocated storage with identical verified results, workload and differences from #62 methodology stated explicitly; native-only control executes the same native kernel/workload without a managed/native transition, and the IL-vs-native time difference by itself is not treated as transition cost; repeated post-warmup observations with raw timestamps/intervals, progress points, batch sizes, completed verified-call denominators, comparable conditions, spread and resolvability limit, inconclusive differences marked as such, compilation/startup/warmup/storage preparation/result verification excluded from measured intervals, absence of forced GC not presented as absence of ordinary GC; per batch size separately, no speedup threshold; no claim for forced-GC comparison, native progress during pause, callback/re-entry delay, batch crossover, lend/lend mutable, failure-path exception containment, remaining eligibility checks, concurrent ABA, or cleanup overlapping forced GC; accepted #104 and Steps 26-40 artifacts preserved; pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, existing .NET 10, no provisioning/downloads/sudo; no commit before acceptance, no push/PR/fetch/tracking changes/publication | .pdca/status/issue-104-105.md (§Step 41); plan-step41-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t+="\n"
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"opened step41 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
