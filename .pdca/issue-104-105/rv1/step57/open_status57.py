#!/usr/bin/env python3
"""Fresh sole writer Step 57: open N=57/r=1/n=1 against primary-attested
boundary pair sha256 d2a472dd... (transition N=56->57). Preserves history."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step57-boundary.md"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA = "d2a472dd4fa001e038a6631ed7bc0798fdf5940cea4aad77751d44c7e3ae15ea"
PLAN_SHA = "b1e3d33bfe5a8a57a6fe60469799d9d2a34ab7a06c17bb3aa9981766b95daddf"
HEAD = "19d408acc6d628d0db354660b4fe0c69cb4f0bb3"
OUTGOING = "ses_d457770efffe65G7l0dtSXEpGx"
MT = "2026-12-28 07:56:53 +0500 / 07:56:53 +0500"
SIZE = 2704526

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
bad = [ln for ln in st.splitlines() if ln.strip() and ".pdca/status/issue-104-105.md" not in ln and "step57/" not in ln]
assert not bad, bad
t = open(STATUS, encoding="utf-8").read()
assert "### Step 56\n" in t and "### Step 57\n" not in t
assert "Step 56 closed N=56/r=1/n=1/3" in t
assert "advances N=56" in t or "N=56→57" in t

def rep(old, new, cnt=1):
    global t
    assert t.count(old) >= cnt, (t.count(old), old[:240])
    t = t.replace(old, new, cnt)

rep("credited: pending (authorized NOT opened; критерии 105-CALLBACK-OTHER-FAULT-1..3 по plan-step57-boundary.md sha256 " + PLAN_SHA + ";",
    f"credited: pending (opened N=57/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 2d2bebba… pair); критерии 105-CALLBACK-OTHER-FAULT-1..3 по plan-step57-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step57/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step57/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 57 (authorized, NOT opened by outgoing Step 56 writer " + OUTGOING + ";",
    f"Current step: 57 (opened N=57/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 56 writer {OUTGOING} idle/manual, no live handles;")
rep("   Phase: DO   Cycle: 56   Plan revision: r1   Attempt: 1/3 (Step 56 opened at n=1 by fresh sole writer ses_d457770efffe65G7l0dtSXEpGx under N=56/r=1/n=1/3, manual;",
    f"   Phase: DO   Cycle: 57   Plan revision: r1   Attempt: 1/3 (Step 57 opened at n=1 by fresh sole writer {SES} under N=57/r=1/n=1/3, manual; Step 56 opened at n=1 by fresh sole writer ses_d457770efffe65G7l0dtSXEpGx under N=56/r=1/n=1/3, manual;")
assert t.count("шаг 57 authorized NOT opened;") == 1
t = t.replace("шаг 57 authorized NOT opened;", f"шаг 57 opened N=57/r=1/n=1/3 by fresh sole writer {SES};", 1)
section = f"""### Step 57

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=57` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=56→57 записан outgoing writer'ом шага 56 до открытия; Step 56 closed N=56/r=1/n=1/3 принят только как доставка обоих крайних payload в before и inline — все четыре сочетания как успешные данные outcome=0 после подтверждённого yield с ровно одним claim/resume, deferred до ack в ранних порядках, retired outcome=2 через generation resolution, after/fast/obtain сохранены, fault/cancel не перезапускались и не засчитаны как новое свидетельство; миграция A→B в before/inline НЕ принята, доказательство обязательной миграции остаётся за шагом 29; синхронный reverse callback пока проверен на отказ только с InvalidOperationException; #105 целиком не принят, кампания не done; Steps 1–56 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 57 — один воспроизводимый отказный вход в смешанной синхронной цепочке из Kolt: сгенерированный native-регион действительно входит в зарегистрированный managed callback через reverse P/Invoke, тело fixture выбрасывает обычное прикладное исключение за пределами типа InvalidOperationException, проверенного на шаге 47; сгенерированный adapter удерживает исключение на managed-стороне C ABI и передаёт различимый исход fault через действующий раздельный канал исхода и данных до возврата через C ABI; native обрабатывает именно отказ, не успешный Int, а managed caller получает один исход ошибки после нативного возврата, без unwinding через ABI или аварийного выхода процесса; трасса связывает выброшенное исключение, результат адаптера, обработку в native и исход у caller для одного вызова, артефакты показывают правило containment и его область действия; фактически приобретённые ресурсы действуют до последнего использования и освобождаются однократно, managed references на границе — непрозрачные rooted handles, успешный путь сохраняется; шаг проверяет ещё один реальный отказ в синхронном callback, а не все исключения CLR или async отказные пути; concurrent ABA, cleanup при перекрытии с forced GC и статические гарантии владения не заявляются; только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; #105 не завершён` · status path: `.pdca/status/issue-104-105.md`
- goal: Deliver one reproducible failure entry in the mixed synchronous Kolt chain: the generated native region actually enters a registered managed callback through reverse P/Invoke, the fixture body throws an ordinary application exception outside the InvalidOperationException type checked in Step 47, and the adapter contains it on the managed side of the C ABI while passing a distinguishable fault outcome through the existing separate outcome/data channel before returning through the C ABI; native handles the refusal rather than a successful Int and the managed caller receives exactly one error outcome after native return, with no unwinding through the ABI or process crash; the trace links thrown exception, adapter result, native handling and caller outcome for the same call and artifacts show the containment rule and its scope; actually acquired resources remain valid through last use and are released exactly once; managed references needed at the boundary are opaque rooted handles; preserve the successful path; one more real failure in a synchronous callback, not all CLR exceptions or async failure paths; do not claim concurrent ABA, cleanup under forced-GC overlap, or static ownership guarantees (105-CALLBACK-OTHER-FAULT-1..3; verdict belongs to CHECK, DO does not prejudge it)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 57 DO, fresh sole writer {SES}; outgoing writer шага 56 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step57-boundary.md` (sha256 {PLAN_SHA}; критерии 105-CALLBACK-OTHER-FAULT-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 56 @{HEAD}, PRIMARY ATTESTATION step-57 boundary checkpoint pair (transition N=56→N=57) sha256 {BA} (uncommitted source /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md, external /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md; identical on both copies, primary-computed; cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 2d2bebba… pair; git HEAD 19d408acc step 56 ACT closed, local-only, ahead 26 of origin/experiment/104-105-native-async; ls-remote = 2b7842d99 step 30 — steps 31–56 unpushed; push needs fresh user show+approve)
- criteria: `105-CALLBACK-OTHER-FAULT-1`, `105-CALLBACK-OTHER-FAULT-2`, `105-CALLBACK-OTHER-FAULT-3` — точный текст в boundary PLAN шага 57, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 57)

.pdca/issue-104-105/rv1/plan-step57-boundary.md — полный дословный оригинал PLAN шага 57 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-CALLBACK-OTHER-FAULT-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 57: N=57/r=1/n=1/3 (advance N=56→57 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate; per-step/cumulative compat vs a35bd10c… из a35bd10c базы). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step57/).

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

- .pdca/status/issue-104-105.md → открытие шага 57 (память/координаты/Checkpoint/Step 57 record/Progress log); история шагов 1–56, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 57 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 56; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 57, cycle 57, r1, attempt 1).

"""
marker = "\n## Campaign outcome\n"
assert marker in t and "### Step 57\n" not in t
t = t.replace(marker, "\n" + section + "## Campaign outcome\n", 1)
row = f"{NOW} | DO | r1 | n=1 | DO started: Step 57 opened as fresh sole writer {SES} (N=57/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 57 boundary PLAN, criteria 105-CALLBACK-OTHER-FAULT-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary 2026-12-28T02:56:53Z; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 2d2bebba… pair); outgoing Step 56 writer {OUTGOING} idle/manual, no live handles; Step 56 closed N=56/r=1/n=1/3 preserved (accepted delivery of both extreme payloads in before/inline as successful data outcome=0 after confirmed yield with exactly one claim/resume, deferred before ack, retired outcome=2, after/fast/obtain preserved, fault/cancel not rerun and not credited; A->B migration in before/inline NOT accepted, mandatory migration proof remains step 29, synchronous reverse callback so far checked for refusal only with InvalidOperationException; #105 whole NOT accepted, campaign NOT done); scope: one reproducible failure entry in the mixed synchronous Kolt chain — generated native region actually enters a registered managed callback through reverse P/Invoke, fixture body throws an ordinary application exception outside the InvalidOperationException type checked in Step 47, generated adapter contains it on the managed side of the C ABI and passes a distinguishable fault outcome through the existing separate outcome/data channel before returning through the C ABI, native handles the refusal rather than a successful Int, managed caller receives exactly one error outcome after native return with no unwinding through the ABI or process crash, trace links thrown exception/adapter result/native handling/caller outcome for the same call, artifacts show containment rule and scope, actually acquired resources valid through last use and released exactly once, opaque rooted handles at the boundary, successful path preserved; one more real failure in a synchronous callback, not all CLR exceptions or async failure paths; concurrent ABA/forced-GC cleanup/static ownership NOT claimed; Context7 (/dotnet/runtime reverse P/Invoke GetFunctionPointerForDelegate exception containment + GCHandle rooting) consulted before changed reverse-P/Invoke/exception-boundary APIs, codegraph first for C# (semantic search consulted; new isolated code not indexed, semantics by compiler+inspector+IR+execution); pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, existing .NET/CPU environment recorded exactly, no provisioning/downloads/sudo; accepted #104 and Steps 26–56 artifacts preserved; no commit before acceptance, no push/PR/fetch/tracking changes/publication | .pdca/status/issue-104-105.md (§Step 57); plan-step57-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t += "\n"
t = t + row
open(STATUS, "w", encoding="utf-8").write(t)
print(f"opened step57 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
