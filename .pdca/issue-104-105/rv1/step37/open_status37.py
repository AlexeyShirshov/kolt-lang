#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step37-boundary.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA="85db056f873947f8e7bdc3a417c3de7838e10eaa38c09e21d251b3e1f4662a10"
PLAN_SHA="de345bcbd3bae7eab3722917d614eb71815fcdc29bdcf7a183d70271a2ce75b2"
HEAD="5a43431cae97dc75780af9811b8f491644aee68b"
OUTGOING="ses_d46c42e5affeWyKXm1lz4mKQpO"
MT="2026-12-28 02:01:18 +0500 / 02:01:21 +0500"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
assert SES!=OUTGOING, SES
pre=sha(STATUS); plan=sha(PLAN); ext=sha(EXT)
assert pre==BA, pre
assert plan==PLAN_SHA, plan
assert ext==BA, ext
assert os.path.getsize(STATUS)==1666142 and os.path.getsize(EXT)==1666142
cmp_rc=subprocess.run(["cmp",STATUS,EXT]).returncode
assert cmp_rc==0, cmp_rc
top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert top==WT and br=="experiment/104-105-native-async" and head==HEAD, (top,br,head)
t=open(STATUS,encoding="utf-8").read()
assert "### Step 36\n" in t and "### Step 37\n" not in t
assert "Step 36 closed N=36/r=1/n=1/3" in t
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:240])
    t=t.replace(old,new,cnt)
rep("credited: pending (authorized NOT opened; критерии 105-MULTI-COMPLETE-1..3 по plan-step37-boundary.md sha256 de345bcbd3bae7eab3722917d614eb71815fcdc29bdcf7a183d70271a2ce75b2;",
    f"credited: pending (opened N=37/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, 1666142/1666142; mtimes {MT}; superseding f3f51c35… pair); критерии 105-MULTI-COMPLETE-1..3 по plan-step37-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step37/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step37/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 37 (authorized, NOT opened by outgoing Step 36 writer ses_d46c42e5affeWyKXm1lz4mKQpO; boundary ACT record advances N=36→37 before fresh-executor opening;",
    f"Current step: 37 (opened N=37/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 36 writer {OUTGOING} idle/manual, no live handles; boundary ACT advance N=36→37 recorded by outgoing Step 36 writer before opening;")
rep("   Phase: DO   Cycle: 36   Plan revision: r1   Attempt: 1/3 (Step 36 opened at n=1 by fresh sole writer ses_d46c42e5affeWyKXm1lz4mKQpO under N=36/r=1/n=1/3, manual; Step 35 opened at n=1 by fresh sole writer ses_d46d1682affeptD1X9QSwIEGIr under N=35/r=1/n=1/3, manual; Step 35 closed N=35/r=1/n=1/3 (ACT completed);",
    f"   Phase: DO   Cycle: 37   Plan revision: r1   Attempt: 1/3 (Step 37 opened at n=1 by fresh sole writer {SES} under N=37/r=1/n=1/3, manual; Step 36 opened at n=1 by fresh sole writer {OUTGOING} under N=36/r=1/n=1/3, manual; Step 36 closed N=36/r=1/n=1/3 (ACT completed); Step 35 opened at n=1 by fresh sole writer ses_d46d1682affeptD1X9QSwIEGIr under N=35/r=1/n=1/3, manual; Step 35 closed N=35/r=1/n=1/3 (ACT completed);")
assert t.count("шаг 37 authorized NOT opened;")>=1
t=t.replace("шаг 37 authorized NOT opened;", f"шаг 37 opened N=37/r=1/n=1/3 by fresh sole writer {SES};",1)
section=f"""### Step 37

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=37` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=36→37 записан outgoing writer'ом шага 36 до открытия; Step 36 closed N=36/r=1/n=1/3 принят только как два управляемых порядка конкуренции callback и teardown одной операции после подтверждённого yield, плюс свидетельство о времени жизни ownership record без изменения кандидата; это не проверка нескольких одновременно живых операций и не общая гарантия безопасности реестра; #105 целиком не принят; Steps 1–36 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 37 — конкурентное завершение двух независимых CLR Task: в одном процессе два сгенерированных из Kolt корутины ожидают два разных pending Task<int>; после подтверждения обоих yield попытки доставки успешных завершений перекрываются (явное перекрытие на разных OS-потоках, сериализация внутри защищённого участка допустима), и каждая корутина получает только свой результат (105-MULTI-COMPLETE-1..3); каждый managed continuation через native C ABI trampoline и свой opaque token получает единственный синхронизированный claim для своей frame, ровно один resume и один правильный нативный результат, входы/результаты различимы так, чтобы перестановка была заметна; каждая операция сохраняет собственные rooted handles и frame до последнего использования, завершение/cleanup одной не повреждает другую, ресурсы освобождаются однократно без concurrent resume/destroy или retired token; loop-affine работа только на владельце loop, прямой resume без libuv wakeup/polling/синхронного ожидания/выделенного ожидающего потока/Kolt scheduler; вывод ограничен двумя проверенными успешными завершениями, общая потокобезопасность реестра/ABA/GC-overlap/миграция по TIDs/измерения/смешанный прототип не заявляются, #105 не завершён; только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки и существующих тестовых контрактов` · status path: `.pdca/status/issue-104-105.md`
- goal: Two genuinely generated Kolt coroutines simultaneously pending on two distinct real CLR Task<int>s after acknowledged yields in one shared-adapter process, with overlapping delivery attempts for both successful completions across distinct OS threads, each receiving only its own result via its own opaque token/frame/single synchronized claim/exactly one resume (105-MULTI-COMPLETE-1..3; вердикт принадлежит CHECK, DO его не предрешает)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 37 DO, fresh sole writer {SES}; outgoing writer шага 36 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step37-boundary.md` (sha256 {PLAN_SHA}; критерии 105-MULTI-COMPLETE-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 36 @{HEAD}, PRIMARY ATTESTATION step-37 boundary checkpoint pair sha256 {BA} (uncommitted source /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md, external /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md; identical on both copies, primary-computed; cmp exit 0, 1666142/1666142; mtimes {MT}; superseding f3f51c35… pair; git HEAD {HEAD[:9]} step 36 ACT closed, local-only, ahead 6 of origin/experiment/104-105-native-async; ls-remote 2b7842d99 step 30 — steps 31–36 unpushed; push needs fresh user show+approve)
- criteria: `105-MULTI-COMPLETE-1`, `105-MULTI-COMPLETE-2`, `105-MULTI-COMPLETE-3` — точный текст в boundary PLAN шага 37, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 37)

.pdca/issue-104-105/rv1/plan-step37-boundary.md — полный дословный оригинал PLAN шага 37 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-MULTI-COMPLETE-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 37: N=37/r=1/n=1/3 (advance N=36→37 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений production compiler/frontend/backend/stdlib, штатной сборки, существующих тестовых контрактов и принятых артефактов #104/#105; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step37/).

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

- .pdca/status/issue-104-105.md → открытие шага 37 (память/координаты/Checkpoint/Step 37 record/Progress log); история шагов 1–36, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 37 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 36; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 37, cycle 37, r1, attempt 1).

"""
marker="\n## Campaign outcome\n"
assert marker in t and "### Step 37\n" not in t
t=t.replace(marker,"\n"+section+"## Campaign outcome\n",1)
row=f"{NOW} | DO | r1 | n=1 | DO started: Step 37 opened as fresh sole writer {SES} (N=37/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 37 boundary PLAN, criteria 105-MULTI-COMPLETE-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, 1666142/1666142; mtimes {MT}; superseding f3f51c35… pair); outgoing Step 36 writer {OUTGOING} idle/manual, no live handles; Step 36 closed N=36/r=1/n=1/3 preserved (accepted only concurrent callback-vs-teardown ownership race in both orders after confirmed yield with overlapping attempts for one operation, plus evidence-round proof that the retained ownership record is static scalar accounting holding no operation resource and separately acquired GCHandle/token/frames were released exactly once in both modes; neither proves multiple simultaneous operations or general registry safety: 105-TEARDOWN-RACE-1..3 met, #105 whole NOT accepted, campaign NOT done); multi-complete path: in one process two genuinely generated Kolt coroutines simultaneously pending on two distinct real CLR Task<int>s after acknowledged yields, overlapping delivery attempts for both successful completions across distinct OS threads (serialization inside a protected section acceptable), each Task -> opaque token -> frame -> single synchronized claim -> exactly one resume -> native result delivered exclusively to its own operation with distinguishable seeds/results so a swap is detectable; each operation retains its rooted handle/frame through last use, cleanup once with no interference, no repeated resume/destroy or use of a retired token, no lost wakeup; loop-affine work only on the loop owner; direct CLR continuation -> C ABI trampoline with no libuv wakeup/polling/synchronous wait/dedicated waiting thread/Kolt scheduler for delivery; no claim for simultaneous internal CAS for Task sources, migration proof from participant TIDs, general registry safety, ABA, GC overlap, measurements or mixed prototype (criteria cover only the two claimed successful completions from #105); Context7/codegraph consultation posture from the frozen route (codegraph called first for production C# symbols; production frontend untouched and not the route, .pdca prototype not in the production index, facts verified by reading/compiler); no production/normal-build/existing-test edits, no provisioning/downloads/sudo/new external dependencies, pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, no commit before acceptance, no push/PR/fetch/tracking/publication | .pdca/status/issue-104-105.md (§Step 37); plan-step37-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t+="\n"
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"opened step37 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
