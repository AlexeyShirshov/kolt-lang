#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step31-boundary.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA="9e4b27e730ba9b206720d2134fe854d94be33e85de181031ee0329903d0dbfb9"
PLAN_SHA="bdab7f15c64cfe03c9b794638aef4b06e9b8854337e5ba70656f76dfd319cd63"
HEAD="2b7842d99d3b11150af07331fc7fc73db97de8f4"
OUTGOING="ses_d471a5c14ffeq4xmDoQL5NzSd5"
MT="2026-12-28 00:21:32 +0500 / 00:21:39 +0500"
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
assert "### Step 30" in t and "### Step 31" not in t
assert "Step 30 closed N=30/r=1/n=1/3" in t
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:240])
    t=t.replace(old,new,cnt)
rep(f"credited: pending (authorized NOT opened; критерии 105-FAULT-1..3 по plan-step31-boundary.md sha256 {PLAN_SHA};",
    f"credited: pending (opened N=31/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, 1303914/1303914; mtimes {MT}; superseding 4b1851ef… pair); критерии 105-FAULT-1..3 по plan-step31-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step31/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step31/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 31 (authorized, NOT opened by outgoing Step 30 writer ses_d471a5c14ffeq4xmDoQL5NzSd5; boundary ACT record advances N=30→N=31 before fresh-executor opening;",
    f"Current step: 31 (opened N=31/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 30 writer {OUTGOING} idle/manual, no live handles; boundary ACT advance N=30→N=31 recorded by outgoing Step 30 writer before opening;")
rep("   Phase: DO   Cycle: 30   Plan revision: r1   Attempt: 1/3 (Step 30 opened at n=1 by fresh sole writer ses_d471a5c14ffeq4xmDoQL5NzSd5 under N=30/r=1/n=1/3, manual; Step 29 closed N=29/r=1/n=1/3 (ACT completed); Step 28 closed N=28/r=1/n=2/3 (ACT completed);",
    f"   Phase: DO   Cycle: 31   Plan revision: r1   Attempt: 1/3 (Step 31 opened at n=1 by fresh sole writer {SES} under N=31/r=1/n=1/3, manual; Step 30 closed N=30/r=1/n=1/3 (ACT completed); Step 29 closed N=29/r=1/n=1/3 (ACT completed); Step 28 closed N=28/r=1/n=2/3 (ACT completed);")
assert t.count("шаг 31 authorized NOT opened;")>=1
t=t.replace("шаг 31 authorized NOT opened;", f"шаг 31 opened N=31/r=1/n=1/3 by fresh sole writer {SES};",1)
assert t.count("Step 31 authorized NOT opened)")==1, t.count("Step 31 authorized NOT opened)")
t=t.replace("Step 31 authorized NOT opened)", f"Step 31 opened N=31/r=1/n=1/3 by fresh sole writer {SES})")
anchor="Step31-boundary refresh этого диспетча: копия этого финального boundary status в тот же внешний путь сразу после записи; доказательство — logs/external-checkpoint-copy-boundary-step31.log (cp/cmp exits, пути, UTC, оба хеша, размеры, HEAD/branch); аттестация этой пары PENDING primary, до неё reliance нет."
assert t.count(anchor)==1, t.count(anchor)
t=t.replace(anchor, anchor+f" Boundary-пара затем ATTESTED primary (sha256 {BA} на обеих копиях, cmp exit 0, 1303914/1303914; mtimes {MT}); Step 31 opened at n=1 by fresh sole writer {SES} под N=31/r=1/n=1/3 против этой пары.",1)
section=f"""### Step 31

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=31` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=30→N=31 записан outgoing writer'ом шага 30 до открытия; Step 30 closed N=30/r=1/n=1/3 принят только как три управляемых порядка CLR handoff after/before/inline, прогоны с Faulted Task принятыми материалами не подтверждены, доказательство миграции шага 29 остаётся ограничено успешным completion после yield и не переносится на before/inline/fault-путь, #105 целиком не принят; Steps 1–30 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 31 — передать ошибку CLR Task через native ABI: реальный Task<int>, ожидаемый сгенерированной из Kolt корутиной, переходит из pending в Faulted после подтверждённого yield; host доказывает yield acknowledgement до того, как fixture завершает тот же Task исключением; direct CLR continuation→native C ABI trampoline с opaque token пробуждает ту же frame ровно один раз после ack с одним терминальным native fault outcome, связанным с контролируемым исключением fixture, без результата 42 и без путаницы success/cancel; managed-исключение не пересекает C ABI через unwinding, процесс завершается нормально в native observation с правильным exit; handle/token/frame удерживаются до последнего использования, exactly-once claim/release/destroy, retired token protection как ранее scoped; без claim для races/migration/ABA/fault at other orderings/cancel; только изолированный эксперимент и свидетельства, без изменений production/compiler/backend/stdlib, штатной сборки, существующих тестов и принятых артефактов шагов 1–30 (105-FAULT-1..3)` · status path: `.pdca/status/issue-104-105.md`
- goal: Faulted CLR Task across native ABI from actual Kolt source (105-FAULT-1..3 from 105-P1..4/105-E1..2/105-D1..2): one reproducible error path — actual Kolt await suspends on a same real pending Task and returns control to the loop without waiting or polling; only after the fixture proves the yield acknowledgement does the host fault that same Task with a controlled exception; its CLR continuation directly calls the native C ABI trampoline with an opaque operation token and the same generated frame resumes exactly once after ack with one terminal native fault outcome bound to the fixture exception, distinct from success and cancellation, no false integer result and no unhandled managed exception unwinding through the C ABI; in this scenario the Task is rooted and error data/token/frame stay valid to last use, exactly-once claim/release/destroy, no retired-token use; no credit for cancellation, fault at other orderings, migration on the error path, completion/cancellation/release/destroy races, ABA, GC stress, metrics or mixed sync prototype; retained Task-only, fast path, pending success and handoff paths preserved; on managed await direct trampoline without libuv wakeup, dedicated waiting thread or Kolt scheduler, loop-affine work stays on the loop owner; actual commands, versions, target and exit codes recorded (вердикт принадлежит CHECK, DO его не предрешает)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 31 DO, fresh sole writer {SES}; outgoing writer шага 30 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step31-boundary.md` (sha256 {PLAN_SHA}; критерии 105-FAULT-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 30 @{HEAD}, PRIMARY ATTESTATION step-31 boundary checkpoint pair sha256 {BA} (cmp exit 0, 1303914/1303914; mtimes {MT}; superseding 4b1851ef… pair; git HEAD 2b7842d99, ls-remote branch == HEAD at step-30 close, primary performed no push, no PR)
- criteria: `105-FAULT-1`, `105-FAULT-2`, `105-FAULT-3` — точный текст в boundary PLAN шага 31, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 31)

.pdca/issue-104-105/rv1/plan-step31-boundary.md — полный дословный оригинал PLAN шага 31 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-FAULT-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 31: N=31/r=1/n=1/3 (advance N=30→N=31 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений production compiler/frontend/backend/stdlib, штатной сборки, существующих тестовых контрактов и принятых артефактов #104/#105; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step31/).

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

- .pdca/status/issue-104-105.md → открытие шага 31 (память/координаты/Checkpoint/Step 31 record/Progress log); история шагов 1–30, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 31 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 30; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 31, cycle 31, r1, attempt 1).

"""
marker="\n## Campaign outcome\n"
assert marker in t and "### Step 31\n" not in t
t=t.replace(marker,"\n"+section+"## Campaign outcome\n",1)
row=f"{NOW} | DO | r1 | n=1 | DO started: Step 31 opened as fresh sole writer {SES} (N=31/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 31 boundary PLAN, criteria 105-FAULT-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, 1303914/1303914; mtimes {MT}); outgoing Step 30 writer {OUTGOING} idle/manual, no live handles; Step 30 closed N=30/r=1/n=1/3 preserved (accepted three controlled CLR handoff orderings after/before/inline via single synchronized cmpxchg claim, seed+35, DT_TEXTREL confirmed non-blocking; Faulted-Task runs NOT established by accepted materials; step-29 migration acceptance limited to successful completion after yield and NOT transferred to before/inline or fault path; #105 whole not accepted, campaign not done); fault path: real Task<int> awaited by generated Kolt coroutine pending->Faulted only after proven yield acknowledgement, direct CLR continuation->native C ABI trampoline via opaque token wakes the same frame exactly once after ack with one terminal native fault outcome tied to the controlled fixture exception, no result 42 and no success/cancel confusion, managed exception must not unwind through the C ABI and the process completes normally in native observation with correct exit, handle/token/frame retained to last use with exactly-once claim/release/destroy and previously scoped retired-token protection, no claim for races/migration/ABA/fault at other orderings/cancel; preserved accepted Step 30 ordered handoff, Step 29 A->B control, Step 28 pending, Step 27 completed, Step 26 Task-only and #104 artifacts; Context7 consulted before new APIs (/websites/learn_microsoft_en-us_dotnet: TrySetException transitions to Faulted, Result on faulted throws AggregateException — fault extraction must avoid Result and never unwind through C ABI), codegraph consulted first for C# symbols (prototype code under .pdca not in index, production frontend untouched and not the route); no production/normal-build/existing-test edits, no provisioning/downloads/sudo/new external dependencies, pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, no commit before acceptance, no push/PR/fetch/tracking/publication | .pdca/status/issue-104-105.md (§Step 31); plan-step31-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t+="\n"
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
os.makedirs(WT+"/.pdca/issue-104-105/rv1/step31/logs",exist_ok=True)
print(f"opened step31 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
