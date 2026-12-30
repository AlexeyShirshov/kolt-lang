#!/usr/bin/env python3
"""Fresh sole writer Step 53: open N=53/r=1/n=1 against primary-attested
boundary pair sha256 18639d19... (transition N=52->53). Preserves history."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step53-boundary.md"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA = "18639d19320d3dc8191af7e2194592f8431f56536a06845b67f90a396ea9b233"
PLAN_SHA = "237bb7dd0d71b9dd646ec34274aa1aba5c2617d5d2ab46f517c48f6bc9550698"
HEAD = "1b1ce0c765e951dd3af8ae78e82e29e76efbcece"
OUTGOING = "ses_d45af9554fferSYfsYNFVkWvcI"
MT = "2026-12-28 06:55:57 +0500 / 06:55:57 +0500"
SIZE = 2497088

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
bad = [ln for ln in st.splitlines() if ln.strip() and ".pdca/status/issue-104-105.md" not in ln and "step53/" not in ln]
assert not bad, bad
t = open(STATUS, encoding="utf-8").read()
assert "### Step 52\n" in t and "### Step 53\n" not in t
assert "Step 52 closed N=52/r=1/n=1/3" in t
assert "advances N=52" in t or "N=52→53" in t

def rep(old, new, cnt=1):
    global t
    assert t.count(old) >= cnt, (t.count(old), old[:240])
    t = t.replace(old, new, cnt)

rep("credited: pending (authorized NOT opened; критерии 105-LEND-OUTCOME-1..3 по plan-step53-boundary.md sha256 " + PLAN_SHA + ";",
    f"credited: pending (opened N=53/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 4a6a988e… pair); критерии 105-LEND-OUTCOME-1..3 по plan-step53-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step53/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step53/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 53 (authorized, NOT opened by outgoing Step 52 writer " + OUTGOING + ";",
    f"Current step: 53 (opened N=53/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 52 writer {OUTGOING} idle/manual, no live handles;")
rep("   Phase: DO   Cycle: 52   Plan revision: r1   Attempt: 1/3 (Step 52 opened at n=1 by fresh sole writer ses_d45af9554fferSYfsYNFVkWvcI under N=52/r=1/n=1/3, manual;",
    f"   Phase: DO   Cycle: 53   Plan revision: r1   Attempt: 1/3 (Step 53 opened at n=1 by fresh sole writer {SES} under N=53/r=1/n=1/3, manual; Step 52 opened at n=1 by fresh sole writer ses_d45af9554fferSYfsYNFVkWvcI under N=52/r=1/n=1/3, manual;")
assert t.count("шаг 53 authorized NOT opened;") == 1
t = t.replace("шаг 53 authorized NOT opened;", f"шаг 53 opened N=53/r=1/n=1/3 by fresh sole writer {SES};", 1)
section = f"""### Step 53

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=53` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=52→53 записан outgoing writer'ом шага 52 до открытия; Step 52 closed N=52/r=1/n=1/3 принят только двухканальный исход синхронного mixed call — outcome отдельным каналом от Int payload на обеих границах, успешные -2147483647/-2147483648 как данные, fault/missing отказы на том же протоколе без unwinding через C ABI и exactly-once cleanup; раздельные каналы приняты для синхронного callback и итогового возврата, НЕ для lend или async; шаги 50–51 исполнили обе ветви acquire-denied обычных lend callers, но успешный -21 не показали; #105 целиком не принят, кампания не done; Steps 1–52 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 53 — один однозначный контракт возврата для обычных сгенерированных из Kolt sharedCaller и mutableCaller: отказ acquire различим от успешного Int, даже если успешное вычисление даёт -21 (105-LEND-OUTCOME-1: для обоих callers решение success или acquire-denied не зависит от численного значения успешного Int, значение -21 не исключается из допустимых данных; 105-LEND-OUTCOME-2: при действительном shared или mutable borrow соответствующий kernel выполняется и доставляет вычисленный -21 как успех, в контрольных запусках с несовместимым заимствованием те же обычные callers доставляют acquire-denied до входа в kernel; 105-LEND-OUTCOME-3: успешные вызовы сохраняют scoped-доступ — shared не пишет, mutable обновляет исходный буфер на месте; отказ не освобождает чужое действующее заимствование и не выдаёт новое, фактически приобретённые ресурсы освобождаются однократно); проверяется граница возврата этих callers, а не коды read/write guard -11 и -12 или async retired-token; только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; другие коды отказа lend guard, async outcome/retired-token discrimination, containment других исключений, статическое владение, concurrent ABA и cleanup под forced GC не заявляются; #105 не завершён` · status path: `.pdca/status/issue-104-105.md`
- goal: Deliver one unambiguous return contract for the ordinary generated sharedCaller and mutableCaller: acquire refusal distinguishable from a successful Int even when the successful computation yields -21, success/acquire-denied decision independent of the numeric successful Int and -21 permitted as data, valid shared/mutable borrow executing the corresponding kernel delivering a computed -21 as success in this step, incompatible borrow delivering acquire-denied before kernel entry on the same ordinary callers, scoped access preserved (shared does not write, mutable updates the original buffer in place), refusal releasing no other party's active borrow and issuing none, actually acquired resources released exactly once (105-LEND-OUTCOME-1..3; verdict belongs to CHECK, DO does not prejudge it)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 53 DO, fresh sole writer {SES}; outgoing writer шага 52 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step53-boundary.md` (sha256 {PLAN_SHA}; критерии 105-LEND-OUTCOME-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 52 @{HEAD}, PRIMARY ATTESTATION step-53 boundary checkpoint pair (transition N=52→N=53) sha256 {BA} (uncommitted source /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md, external /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md; identical on both copies, primary-computed; cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 4a6a988e… pair; git HEAD 1b1ce0c76 step 52 ACT closed, local-only, ahead 22 of origin/experiment/104-105-native-async; ls-remote = 2b7842d99 step 30 — steps 31–52 unpushed; push needs fresh user show+approve)
- criteria: `105-LEND-OUTCOME-1`, `105-LEND-OUTCOME-2`, `105-LEND-OUTCOME-3` — точный текст в boundary PLAN шага 53, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 53)

.pdca/issue-104-105/rv1/plan-step53-boundary.md — полный дословный оригинал PLAN шага 53 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-LEND-OUTCOME-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 53: N=53/r=1/n=1/3 (advance N=52→53 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate; per-step/cumulative compat vs a35bd10c… из a35bd10c базы). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step53/).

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

- .pdca/status/issue-104-105.md → открытие шага 53 (память/координаты/Checkpoint/Step 53 record/Progress log); история шагов 1–52, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 53 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 52; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 53, cycle 53, r1, attempt 1).

"""
marker = "\n## Campaign outcome\n"
assert marker in t and "### Step 53\n" not in t
t = t.replace(marker, "\n" + section + "## Campaign outcome\n", 1)
row = f"{NOW} | DO | r1 | n=1 | DO started: Step 53 opened as fresh sole writer {SES} (N=53/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 53 boundary PLAN, criteria 105-LEND-OUTCOME-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary 2026-12-28T01:55:57Z; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 4a6a988e… pair); outgoing Step 52 writer {OUTGOING} idle/manual, no live handles; Step 52 closed N=52/r=1/n=1/3 preserved (accepted only two-channel outcome boundary for the synchronous mixed call — outcome code separate from Int payload on both boundaries, successful -2147483647/-2147483648 as data, fault/missing refusals on same protocol without C-ABI unwinding; separate channels accepted for synchronous callback/final return, NOT for lend/async; steps 50-51 executed both acquire-denied branches of ordinary lend callers but did not show successful -21; #105 whole NOT accepted, campaign NOT done); scope: one unambiguous return contract for ordinary generated sharedCaller and mutableCaller — acquire refusal distinguishable from successful Int even if computation yields -21, no dependence on numeric successful Int, -21 permitted data; valid shared/mutable borrow executes corresponding kernel delivering computed -21 as success in this step; incompatible borrow ordinary callers deliver acquire-denied before kernel entry; events link access mode/acquire decision/kernel entry/outcome/payload at receiver; successful shared does not write, mutable updates original buffer in place; refusal releases no other party's active borrow and issues none, actually acquired resources released exactly once; other lend guard codes (-11/-12), async outcome/retired-token discrimination, containment of other exceptions, static ownership, concurrent ABA and forced-GC cleanup NOT claimed; Context7 (/dotnet/runtime C# out-parameter Try pattern: out assigned on all paths incl. refusal) consulted before new/changed ABI outcome/out-parameter APIs, codegraph first for C# (csharp semantic search consulted; new isolated code not indexed, semantics by compiler+inspector+IL+execution); pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, existing .NET/CPU environment recorded exactly, no provisioning/downloads/sudo; accepted #104 and Steps 26–52 artifacts preserved; no commit before acceptance, no push/PR/fetch/tracking changes/publication | .pdca/status/issue-104-105.md (§Step 53); plan-step53-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t += "\n"
t = t + row
open(STATUS, "w", encoding="utf-8").write(t)
print(f"opened step53 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
