#!/usr/bin/env python3
"""Fresh sole writer Step 47: open N=47/r=1/n=1 against primary-attested
boundary pair sha256 28005ad8... (transition N=46->47). Preserves history."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step47-boundary.md"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA = "28005ad822fe3925327ce912b0ad3b36a962e47970d9ac674e31be524dc3df4a"
PLAN_SHA = "8fe82f79160588d1ee53143101939c9eb082ac0cdebe20e47a12836d4bbd2fa4"
HEAD = "00642baf0b5dedd0f98350fd99bdc1575273cd77"
OUTGOING = "ses_d45fb3529ffeSalawUMRsYliVU"
MT = "2026-12-28 05:33:55 +0500 / 05:33:58 +0500"
SIZE = 2225365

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
bad = [ln for ln in st.splitlines() if ln.strip() and ".pdca/status/issue-104-105.md" not in ln and "step47/" not in ln]
assert not bad, bad
t = open(STATUS, encoding="utf-8").read()
assert "### Step 46\n" in t and "### Step 47\n" not in t
assert "Step 46 closed N=46/r=1/n=1/3" in t

def rep(old, new, cnt=1):
    global t
    assert t.count(old) >= cnt, (t.count(old), old[:240])
    t = t.replace(old, new, cnt)

rep("credited: pending (authorized NOT opened; критерии 105-SYNC-FAULT-1..3 по plan-step47-boundary.md sha256 " + PLAN_SHA + ";",
    f"credited: pending (opened N=47/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 2a61af33… pair); критерии 105-SYNC-FAULT-1..3 по plan-step47-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step47/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step47/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 47 (authorized, NOT opened by outgoing Step 46 writer " + OUTGOING + "; boundary ACT record advances N=46→47 before fresh-executor opening;",
    f"Current step: 47 (opened N=47/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 46 writer {OUTGOING} idle/manual, no live handles; boundary ACT record advances N=46→47 before fresh-executor opening;")
rep("   Phase: DO   Cycle: 46   Plan revision: r1   Attempt: 1/3 (Step 46 opened at n=1 by fresh sole writer ses_d45fb3529ffeSalawUMRsYliVU under N=46/r=1/n=1/3, manual;",
    f"   Phase: DO   Cycle: 47   Plan revision: r1   Attempt: 1/3 (Step 47 opened at n=1 by fresh sole writer {SES} under N=47/r=1/n=1/3, manual; Step 46 opened at n=1 by fresh sole writer ses_d45fb3529ffeSalawUMRsYliVU under N=46/r=1/n=1/3, manual;")
assert t.count("шаг 47 authorized NOT opened;") >= 1
t = t.replace("шаг 47 authorized NOT opened;", f"шаг 47 opened N=47/r=1/n=1/3 by fresh sole writer {SES};", 1)
if "; Step 47 authorized NOT opened)" in t:
    t = t.replace("; Step 47 authorized NOT opened)", f"; Step 47 opened N=47/r=1/n=1 by fresh sole writer {SES})", 1)
section = f"""### Step 47

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=47` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=46→47 записан outgoing writer'ом шага 46 до открытия; Step 46 closed N=46/r=1/n=1/3 принят только исполняемый срез 105-S3 lend/lend mutable над стабильным unmanaged-буфером; runtime-контракты lend приняты, containment исключений НЕ установлен; шаг 40 подтвердил успешную синхронную цепочку с reverse P/Invoke; статические deny-пробы и ветка missing-callback не доказывают обработку исключения в реально вызванном callback; #105 целиком не принят, кампания не done; Steps 1–46 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 47 — один воспроизводимый отказный путь смешанного синхронного прототипа из Kolt: сгенерированный native-регион вызывает зарегистрированный managed callback через reverse P/Invoke, тело callback действительно выбрасывает контролируемое исключение, сгенерированная связка возвращает явный исход ошибки ABI без unwinding через C ABI (105-SYNC-FAULT-1: фактический образец через generated managed caller и native-регион к callback, исключение связано исходником + generated IL/LLVM IR + событиями одного вызова; missing-callback/acquire-отказ/подставленный хостом код не засчитываются; 105-SYNC-FAULT-2: исключение перехвачено на managed-стороне, native получает предусмотренное ABI-представление ошибки, не выполняет успешную ветвь, исходный managed caller получает ровно один различимый отказ после возврата из native, без unwinding через C ABI и без crash; 105-SYNC-FAULT-3: ресурсы вызова действительны до последнего использования и освобождаются однократно, при scoped lend/opaque rooted handle отказ не оставляет живое заимствование/неосвобождённый handle, наблюдаемо до выхода); только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; принятый успешный путь и runtime-поведение lend сохраняются; containment для всех исключений, missing-callback/acquire-denied пути, полная eligibility-приёмка, static ownership, concurrent ABA и cleanup под forced GC не засчитываются; #105 не завершён` · status path: `.pdca/status/issue-104-105.md`
- goal: Deliver one reproducible failure path of the mixed synchronous Kolt prototype: the Kolt-generated native region calls a registered managed callback through reverse P/Invoke, the callback body actually throws a controlled exception, and the generated linkage returns an explicit ABI error outcome without managed unwinding through the C ABI, with exactly-once cleanup (105-SYNC-FAULT-1..3; вердикт принадлежит CHECK, DO его не предрешает)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 47 DO, fresh sole writer {SES}; outgoing writer шага 46 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step47-boundary.md` (sha256 {PLAN_SHA}; критерии 105-SYNC-FAULT-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 46 @{HEAD}, PRIMARY ATTESTATION step-47 boundary checkpoint pair (transition N=46→N=47) sha256 {BA} (uncommitted source /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md, external /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md; identical on both copies, primary-computed; cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 2a61af33… pair; git HEAD 00642baf0 step 46 ACT closed, local-only, ahead 16 of origin/experiment/104-105-native-async; ls-remote = 2b7842d99 step 30 — steps 31–46 unpushed; push needs fresh user show+approve)
- criteria: `105-SYNC-FAULT-1`, `105-SYNC-FAULT-2`, `105-SYNC-FAULT-3` — точный текст в boundary PLAN шага 47, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 47)

.pdca/issue-104-105/rv1/plan-step47-boundary.md — полный дословный оригинал PLAN шага 47 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-SYNC-FAULT-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 47: N=47/r=1/n=1/3 (advance N=46→47 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step47/).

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

- .pdca/status/issue-104-105.md → открытие шага 47 (память/координаты/Checkpoint/Step 47 record/Progress log); история шагов 1–46, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 47 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 46; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 47, cycle 47, r1, attempt 1).

"""
marker = "\n## Campaign outcome\n"
assert marker in t and "### Step 47\n" not in t
t = t.replace(marker, "\n" + section + "## Campaign outcome\n", 1)
row = f"{NOW} | DO | r1 | n=1 | DO started: Step 47 opened as fresh sole writer {SES} (N=47/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 47 boundary PLAN, criteria 105-SYNC-FAULT-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 2a61af33… pair); outgoing Step 46 writer {OUTGOING} idle/manual, no live handles; Step 46 closed N=46/r=1/n=1/3 preserved (accepted only the executable 105-S3 lend slice — shared access reads without writing, mutable access changes the same buffer in place, stale token rejected after scope closure before owner release; runtime lend contracts accepted, failure-path exception containment NOT established; Step 40 confirmed the successful mixed synchronous chain with reverse P/Invoke; static deny probes and the missing-callback branch do not prove exception handling in an actually invoked callback; #105 whole not accepted, campaign not done); fault path: one reproducible failure path of the mixed synchronous prototype — Kolt-generated native region calls a registered managed callback through reverse P/Invoke, the callback body actually throws a controlled exception, and the generated linkage returns an explicit ABI error outcome without managed unwinding through the C ABI; exception caught on the managed side, native receives the designed ABI error representation and does not execute the success branch, the original managed caller receives exactly one distinguishable failure after native returns, no process crash; resources acquired for the call remain valid through last use and are released exactly once, with no live borrow or unreleased rooted handle after failure observed before process exit; accepted successful path and runtime lend behavior preserved; no claims for containment of all exceptions, missing-callback or acquire-denied paths, full eligibility acceptance, static ownership, concurrent ABA or cleanup under forced GC; Context7 consulted (/dotnet/runtime Marshal.GetFunctionPointerForDelegate/GCHandle.Alloc/Free/KeepAlive reverse P/Invoke) before new/changed reverse-P/Invoke or exception-boundary API use, codegraph first for C# (semantic search consulted; new isolated code not in index, semantics by compiler+inspector+execution); pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, existing .NET/CPU environment recorded exactly, no provisioning/downloads/sudo; accepted #104 and Steps 26–46 artifacts preserved; no commit before acceptance, no push/PR/fetch/tracking changes/publication | .pdca/status/issue-104-105.md (§Step 47); plan-step47-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t += "\n"
t = t + row
open(STATUS, "w", encoding="utf-8").write(t)
print(f"opened step47 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
