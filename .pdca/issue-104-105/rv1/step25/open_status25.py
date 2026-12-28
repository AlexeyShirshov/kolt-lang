#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step25-boundary.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA="8df4119afd8298dcc3569703845ae3ba620e44b6dad189a8bce9f3af04fc2517"
PLAN_SHA="39d95bfc3ae4c41e41c8c06f3e7fde9dfd5092358401f33028453b4074bcd352"
HEAD="b013c37a8661c2b0eda5a68e78336282531a1d40"
OUTGOING="ses_d47a6a95fffeQ2LM7S8s5wV62S"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
assert SES!=OUTGOING, SES
pre=sha(STATUS); plan=sha(PLAN); ext=sha(EXT)
assert pre==BA, pre
assert plan==PLAN_SHA, plan
assert ext==BA, ext
top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert top==WT and br=="experiment/104-105-native-async" and head==HEAD, (top,br,head)
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:240])
    t=t.replace(old,new,cnt)
# 1 Steps index step25 segment
rep("credited: pending (authorized NOT opened; критерии 105-SRC-NATIVE-1..3 по plan-step25-boundary.md sha256 39d95bfc3ae4c41e41c8c06f3e7fde9dfd5092358401f33028453b4074bcd352;",
    f"credited: pending (opened N=25/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, 958753/958753; mtimes 2026-12-27 22:16:11 +0500 / 22:16:18 +0500; log: .pdca/issue-104-105/rv1/logs/external-checkpoint-copy-boundary-step25.log; superseding d46f49cc… pair); критерии 105-SRC-NATIVE-1..3 по plan-step25-boundary.md sha256 {PLAN_SHA};")
rep("(planned successor locator; overlay pdca-coder)","(candidate in progress; overlay pdca-coder)")
# 2 Current step line
rep("Current step: 25 (authorized, NOT opened by outgoing Step 24 writer ses_d47a6a95fffeQ2LM7S8s5wV62S; boundary ACT record advances N=24→N=25 before fresh-executor opening;",
    f"Current step: 25 (opened N=25/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 24 writer {OUTGOING} idle/manual, no live handles; boundary ACT advance N=24→N=25 recorded by outgoing Step 24 writer before opening;")
rep("   Phase: ACT   Cycle: 24   Plan revision: r1   Attempt: 1/3 (",
    "   Phase: DO   Cycle: 25   Plan revision: r1   Attempt: 1/3 (Step 25 opened at n=1 by fresh sole writer "+SES+" under N=25/r=1/n=1/3, manual; ")
rep("; Step 25 authorized NOT opened)\nNext-step seed:",
    f"; Step 24 closed N=24/r=1/n=1/3 (ACT completed); boundary ACT record advances N=24→N=25 before fresh-executor opening; Step 25 opened N=25/r=1/n=1/3 by fresh sole writer {SES})\nNext-step seed:")
# 3 Overlay line
rep("pdca-coder (шаги 2–5, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 25 authorized NOT opened)",
    f"pdca-coder (шаги 2–5, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 25 opened N=25/r=1/n=1/3 by fresh sole writer {SES})")
# 4 Stop verdict ending
rep("boundary ACT advances N=24→N=25; Step 25 authorized NOT opened) — см. §Campaign outcome",
    f"boundary ACT advances N=24→N=25; Step 25 opened N=25/r=1/n=1/3 by fresh sole writer {SES}) — см. §Campaign outcome")
# 5 Checkpoint anchor
anchor="Step25-boundary refresh этого диспетча: копия этого финального boundary status в тот же внешний путь сразу после записи; доказательство — logs/external-checkpoint-copy-boundary-step25.log (cp/cmp exits, пути, UTC, оба хеша, размеры, HEAD/branch); аттестация этой пары PENDING primary, до неё reliance нет."
assert t.count(anchor)==1, t.count(anchor)
t=t.replace(anchor, anchor+f" Boundary-пара затем ATTESTED primary (sha256 {BA} на обеих копиях, cmp exit 0, 958753/958753; mtimes 2026-12-27 22:16:11 +0500 / 22:16:18 +0500; log: logs/external-checkpoint-copy-boundary-step25.log) — superseding d46f49cc… pair; Step 25 opened at n=1 by fresh sole writer {SES} под N=25/r=1/n=1/3 против этой пары.",1)
section=f"""### Step 25

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-coder`
- mode: `autonomous`
- cycle: `N=25` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=24→N=25 записан outgoing writer'ом шага 24 до открытия; Step 24 closed N=24/r=1/n=1/3 принят только как диагностика, #105 целиком не принят, Steps 1–24 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 25 — первый исполняемый синхронный Kolt → native срез #105: фактическая .kolt-функция с Int-параметрами, локальным значением и Int-результатом компилируется изолированным прототипом в сгенерированный LLVM IR и исполняется как native-код с runtime-аргументами; контролируемая правка тела при тех же аргументах меняет сгенерированное вычисление и результат; неподдерживаемые конструкции явно отклоняются; без Task/suspension/CLR interop, без изменений production compiler/frontend/backend/stdlib, штатной сборки, существующих тестов и принятых артефактов #104 (105-SRC-NATIVE-1..3)` · status path: `.pdca/status/issue-104-105.md`
- goal: one executable synchronous slice (105-SRC-NATIVE-1..3 from 105-P1/105-T): an isolated prototype accepts an actual .kolt source (Int parameters, a local value, Int result), emits generated LLVM IR and a native artifact, and a native call with runtime arguments yields the source function's result; a supported body edit at the same arguments changes both the generated computation and the native result (no pre-made fixture kernel substitution); the supported subset and explicit rejection of unsupported constructs are recorded with a reproducible recipe (actual commands, pinned LLVM 14 versions/target, exit codes); Task, suspension, the full Reader.ReadAsync()/await sample, CLR interop and migration are NOT accepted by this step — all remaining 105-T/P/M/E/D/S requirements preserved (§PLAN record шага 25 и §Original task авторитетны; вердикт принадлежит CHECK, DO его не предрешает)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 25 DO, fresh sole writer {SES}; outgoing writer шага 24 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step25-boundary.md` (sha256 {PLAN_SHA}; критерии 105-SRC-NATIVE-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 24 @{HEAD}, PRIMARY ATTESTATION step-25 boundary checkpoint pair sha256 {BA} (cmp exit 0, 958753/958753; mtimes 2026-12-27 22:16:11 +0500 / 22:16:18 +0500; log: .pdca/issue-104-105/rv1/logs/external-checkpoint-copy-boundary-step25.log; superseding d46f49cc… pair)
- criteria: `105-SRC-NATIVE-1`, `105-SRC-NATIVE-2`, `105-SRC-NATIVE-3` — точный текст в boundary PLAN шага 25, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 25)

.pdca/issue-104-105/rv1/plan-step25-boundary.md — полный дословный оригинал PLAN шага 25 (sha256 {PLAN_SHA}; overlay pdca-coder; критерии 105-SRC-NATIVE-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 25: N=25/r=1/n=1/3 (advance N=24→N=25 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений production compiler/frontend/backend/stdlib, штатной сборки, существующих тестовых контрактов и артефактов #104; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step25/).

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

- .pdca/status/issue-104-105.md → открытие шага 25 (память/координаты/Checkpoint/Step 25 record/Progress log); история шагов 1–24, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 25 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 24; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 25, cycle 25, r1, attempt 1).

"""
marker="\n## Campaign outcome\n"
assert marker in t and "### Step 25\n" not in t
t=t.replace(marker,"\n"+section+"## Campaign outcome\n",1)
row=f"{NOW} | DO | r1 | n=1 | DO started: Step 25 opened as fresh sole writer {SES} (N=25/r=1/n=1/3, manual, no elected adapters, overlay pdca-coder); plan ready (Step 25 boundary PLAN, criteria 105-SRC-NATIVE-1..3, overlay pdca-coder; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; Step 24 closed N=24/r=1/n=1/3 preserved (accepted diagnostic scope only, #105 whole not accepted, KSE0008/KSE0017/binding/suspension unverified, campaign not done); one executable synchronous Kolt-to-native slice: actual .kolt function (Int params, local, Int result) compiled by an isolated prototype to generated LLVM IR and executed natively with runtime arguments; a supported body edit at the same arguments must change both generated computation and native result; unsupported constructs explicitly rejected, no silent stub; Task/suspension/CLR interop excluded; pinned user-local LLVM 14 absolute tool paths with recorded LD_LIBRARY_PATH/rpath caveat, no install/download/sudo; Context7 (LLVM LangRef) consulted before new API use, actual pinned tool versions recorded in logs; no production/frontend/backend/stdlib/normal-build/existing-test edits, accepted #104 artifacts unchanged, no commit before acceptance, no push/PR/fetch/tracking/publication | .pdca/status/issue-104-105.md (§Step 25); plan-step25-boundary.md (sha256 {PLAN_SHA})\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"opened step25 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
