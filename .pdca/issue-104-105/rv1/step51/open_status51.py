#!/usr/bin/env python3
"""Fresh sole writer Step 51: open N=51/r=1/n=1 against primary-attested
boundary pair sha256 2be26da1... (transition N=50->51). Preserves history."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step51-boundary.md"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA = "2be26da1b40ead58bc806549286a3bec6575d780d3131bc4ad16720927a41062"
PLAN_SHA = "4624be470faecf72d90aa84cbec9a47617ccc373ed3a727fff7167535b20a19f"
HEAD = "1429a104f7991fd45bdd5399cbbeab197043659d"
OUTGOING = "ses_d45c4e56affe0zcMG5VpxFBjuM"
MT = "2026-12-28 06:30:46 +0500 / 06:30:48 +0500"
SIZE = 2403687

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
bad = [ln for ln in st.splitlines() if ln.strip() and ".pdca/status/issue-104-105.md" not in ln and "step51/" not in ln]
assert not bad, bad
t = open(STATUS, encoding="utf-8").read()
assert "### Step 50\n" in t and "### Step 51\n" not in t
assert "Step 50 closed N=50/r=1/n=1/3" in t

def rep(old, new, cnt=1):
    global t
    assert t.count(old) >= cnt, (t.count(old), old[:240])
    t = t.replace(old, new, cnt)

rep("credited: pending (authorized NOT opened; критерии 105-REVERSE-DENIED-1..3 по plan-step51-boundary.md sha256 " + PLAN_SHA + ";",
    f"credited: pending (opened N=51/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 9366426b… pair); критерии 105-REVERSE-DENIED-1..3 по plan-step51-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step51/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step51/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 51 (authorized, NOT opened by outgoing Step 50 writer " + OUTGOING + "; boundary ACT record advances N=50→51 before fresh-executor opening;",
    f"Current step: 51 (opened N=51/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 50 writer {OUTGOING} idle/manual, no live handles; boundary ACT record advances N=50→51 before fresh-executor opening;")
rep("   Phase: DO   Cycle: 50   Plan revision: r1   Attempt: 1/3 (Step 50 opened at n=1 by fresh sole writer ses_d45c4e56affe0zcMG5VpxFBjuM under N=50/r=1/n=1/3, manual;",
    f"   Phase: DO   Cycle: 51   Plan revision: r1   Attempt: 1/3 (Step 51 opened at n=1 by fresh sole writer {SES} under N=51/r=1/n=1/3, manual; Step 50 opened at n=1 by fresh sole writer ses_d45c4e56affe0zcMG5VpxFBjuM under N=50/r=1/n=1/3, manual;")
assert t.count("шаг 51 authorized NOT opened;") == 1
t = t.replace("шаг 51 authorized NOT opened;", f"шаг 51 opened N=51/r=1/n=1/3 by fresh sole writer {SES};", 1)
section = f"""### Step 51

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=51` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=50→51 записан outgoing writer'ом шага 50 до открытия; Step 50 closed N=50/r=1/n=1/3 принят только отказ обычного mutableCaller при активном shared borrow; обратный конфликт ранее проверялся через guard probe, но обычный sharedCaller при ещё действующем mutable borrow не запускался; #105 целиком не принят, кампания не done; Steps 1–50 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 51 — один воспроизводимый обратный конфликт: обычный Kolt-generated sharedCaller получает отказ на том же unmanaged buffer, пока действует исключительное mutable-заимствование (105-REVERSE-DENIED-1: обычный sharedCaller, сгенерированный из Kolt, запрашивает shared-доступ к тому же буферу при действующем mutable borrow; guard отказывает, исполняется ветвь acquire-denied самого caller; 105-REVERSE-DENIED-2: отказ возвращается как acquire-denied (-21 в текущем экспериментальном ABI), отклонённый caller не запускает shared native kernel и не читает или изменяет буфер, вызов guard не считается входом в kernel; 105-REVERSE-DENIED-3: отказ не закрывает действующий mutable scope и не освобождает его token, после законного завершения scope sharedCaller на том же буфере успешно читает ожидаемые данные, фактически приобретённые ресурсы освобождаются однократно, невыданный shared token не освобождается); только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; это проверка конфликта перекрывающихся сроков жизни заимствований, не межпоточной гонки; уникальность -21 во всём диапазоне Int, общее containment исключений, статическое владение, concurrent ABA и cleanup под forced GC не засчитываются; #105 не завершён` · status path: `.pdca/status/issue-104-105.md`
- goal: Deliver one reproducible reverse conflict: the ordinary Kolt-generated sharedCaller is refused on the same unmanaged buffer while an exclusive mutable borrow is active, executing its own acquire-denied branch (-21), without launching the shared native kernel and without reading or changing the buffer, without closing the active mutable scope or releasing its token, and with the same sharedCaller successfully reading the expected data after that scope closes lawfully (105-REVERSE-DENIED-1..3; verdict belongs to CHECK, DO does not prejudge it)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 51 DO, fresh sole writer {SES}; outgoing writer шага 50 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step51-boundary.md` (sha256 {PLAN_SHA}; критерии 105-REVERSE-DENIED-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 50 @{HEAD}, PRIMARY ATTESTATION step-51 boundary checkpoint pair (transition N=50→N=51) sha256 {BA} (uncommitted source /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md, external /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md; identical on both copies, primary-computed; cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 9366426b… pair; git HEAD 1429a104f step 50 ACT closed, local-only, ahead 20 of origin/experiment/104-105-native-async; ls-remote = 2b7842d99 step 30 — steps 31–50 unpushed; push needs fresh user show+approve)
- criteria: `105-REVERSE-DENIED-1`, `105-REVERSE-DENIED-2`, `105-REVERSE-DENIED-3` — точный текст в boundary PLAN шага 51, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 51)

.pdca/issue-104-105/rv1/plan-step51-boundary.md — полный дословный оригинал PLAN шага 51 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-REVERSE-DENIED-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 51: N=51/r=1/n=1/3 (advance N=50→51 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step51/).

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

- .pdca/status/issue-104-105.md → открытие шага 51 (память/координаты/Checkpoint/Step 51 record/Progress log); история шагов 1–50, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 51 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 50; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 51, cycle 51, r1, attempt 1).

"""
marker = "\n## Campaign outcome\n"
assert marker in t and "### Step 51\n" not in t
t = t.replace(marker, "\n" + section + "## Campaign outcome\n", 1)
row = f"{NOW} | DO | r1 | n=1 | DO started: Step 51 opened as fresh sole writer {SES} (N=51/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 51 boundary PLAN, criteria 105-REVERSE-DENIED-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 9366426b… pair); outgoing Step 50 writer {OUTGOING} idle/manual, no live handles; Step 50 closed N=50/r=1/n=1/3 preserved (accepted only refusal of the ordinary generated mutableCaller under a held shared borrow — generated caller executes its own -21 refusal branch, no kernel launch, no buffer change, shared borrow survives, same caller succeeds after shared-scope closure; reverse conflict was previously checked via a guard probe, but the ordinary sharedCaller under a still-active mutable borrow was not invoked; whole-Int -21 uniqueness, static ownership, general exception containment, concurrent ABA and forced-GC cleanup NOT established; #105 whole not accepted, campaign not done); scope: one reproducible reverse conflict — ordinary Kolt-generated sharedCaller refused on the same unmanaged buffer while an exclusive mutable borrow is active, executing its own acquire-denied branch; refusal returns acquire-denied (-21), denied caller must not launch the shared native kernel and must not read or change the buffer (guard call itself is not kernel entry), refusal must not close the active mutable scope or release its token, after lawful closure of that scope the same sharedCaller on the same buffer must successfully read the expected data, actually acquired resources released exactly once, unissued shared token must not be released; overlapping borrow lifetimes, not a multithreaded race; whole-Int -21 uniqueness, general exception containment, static ownership, concurrent ABA and forced-GC cleanup NOT claimed; Context7 (/dotnet/runtime AllocHGlobal/FreeHGlobal, ordinary DllImport Cdecl) consulted before new/changed unmanaged-memory or .NET API use (no new APIs beyond accepted Step 46/50 patterns), codegraph first for C# (semantic search consulted; new isolated code not in index, semantics by compiler+inspector+IL+execution); pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, existing .NET/CPU environment recorded exactly, no provisioning/downloads/sudo; accepted #104 and Steps 26–50 artifacts preserved; no commit before acceptance, no push/PR/fetch/tracking changes/publication | .pdca/status/issue-104-105.md (§Step 51); plan-step51-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t += "\n"
t = t + row
open(STATUS, "w", encoding="utf-8").write(t)
print(f"opened step51 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
