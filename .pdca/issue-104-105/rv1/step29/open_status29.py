#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step29-boundary.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA="dc50e015b85bd5f6b6ac0abb5d091f8a5ae3efcf04a02da9a501a7ac985ce572"
PLAN_SHA="707eaa86dab00aa238a8e5e14bae65c186f9533330b4dc7033d78b9c9e5e532c"
HEAD="59a5adef58e6a7efcd758b50e7c4bd2e05c5dd04"
OUTGOING="ses_d4745dc82ffepUc9HpVyMiTQq8"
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
assert "### Step 28" in t and "### Step 29" not in t
assert "Step 28 closed N=28/r=1/n=2/3" in t
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:240])
    t=t.replace(old,new,cnt)
rep(f"credited: pending (authorized NOT opened; критерии 105-MIGRATION-1..4 по plan-step29-boundary.md sha256 {PLAN_SHA};",
    f"credited: pending (opened N=29/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, 1193952/1193952; mtimes 2026-12-27 23:51:00 +0500 / 23:51:03 +0500; log: .pdca/issue-104-105/rv1/logs/external-checkpoint-copy-boundary-step29.log; superseding 27b97b70… pair); критерии 105-MIGRATION-1..4 по plan-step29-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step29/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step29/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 29 (authorized, NOT opened by outgoing Step 28 writer ses_d4745dc82ffepUc9HpVyMiTQq8; boundary ACT record advances N=28→N=29 before fresh-executor opening;",
    f"Current step: 29 (opened N=29/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 28 writer {OUTGOING} idle/manual, no live handles; boundary ACT advance N=28→N=29 recorded by outgoing Step 28 writer before opening;")
rep("   Phase: DO   Cycle: 28   Plan revision: r1   Attempt: 2/3 (corrective DO advances n=1→2 at correction start for step28-pending-loop-dispatch-absent, first occurrence Step 28 (CHECK r1 unverified at n=1, recheck confirmed unmet at n=1), no prior fix/recurrence, N/r unchanged; Step 28 opened at n=1 by fresh sole writer ses_d4745dc82ffepUc9HpVyMiTQq8 under N=28/r=1/n=1/3, manual; ",
    f"   Phase: DO   Cycle: 29   Plan revision: r1   Attempt: 1/3 (Step 29 opened at n=1 by fresh sole writer {SES} under N=29/r=1/n=1/3, manual; Step 28 closed N=28/r=1/n=2/3 (ACT completed); corrective DO advances n=1→2 at correction start for step28-pending-loop-dispatch-absent, first occurrence Step 28 (CHECK r1 unverified at n=1, recheck confirmed unmet at n=1), no prior fix/recurrence, N/r unchanged; Step 28 opened at n=1 by fresh sole writer ses_d4745dc82ffepUc9HpVyMiTQq8 under N=28/r=1/n=1/3, manual; ")
# Overlay line шага 29 (first occurrence in Campaign state) and two summary suffixes
assert t.count("шаг 29 authorized NOT opened;")>=1
t=t.replace("шаг 29 authorized NOT opened;", f"шаг 29 opened N=29/r=1/n=1/3 by fresh sole writer {SES};",1)
assert t.count("Step 29 authorized NOT opened)")==2, t.count("Step 29 authorized NOT opened)")
t=t.replace("Step 29 authorized NOT opened)", f"Step 29 opened N=29/r=1/n=1/3 by fresh sole writer {SES})")
anchor="Step29-boundary refresh этого диспетча: копия этого финального boundary status в тот же внешний путь сразу после записи; доказательство — logs/external-checkpoint-copy-boundary-step29.log (cp/cmp exits, пути, UTC, оба хеша, размеры, HEAD/branch); аттестация этой пары PENDING primary, до неё reliance нет."
assert t.count(anchor)==1, t.count(anchor)
t=t.replace(anchor, anchor+f" Boundary-пара затем ATTESTED primary (sha256 {BA} на обеих копиях, cmp exit 0, 1193952/1193952; mtimes 2026-12-27 23:51:00 +0500 / 23:51:03 +0500; log: logs/external-checkpoint-copy-boundary-step29.log) — superseding 27b97b70… pair; Step 29 opened at n=1 by fresh sole writer {SES} под N=29/r=1/n=1/3 против этой пары.",1)
section=f"""### Step 29

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=29` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=28→N=29 записан outgoing writer'ом шага 28 до открытия; Step 28 closed N=28/r=1/n=2/3 принят только как pending await + loop dispatch срез, #105 целиком не принят, различие TID continuation и результат 42 сами по себе НЕ являются доказательством миграции; Steps 1–28 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 29 — одна принудительная успешная миграция #105: та же сгенерированная Kolt-корутина приостанавливается на фактическом OS-потоке A с реальным pending CLR Task; completion удерживается до подтверждения native caller'ом suspended состояния; та же frame возобновляется ровно один раз на отличном фактическом OS-потоке B, пока A остаётся жив; внутри той же сгенерированной корутины непосредственно до suspend и сразу после входа в продолжение записаны фактические OS TIDs, связанные одной идентичностью корутины/frame, при seed=7 и результате того же Task 35 нативный caller получает ровно один результат 42; прямой managed Task continuation → native C ABI trampoline с opaque token без libuv wakeup/выделенного ожидающего потока/Kolt scheduler для этого await, loop-affine операции остаются на владельце loop; ровно один claim/resume, нет concurrent resume/destroy, frame/request/token удержаны до фактического completion и очищены ровно один раз, указатели стека A/thread-affine ресурсы исключены или защищены явно; Task-only и completed fast-path контроли отдельно, без миграционного кредита там; раннее/inline completion, гонки/cancel/GC-стресс/измерения не в scope и не заявляются; только изолированный эксперимент и свидетельства, без изменений production/compiler/backend/stdlib, штатной сборки и принятых артефактов шагов 1–28 (105-MIGRATION-1..4)` · status path: `.pdca/status/issue-104-105.md`
- goal: one forced successful migration from actual Kolt source (105-MIGRATION-1..4 from 105-M1/105-D3/105-M2/105-E1/105-P3..4/105-D1): the same generated Kolt coroutine suspends on actual OS thread A with a real pending CLR Task, completion is held until the native caller confirms the suspended state, the same frame resumes exactly once on distinct actual OS thread B while A remains alive; actual OS TIDs recorded inside the same generated coroutine immediately before suspension and immediately after entering the continuation, correlated by one coroutine/frame identity (distinct continuation/tid or callback-on-B alone is failure); seed=7, same Task result=35, native caller receives exactly 42; direct managed Task continuation → native C ABI trampoline with opaque token, no libuv wakeup/dedicated waiting thread/Kolt scheduler for this await, loop-affine operations stay on the loop owner; exactly one claim/resume, no concurrent resume/destroy, retained frame/request/buffer/token through actual completion and exactly-once cleanup, A-stack/thread-affine pointers excluded or protected explicitly; Task-only and completed fast-path controls kept separate with no migration credit there; early/inline completion, races/cancellation/GC-stress/measurements not in scope and not claimed; actual commands, versions, target and exit codes recorded (вердикт принадлежит CHECK, DO его не предрешает)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 29 DO, fresh sole writer {SES}; outgoing writer шага 28 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step29-boundary.md` (sha256 {PLAN_SHA}; критерии 105-MIGRATION-1..4), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 28 @{HEAD}, PRIMARY ATTESTATION step-29 boundary checkpoint pair sha256 {BA} (cmp exit 0, 1193952/1193952; mtimes 2026-12-27 23:51:00 +0500 / 23:51:03 +0500; log: .pdca/issue-104-105/rv1/logs/external-checkpoint-copy-boundary-step29.log; superseding 27b97b70… pair)
- criteria: `105-MIGRATION-1`, `105-MIGRATION-2`, `105-MIGRATION-3`, `105-MIGRATION-4` — точный текст в boundary PLAN шага 29, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 29)

.pdca/issue-104-105/rv1/plan-step29-boundary.md — полный дословный оригинал PLAN шага 29 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-MIGRATION-1..4). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 29: N=29/r=1/n=1/3 (advance N=28→N=29 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений production compiler/frontend/backend/stdlib, штатной сборки, существующих тестовых контрактов и принятых артефактов #104/#105; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step29/).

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

- .pdca/status/issue-104-105.md → открытие шага 29 (память/координаты/Checkpoint/Step 29 record/Progress log); история шагов 1–28, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 29 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 28; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 29, cycle 29, r1, attempt 1).

"""
marker="\n## Campaign outcome\n"
assert marker in t and "### Step 29\n" not in t
t=t.replace(marker,"\n"+section+"## Campaign outcome\n",1)
row=f"{NOW} | DO | r1 | n=1 | DO started: Step 29 opened as fresh sole writer {SES} (N=29/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 29 boundary PLAN, criteria 105-MIGRATION-1..4, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, 1193952/1193952; mtimes 2026-12-27 23:51:00 +0500 / 23:51:03 +0500); outgoing Step 28 writer {OUTGOING} idle/manual, no live handles; Step 28 closed N=28/r=1/n=2/3 preserved (accepted pending await + loop dispatch slice incl. corrective fix 1 and regression receipt red-exit1/green-exit0; differing continuation TID and result 42 explicitly NOT migration proof; #105 whole not accepted, campaign not done); mandatory migration of the SAME generated Kolt coroutine: real pending Task held until native caller confirms suspension, same frame resumes once on distinct actual OS thread B while A remains alive, actual OS TIDs inside the same coroutine immediately before awaiting and immediately after entering continuation correlated by one coroutine/frame identity, seed=7 + same Task result 35 -> native caller exactly 42; direct managed Task continuation -> native C ABI trampoline with opaque token, no libuv wakeup/dedicated waiting thread/Kolt scheduler for this await, loop-affine operations stay on loop owner; exactly one claim/resume, no concurrent resume/destroy, retained frame/request/token through actual completion and exactly-once cleanup, A-stack pointers excluded or protected explicitly; Task-only and completed fast-path controls separate, no migration credit there; early/inline completion/races/cancel/GC-stress/measurements not in scope and not claimed; preserved #104 and earlier #105 artifacts hash-checked unchanged, exact resolved metadata verified by inspector; Context7 consulted before new APIs, codegraph consulted for existing C# (production frontend untouched and not the route); no production/normal-build/existing-test edits, no provisioning/downloads/sudo/new external dependencies, no commit before acceptance, no push/PR/fetch/tracking/publication | .pdca/status/issue-104-105.md (§Step 29); plan-step29-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t+="\n"
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
os.makedirs(WT+"/.pdca/issue-104-105/rv1/step29/logs",exist_ok=True)
print(f"opened step29 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
