#!/usr/bin/env python3
"""Fresh sole writer Step 50: open N=50/r=1/n=1 against primary-attested
boundary pair sha256 d906f600... (transition N=49->50). Preserves history."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step50-boundary.md"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA = "d906f600d99211b7630f7df24545abe66370f7ec01939995bef4400d28de3069"
PLAN_SHA = "0a38a71ff3d97a597213ec0a43f3c3d334bf30eecb32ef6d6f7448fb5b246b86"
HEAD = "21aa14fbe64e5bdd21ba8519b5a327b1c47e5c91"
OUTGOING = "ses_d45d14ce5ffe5EmYDFZdm1z5Gd"
MT = "2026-12-28 06:18:56 +0500 / 06:18:59 +0500"
SIZE = 2359640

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
bad = [ln for ln in st.splitlines() if ln.strip() and ".pdca/status/issue-104-105.md" not in ln and "step50/" not in ln]
assert not bad, bad
t = open(STATUS, encoding="utf-8").read()
assert "### Step 49\n" in t and "### Step 50\n" not in t
assert "Step 49 closed N=49/r=1/n=1/3" in t

def rep(old, new, cnt=1):
    global t
    assert t.count(old) >= cnt, (t.count(old), old[:240])
    t = t.replace(old, new, cnt)

rep("credited: pending (authorized NOT opened; критерии 105-ACQUIRE-DENIED-1..3 по plan-step50-boundary.md sha256 " + PLAN_SHA + ";",
    f"credited: pending (opened N=50/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding aebd6424… pair); критерии 105-ACQUIRE-DENIED-1..3 по plan-step50-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step50/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step50/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 50 (authorized, NOT opened by outgoing Step 49 writer " + OUTGOING + "; boundary ACT record advances N=49→50 before fresh-executor opening;",
    f"Current step: 50 (opened N=50/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 49 writer {OUTGOING} idle/manual, no live handles; boundary ACT record advances N=49→50 before fresh-executor opening;")
rep("   Phase: DO   Cycle: 49   Plan revision: r1   Attempt: 1/3 (Step 49 opened at n=1 by fresh sole writer ses_d45d14ce5ffe5EmYDFZdm1z5Gd under N=49/r=1/n=1/3, manual;",
    f"   Phase: DO   Cycle: 50   Plan revision: r1   Attempt: 1/3 (Step 50 opened at n=1 by fresh sole writer {SES} under N=50/r=1/n=1/3, manual; Step 49 opened at n=1 by fresh sole writer ses_d45d14ce5ffe5EmYDFZdm1z5Gd under N=49/r=1/n=1/3, manual;")
assert t.count("шаг 50 authorized NOT opened;") == 1
t = t.replace("шаг 50 authorized NOT opened;", f"шаг 50 opened N=50/r=1/n=1/3 by fresh sole writer {SES};", 1)
section = f"""### Step 50

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=50` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=49→50 записан outgoing writer'ом шага 49 до открытия; Step 49 closed N=49/r=1/n=1/3 принят только отказ при незарегистрированном callback; отдельно шаг 46 подтвердил отказ конфликтующего acquire через probe, но обычный сгенерированный caller запускался при свободном буфере и ветвь -21 не исполнял; #105 целиком не принят, кампания не done; Steps 1–49 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 50 — один воспроизводимый отказ обычного Kolt-generated mutable caller, пока на тот же unmanaged buffer действует shared borrow (105-ACQUIRE-DENIED-1: обычный managed caller, сгенерированный из Kolt, пытается получить исключительный mutable-доступ к тому же буферу при действующем shared borrow; guard отказывает, исполняется ветвь отказа самого caller; 105-ACQUIRE-DENIED-2: отказ возвращается как acquire-denied (-21 в текущем экспериментальном ABI), native kernel не запускается и буфер не изменяется, вызов guard через ABI допустим и не считается входом в kernel; 105-ACQUIRE-DENIED-3: неудачная попытка не прекращает и не освобождает действующий shared borrow, после штатного закрытия shared scope тот же обычный mutable caller может получить доступ и выполнить ожидаемое обновление на месте, приобретённые ресурсы освобождаются однократно, невыданный mutable token не освобождается); только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; обратное направление конфликта через обычный caller, бесколлизионность sentinel для всего Int, статическое владение, containment других исключений, concurrent ABA и cleanup под forced GC не засчитываются; #105 не завершён` · status path: `.pdca/status/issue-104-105.md`
- goal: Deliver one reproducible refusal of the ordinary Kolt-generated mutable caller while a shared borrow is active on the same unmanaged buffer, through the path from the ordinary call to refusal at the acquire boundary (not a direct guard probe), returning acquire-denied (-21), without launching the native kernel or changing the buffer, without terminating/releasing the active shared borrow, and with the same ordinary mutable caller succeeding after the shared scope closes normally (105-ACQUIRE-DENIED-1..3; verdict belongs to CHECK, DO does not prejudge it)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 50 DO, fresh sole writer {SES}; outgoing writer шага 49 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step50-boundary.md` (sha256 {PLAN_SHA}; критерии 105-ACQUIRE-DENIED-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 49 @{HEAD}, PRIMARY ATTESTATION step-50 boundary checkpoint pair (transition N=49→N=50) sha256 {BA} (uncommitted source /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md, external /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md; identical on both copies, primary-computed; cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding aebd6424… pair; git HEAD 21aa14fbe step 49 ACT closed, local-only, ahead 19 of origin/experiment/104-105-native-async; ls-remote = 2b7842d99 step 30 — steps 31–49 unpushed; push needs fresh user show+approve)
- criteria: `105-ACQUIRE-DENIED-1`, `105-ACQUIRE-DENIED-2`, `105-ACQUIRE-DENIED-3` — точный текст в boundary PLAN шага 50, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 50)

.pdca/issue-104-105/rv1/plan-step50-boundary.md — полный дословный оригинал PLAN шага 50 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-ACQUIRE-DENIED-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 50: N=50/r=1/n=1/3 (advance N=49→50 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step50/).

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

- .pdca/status/issue-104-105.md → открытие шага 50 (память/координаты/Checkpoint/Step 50 record/Progress log); история шагов 1–49, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 50 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 49; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 50, cycle 50, r1, attempt 1).

"""
marker = "\n## Campaign outcome\n"
assert marker in t and "### Step 50\n" not in t
t = t.replace(marker, "\n" + section + "## Campaign outcome\n", 1)
row = f"{NOW} | DO | r1 | n=1 | DO started: Step 50 opened as fresh sole writer {SES} (N=50/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 50 boundary PLAN, criteria 105-ACQUIRE-DENIED-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding aebd6424… pair); outgoing Step 49 writer {OUTGOING} idle/manual, no live handles; Step 49 closed N=49/r=1/n=1/3 preserved (accepted only executed missing-callback runtime refusal — generated stub detects absent registration before the call, exactly one distinguishable missing-callback outcome after normal ABI return, registered/fault controls preserved; separately Step 46 confirmed conflicting-acquire refusal via a probe, but the ordinary generated caller ran with a free buffer and did not execute the -21 branch; reverse-direction conflict via ordinary caller, whole-Int sentinel non-collision, static ownership, other-exception containment, concurrent ABA and forced-GC cleanup NOT established; #105 whole not accepted, campaign not done); scope: one reproducible refusal of the ordinary Kolt-generated mutable caller while a shared borrow is active on the same unmanaged buffer, through the path from the ordinary call to refusal at the acquire boundary (not a direct guard probe); refusal returns acquire-denied (-21), native kernel must not launch and buffer must not change (guard call through ABI allowed, not kernel entry), failed attempt must not terminate/release the active shared borrow, after normal shared-scope closure the same ordinary mutable caller must acquire and perform the expected in-place update, acquired resources released exactly once, unissued mutable token must not be released; reverse-direction conflict via ordinary caller, whole-Int sentinel non-collision, static ownership, other-exception containment, concurrent ABA and forced-GC cleanup NOT claimed; Context7 (/dotnet/runtime AllocHGlobal/FreeHGlobal, ordinary DllImport Cdecl) consulted before new/changed unmanaged-memory or .NET API use (no new APIs beyond accepted Step 46 patterns), codegraph first for C# (semantic search consulted; new isolated code not in index, semantics by compiler+inspector+IL+execution); pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, existing .NET/CPU environment recorded exactly, no provisioning/downloads/sudo; accepted #104 and Steps 26–49 artifacts preserved; no commit before acceptance, no push/PR/fetch/tracking changes/publication | .pdca/status/issue-104-105.md (§Step 50); plan-step50-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t += "\n"
t = t + row
open(STATUS, "w", encoding="utf-8").write(t)
print(f"opened step50 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
