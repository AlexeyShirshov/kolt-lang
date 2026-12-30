#!/usr/bin/env python3
"""Fresh sole writer Step 48: open N=48/r=1/n=1 against primary-attested
boundary pair sha256 6c65852c... (transition N=47->48). Preserves history."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step48-boundary.md"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA = "6c65852ca796ae11c92d0126786c501b680e63b96509a3ec9f18bbac252e736e"
PLAN_SHA = "1069370a268b68ca66eb5457b3cf989bafb460b0d876103981852ff5e960790e"
HEAD = "0a037f52365105c1b3b04a0af43b33bde6cb8e41"
OUTGOING = "ses_d45ee0a58ffeRttJZlVzrjVa5U"
MT = "2026-12-28 05:50:26 +0500 / 05:50:28 +0500"
SIZE = 2268963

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
bad = [ln for ln in st.splitlines() if ln.strip() and ".pdca/status/issue-104-105.md" not in ln and "step48/" not in ln]
assert not bad, bad
t = open(STATUS, encoding="utf-8").read()
assert "### Step 47\n" in t and "### Step 48\n" not in t
assert "Step 47 closed N=47/r=1/n=1/3" in t

def rep(old, new, cnt=1):
    global t
    assert t.count(old) >= cnt, (t.count(old), old[:240])
    t = t.replace(old, new, cnt)

rep("credited: pending (authorized NOT opened; критерии 105-ELIGIBILITY-1..3 по plan-step48-boundary.md sha256 " + PLAN_SHA + ";",
    f"credited: pending (opened N=48/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 123a0acb… pair); критерии 105-ELIGIBILITY-1..3 по plan-step48-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step48/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step48/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 48 (authorized, NOT opened by outgoing Step 47 writer " + OUTGOING + "; boundary ACT record advances N=47→48 before fresh-executor opening;",
    f"Current step: 48 (opened N=48/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 47 writer {OUTGOING} idle/manual, no live handles; boundary ACT record advances N=47→48 before fresh-executor opening;")
rep("   Phase: DO   Cycle: 47   Plan revision: r1   Attempt: 1/3 (Step 47 opened at n=1 by fresh sole writer ses_d45ee0a58ffeRttJZlVzrjVa5U under N=47/r=1/n=1/3, manual;",
    f"   Phase: DO   Cycle: 48   Plan revision: r1   Attempt: 1/3 (Step 48 opened at n=1 by fresh sole writer {SES} under N=48/r=1/n=1/3, manual; Step 47 opened at n=1 by fresh sole writer ses_d45ee0a58ffeRttJZlVzrjVa5U under N=47/r=1/n=1/3, manual;")
assert t.count("шаг 48 authorized NOT opened;") >= 1
t = t.replace("шаг 48 authorized NOT opened;", f"шаг 48 opened N=48/r=1/n=1/3 by fresh sole writer {SES};", 1)
section = f"""### Step 48

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=48` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=47→48 записан outgoing writer'ом шага 47 до открытия; Step 47 closed N=47/r=1/n=1/3 принят только один воспроизводимый отказный сценарий — контролируемое исключение callback перехвачено на managed-стороне, native получил ABI-сентинель -2147483647 без успешной ветви и без unwinding через C ABI для этого вызова, ровно один отказ caller после возврата native, handle освобождён ровно один раз; containment НЕ обобщён на другие исключения, missing-callback/acquire-denied, коллизию сентинеля на всём Int или cleanup под forced GC; шаг 40 показал границу одного образца с явным adapter, но не применение правила допуска к другим входам; #105 целиком не принят, кампания не done; Steps 1–47 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 48 — одно минимальное задокументированное и применяемое компилятором правило 105-S4 для изолированного синхронного Kolt-прототипа (105-ELIGIBILITY-1: правило указывает допустимые операции, типы и границы вызовов в экспериментальном native-регионе и действительно применяется к фактическим Kolt-входам включая смысловой вариант исходного образца; маркировка региона сама не разрешает неподдержанные managed operations; 105-ELIGIBILITY-2: допустимый managed-вызов из native-региона проходит только через явно разрешённый adapter к точной CLR-декларации, сгенерированные stubs используются в исполнении и native-продолжение получает ожидаемый результат; 105-ELIGIBILITY-3: неподдержанная managed operation без применимого adapter явно отклоняется на границе eligibility, вариант достигает этой проверки (отказ парсера или runtime missing-callback её не заменяет), для отклонённого региона нет исполняемого native-пути в обход); только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; общий автоматический partitioner не требуется; containment шага 47 на другие исключения, бесколлизионность сентинеля на всём Int, missing-callback/acquire-denied исполнение, static ownership, concurrent ABA и cleanup под forced GC не засчитываются; #105 не завершён` · status path: `.pdca/status/issue-104-105.md`
- goal: Deliver one minimal documented compiler-applied eligibility rule (105-S4) for the isolated synchronous Kolt prototype defining what executes natively, what is allowed only through an explicit adapter bound to the exact CLR declaration, and what is rejected at the eligibility boundary with no bypassing native path, applied to factual Kolt inputs including a semantic variant of the original sample (105-ELIGIBILITY-1..3; вердикт принадлежит CHECK, DO его не предрешает)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 48 DO, fresh sole writer {SES}; outgoing writer шага 47 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step48-boundary.md` (sha256 {PLAN_SHA}; критерии 105-ELIGIBILITY-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 47 @{HEAD}, PRIMARY ATTESTATION step-48 boundary checkpoint pair (transition N=47→N=48) sha256 {BA} (uncommitted source /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md, external /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md; identical on both copies, primary-computed; cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 123a0acb… pair; git HEAD 0a037f523 step 47 ACT closed, local-only, ahead 17 of origin/experiment/104-105-native-async; ls-remote = 2b7842d99 step 30 — steps 31–47 unpushed; push needs fresh user show+approve)
- criteria: `105-ELIGIBILITY-1`, `105-ELIGIBILITY-2`, `105-ELIGIBILITY-3` — точный текст в boundary PLAN шага 48, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 48)

.pdca/issue-104-105/rv1/plan-step48-boundary.md — полный дословный оригинал PLAN шага 48 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-ELIGIBILITY-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 48: N=48/r=1/n=1/3 (advance N=47→48 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step48/).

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

- .pdca/status/issue-104-105.md → открытие шага 48 (память/координаты/Checkpoint/Step 48 record/Progress log); история шагов 1–47, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 48 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 47; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 48, cycle 48, r1, attempt 1).

"""
marker = "\n## Campaign outcome\n"
assert marker in t and "### Step 48\n" not in t
t = t.replace(marker, "\n" + section + "## Campaign outcome\n", 1)
row = f"{NOW} | DO | r1 | n=1 | DO started: Step 48 opened as fresh sole writer {SES} (N=48/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 48 boundary PLAN, criteria 105-ELIGIBILITY-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 123a0acb… pair); outgoing Step 47 writer {OUTGOING} idle/manual, no live handles; Step 47 closed N=47/r=1/n=1/3 preserved (accepted only one reproducible failure scenario — controlled callback exception caught on the managed side, native received explicit ABI sentinel -2147483647 with no success branch and no unwinding through the C ABI for this call, exactly one caller failure after native return, rooted handle freed exactly once; containment NOT generalized to other exceptions, missing-callback/acquire-denied, whole-Int sentinel collision-freedom or forced-GC cleanup; Step 40 showed one sample boundary with explicit adapter but did not establish eligibility-rule application to other inputs; #105 whole not accepted, campaign not done); eligibility rule: one minimal documented compiler-applied rule 105-S4 for the isolated synchronous Kolt prototype defining what executes natively, what is allowed only through an explicitly authorized adapter bound to the exact CLR declaration, and what is rejected at the eligibility boundary; applied to factual Kolt inputs including a semantic variant of the original sample; region marking alone must not authorize unsupported managed operations; a created output/adapter path is labelled ADAPTER_ROUTE with generated artifact and execution evidence, the operation itself not presented as native-eligible; eligible managed call only through the explicit adapter with generated stubs used in execution and native continuation receiving the expected result; unsupported managed operation without an applicable adapter explicitly rejected at the eligibility boundary (variant must reach that check, parser failure or runtime missing-callback does not substitute) with no executable native path bypassing the rule for the rejected region; no general automatic partitioner required; Context7 (/dotnet/runtime GetFunctionPointerForDelegate/GCHandle) consulted before new/changed interop API use (no new APIs beyond accepted steps 40/47 patterns), codegraph first for C# (semantic search consulted; new isolated code not in index, semantics by compiler+inspector+execution); pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, existing .NET/CPU environment recorded exactly, no provisioning/downloads/sudo; accepted #104 and Steps 26–47 artifacts preserved; no commit before acceptance, no push/PR/fetch/tracking changes/publication | .pdca/status/issue-104-105.md (§Step 48); plan-step48-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t += "\n"
t = t + row
open(STATUS, "w", encoding="utf-8").write(t)
print(f"opened step48 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
