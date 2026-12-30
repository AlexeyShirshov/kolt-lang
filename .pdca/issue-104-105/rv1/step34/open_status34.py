#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step34-boundary.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA="39782d5101d9bd6806e82a073754e7cfaef93a38b3ba63e129da3d532817dd3e"
PLAN_SHA="0b38a27f2585d267ff9031dbf5bf98fc8c652adb9cc662399fffb875c114b08c"
HEAD="3a6f370982e2d331b41f43ca3a8f1aadb8b2fe0b"
OUTGOING="ses_d46ee7ff7ffe4r0hJJZfKEW3m2"
MT="2026-12-28 01:09:52 +0500 / 01:09:59 +0500"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
assert SES!=OUTGOING, SES
pre=sha(STATUS); plan=sha(PLAN); ext=sha(EXT)
assert pre==BA, pre
assert plan==PLAN_SHA, plan
assert ext==BA, ext
assert os.path.getsize(STATUS)==1475109 and os.path.getsize(EXT)==1475109
top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert top==WT and br=="experiment/104-105-native-async" and head==HEAD, (top,br,head)
t=open(STATUS,encoding="utf-8").read()
assert "### Step 33\n" in t and "### Step 34\n" not in t
assert "Step 33 closed N=33/r=1/n=1/3" in t
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:240])
    t=t.replace(old,new,cnt)
rep(f"credited: pending (authorized NOT opened; критерии 105-LATE-CALLBACK-1..3 по plan-step34-boundary.md sha256 {PLAN_SHA};",
    f"credited: pending (opened N=34/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, 1475109/1475109; mtimes {MT}; superseding b80d96a1… pair); критерии 105-LATE-CALLBACK-1..3 по plan-step34-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step34/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step34/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 34 (authorized, NOT opened by outgoing Step 33 writer ses_d46ee7ff7ffe4r0hJJZfKEW3m2; boundary ACT record advances N=33→N=34 before fresh-executor opening;",
    f"Current step: 34 (opened N=34/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 33 writer {OUTGOING} idle/manual, no live handles; boundary ACT advance N=33→N=34 recorded by outgoing Step 33 writer before opening;")
rep("   Phase: DO   Cycle: 33   Plan revision: r1   Attempt: 1/3 (Step 33 opened at n=1 by fresh sole writer ses_d46ee7ff7ffe4r0hJJZfKEW3m2 under N=33/r=1/n=1/3, manual; Step 32 closed N=32/r=1/n=1/3 (ACT completed);",
    f"   Phase: DO   Cycle: 34   Plan revision: r1   Attempt: 1/3 (Step 34 opened at n=1 by fresh sole writer {SES} under N=34/r=1/n=1/3, manual; Step 33 closed N=33/r=1/n=1/3 (ACT completed); Step 32 closed N=32/r=1/n=1/3 (ACT completed);")
assert t.count("шаг 34 authorized NOT opened;")>=1
t=t.replace("шаг 34 authorized NOT opened;", f"шаг 34 opened N=34/r=1/n=1/3 by fresh sole writer {SES};",1)
assert t.count("Step 34 authorized NOT opened)")==1, t.count("Step 34 authorized NOT opened)")
t=t.replace("Step 34 authorized NOT opened)", f"Step 34 opened N=34/r=1/n=1/3 by fresh sole writer {SES})")
anchor="Step34-boundary refresh этого диспетча: копия этого финального boundary status в тот же внешний путь сразу после записи; доказательство — logs/external-checkpoint-copy-boundary-step34.log (cp/cmp exits, пути, UTC, оба хеша, размеры, HEAD/branch); аттестация этой пары PENDING primary, до неё reliance нет."
assert t.count(anchor)==1, t.count(anchor)
t=t.replace(anchor, anchor+f" Boundary-пара затем ATTESTED primary (sha256 {BA} на обеих копиях, cmp exit 0, 1475109/1475109; mtimes {MT}); Step 34 opened at n=1 by fresh sole writer {SES} под N=34/r=1/n=1/3 против этой пары.",1)
section=f"""### Step 34

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=34` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=33→N=34 записан outgoing writer'ом шага 33 до открытия; Step 33 closed N=33/r=1/n=1/3 принят только как перекрытие попыток success и cancellation после yield, не одновременное исполнение внутренних CAS; cleanup шёл после возврата trampoline; поздний callback после teardown не проверялся; одиночный claim и последовательные retired-token probes не доказывают конкурентную безопасность; #105 целиком не принят; Steps 1–33 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 34 — безопасная обработка CLR callback после teardown: один контролируемый сценарий позднего callback, когда после teardown приостановленной операции настоящий CLR Task завершается и ранее зарегистрированное продолжение получает уведомление; корутина из фактического Kolt-исходника регистрирует continuation на pending Task и подтверждённо уступает управление; операция проходит teardown, frame уничтожается; после этого тот же CLR Task завершается и фактически вызывает ранее зарегистрированное continuation; позднее уведомление безопасно отклоняется до обращения к освобождённому состоянию, не получает resume, не выдаёт второй терминальный исход и не запускает повторный destroy; для ещё живых операций сохраняется принятый прямой CLR → native путь; у операции один терминальный исход, приобретённые frame и handles освобождаются однократно после последнего использования, данные для безопасного отклонения отделены по сроку жизни от уничтоженной frame (105-LATE-CALLBACK-1..3); этот шаг проверяет callback после teardown, а не их конкурентное исполнение; гонки с release/destroy, ABA, forced GC, concurrent completions, метрики и смешанный синхронный прототип не заявляются и не засчитываются; только изолированный эксперимент и свидетельства, без изменений production-кода, штатной сборки, существующих тестовых контрактов и принятых артефактов шагов 1–33` · status path: `.pdca/status/issue-104-105.md`
- goal: Late CLR callback after teardown safely rejected from actual Kolt source through native ABI (105-LATE-CALLBACK-1..3): a generated Kolt coroutine registers a continuation on a real pending CLR Task and control is confirmed yielded; teardown destroys the frame and releases operation state (any callback-needed data separated in lifetime as documented); only then does the same CLR Task terminally complete and actually invoke the earlier registered continuation; the late notification is refused before any access to destroyed frame/state, granting no resume, no second terminal outcome and no repeat destroy, with identity-bound direct observation (not a manual trampoline probe or mere absence of callback); still-live operations keep the accepted direct CLR-to-native path; one terminal outcome in the tested scenario, acquired frame/handles freed exactly once after last use; commands, versions, target and exit codes recorded (вердикт принадлежит CHECK, DO его не предрешает)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 34 DO, fresh sole writer {SES}; outgoing writer шага 33 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step34-boundary.md` (sha256 {PLAN_SHA}; критерии 105-LATE-CALLBACK-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 33 @{HEAD}, PRIMARY ATTESTATION step-34 boundary checkpoint pair sha256 {BA} (uncommitted source /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md, external /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md; identical on both copies, primary-computed; cmp exit 0, 1475109/1475109; mtimes {MT}; superseding b80d96a1… pair; git HEAD 3a6f37098 step 33 ACT closed, local-only, ahead 3 of origin/experiment/104-105-native-async, ls-remote 2b7842d99 step 30, steps 31-33 unpushed, push needs fresh user show+approve, primary no push/PR)
- criteria: `105-LATE-CALLBACK-1`, `105-LATE-CALLBACK-2`, `105-LATE-CALLBACK-3` — точный текст в boundary PLAN шага 34, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 34)

.pdca/issue-104-105/rv1/plan-step34-boundary.md — полный дословный оригинал PLAN шага 34 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-LATE-CALLBACK-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 34: N=34/r=1/n=1/3 (advance N=33→N=34 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений production compiler/frontend/backend/stdlib, штатной сборки, существующих тестовых контрактов и принятых артефактов #104/#105; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step34/).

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

- .pdca/status/issue-104-105.md → открытие шага 34 (память/координаты/Checkpoint/Step 34 record/Progress log); история шагов 1–33, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 34 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 33; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 34, cycle 34, r1, attempt 1).

"""
marker="\n## Campaign outcome\n"
assert marker in t and "### Step 34\n" not in t
t=t.replace(marker,"\n"+section+"## Campaign outcome\n",1)
row=f"{NOW} | DO | r1 | n=1 | DO started: Step 34 opened as fresh sole writer {SES} (N=34/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 34 boundary PLAN, criteria 105-LATE-CALLBACK-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, 1475109/1475109; mtimes {MT}; superseding b80d96a1… pair); outgoing Step 33 writer {OUTGOING} idle/manual, no live handles; Step 33 closed N=33/r=1/n=1/3 preserved (accepted only overlapping success/cancellation attempt intervals after proven yield with exactly one winner per run, simultaneous internal TCS CAS explicitly NOT claimed, exactly one claim/resume/terminal outcome per run, DT_TEXTREL confirmed non-blocking; cleanup ran after trampoline return and a late callback after teardown was NOT verified, single claim and sequential retired-token probes do not prove concurrent safety: 105-CANCEL-RACE-1..3 met, #105 whole NOT accepted, campaign not done); late-callback path: one controlled ordered sequence — generated Kolt coroutine registers continuation on the same real pending CLR Task, control confirmed yielded (ack deferred, loop dispatches pending), teardown on loop-owner A destroys child/parent frames and releases token+adapter handle while the same Task is still WaitingForActivation (callback-needed retired snapshot separated in bridge registry/managed closure, documented), and only then the same Task completes and actually invokes the earlier registered continuation; late notification must be safely refused before any access to destroyed frame/state (no resume claim, no second terminal outcome, no repeat destroy) with identity-bound direct observation of the actual continuation delivery, not a manual trampoline probe or absence of callback; still-live operations keep the accepted direct CLR-to-native path (sequential cancel/fault/after/race regressions preserved without late credit); no claim of simultaneous race/ABA/GC safety, only this ordered late callback; Context7 consulted before new APIs (/websites/learn_microsoft_en-us_dotnet: a continuation registered on a pending task is not scheduled until the antecedent completes, ExecuteSynchronously runs on the thread causing the final transition unless the TCS uses RunContinuationsAsynchronously which queues continuations asynchronously), codegraph consulted first for C# symbols (production frontend untouched and not the route; .pdca prototype not in index, facts verified by reading/compiler); no production/normal-build/existing-test edits, no provisioning/downloads/sudo/new external dependencies, pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, no commit before acceptance, no push/PR/fetch/tracking/publication | .pdca/status/issue-104-105.md (§Step 34); plan-step34-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t+="\n"
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"opened step34 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
