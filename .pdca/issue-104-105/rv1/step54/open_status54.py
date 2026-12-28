#!/usr/bin/env python3
"""Fresh sole writer Step 54: open N=54/r=1/n=1 against primary-attested
boundary pair sha256 48b86195... (transition N=53->54). Preserves history."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step54-boundary.md"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA = "48b8619532b9384d8112e929aebcd3d18e1bc2d889abb5101efa956aa4d08117"
PLAN_SHA = "d6762c2f5fb4944a4eb49dc01d38b5fb2fff08bbaed95cb661bb1c400f48a50e"
HEAD = "458fbaa457fb2257262860fae98ac72449fd0be1"
OUTGOING = "ses_d45a30963ffe5pGMKIcoctLA6R"
MT = "2026-12-28 07:07:50 +0500 / 07:07:50 +0500"
SIZE = 2544290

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
bad = [ln for ln in st.splitlines() if ln.strip() and ".pdca/status/issue-104-105.md" not in ln and "step54/" not in ln]
assert not bad, bad
t = open(STATUS, encoding="utf-8").read()
assert "### Step 53\n" in t and "### Step 54\n" not in t
assert "Step 53 closed N=53/r=1/n=1/3" in t
assert "advances N=53" in t or "N=53→54" in t

def rep(old, new, cnt=1):
    global t
    assert t.count(old) >= cnt, (t.count(old), old[:240])
    t = t.replace(old, new, cnt)

rep("credited: pending (authorized NOT opened; критерии 105-LEND-GUARD-1..3 по plan-step54-boundary.md sha256 " + PLAN_SHA + ";",
    f"credited: pending (opened N=54/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 5e4319e0… pair); критерии 105-LEND-GUARD-1..3 по plan-step54-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step54/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step54/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 54 (authorized, NOT opened by outgoing Step 53 writer " + OUTGOING + ";",
    f"Current step: 54 (opened N=54/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 53 writer {OUTGOING} idle/manual, no live handles;")
rep("   Phase: DO   Cycle: 53   Plan revision: r1   Attempt: 1/3 (Step 53 opened at n=1 by fresh sole writer ses_d45a30963ffe5pGMKIcoctLA6R under N=53/r=1/n=1/3, manual;",
    f"   Phase: DO   Cycle: 54   Plan revision: r1   Attempt: 1/3 (Step 54 opened at n=1 by fresh sole writer {SES} under N=54/r=1/n=1/3, manual; Step 53 opened at n=1 by fresh sole writer ses_d45a30963ffe5pGMKIcoctLA6R under N=53/r=1/n=1/3, manual;")
assert t.count("шаг 54 authorized NOT opened;") == 1
t = t.replace("шаг 54 authorized NOT opened;", f"шаг 54 opened N=54/r=1/n=1/3 by fresh sole writer {SES};", 1)
section = f"""### Step 54

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=54` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=53→54 записан outgoing writer'ом шага 53 до открытия; Step 53 closed N=53/r=1/n=1/3 принят только lend outcome-протокол — отдельный outcome-канал от Int payload на ordinary sharedCaller/mutableCaller, вычисленный -21 как успешные данные на обоих callers, acquire-denied до входа в kernel, сохранённый scoped-доступ и exactly-once release; принятие покрывает отказ ДО входа в kernel (acquire), НЕ отказы read/write guard после успешного acquire через ordinary callers (только пробы шага 46); #105 целиком не принят, кампания не done; Steps 1–53 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 54 — один исполняемый результат для lend ABI: после успешного acquire обычный Kolt-generated caller получает различимый исход отказа read или write guard, при этом успешные Int со значениями -11 и -12 остаются данными; отдельно исполнены отказ read guard и отказ write guard после успешного acquire через обычные generated callers, guard реально отклоняет запрошенный доступ до чтения или записи и вызывающий получает соответствующий отказ, прямой guard probe/acquire-denied/подставленный итоговый статус не засчитываются; на проверяемой границе success, read-denied, write-denied и acquire-denied различаются независимо от численного значения успешного Int, в реальных успешных вызовах сгенерированный kernel выдаёт -11 и -12 и вызывающий получает их как данные, числовое совпадение само по себе не определяет исход; отклонённый доступ не выполняется, в проверенных путях заимствование и приобретённые ресурсы освобождаются однократно после последнего использования, сохраняются принятые shared/mutable и acquire-denied пути; готовый контроль для запусков -11/-12 не предполагается, его создание входит в шаг; проверяются guard до запрещённого доступа, не обращение к освобождённой памяти; async retired-token discrimination, containment других исключений, статическое владение, concurrent ABA и cleanup под forced GC не заявляются; только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; #105 не завершён` · status path: `.pdca/status/issue-104-105.md`
- goal: Deliver one executable lend-ABI result: after successful acquire an ordinary Kolt-generated caller receives a distinguishable read-guard or write-guard refusal outcome, while successful Int values -11 and -12 remain data; separately execute a read-guard refusal and a write-guard refusal after successful acquire through ordinary generated callers, guard actually rejecting the requested access before reading or writing, caller receiving the corresponding refusal; direct guard probes, acquire-denied outcomes or substituted final statuses do not count; on the checked boundary success, read-denied, write-denied and acquire-denied distinguished independently of the numeric successful Int, generated kernel yielding -11 and -12 in real successful calls delivered as data (controls created in this step); denied access not performed, borrow and acquired resources released exactly once after last use in checked paths, accepted shared/mutable and acquire-denied paths preserved; no claim for async retired-token discrimination, containment of other exceptions, static ownership, concurrent ABA or cleanup under forced GC (105-LEND-GUARD-1..3; verdict belongs to CHECK, DO does not prejudge it)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 54 DO, fresh sole writer {SES}; outgoing writer шага 53 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step54-boundary.md` (sha256 {PLAN_SHA}; критерии 105-LEND-GUARD-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 53 @{HEAD}, PRIMARY ATTESTATION step-54 boundary checkpoint pair (transition N=53→N=54) sha256 {BA} (uncommitted source /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md, external /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md; identical on both copies, primary-computed; cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 5e4319e0… pair; git HEAD 458fbaa45 step 53 ACT closed, local-only, ahead 23 of origin/experiment/104-105-native-async; ls-remote = 2b7842d99 step 30 — steps 31–53 unpushed; push needs fresh user show+approve)
- criteria: `105-LEND-GUARD-1`, `105-LEND-GUARD-2`, `105-LEND-GUARD-3` — точный текст в boundary PLAN шага 54, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 54)

.pdca/issue-104-105/rv1/plan-step54-boundary.md — полный дословный оригинал PLAN шага 54 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-LEND-GUARD-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 54: N=54/r=1/n=1/3 (advance N=53→54 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate; per-step/cumulative compat vs a35bd10c… из a35bd10c базы). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step54/).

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

- .pdca/status/issue-104-105.md → открытие шага 54 (память/координаты/Checkpoint/Step 54 record/Progress log); история шагов 1–53, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 54 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 53; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 54, cycle 54, r1, attempt 1).

"""
marker = "\n## Campaign outcome\n"
assert marker in t and "### Step 54\n" not in t
t = t.replace(marker, "\n" + section + "## Campaign outcome\n", 1)
row = f"{NOW} | DO | r1 | n=1 | DO started: Step 54 opened as fresh sole writer {SES} (N=54/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 54 boundary PLAN, criteria 105-LEND-GUARD-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary 2026-12-28T02:07:50Z; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 5e4319e0… pair); outgoing Step 53 writer {OUTGOING} idle/manual, no live handles; Step 53 closed N=53/r=1/n=1/3 preserved (accepted only lend outcome protocol — separate outcome channel from Int payload on both ordinary generated callers, computed -21 as successful data on both, acquire-denied before kernel entry on the same callers, scoped access preserved and exactly-once release; acceptance covers refusal BEFORE kernel entry (acquire), NOT read/write guard refusals after successful acquire through ordinary callers (step 46 probes only); #105 whole NOT accepted, campaign NOT done); scope: one executable lend-ABI result — after successful acquire an ordinary Kolt-generated caller receives a distinguishable read-guard or write-guard refusal outcome while successful Int -11 and -12 remain data; separately execute read-guard and write-guard refusals after successful acquire through ordinary generated callers with guard rejecting before reading/writing and caller receiving corresponding refusal (direct probes/acquire-denied/substituted statuses do not count); on checked boundary success/read-denied/write-denied/acquire-denied distinguished independently of numeric successful Int, generated kernel yielding -11 and -12 in real successful calls delivered as data with controls created in this step; denied access not performed, borrow/acquired resources released exactly once after last use, accepted shared/mutable and acquire-denied paths preserved; guard-before-forbidden-access checked, not freed-memory access; async retired-token discrimination, containment of other exceptions, static ownership, concurrent ABA and cleanup under forced GC NOT claimed; Context7 (/dotnet/runtime out-parameter/PInvoke: out assigned on all paths, out int marshals as int*) consulted before new/changed ABI outcome/out-parameter APIs, codegraph first for C# (csharp semantic search consulted; new isolated code not indexed, semantics by compiler+inspector+IL+execution); pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, existing .NET/CPU environment recorded exactly, no provisioning/downloads/sudo; accepted #104 and Steps 26–53 artifacts preserved; no commit before acceptance, no push/PR/fetch/tracking changes/publication | .pdca/status/issue-104-105.md (§Step 54); plan-step54-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t += "\n"
t = t + row
open(STATUS, "w", encoding="utf-8").write(t)
print(f"opened step54 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
