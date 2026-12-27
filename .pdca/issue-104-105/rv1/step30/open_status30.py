#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step30-boundary.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA="47d5173418c48481e99eef14ebae057f60181f82d9fbd63e6727bae0827b2d06"
PLAN_SHA="3dad7c2635c2e9ca72344926016d53e7fe35ffe480908d19f94f0aace5bb00ab"
HEAD="23821e10b73408c46caf888862addb9f81aade60"
OUTGOING="ses_d472816d7ffepQvHIakTtVHwiV"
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
assert "### Step 29" in t and "### Step 30" not in t
assert "Step 29 closed N=29/r=1/n=1/3" in t
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:240])
    t=t.replace(old,new,cnt)
rep(f"credited: pending (authorized NOT opened; критерии 105-CLR-HANDOFF-1..3 по plan-step30-boundary.md sha256 {PLAN_SHA};",
    f"credited: pending (opened N=30/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, 1247407/1247407; mtimes 2026-12-28 00:05:55 +0500 / 00:06:02 +0500; superseding d5a3e50f… pair); критерии 105-CLR-HANDOFF-1..3 по plan-step30-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step30/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step30/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 30 (authorized, NOT opened by outgoing Step 29 writer ses_d472816d7ffepQvHIakTtVHwiV; boundary ACT record advances N=29→N=30 before fresh-executor opening;",
    f"Current step: 30 (opened N=30/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 29 writer {OUTGOING} idle/manual, no live handles; boundary ACT advance N=29→N=30 recorded by outgoing Step 29 writer before opening;")
rep("   Phase: DO   Cycle: 29   Plan revision: r1   Attempt: 1/3 (Step 29 opened at n=1 by fresh sole writer ses_d472816d7ffepQvHIakTtVHwiV under N=29/r=1/n=1/3, manual; Step 28 closed N=28/r=1/n=2/3 (ACT completed);",
    f"   Phase: DO   Cycle: 30   Plan revision: r1   Attempt: 1/3 (Step 30 opened at n=1 by fresh sole writer {SES} under N=30/r=1/n=1/3, manual; Step 29 closed N=29/r=1/n=1/3 (ACT completed); Step 28 closed N=28/r=1/n=2/3 (ACT completed);")
assert t.count("шаг 30 authorized NOT opened;")>=1
t=t.replace("шаг 30 authorized NOT opened;", f"шаг 30 opened N=30/r=1/n=1/3 by fresh sole writer {SES};",1)
assert t.count("Step 30 authorized NOT opened)")==2, t.count("Step 30 authorized NOT opened)")
t=t.replace("Step 30 authorized NOT opened)", f"Step 30 opened N=30/r=1/n=1/3 by fresh sole writer {SES})")
anchor="Step30-boundary refresh этого диспетча: копия этого финального boundary status в тот же внешний путь сразу после записи;"
assert t.count(anchor)==1, t.count(anchor)
t=t.replace(anchor, anchor+f" Boundary-пара затем ATTESTED primary (sha256 {BA} на обеих копиях, cmp exit 0, 1247407/1247407; mtimes 2026-12-28 00:05:55 +0500 / 00:06:02 +0500); Step 30 opened at n=1 by fresh sole writer {SES} под N=30/r=1/n=1/3 против этой пары.",1)
section=f"""### Step 30

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=30` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=29→N=30 записан outgoing writer'ом шага 29 до открытия; Step 29 closed N=29/r=1/n=1/3 принят только как миграция A→B для completion после подтверждённого yield, #105 целиком не принят, доказательство миграции на ранний/inline путь НЕ переносится; Steps 1–29 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 30 — CLR handoff вокруг регистрации и yield: фактический Kolt await с реальным Task continuation через native C ABI trampoline с opaque token; исход публикуется до и после фактического yield acknowledgement в отдельных управляемых запусках, в обоих та же frame возобновляется ровно один раз после подтверждённого yield с правильным результатом без потери пробуждения/re-entry/преждевременного resume/loop-directed delivery; отдельно inline-случай (Task pending при выборе ветки await, continuation публикует исход внутри ещё не вернувшегося вызова регистрации); перед каждым resume ровно одна сторона получает право через единую синхронизированную claim-точку, retired token не даёт доступа к frame, владение и однократное освобождение определены для проверенных порядков; completed fast path и Task-only контроли отдельно; доказательство миграции остаётся только шагом 29; гонки/cancel/ошибки/GC-стресс/измерения/смешанный прототип не в scope и не заявляются; только изолированный эксперимент и свидетельства, без изменений production/compiler/backend/stdlib, штатной сборки и принятых артефактов шагов 1–29 (105-CLR-HANDOFF-1..3)` · status path: `.pdca/status/issue-104-105.md`
- goal: CLR handoff orderings from actual Kolt source (105-CLR-HANDOFF-1..3 from 105-D1..2/105-P2..3/105-D2/105-P4): one reproducible CLR handoff for the actual Kolt await, real Task continuation through the native C ABI trampoline with an opaque operation token; outcome published before and after the actual yield acknowledgement in separate controlled runs, in both the same genuinely suspended frame resumes exactly once after the confirmed yield with the correct result, direct path uses no libuv wakeup/dedicated waiting thread/Kolt scheduler/synchronous wait/polling and loop-affine work stays on the loop owner; separately the inline case (Task observed pending when the await branch was selected, continuation publishes the outcome inline inside the still-unreturned registration call, outcome not lost, no re-entry, observed-distinguished from a completed-before-registration fast path and from another-thread callback between labels); before each resume exactly one side obtains the right through a single synchronized claim point, no re-entry into an active frame, no repeated terminal outcome, no access through a retired token, ownership and exactly-once cleanup defined for the checked orders; migration proof remains Step 29 only and is NOT transferred to early/inline paths; general races/cancellation/failure/GC-stress/timings/mixed prototype not in scope and not claimed; actual commands, versions, target and exit codes recorded (вердикт принадлежит CHECK, DO его не предрешает)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 30 DO, fresh sole writer {SES}; outgoing writer шага 29 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step30-boundary.md` (sha256 {PLAN_SHA}; критерии 105-CLR-HANDOFF-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 29 @{HEAD}, PRIMARY ATTESTATION step-30 boundary checkpoint pair sha256 {BA} (cmp exit 0, 1247407/1247407; mtimes 2026-12-28 00:05:55 +0500 / 00:06:02 +0500; superseding d5a3e50f… pair)
- criteria: `105-CLR-HANDOFF-1`, `105-CLR-HANDOFF-2`, `105-CLR-HANDOFF-3` — точный текст в boundary PLAN шага 30, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 30)

.pdca/issue-104-105/rv1/plan-step30-boundary.md — полный дословный оригинал PLAN шага 30 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-CLR-HANDOFF-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 30: N=30/r=1/n=1/3 (advance N=29→N=30 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений production compiler/frontend/backend/stdlib, штатной сборки, существующих тестовых контрактов и принятых артефактов #104/#105; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step30/).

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

- .pdca/status/issue-104-105.md → открытие шага 30 (память/координаты/Checkpoint/Step 30 record/Progress log); история шагов 1–29, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 30 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 29; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 30, cycle 30, r1, attempt 1).

"""
marker="\n## Campaign outcome\n"
assert marker in t and "### Step 30\n" not in t
t=t.replace(marker,"\n"+section+"## Campaign outcome\n",1)
row=f"{NOW} | DO | r1 | n=1 | DO started: Step 30 opened as fresh sole writer {SES} (N=30/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 30 boundary PLAN, criteria 105-CLR-HANDOFF-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, 1247407/1247407; mtimes 2026-12-28 00:05:55 +0500 / 00:06:02 +0500); outgoing Step 29 writer {OUTGOING} idle/manual, no live handles; Step 29 closed N=29/r=1/n=1/3 preserved (accepted mandatory A->B migration slice for completion after confirmed yield only, in-coroutine OS TIDs with A alive, 7+35=42 on B, DT_TEXTREL non-blocking; migration proof NOT transferred to early/inline paths; #105 whole not accepted, campaign not done); CLR handoff orderings: real Task continuation through native C ABI trampoline with opaque token, outcome published before and after actual yield acknowledgement in separate controlled runs with the same frame resumed exactly once after ack with correct seed/result and no lost wakeup/re-entry/premature resume/loop-directed delivery, inline completion inside the still-unreturned registration call distinguished from precompleted fast path and another-thread callback by observed registration-boundary traces, single synchronized claim point across publication/ack races on this controlled path, retired-token inaccessibility, retained rooted Task/frame/token and exactly-once cleanup; no migration claim for early/inline, no general atomicity beyond tested path, races/cancel/failure/GC stress/timings/mixed prototype unclaimed; preserved accepted Step 15 hook boundary, Step 28 pending direct path, Step 29 migration, Step 26/27 controls and #104 artifacts; Context7 consulted before new APIs (/dotnet/docs TCS RunContinuationsAsynchronously + ContinueWith/TaskScheduler.Default; inline ExecuteSynchronously behavior to be observed empirically in traces), codegraph consulted first for C# symbols (prototype code under .pdca not in index, production frontend untouched and not the route); no production/normal-build/existing-test edits, no provisioning/downloads/sudo/new external dependencies, pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, no commit before acceptance, no push/PR/fetch/tracking/publication | .pdca/status/issue-104-105.md (§Step 30); plan-step30-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t+="\n"
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
os.makedirs(WT+"/.pdca/issue-104-105/rv1/step30/logs",exist_ok=True)
print(f"opened step30 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
