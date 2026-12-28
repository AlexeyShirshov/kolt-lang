#!/usr/bin/env python3
"""Fresh sole writer Step 49: open N=49/r=1/n=1 against primary-attested
boundary pair sha256 0849e20d... (transition N=48->49). Preserves history."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step49-boundary.md"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA = "0849e20d8526a57158de562753e466323e1a80e95e9d100331cafb1d73359c81"
PLAN_SHA = "add6d578f920342d7ce85b0695e73bdb3dd0b77d25eb1efe61fddb96485ef6f4"
HEAD = "a872a144efc970e46057519eae1281200d7161d7"
OUTGOING = "ses_d45df03d5ffeIlidkuTcKNWwIc"
MT = "2026-12-28 06:05:25 +0500 / 06:05:27 +0500"
SIZE = 2314204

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
bad = [ln for ln in st.splitlines() if ln.strip() and ".pdca/status/issue-104-105.md" not in ln and "step49/" not in ln]
assert not bad, bad
t = open(STATUS, encoding="utf-8").read()
assert "### Step 48\n" in t and "### Step 49\n" not in t
assert "Step 48 closed N=48/r=1/n=1/3" in t

def rep(old, new, cnt=1):
    global t
    assert t.count(old) >= cnt, (t.count(old), old[:240])
    t = t.replace(old, new, cnt)

rep("credited: pending (authorized NOT opened; критерии 105-MISSING-CALLBACK-1..3 по plan-step49-boundary.md sha256 " + PLAN_SHA + ";",
    f"credited: pending (opened N=49/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 13baead6… pair); критерии 105-MISSING-CALLBACK-1..3 по plan-step49-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step49/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step49/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 49 (authorized, NOT opened by outgoing Step 48 writer " + OUTGOING + "; boundary ACT record advances N=48→49 before fresh-executor opening;",
    f"Current step: 49 (opened N=49/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 48 writer {OUTGOING} idle/manual, no live handles; boundary ACT record advances N=48→49 before fresh-executor opening;")
rep("   Phase: DO   Cycle: 48   Plan revision: r1   Attempt: 1/3 (Step 48 opened at n=1 by fresh sole writer ses_d45df03d5ffeIlidkuTcKNWwIc under N=48/r=1/n=1/3, manual;",
    f"   Phase: DO   Cycle: 49   Plan revision: r1   Attempt: 1/3 (Step 49 opened at n=1 by fresh sole writer {SES} under N=49/r=1/n=1/3, manual; Step 48 opened at n=1 by fresh sole writer ses_d45df03d5ffeIlidkuTcKNWwIc under N=48/r=1/n=1/3, manual;")
assert t.count("шаг 49 authorized NOT opened;") >= 1
t = t.replace("шаг 49 authorized NOT opened;", f"шаг 49 opened N=49/r=1/n=1/3 by fresh sole writer {SES};", 1)
section = f"""### Step 49

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=49` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=48→49 записан outgoing writer'ом шага 48 до открытия; Step 48 closed N=48/r=1/n=1/3 принят только документированное правило допуска 105-S4 для изолированного синхронного прототипа, применённое к исходному образцу и смысловому варианту — допустимые managed-вызовы только через явный ADAPTER_ROUTE к точной декларации Adjust с исполненными generated stubs, неподдержанный Triple отклонён на границе eligibility без native-выходов; это НЕ проверка наличия callback при исполнении: шаг 47 проверил исключение из зарегистрированного callback, сгенерированная ветвь missing-callback не исполнялась; #105 целиком не принят, кампания не done; Steps 1–48 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 49 — один воспроизводимый отказный путь смешанного синхронного прототипа: допустимый Kolt-образец компилируется с явным adapter, но при запуске соответствующий callback не зарегистрирован; generated путь обнаруживает это до попытки вызова и возвращает вызывающему определённый отказ (105-MISSING-CALLBACK-1: фактический Kolt-образец проходит eligibility и компиляцию, generated managed caller входит в native-регион, где generated граница adapter обнаруживает отсутствие регистрации callback, с различением исполненного runtime-отказа от linking error/test-host guard/одной лишь ветви в IR; 105-MISSING-CALLBACK-2: нет попытки вызова отсутствующей цели или исполнения тела callback, после штатного возврата через ABI managed caller получает ровно один исход missing-callback, различимый от успеха и исключения вызванного callback, путь не продолжает успешное вычисление и не падает, события проверки регистрации/native return/обработки отказа относятся к одному вызову; 105-MISSING-CALLBACK-3: все фактически приобретённые до отказа ресурсы освобождаются однократно после последнего использования, освобождение never-created handle не требуется, путь с зарегистрированным callback сохранён как контроль); только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; ordinary-caller acquire-denied, sentinel non-collision на всём Int, containment других исключений, concurrent ABA и cleanup под forced GC не засчитываются; #105 не завершён` · status path: `.pdca/status/issue-104-105.md`
- goal: Deliver one reproducible failure path of the mixed synchronous prototype: an eligible Kolt sample compiles with an explicit adapter, but at runtime the corresponding callback is not registered; the generated path detects this before attempting the call and returns a defined refusal, with no attempted call to the absent target, no callback-body execution, exactly one missing-callback outcome after normal ABI return distinguishable from success and from an exception thrown by a called callback, exactly-once release of actually acquired resources, and the registered-callback path preserved as control (105-MISSING-CALLBACK-1..3; вердикт принадлежит CHECK, DO его не предрешает)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 49 DO, fresh sole writer {SES}; outgoing writer шага 48 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step49-boundary.md` (sha256 {PLAN_SHA}; критерии 105-MISSING-CALLBACK-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 48 @{HEAD}, PRIMARY ATTESTATION step-49 boundary checkpoint pair (transition N=48→N=49) sha256 {BA} (uncommitted source /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md, external /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md; identical on both copies, primary-computed; cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 13baead6… pair; git HEAD a872a144e step 48 ACT closed, local-only, ahead 18 of origin/experiment/104-105-native-async; ls-remote = 2b7842d99 step 30 — steps 31–48 unpushed; push needs fresh user show+approve)
- criteria: `105-MISSING-CALLBACK-1`, `105-MISSING-CALLBACK-2`, `105-MISSING-CALLBACK-3` — точный текст в boundary PLAN шага 49, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 49)

.pdca/issue-104-105/rv1/plan-step49-boundary.md — полный дословный оригинал PLAN шага 49 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-MISSING-CALLBACK-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 49: N=49/r=1/n=1/3 (advance N=48→49 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step49/).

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

- .pdca/status/issue-104-105.md → открытие шага 49 (память/координаты/Checkpoint/Step 49 record/Progress log); история шагов 1–48, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 49 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 48; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 49, cycle 49, r1, attempt 1).

"""
marker = "\n## Campaign outcome\n"
assert marker in t and "### Step 49\n" not in t
t = t.replace(marker, "\n" + section + "## Campaign outcome\n", 1)
row = f"{NOW} | DO | r1 | n=1 | DO started: Step 49 opened as fresh sole writer {SES} (N=49/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 49 boundary PLAN, criteria 105-MISSING-CALLBACK-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 13baead6… pair); outgoing Step 48 writer {OUTGOING} idle/manual, no live handles; Step 48 closed N=48/r=1/n=1/3 preserved (accepted only documented eligibility rule 105-S4 for the isolated synchronous prototype applied to the original sample and a semantic variant — permitted managed calls only through explicit ADAPTER_ROUTE to the exact Adjust declaration with generated stubs executed and native continuation receiving the result, unsupported Triple rejected at the eligibility boundary with no native outputs; this is NOT runtime callback-presence checking: Step 47 checked an exception from a registered callback and the generated missing-callback branch was not executed; arbitrary partitioning, other adapters, containment beyond the Step 47 case, missing-callback/acquire-denied execution, whole-Int sentinel collision-freedom, concurrent ABA and forced-GC cleanup NOT established; #105 whole not accepted, campaign not done); scope: one reproducible failure path — eligible Kolt sample compiles with explicit adapter but the corresponding callback is not registered at runtime; generated path detects this before attempting the call and returns a defined refusal; no attempted call to the absent target and no callback-body execution; after normal ABI return the managed caller receives exactly one missing-callback outcome distinguishable from both success and an exception thrown by a called callback, without continuing successful computation or crashing; registration-check/native-return/refusal events relate to the same call; actually acquired resources released exactly once after last use (releasing a never-created handle not required); registered-callback path preserved as control; ordinary-caller acquire-denied, whole-Int sentinel non-collision, other-exception containment, concurrent ABA and forced-GC cleanup NOT claimed; Context7 (/dotnet/runtime GetFunctionPointerForDelegate/GCHandle) consulted before new/changed interop API use (no new APIs beyond accepted steps 40/47/48 patterns), codegraph first for C# (semantic search consulted; new isolated code not in index, semantics by compiler+inspector+execution); pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, existing .NET/CPU environment recorded exactly, no provisioning/downloads/sudo; accepted #104 and Steps 26–48 artifacts preserved; no commit before acceptance, no push/PR/fetch/tracking changes/publication | .pdca/status/issue-104-105.md (§Step 49); plan-step49-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t += "\n"
t = t + row
open(STATUS, "w", encoding="utf-8").write(t)
print(f"opened step49 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
