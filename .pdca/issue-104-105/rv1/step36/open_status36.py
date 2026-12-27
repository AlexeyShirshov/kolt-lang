#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step36-boundary.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA="3aa671de1ee05a9963d1737bfacdfc90b2433c0aaf1d9c36bcfdc4ba477b7e15"
PLAN_SHA="96e7f92c9bbe82d9cede5ad4886cf39bb11854d8f28702b4559df9ef9d8ab891"
HEAD="1bfac8f95ab788ebdbb5db333193346bb4626e38"
OUTGOING="ses_d46d1682affeptD1X9QSwIEGIr"
MT="2026-12-28 01:40:02 +0500 / 01:40:10 +0500"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
assert SES!=OUTGOING, SES
pre=sha(STATUS); plan=sha(PLAN); ext=sha(EXT)
assert pre==BA, pre
assert plan==PLAN_SHA, plan
assert ext==BA, ext
assert os.path.getsize(STATUS)==1598491 and os.path.getsize(EXT)==1598491
top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert top==WT and br=="experiment/104-105-native-async" and head==HEAD, (top,br,head)
t=open(STATUS,encoding="utf-8").read()
assert "### Step 35\n" in t and "### Step 36\n" not in t
assert "Step 35 closed N=35/r=1/n=1/3" in t
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:240])
    t=t.replace(old,new,cnt)
rep("credited: pending (authorized NOT opened; критерии 105-TEARDOWN-RACE-1..3 по plan-step36-boundary.md sha256 96e7f92c9bbe82d9cede5ad4886cf39bb11854d8f28702b4559df9ef9d8ab891;",
    f"credited: pending (opened N=36/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, 1598491/1598491; mtimes {MT}; superseding 262a53ed… pair); критерии 105-TEARDOWN-RACE-1..3 по plan-step36-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step36/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step36/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 36 (authorized, NOT opened by outgoing Step 35 writer ses_d46d1682affeptD1X9QSwIEGIr; boundary ACT record advances N=35→36 before fresh-executor opening;",
    f"Current step: 36 (opened N=36/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 35 writer {OUTGOING} idle/manual, no live handles; boundary ACT advance N=35→36 recorded by outgoing Step 35 writer before opening;")
rep("   Phase: DO   Cycle: 35   Plan revision: r1   Attempt: 1/3 (Step 35 opened at n=1 by fresh sole writer ses_d46d1682affeptD1X9QSwIEGIr under N=35/r=1/n=1/3, manual; Step 34 closed N=34/r=1/n=1/3 (ACT completed);",
    f"   Phase: DO   Cycle: 36   Plan revision: r1   Attempt: 1/3 (Step 36 opened at n=1 by fresh sole writer {SES} under N=36/r=1/n=1/3, manual; Step 35 opened at n=1 by fresh sole writer {OUTGOING} under N=35/r=1/n=1/3, manual; Step 35 closed N=35/r=1/n=1/3 (ACT completed); Step 34 closed N=34/r=1/n=1/3 (ACT completed);")
assert t.count("шаг 36 authorized NOT opened;")>=1
t=t.replace("шаг 36 authorized NOT opened;", f"шаг 36 opened N=36/r=1/n=1/3 by fresh sole writer {SES};",1)
assert t.count("Step 36 authorized NOT opened)")==1, t.count("Step 36 authorized NOT opened)")
t=t.replace("Step 36 authorized NOT opened)", f"Step 36 opened N=36/r=1/n=1/3 by fresh sole writer {SES})")
section=f"""### Step 36

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=36` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=35→36 записан outgoing writer'ом шага 35 до открытия; Step 35 closed N=35/r=1/n=1/3 принят только как yield → forced GC при pending Task → completion → один resume → cleanup; шаг 34 проверил callback после завершённого teardown; ни одна из приёмок не доказывает безопасность перекрытия callback и teardown, наличие claim в generated IR само по себе не защищает весь жизненный цикл frame и handle; #105 целиком не принят; Steps 1–35 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 36 — безопасный handoff при перекрытии callback и teardown: два детерминированных подлинно перекрывающихся сценария для одной сгенерированной Kolt-корутины после подтверждённого yield — (A) callback выигрывает право на resume и один прямой resume той же frame завершает корректный результат, teardown ждёт и не уничтожает frame, пока продолжение ею пользуется; (B) teardown выигрывает/закрывает право на resume первым и тот же фактический CLR continuation затем безопасно отклоняется до доступа к освобождённому состоянию, без resume/второго исхода/повторного destroy (105-TEARDOWN-RACE-1..3); единый синхронизированный ownership/claim через callback и teardown в проверяемых путях; ресурсы действительны до последнего использования, освобождение ровно однократно, loop-affine операции на владельце loop; вывод ограничен двумя проверенными случаями; общая потокобезопасность реестра, ABA, GC-перекрытие, миграция/замеры/concurrent completions/смешанный прототип не заявляются; только изолированный эксперимент и свидетельства, без изменений production-кода, штатной сборки, существующих тестовых контрактов и принятых артефактов шагов 1–35` · status path: `.pdca/status/issue-104-105.md`
- goal: Safe resolution of competition between the real registered CLR continuation and a teardown request for one suspended generated Kolt coroutine after confirmed yield (105-TEARDOWN-RACE-1..3): both winning orders with genuinely overlapping attempts on distinct OS threads bound to the same Task/token/frame — callback-wins gives exactly one direct resume of the same frame with the correct result while teardown waits and does not destroy the in-use frame, teardown-wins closes the resume right first and the same actual CLR continuation is then safely refused before freed-state access with no resume, second outcome or repeat destroy; unified synchronized ownership/claim across callback and teardown in the tested paths, resources valid through last use, exactly-once cleanup, loop-affine work on the loop owner (вердикт принадлежит CHECK, DO его не предрешает)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 36 DO, fresh sole writer {SES}; outgoing writer шага 35 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step36-boundary.md` (sha256 {PLAN_SHA}; критерии 105-TEARDOWN-RACE-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 35 @{HEAD}, PRIMARY ATTESTATION step-36 boundary checkpoint pair sha256 {BA} (uncommitted source /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md, external /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md; identical on both copies, primary-computed; cmp exit 0, 1598491/1598491; mtimes {MT}; superseding 262a53ed… pair; git HEAD 1bfac8f95 step 35 ACT closed, local-only, ahead 5 of origin/experiment/104-105-native-async; ls-remote 2b7842d99 step 30; steps 31–35 unpushed; push needs fresh user show+approve)
- criteria: `105-TEARDOWN-RACE-1`, `105-TEARDOWN-RACE-2`, `105-TEARDOWN-RACE-3` — точный текст в boundary PLAN шага 36, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 36)

.pdca/issue-104-105/rv1/plan-step36-boundary.md — полный дословный оригинал PLAN шага 36 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-TEARDOWN-RACE-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 36: N=36/r=1/n=1/3 (advance N=35→36 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений production compiler/frontend/backend/stdlib, штатной сборки, существующих тестовых контрактов и принятых артефактов #104/#105; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step36/).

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

- .pdca/status/issue-104-105.md → открытие шага 36 (память/координаты/Checkpoint/Step 36 record/Progress log); история шагов 1–35, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 36 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 35; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 36, cycle 36, r1, attempt 1).

"""
marker="\n## Campaign outcome\n"
assert marker in t and "### Step 36\n" not in t
t=t.replace(marker,"\n"+section+"## Campaign outcome\n",1)
row=f"{NOW} | DO | r1 | n=1 | DO started: Step 36 opened as fresh sole writer {SES} (N=36/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 36 boundary PLAN, criteria 105-TEARDOWN-RACE-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, 1598491/1598491; mtimes {MT}; superseding 262a53ed… pair); outgoing Step 35 writer {OUTGOING} idle/manual, no live handles; Step 35 closed N=35/r=1/n=1/3 preserved (accepted only yield -> forced GC at pending Task -> completion -> one resume of the same frame returning seed+35 -> exactly-once cleanup before exit, with the same Task still WaitingForActivation when the forced gen2 GC completed; Step 34 verified callback after completed teardown; neither acceptance proves callback/teardown overlap safety, and a claim in generated IR alone does not protect the whole frame/handle lifecycle: 105-GC-LIFETIME-1..3 met, #105 whole NOT accepted, campaign not done); teardown-race path: two deterministic genuinely overlapping post-yield scenarios for one same generated Kolt coroutine — (A) registered CLR continuation enters the ownership protocol and wins, exactly one direct resume of the same frame completes the correct result, teardown waits/does not destroy while the continuation uses the frame; (B) teardown enters first/closes the resume right, the same actual CLR continuation is then safely refused before freed-state access with no resume/second outcome/repeat destroy; events correlate the same Task/token/frame, confirmed yield, attempt boundaries and distinct OS TIDs, not a sequential/late ordered Step-34 case; unified synchronized ownership/claim across callback and teardown needed in the tested paths, resources valid through last use, exactly-once cleanup, loop-affine operations on the loop owner; if a deterministic overlap cannot be established with changed host/bridge within the isolated prototype, report the exact limitation rather than a sequential substitution; no claim for general registry safety, ABA, GC overlap, migration/error measurements/mixed, and retired token identity is not automatically proof if reuse is introduced (criteria cover only the two claimed cases from #105); Context7/codegraph consultation posture from the frozen route (codegraph called first for production C# symbols; production frontend untouched and not the route, .pdca prototype not in the production index, facts verified by reading/compiler); no production/normal-build/existing-test edits, no provisioning/downloads/sudo/new external dependencies, pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, no commit before acceptance, no push/PR/fetch/tracking/publication | .pdca/status/issue-104-105.md (§Step 36); plan-step36-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t+="\n"
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"opened step36 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
