#!/usr/bin/env python3
"""Fresh sole writer Step 52: open N=52/r=1/n=1 against primary-attested
boundary pair sha256 ab6a0655... (transition N=51->52). Preserves history."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step52-boundary.md"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA = "ab6a065526311bfe0130f5ba88750e291fa2f85017ef0bf144c0a8966b090989"
PLAN_SHA = "0ffdf0ef01c6a4faff21138e5d80516fd3d37dea02169d7855b79305063d7a16"
HEAD = "6cadaabeaa2047fdda4be02d4378d018bb59565a"
OUTGOING = "ses_d45ba1043ffeUmHqVeEy7Cvsip"
MT = "2026-12-28 06:42:14 +0500 / 06:42:17 +0500"
SIZE = 2448734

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
bad = [ln for ln in st.splitlines() if ln.strip() and ".pdca/status/issue-104-105.md" not in ln and "step52/" not in ln]
assert not bad, bad
t = open(STATUS, encoding="utf-8").read()
assert "### Step 51\n" in t and "### Step 52\n" not in t
assert "Step 51 closed N=51/r=1/n=1/3" in t
assert "advances N=51→52" in t or "advance N=51" in t or "N=51->N=52" in t or "N=51→52" in t

def rep(old, new, cnt=1):
    global t
    assert t.count(old) >= cnt, (t.count(old), old[:240])
    t = t.replace(old, new, cnt)

rep("credited: pending (authorized NOT opened; критерии 105-ABI-OUTCOME-1..3 по plan-step52-boundary.md sha256 " + PLAN_SHA + ";",
    f"credited: pending (opened N=52/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding dfdc7cbe… pair); критерии 105-ABI-OUTCOME-1..3 по plan-step52-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step52/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step52/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 52 (authorized, NOT opened by outgoing Step 51 writer " + OUTGOING + ";",
    f"Current step: 52 (opened N=52/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 51 writer {OUTGOING} idle/manual, no live handles;")
rep("   Phase: DO   Cycle: 51   Plan revision: r1   Attempt: 1/3 (Step 51 opened at n=1 by fresh sole writer ses_d45ba1043ffeUmHqVeEy7Cvsip under N=51/r=1/n=1/3, manual;",
    f"   Phase: DO   Cycle: 52   Plan revision: r1   Attempt: 1/3 (Step 52 opened at n=1 by fresh sole writer {SES} under N=52/r=1/n=1/3, manual; Step 51 opened at n=1 by fresh sole writer ses_d45ba1043ffeUmHqVeEy7Cvsip under N=51/r=1/n=1/3, manual;")
assert t.count("шаг 52 authorized NOT opened;") == 1
t = t.replace("шаг 52 authorized NOT opened;", f"шаг 52 opened N=52/r=1/n=1/3 by fresh sole writer {SES};", 1)
section = f"""### Step 52

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=52` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=51→52 записан outgoing writer'ом шага 51 до открытия; Step 51 closed N=51/r=1/n=1/3 принят только обратный конфликт — отказ обычного sharedCaller при действующем mutable borrow с -21 без запуска sharedRead; глобальная уникальность -21 не доказана, шаги 47/49 не доказали, что числовые sentinel не совпадут с успешным Int; #105 целиком не принят, кампания не done; Steps 1–51 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 52 — одна однозначная граница результатов для смешанного синхронного вызова из Kolt: успех с произвольной полезной нагрузкой Int различим от callback-fault и missing-callback независимо от численного значения успешного Int (105-ABI-OUTCOME-1: на обеих проверяемых границах success, callback-fault и missing-callback различаются независимо от численного значения успешного Int, прежние sentinel нельзя исключать из допустимых успешных результатов; 105-ABI-OUTCOME-2: в реальных запусках Kolt-прототипа успешные -2147483647 и -2147483648 проходят как данные и при возврате из managed callback в native, и при итоговой доставке из native в managed caller, разные контрольные вызовы допустимы; 105-ABI-OUTCOME-3: на том же протоколе контролируемый InvalidOperationException и отсутствие зарегистрированного callback дают два соответствующих отказа, не успешный Int, без managed unwinding через C ABI, фактически приобретённые ресурсы освобождаются однократно); область — reverse callback и итоговый возврат из native-региона в managed caller, ABI отказа lend с -21 в этот срез не входит; только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; -21 в lend ABI, другие типы исключений, async retired-token paths, concurrent ABA и cleanup под forced GC не заявляются; #105 не завершён` · status path: `.pdca/status/issue-104-105.md`
- goal: Deliver one unambiguous outcome boundary for the mixed synchronous Kolt call: success with an arbitrary Int payload distinguishable from callback-fault and missing-callback independently of the successful numeric value, with executed InvalidOperationException and unregistered-callback controls refusing (not succeeding) on the same protocol, no managed unwinding through the C ABI, acquired resources released exactly once, and successful -2147483647/-2147483648 passing as data on both the callback->native and native->caller boundaries (105-ABI-OUTCOME-1..3; verdict belongs to CHECK, DO does not prejudge it)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 52 DO, fresh sole writer {SES}; outgoing writer шага 51 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step52-boundary.md` (sha256 {PLAN_SHA}; критерии 105-ABI-OUTCOME-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 51 @{HEAD}, PRIMARY ATTESTATION step-52 boundary checkpoint pair (transition N=51→N=52) sha256 {BA} (uncommitted source /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md, external /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md; identical on both copies, primary-computed; cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding dfdc7cbe… pair; git HEAD 6cadaabea step 51 ACT closed, local-only, ahead 21 of origin/experiment/104-105-native-async; ls-remote = 2b7842d99 step 30 — steps 31–51 unpushed; push needs fresh user show+approve)
- criteria: `105-ABI-OUTCOME-1`, `105-ABI-OUTCOME-2`, `105-ABI-OUTCOME-3` — точный текст в boundary PLAN шага 52, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 52)

.pdca/issue-104-105/rv1/plan-step52-boundary.md — полный дословный оригинал PLAN шага 52 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-ABI-OUTCOME-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 52: N=52/r=1/n=1/3 (advance N=51→52 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate; per-step/cumulative compat vs a35bd10c… из a35bd10c базы). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step52/).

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

- .pdca/status/issue-104-105.md → открытие шага 52 (память/координаты/Checkpoint/Step 52 record/Progress log); история шагов 1–51, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 52 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 51; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 52, cycle 52, r1, attempt 1).

"""
marker = "\n## Campaign outcome\n"
assert marker in t and "### Step 52\n" not in t
t = t.replace(marker, "\n" + section + "## Campaign outcome\n", 1)
row = f"{NOW} | DO | r1 | n=1 | DO started: Step 52 opened as fresh sole writer {SES} (N=52/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 52 boundary PLAN, criteria 105-ABI-OUTCOME-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary 2026-12-28T01:42:14Z; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding dfdc7cbe… pair); outgoing Step 51 writer {OUTGOING} idle/manual, no live handles; Step 51 closed N=51/r=1/n=1/3 preserved (accepted only reverse conflict — ordinary generated sharedCaller refused with -21 under a held mutable borrow executing its own refusal branch, no sharedRead launch, no buffer read/change by the denied caller, refusal does not close the mutable scope, same caller successfully reads expected data after lawful closure; whole-Int -21 uniqueness NOT established, Steps 47/49 callback-fault/missing-callback did not prove sentinel non-coincidence with a successful Int; #105 whole not accepted, campaign not done); scope: one unambiguous outcome boundary for the mixed synchronous Kolt call — success with an arbitrary Int payload distinguishable from callback-fault and missing-callback independently of the successful numeric value, former sentinels not excluded from permitted successful results; reverse callback and final native->managed return only, lend -21 ABI not redefined in this slice; on the same outcome protocol a controlled InvalidOperationException and an unregistered-callback control must produce the two corresponding refusals rather than a successful Int, no managed unwinding through the C ABI, actually acquired resources released exactly once; successful -2147483647 and -2147483648 must pass as data in real Kolt-prototype runs both callback->native and native->managed (different controls allowed); lend -21 discrimination, other exception types, async retired-token paths, concurrent ABA and forced-GC cleanup NOT claimed; Context7 (/dotnet/runtime reverse P/Invoke, GetFunctionPointerForDelegate, out-parameter blittable delegate) consulted before new/changed ABI outcome/out-parameter APIs, codegraph first for C# (semantic search consulted; new isolated code not in index, semantics by compiler+inspector+IL+execution); pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, existing .NET/CPU environment recorded exactly, no provisioning/downloads/sudo; accepted #104 and Steps 26–51 artifacts preserved; no commit before acceptance, no push/PR/fetch/tracking changes/publication | .pdca/status/issue-104-105.md (§Step 52); plan-step52-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t += "\n"
t = t + row
open(STATUS, "w", encoding="utf-8").write(t)
print(f"opened step52 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
