#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step33-boundary.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA="d7084fb4aef90e65968128c12c3b8a02ae23a4bc4a96f0b8267faafc23625bc6"
PLAN_SHA="11531d6798c16f67d257a0dcb8424b8a60d3e9835a75f013ea4bacdc3799d4ba"
HEAD="fd42fd405389a8f172eee8d33a83ee6b0423d242"
OUTGOING="ses_d46fd8b54ffeaTfnY80z6zRxF6"
MT="2026-12-28 00:53:51 +0500 / 00:53:51 +0500"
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
assert "### Step 32" in t and "### Step 33\n" not in t
assert "Step 32 closed N=32/r=1/n=1/3" in t
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:240])
    t=t.replace(old,new,cnt)
rep(f"credited: pending (authorized NOT opened; критерии 105-CANCEL-RACE-1..3 по plan-step33-boundary.md sha256 {PLAN_SHA};",
    f"credited: pending (opened N=33/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, 1415100/1415100; mtimes {MT}; superseding 5561901c… pair); критерии 105-CANCEL-RACE-1..3 по plan-step33-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step33/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step33/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 33 (authorized, NOT opened by outgoing Step 32 writer ses_d46fd8b54ffeaTfnY80z6zRxF6; boundary ACT record advances N=32→N=33 before fresh-executor opening;",
    f"Current step: 33 (opened N=33/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 32 writer {OUTGOING} idle/manual, no live handles; boundary ACT advance N=32→N=33 recorded by outgoing Step 32 writer before opening;")
rep("   Phase: DO   Cycle: 32   Plan revision: r1   Attempt: 1/3 (Step 32 opened at n=1 by fresh sole writer ses_d46fd8b54ffeaTfnY80z6zRxF6 under N=32/r=1/n=1/3, manual; Step 31 closed N=31/r=1/n=1/3 (ACT completed);",
    f"   Phase: DO   Cycle: 33   Plan revision: r1   Attempt: 1/3 (Step 33 opened at n=1 by fresh sole writer {SES} under N=33/r=1/n=1/3, manual; Step 32 closed N=32/r=1/n=1/3 (ACT completed); Step 31 closed N=31/r=1/n=1/3 (ACT completed);")
assert t.count("шаг 33 authorized NOT opened;")>=1
t=t.replace("шаг 33 authorized NOT opened;", f"шаг 33 opened N=33/r=1/n=1/3 by fresh sole writer {SES};",1)
assert t.count("Step 33 authorized NOT opened)")==1, t.count("Step 33 authorized NOT opened)")
t=t.replace("Step 33 authorized NOT opened)", f"Step 33 opened N=33/r=1/n=1/3 by fresh sole writer {SES})")
anchor="Step33-boundary refresh этого диспетча: копия этого финального boundary status в тот же внешний путь сразу после записи; доказательство — logs/external-checkpoint-copy-boundary-step33.log (cp/cmp exits, пути, UTC, оба хеша, размеры, HEAD/branch); аттестация этой пары PENDING primary, до неё reliance нет."
assert t.count(anchor)==1, t.count(anchor)
t=t.replace(anchor, anchor+f" Boundary-пара затем ATTESTED primary (sha256 {BA} на обеих копиях, cmp exit 0, 1415100/1415100; mtimes {MT}); Step 33 opened at n=1 by fresh sole writer {SES} под N=33/r=1/n=1/3 против этой пары.",1)
section=f"""### Step 33

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=33` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=32→N=33 записан outgoing writer'ом шага 32 до открытия; Step 32 closed N=32/r=1/n=1/3 принят только как последовательный порядок подтверждённый yield → отмена → один native canceled (код 32031); он не доказывает конкурентную безопасность, наличие claim-точки и реестров в исходниках не заменяет проверку гонки; #105 целиком не принят; Steps 1–32 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 33 — гонка успешного завершения и отмены одного CLR Task: один воспроизводимый сценарий конкуренции success и cancellation за исход одного pending Task<int>, ожидаемого сгенерированной Kolt-корутиной; после подтверждения yield два управляемых запуска с перекрывающимися попытками на разных OS-потоках — в одном выигрывает success, в другом cancellation; последовательный второй вызов после завершения Task не засчитывается; correlate Task/token/frame/TID/подтверждённый yield с единственным синхронизированным claim/ровно одним resume той же generated frame; native исход — success value (seed+same Task result) либо чистый canceled, отличный от fault, без второго исхода/re-entry/lost wakeup; ресурсы действительны до последнего использования, cleanup ровно один раз, без concurrent destroy/retired access в проверенных сценариях; без claim общей race-безопасности реестра, ABA, позднего teardown/GC-стресса, замеров/смешанного прототипа; только изолированный эксперимент и свидетельства, без изменений production/compiler/backend/stdlib, штатной сборки, существующих тестов и принятых артефактов шагов 1–32 (105-CANCEL-RACE-1..3)` · status path: `.pdca/status/issue-104-105.md`
- goal: Success/cancellation race for one pending CLR Task across native ABI from actual Kolt source (105-CANCEL-RACE-1..3): two controlled runs after confirmed yield where distinct OS-thread attempts first enter/try the terminal transition for exactly one same pending CLR Task, one success-win and one cancel-win; a sequential second call beginning after termination does not count; Task/token/frame/TIDs and confirmed yield are correlated to the single synchronized claim and exactly one resume of the same generated frame; native terminal outcome is the success value (seed + same Task result) or pure canceled distinct from fault, with no second outcome, re-entry or lost wakeup; resources stay valid to last use with exactly-once cleanup and no concurrent destroy/retired access within the tested scenarios; the accepted sequential Step 32 cancel path and earlier task/fault/migration/success paths are preserved; no claim of general registry race safety, ABA, late teardown/GC stress, timings or mixed prototype; direct trampoline without libuv wakeup, dedicated waiting thread for the await, Kolt scheduler, synchronous wait or polling, loop-affine work stays on the loop owner; actual commands, versions, target and exit codes recorded (вердикт принадлежит CHECK, DO его не предрешает)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 33 DO, fresh sole writer {SES}; outgoing writer шага 32 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step33-boundary.md` (sha256 {PLAN_SHA}; критерии 105-CANCEL-RACE-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 32 @{HEAD}, PRIMARY ATTESTATION step-33 boundary checkpoint pair sha256 {BA} (uncommitted source /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md, external /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md; identical on both copies, primary-computed; cmp exit 0, 1415100/1415100; mtimes {MT}; superseding 5561901c… pair; git HEAD fd42fd405 step 32 ACT closed, local-only, ahead 2 of origin/experiment/104-105-native-async, ls-remote = 2b7842d99 step 30, push needs fresh user show+approve, primary no push/PR)
- criteria: `105-CANCEL-RACE-1`, `105-CANCEL-RACE-2`, `105-CANCEL-RACE-3` — точный текст в boundary PLAN шага 33, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 33)

.pdca/issue-104-105/rv1/plan-step33-boundary.md — полный дословный оригинал PLAN шага 33 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-CANCEL-RACE-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 33: N=33/r=1/n=1/3 (advance N=32→N=33 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений production compiler/frontend/backend/stdlib, штатной сборки, существующих тестовых контрактов и принятых артефактов #104/#105; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step33/).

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

- .pdca/status/issue-104-105.md → открытие шага 33 (память/координаты/Checkpoint/Step 33 record/Progress log); история шагов 1–32, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 33 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 32; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 33, cycle 33, r1, attempt 1).

"""
marker="\n## Campaign outcome\n"
assert marker in t and "### Step 33\n" not in t
t=t.replace(marker,"\n"+section+"## Campaign outcome\n",1)
row=f"{NOW} | DO | r1 | n=1 | DO started: Step 33 opened as fresh sole writer {SES} (N=33/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 33 boundary PLAN, criteria 105-CANCEL-RACE-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, 1415100/1415100; mtimes {MT}; superseding 5561901c… pair); outgoing Step 32 writer {OUTGOING} idle/manual, no live handles; Step 32 closed N=32/r=1/n=1/3 preserved (accepted only the sequential ack->cancel ordering: same Task Pending->Canceled after proven yield acknowledgement with the cancellation request alone not credited, one terminal native canceled code 32031, no managed exception through C ABI, DT_TEXTREL confirmed non-blocking; the sequential ordering does not prove concurrent safety and presence of claim point/registries in sources does not substitute a race check, #105 whole not accepted, campaign not done); race path: controlled overlapping success/cancellation attempts on distinct OS threads after confirmed yield for exactly one same pending CLR Task, one success-win run and one cancel-win run, a sequential second call beginning after termination not credited, Task/token/frame/TIDs/yield correlated to the single synchronized claim and exactly one same-frame resume, native outcome success value (seed+same Task result) or pure canceled distinct from fault with no second outcome/re-entry/lost wakeup, resources valid to last use and cleanup exactly once with no concurrent destroy/retired access within tested scenarios, no claim of general registry race safety/ABA/late teardown/GC stress/timings/mixed; if deterministic overlap cannot be achieved with the available fixture/host the dispatch stops and reports the exact observed blocker instead of staging sequential calls as a race; preserved accepted sequential Step 32 cancel, Step 31 fault, Step 30 ordered handoff, Step 29 A->B control, Step 28 pending, Step 27 completed, Step 26 Task-only paths and #104 artifacts; Context7 consulted before new APIs (/websites/learn_microsoft_en-us_dotnet: TrySetResult/TrySetCanceled return false when the task is already in a final state so first completion wins without throwing, CancellationTokenSource.Cancel does not return until callbacks complete and callbacks run synchronously on the calling thread), codegraph consulted first for C# symbols (prototype code under .pdca not in index, production frontend untouched and not the route); no production/normal-build/existing-test edits, no provisioning/downloads/sudo/new external dependencies, pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, no commit before acceptance, no push/PR/fetch/tracking/publication | .pdca/status/issue-104-105.md (§Step 33); plan-step33-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t+="\n"
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
os.makedirs(WT+"/.pdca/issue-104-105/rv1/step33/logs",exist_ok=True)
print(f"opened step33 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
