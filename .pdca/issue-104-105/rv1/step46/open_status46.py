#!/usr/bin/env python3
"""Fresh sole writer Step 46: open N=46/r=1/n=1 against primary-attested
boundary pair sha256 dcba6395... (transition N=45->46). Preserves history."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step46-boundary.md"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA = "dcba639545a59e74708a07012ecc59479b12055de88b441afaacc1728d746882"
PLAN_SHA = "a7edc569b1622f7bda983755261225102d6baf18ba8e008e83f562434b02bbbf"
HEAD = "3d3bd3a5c9374cef69a9064e598bd59b0e039f22"
OUTGOING = "ses_d460e5d8cffelGdlR1wV4Tp6fq"
MT = "2026-12-28 05:19:35 +0500 / 05:19:38 +0500"
SIZE = 2181002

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
bad = [ln for ln in st.splitlines() if ln.strip() and ".pdca/status/issue-104-105.md" not in ln and "step46/" not in ln]
assert not bad, bad
t = open(STATUS, encoding="utf-8").read()
assert "### Step 45\n" in t and "### Step 46\n" not in t
assert "Step 45 closed N=45/r=1/n=1/3" in t

def rep(old, new, cnt=1):
    global t
    assert t.count(old) >= cnt, (t.count(old), old[:240])
    t = t.replace(old, new, cnt)

rep("credited: pending (authorized NOT opened; критерии 105-LEND-1..3 по plan-step46-boundary.md sha256 " + PLAN_SHA + ";",
    f"credited: pending (opened N=46/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding adfa6574… pair); критерии 105-LEND-1..3 по plan-step46-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step46/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step46/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 46 (authorized, NOT opened by outgoing Step 45 writer " + OUTGOING + "; boundary ACT record advances N=45→46 before fresh-executor opening;",
    f"Current step: 46 (opened N=46/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 45 writer {OUTGOING} idle/manual, no live handles; boundary ACT record advances N=45→46 before fresh-executor opening;")
rep("   Phase: DO   Cycle: 45   Plan revision: r1   Attempt: 1/3 (Step 45 opened at n=1 by fresh sole writer ses_d460e5d8cffelGdlR1wV4Tp6fq under N=45/r=1/n=1/3, manual;",
    f"   Phase: DO   Cycle: 46   Plan revision: r1   Attempt: 1/3 (Step 46 opened at n=1 by fresh sole writer {SES} under N=46/r=1/n=1/3, manual; Step 45 opened at n=1 by fresh sole writer ses_d460e5d8cffelGdlR1wV4Tp6fq under N=45/r=1/n=1/3, manual;")
assert t.count("шаг 46 authorized NOT opened;") >= 1
t = t.replace("шаг 46 authorized NOT opened;", f"шаг 46 opened N=46/r=1/n=1/3 by fresh sole writer {SES};", 1)
if "; Step 46 authorized NOT opened)" in t:
    t = t.replace("; Step 46 authorized NOT opened)", f"; Step 46 opened N=46/r=1/n=1 by fresh sole writer {SES})", 1)
section = f"""### Step 46

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=46` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=45→46 записан outgoing writer'ом шага 45 до открытия; Step 45 closed N=45/r=1/n=1/3 принят только batch-crossover измерение с сохранённым отрицательным результатом — crossover НЕ установлен ни в одном режиме и не доказан отсутствующим, различимый положительный Δ только на контрольном batch0 (+6.197 нс/batch без forced GC, +8.010 с forced GC), все ненулевые размеры неубедительны, без интерполяции; шаг 45 не переоткрывать ради различимого знака; шаг 40 подтвердил смешанную цепочку, но не заимствование буфера; #105 целиком не принят, кампания не done; Steps 1–45 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 46 — один исполняемый срез 105-S3: scoped shared lend для чтения и исключительный lend mutable для записи на месте над стабильным unmanaged buffer в изолированном смешанном прототипе из Kolt; экспериментальные контракты, не production-синтаксис владения (105-LEND-1: shared-сценарий читает исходный буфер в пределах scope не меняя его, shared-доступ не даёт права записи/mutable-доступа, свидетельство границы доступа отличает соблюдение от отсутствия видимого конфликта; 105-LEND-2: mutable-сценарий исключителен в пределах scope, сгенерированный код меняет данные на месте, владелец после завершения видит ожидаемые изменения в том же буфере, несовместимый доступ не допускается, события/идентичность storage/значения до-после отличают запись от копии или возврата результата без записи; 105-LEND-3/105-S4: заимствование не передаёт владение и не сохраняет доступ после scope, после последнего использования владелец может безопасно переиспользовать/освободить storage, runtime-ограничения явно отделены от недоказанных статических гарантий, проверка запрета после scope не требует доступа к освобождённой памяти); только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; containment исключений на отказных путях, полная eligibility-приёмка, static ownership, concurrent ABA и cleanup под forced GC не засчитываются; #105 не завершён` · status path: `.pdca/status/issue-104-105.md`
- goal: Deliver one executable 105-S3 slice: scoped shared lend (read-only) and exclusive lend mutable (in-place write) over a stable unmanaged buffer in the isolated mixed Kolt prototype, with access-boundary evidence, in-place write distinct from copy/return-only, and access closure after scope exit without accessing freed memory (105-LEND-1..3; вердикт принадлежит CHECK, DO его не предрешает)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 46 DO, fresh sole writer {SES}; outgoing writer шага 45 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step46-boundary.md` (sha256 {PLAN_SHA}; критерии 105-LEND-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 45 @{HEAD}, PRIMARY ATTESTATION step-46 boundary checkpoint pair (transition N=45→N=46) sha256 {BA} (uncommitted source /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md, external /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md; identical on both copies, primary-computed; cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding adfa6574… pair; git HEAD 3d3bd3a5c step 45 ACT closed, local-only, ahead 15 of origin/experiment/104-105-native-async; ls-remote = 2b7842d99 step 30 — steps 31–45 unpushed; push needs fresh user show+approve)
- criteria: `105-LEND-1`, `105-LEND-2`, `105-LEND-3` — точный текст в boundary PLAN шага 46, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 46)

.pdca/issue-104-105/rv1/plan-step46-boundary.md — полный дословный оригинал PLAN шага 46 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-LEND-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 46: N=46/r=1/n=1/3 (advance N=45→46 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step46/).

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

- .pdca/status/issue-104-105.md → открытие шага 46 (память/координаты/Checkpoint/Step 46 record/Progress log); история шагов 1–45, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 46 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 45; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 46, cycle 46, r1, attempt 1).

"""
marker = "\n## Campaign outcome\n"
assert marker in t and "### Step 46\n" not in t
t = t.replace(marker, "\n" + section + "## Campaign outcome\n", 1)
row = f"{NOW} | DO | r1 | n=1 | DO started: Step 46 opened as fresh sole writer {SES} (N=46/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 46 boundary PLAN, criteria 105-LEND-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding adfa6574… pair); outgoing Step 45 writer {OUTGOING} idle/manual, no live handles; Step 45 closed N=45/r=1/n=1/3 preserved (accepted only the batch-crossover measurement with negative result preserved — crossover NOT established in either mode and not proven absent, distinguishable positive Delta only at control batch0 (+6.197ns/batch without forced GC, +8.010 with forced GC), all non-zero sizes inconclusive, no interpolation; Step 45 not re-opened to force a distinguishable sign; Step 40 confirmed the mixed chain but not buffer borrowing; #105 whole not accepted, campaign not done); lend path: one executable 105-S3 slice — scoped shared lend for reading and exclusive lend mutable for in-place writing over a stable unmanaged buffer in the isolated mixed Kolt prototype; shared scenario generated code reads the original buffer within scope without changing it, shared access gives no write or incompatible mutable-access right with access-boundary evidence rather than mere absence of a visible conflicting access; mutable scenario access exclusive within scope, generated code changes data in place, owner after borrow completion sees expected changes in the same buffer, events/values/storage identity distinguish a real write from modifying a copy or returning a computed result without writing; lending transfers no ownership and retains no access rights after scope exit, after last use owner can safely reuse or free the storage, after-scope denial proven without accessing freed memory; proven runtime restrictions explicitly separated from unproven static guarantees; managed references crossing the ABI (if any) remain opaque rooted handles, stable unmanaged memory needs no pinning, no movable-CLR-storage or #34 GC-safety/necessity claim; no claims for failure-path exception containment, full eligibility acceptance, static ownership, concurrent ABA or cleanup under forced GC; Context7 consulted (/dotnet/runtime Marshal.AllocHGlobal/FreeHGlobal lifetime, ordinary DllImport/CallConvCdecl) before new/changed unmanaged-memory/PInvoke API use, codegraph first for C# (semantic search consulted; new isolated code not in index, semantics by compiler+inspector+execution); pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, existing .NET/CPU environment recorded exactly, no provisioning/downloads/sudo; accepted #104 and Steps 26–45 artifacts preserved; no commit before acceptance, no push/PR/fetch/tracking changes/publication | .pdca/status/issue-104-105.md (§Step 46); plan-step46-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t += "\n"
t = t + row
open(STATUS, "w", encoding="utf-8").write(t)
print(f"opened step46 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
