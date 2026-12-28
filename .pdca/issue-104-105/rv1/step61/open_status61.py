#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step61-boundary.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA="75ab051b25b797e505d23377971f810fb7a838ce8475902d0245ca9542b9dea9"
PLAN_SHA="455b4ed93e37a1dbf68c9e7083eecc035208104313cfa0b5944df6c736169214"
HEAD="0581d61c0bc48ada74bfc9733b536a8ae54c5013"
OUTGOING="ses_d45372638ffeua5EXxavpFSQyJ"
MT="2026-12-28 09:07:48 +0500 / 09:07:52 +0500"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
assert SES!=OUTGOING, SES
pre=sha(STATUS); plan=sha(PLAN); ext=sha(EXT)
assert pre==BA, pre
assert plan==PLAN_SHA, plan
assert ext==BA, ext
assert os.path.getsize(STATUS)==2938935 and os.path.getsize(EXT)==2938935
top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert top==WT and br=="experiment/104-105-native-async" and head==HEAD, (top,br,head)
t=open(STATUS,encoding="utf-8").read()
assert "### Step 60\n" in t and "### Step 61\n" not in t
assert "Step 60 closed N=60/r=1/n=1/3" in t
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:240])
    t=t.replace(old,new,cnt)
rep("credited: pending (authorized NOT opened; критерии 105-ASYNC-DIAG-1..3 по plan-step61-boundary.md sha256 455b4ed93e37a1dbf68c9e7083eecc035208104313cfa0b5944df6c736169214;",
    f"credited: pending (opened N=61/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, 2938935/2938935; mtimes {MT}; superseding 6ebfcfb8… pair); критерии 105-ASYNC-DIAG-1..3 по plan-step61-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step61/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step61/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 61 (authorized, NOT opened by outgoing Step 60 writer ses_d45372638ffeua5EXxavpFSQyJ; boundary ACT record advances N=60→61 before fresh-executor opening;",
    f"Current step: 61 (opened N=61/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 60 writer {OUTGOING} idle/manual, no live handles; boundary ACT advance N=60→61 recorded by outgoing Step 60 writer before opening;")
# Phase/Cycle counters live at the end of the giant Current step line
assert t.count("Phase: DO   Cycle: 60   Plan revision: r1   Attempt: 1/3 (Step 60 opened at n=1 by fresh sole writer ses_d45372638ffeua5EXxavpFSQyJ")==1
t=t.replace("Phase: DO   Cycle: 60   Plan revision: r1   Attempt: 1/3 (Step 60 opened at n=1 by fresh sole writer ses_d45372638ffeua5EXxavpFSQyJ",
            f"Phase: DO   Cycle: 61   Plan revision: r1   Attempt: 1/3 (Step 61 opened at n=1 by fresh sole writer {SES} under N=61/r=1/n=1/3, manual; Step 60 opened at n=1 by fresh sole writer ses_d45372638ffeua5EXxavpFSQyJ",1)
assert t.count("шаг 61 authorized NOT opened;")>=1
t=t.replace("шаг 61 authorized NOT opened;", f"шаг 61 opened N=61/r=1/n=1/3 by fresh sole writer {SES};",1)
section=f"""### Step 61

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=61` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=60→61 записан outgoing writer'ом шага 60 до открытия; Step 60 closed N=60/r=1/n=1/3 принят только как teardown-wins при перекрытии с forced GC — teardown закрыл право на resume первым, forced GC завершился внутри overlap, доставленный callback отклонён без resume и без второго исхода, cleanup ровно один раз, verify 352/352; шаг 31 уже подтвердил один async-путь yield → Faulted → native fault, а шаг 58 защитил чтение Message на синхронной границе — разные свидетельства, ни одно не подтверждает async-доставку при сбое диагностики; приёмка A→B остаётся за порядком шага 29 после подтверждённого yield и не переносится на before или inline; #105 целиком не принят, кампания не done; Steps 1–60 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 61 — один воспроизводимый async fault после подтверждённого yield: реальный Task<int>, ожидаемый сгенерированной Kolt-корутиной, завершается исключением, у которого чтение Message выбрасывает вторичное исключение; сбой диагностики не должен подменить исходный исход Task или сорвать его доставку через native ABI (105-ASYNC-DIAG-1..3); фактический Kolt await приостанавливается на pending Task, после подтверждённого yield тот же Task переходит в Faulted с контролируемым исключением, чей accessor Message выбрасывает; реальный managed continuation напрямую вызывает native C ABI trampoline с opaque token, после единственного синхронизированного claim та же сгенерированная frame возобновляется один раз, native caller получает ровно один fault, относящийся к исходному Task, без ложного success, cancellation или managed unwinding через ABI; извлечение диагностики защищено или не зависит от проблемного accessor, свидетельство различает перехваченный сбой чтения Message и намеренный отказ читать его; Task handle, token, frame и любые удерживаемые данные ошибки действительны до последнего использования, приобретённые ресурсы освобождаются однократно, без повторного resume или обращения через retired token в этом порядке; прямой путь без libuv wakeup, выделенного ожидающего потока или Kolt scheduler, без синхронного ожидания и polling; другие async-порядки, миграция на fault-пути, произвольные диагностические accessor, конкурентный ABA и общая безопасность cleanup под forced GC не заявляются; только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов и принятых артефактов шагов 1–60` · status path: `.pdca/status/issue-104-105.md`
- goal: Async fault survives a diagnostic Message-read failure: after a confirmed yield the same real Task<int> transitions to Faulted with a controlled exception whose Message getter throws a secondary exception, and exactly one native fault belonging to the original Task is delivered through the C ABI after a single synchronized claim and one same-frame resume, with protected diagnostic extraction and exactly-once cleanup (105-ASYNC-DIAG-1..3; вердикт принадлежит CHECK, DO его не предрешает)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 61 DO, fresh sole writer {SES}; outgoing writer шага 60 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step61-boundary.md` (sha256 {PLAN_SHA}; критерии 105-ASYNC-DIAG-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 60 @{HEAD}, PRIMARY ATTESTATION step-61 boundary checkpoint pair sha256 {BA} (uncommitted source /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md, external /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md; identical on both copies, primary-computed; cmp exit 0, 2938935/2938935; mtimes {MT}; superseding 6ebfcfb8… pair; git HEAD 0581d61c0 step 60 ACT closed, local-only, ahead 30 of origin/experiment/104-105-native-async; ls-remote = 2b7842d99 step 30 — steps 31–60 unpushed; push needs fresh user show+approve)
- criteria: `105-ASYNC-DIAG-1`, `105-ASYNC-DIAG-2`, `105-ASYNC-DIAG-3` — точный текст в boundary PLAN шага 61, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 61)

.pdca/issue-104-105/rv1/plan-step61-boundary.md — полный дословный оригинал PLAN шага 61 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-ASYNC-DIAG-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 61: N=61/r=1/n=1/3 (advance N=60→61 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate; per-step/cumulative compat vs a35bd10c… из a35bd10c базы). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step61/).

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

- .pdca/status/issue-104-105.md → открытие шага 61 (память/координаты/Checkpoint/Step 61 record/Progress log); история шагов 1–60, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 61 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 60; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 61, cycle 61, r1, attempt 1).

"""
marker="\n## Campaign outcome\n"
assert marker in t and "### Step 61\n" not in t
t=t.replace(marker,"\n"+section+"## Campaign outcome\n",1)
row=f"{NOW} | DO | r1 | n=1 | DO started: Step 61 opened as fresh sole writer {SES} (N=61/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 61 boundary PLAN, criteria 105-ASYNC-DIAG-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, 2938935/2938935; mtimes {MT}; superseding 6ebfcfb8… pair); outgoing Step 60 writer {OUTGOING} idle/manual, no live handles; Step 60 closed N=60/r=1/n=1/3 preserved (accepted teardown-wins-under-GC scope only — teardown closed the resume right first, forced GC completed inside the overlap, delivered callback rejected without resume and without a second outcome, cleanup exactly once, verify 352/352; Step 31 confirmed one async yield->Faulted->native fault path and Step 58 protected Message reads on the synchronous boundary only — different evidence, neither confirms async diagnostic-failure delivery; A->B acceptance remains with the Step 29 scenario after confirmed yield, Step 56 does not extend it to before/inline; #105 whole NOT accepted, campaign not done); scope: ONE reproducible async fault after confirmed yield — the actual Kolt await suspends on the pending real Task<int>; after the proven yield acknowledgement the SAME Task transitions to Faulted with a controlled exception whose Message getter throws a secondary exception; the real managed continuation directly calls the native C ABI trampoline with the opaque token, after the single synchronized claim the same generated frame resumes exactly once, and the native caller receives exactly one fault belonging to the original Task with no false success, cancellation or managed unwinding through the ABI; diagnostic extraction is protected and independent of the problematic Message accessor, with evidence distinguishing a caught Message-read failure on the async path from an intentional decision not to read it; Task handle, token, frame and retained error data remain valid through last use, acquired resources are released exactly once with no repeated resume or retired-token access in this ordering; direct path without libuv wakeup, dedicated waiting thread or Kolt scheduler, no synchronous waiting or polling; no claim for other async orderings, migration on the fault path, arbitrary diagnostic accessors, concurrent ABA or general cleanup safety under forced GC; Context7 consulted before changed exception-boundary code (/websites/learn_microsoft_en-us_dotnet: TrySetException attempts to transition the underlying Task<TResult> into Faulted and binds the specified exception; Exception.Message is virtual and overridden in derived classes that control message content), codegraph consulted first for C# symbols (production frontend untouched and not the route; .pdca prototype not in the production index, facts verified by reading/compiler); pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, existing .NET environment recorded exactly, no provisioning/downloads/sudo; no commit before acceptance, no push/PR/fetch/tracking/publication | .pdca/status/issue-104-105.md (§Step 61); plan-step61-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t+="\n"
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"opened step61 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
