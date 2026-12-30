#!/usr/bin/env python3
"""Fresh sole writer Step 58: open N=58/r=1/n=1 against primary-attested
boundary pair sha256 6ac48acf... (transition N=57->58). Preserves history."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
EXT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step58-boundary.md"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA = "6ac48acf17419dc5b70e1949ff83c57a829f416d7a0c14a6fa87c0b6ef7be1bd"
PLAN_SHA = "3e65ddd4eb54d0fa6bd20fb4cff1a9f4b0811b44e8e124e2f4f02be0d23ee281"
HEAD = "6fe6470f5170045f29fd5507e88dc31d06967f9d"
OUTGOING = "ses_d456b4cb1ffeCA8gxTnjeAlwNP"
MT = "2026-12-28 08:08:48 +0500 / 08:08:52 +0500"
SIZE = 2753493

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
bad = [ln for ln in st.splitlines() if ln.strip() and ".pdca/status/issue-104-105.md" not in ln and "step58/" not in ln]
assert not bad, bad
t = open(STATUS, encoding="utf-8").read()
assert "### Step 57\n" in t and "### Step 58\n" not in t
assert "Step 57 closed N=57/r=1/n=1/3" in t
assert "advances N=57→58" in t or "N=57→58" in t

def rep(old, new, cnt=1):
    global t
    assert t.count(old) >= cnt, (t.count(old), old[:240])
    t = t.replace(old, new, cnt)

rep("credited: pending (authorized NOT opened; критерии 105-SYNC-CONTAIN-1..3 по plan-step58-boundary.md sha256 " + PLAN_SHA + ";",
    f"credited: pending (opened N=58/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 7ad7ae99… pair); критерии 105-SYNC-CONTAIN-1..3 по plan-step58-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step58/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step58/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 58 (authorized, NOT opened by outgoing Step 57 writer " + OUTGOING + ";",
    f"Current step: 58 (opened N=58/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 57 writer {OUTGOING} idle/manual, no live handles;")
rep("   Phase: DO   Cycle: 57   Plan revision: r1   Attempt: 1/3 (Step 57 opened at n=1 by fresh sole writer ses_d456b4cb1ffeCA8gxTnjeAlwNP under N=57/r=1/n=1/3, manual;",
    f"   Phase: DO   Cycle: 58   Plan revision: r1   Attempt: 1/3 (Step 58 opened at n=1 by fresh sole writer {SES} under N=58/r=1/n=1/3, manual; Step 57 opened at n=1 by fresh sole writer ses_d456b4cb1ffeCA8gxTnjeAlwNP under N=57/r=1/n=1/3, manual;")
assert t.count("шаг 58 authorized NOT opened;") == 1
t = t.replace("шаг 58 authorized NOT opened;", f"шаг 58 opened N=58/r=1/n=1/3 by fresh sole writer {SES};", 1)
section = f"""### Step 58

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=58` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=57→58 записан outgoing writer'ом шага 57 до открытия; Step 57 closed N=57/r=1/n=1/3 принят только как containment одного другого исключения — seed 29 FormatException с узким generated catch, InvalidOperationException на шагах 47/57 упражнялся в разных вариантах с узкими обработчиками, что не является свидетельством единой защищённой границы; приёмка A→B остаётся за сценарием шага 29 после подтверждённого yield, порядки и payload шага 56 не расширяют её на before или inline; #105 целиком не принят, кампания не done; Steps 1–57 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 58 — один сгенерированный синхронный reverse-P/Invoke adapter, преобразующий обычные перехватываемые managed-исключения из тела поддерживаемого callback в fault до возврата через C ABI; общая обработка на этой границе, а не ещё одна сборка с заменённым типом catch; на одной сборке смешанного прототипа из фактического Kolt-исходника реально исполняются оба отказа InvalidOperationException и FormatException из зарегистрированного managed callback, в обоих случаях вызов приходит из сгенерированного native-региона; для обычных перехватываемых исключений, вышедших из тела поддерживаемого callback, правило преобразования в fault не зависит от совпадения с двумя именами fixture-типов; в проверенных запусках native получает отдельный исход ошибки, не Int payload, managed caller получает один отказ после штатного native return; нет managed unwinding через ABI или успешного результата на отказном пути; ресурсы, приобретённые в каждом проверенном вызове, действительны до последнего использования и освобождаются однократно, успешный вызов и разделение исхода и payload сохранены; область — тело поддерживаемого синхронного callback, не фатальные отказы процесса, другие ABI-пути или общий CLR exception lowering; новые async отказы, конкурентное освобождение, ABA, forced-GC cleanup и статическое владение не заявляются; только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; #105 не завершён` · status path: `.pdca/status/issue-104-105.md`
- goal: Deliver one generated synchronous reverse-P/Invoke adapter that converts ordinary catchable managed exceptions from the body of the supported callback into fault before returning through the C ABI; common handling at this boundary is required, not another build with a replaced catch type. On one build of the mixed prototype from actual Kolt source, actually execute both InvalidOperationException and FormatException from the registered managed callback in both cases with the call arriving from the generated native region. Source, generated IL/LLVM IR/stubs and runtime events must link entry into the real callback, thrown type and the same adapter; two specialized builds or a host-substituted status do not count. For ordinary catchable exceptions leaving the supported callback body, the conversion rule to fault must not depend on matching the two fixture type names. In checked runs native receives a separate error outcome, not an Int payload; the managed caller receives exactly one refusal after normal native return. There must be no managed unwinding through the ABI and no successful result on the failure path. Resources acquired in each checked call remain valid through last use and are released exactly once; preserve the successful call and outcome/payload separation. Scope is the body of the supported synchronous callback, not fatal process failures, other ABI paths, or general CLR exception lowering. Do not claim new async failures, concurrent release, ABA, cleanup under forced GC, or static ownership guarantees (105-SYNC-CONTAIN-1..3; verdict belongs to CHECK, DO does not prejudge it)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 58 DO, fresh sole writer {SES}; outgoing writer шага 57 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step58-boundary.md` (sha256 {PLAN_SHA}; критерии 105-SYNC-CONTAIN-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 57 @{HEAD}, PRIMARY ATTESTATION step-58 boundary checkpoint pair (transition N=57→N=58) sha256 {BA} (uncommitted source /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md, external /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md; identical on both copies, primary-computed; cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 7ad7ae99… pair; git HEAD 6fe6470f5 step 57 ACT closed, local-only, ahead 27 of origin/experiment/104-105-native-async; ls-remote = 2b7842d99 step 30 — steps 31–57 unpushed; push needs fresh user show+approve)
- criteria: `105-SYNC-CONTAIN-1`, `105-SYNC-CONTAIN-2`, `105-SYNC-CONTAIN-3` — точный текст в boundary PLAN шага 58, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 58)

.pdca/issue-104-105/rv1/plan-step58-boundary.md — полный дословный оригинал PLAN шага 58 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-SYNC-CONTAIN-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 58: N=58/r=1/n=1/3 (advance N=57→58 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate; per-step/cumulative compat vs a35bd10c… из a35bd10c базы). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step58/).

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

- .pdca/status/issue-104-105.md → открытие шага 58 (память/координаты/Checkpoint/Step 58 record/Progress log); история шагов 1–57, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 58 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 57; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 58, cycle 58, r1, attempt 1).

"""
marker = "\n## Campaign outcome\n"
assert marker in t and "### Step 58\n" not in t
t = t.replace(marker, "\n" + section + "## Campaign outcome\n", 1)
row = f"{NOW} | DO | r1 | n=1 | DO started: Step 58 opened as fresh sole writer {SES} (N=58/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 58 boundary PLAN, criteria 105-SYNC-CONTAIN-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary 2026-12-28T03:08:48Z; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding 7ad7ae99… pair); outgoing Step 57 writer {OUTGOING} idle/manual, no live handles; Step 57 closed N=57/r=1/n=1/3 preserved (accepted seed 29 FormatException containment in the synchronous reverse callback — actually-entered callback threw System.FormatException outside the Step 47 InvalidOperationException type, narrow generated adapter catch converted it to fault outcome=1 before C ABI return, native executed no success branch, exactly one caller error after native return, handle released exactly once, success/extreme preserved, missing outcome=2 distinct; Steps 47 and 57 executed InvalidOperationException and FormatException in different variants with narrow handlers, which is not evidence of one unified boundary; A->B acceptance remains with the Step 29 scenario after confirmed yield, Step 56 orderings/payloads do not extend it to before/inline; #105 whole NOT accepted, campaign NOT done); scope: one generated synchronous reverse-P/Invoke adapter converting ordinary catchable managed exceptions from the supported callback body into fault before returning through the C ABI, common handling at this boundary not another build with a replaced catch type; on one build of the mixed prototype from actual Kolt source actually execute both InvalidOperationException and FormatException from the registered managed callback with the call arriving from the generated native region in both cases (source/generated IL/IR/stubs/runtime events link entry into the real callback, thrown type and the same adapter; two specialized builds or host-substituted status do not count); for ordinary catchable exceptions leaving the supported callback body the conversion rule to fault must not depend on matching the two fixture type names; native receives a separate error outcome not an Int payload, managed caller receives exactly one refusal after normal native return, no managed unwinding through the ABI and no successful result on the failure path; resources acquired in each checked call valid through last use and released exactly once, successful call and outcome/payload separation preserved; scope is the body of the supported synchronous callback, not fatal process failures, other ABI paths or general CLR exception lowering; new async failures, concurrent release, ABA, cleanup under forced GC and static ownership NOT claimed; Context7 (/dotnet/runtime reverse P/Invoke, GetFunctionPointerForDelegate, blittable out-parameter delegate, GCHandle rooting, unmanaged-to-managed exception boundary) consulted before changed reverse-P/Invoke/exception-boundary APIs, codegraph first for C# (semantic search consulted; new isolated code not indexed, semantics by compiler+inspector+IR+execution); pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, existing .NET no provisioning/downloads/sudo; accepted #104 and Steps 26–57 artifacts preserved; no commit before acceptance, no push/PR/fetch/tracking changes/publication | .pdca/status/issue-104-105.md (§Step 58); plan-step58-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t += "\n"
t = t + row
open(STATUS, "w", encoding="utf-8").write(t)
print(f"opened step58 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
