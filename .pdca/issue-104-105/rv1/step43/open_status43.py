#!/usr/bin/env python3
"""Fresh sole writer Step 43: open N=43/r=1/n=1 against primary-attested
boundary pair sha256 ac952d08... (transition N=42->43). Preserves history."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXT="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step43-boundary.md"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA="ac952d08cd96c1a08131d425b37c953f54b37dad4f7d5172cb61f4714dd62aeb"
PLAN_SHA="aa25457762bf35255b232ffae10ff2a285eb36e1f3c4b0272975b2032e8212d7"
HEAD="e1cf6e623dc50ece767aa1bbcdbf2d21eb3cf46a"
OUTGOING="ses_d4644cb92ffebeKsKrXOtnm6v2"
MT="2026-12-28 04:22:23 +0500 / 04:22:29 +0500"
SIZE=2043099
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_") and SES!=OUTGOING, SES
pre=sha(STATUS); plan=sha(PLAN); ext=sha(EXT)
assert pre==BA, pre
assert plan==PLAN_SHA, plan
assert ext==BA, ext
assert os.path.getsize(STATUS)==SIZE and os.path.getsize(EXT)==SIZE
cmp_rc=subprocess.run(["cmp",STATUS,EXT]).returncode
assert cmp_rc==0, cmp_rc
top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
st=subprocess.run(["git","status","--porcelain=v1"],cwd=WT,capture_output=True,text=True).stdout
assert top==WT and br=="experiment/104-105-native-async" and head==HEAD, (top,br,head)
bad=[ln for ln in st.splitlines() if ln.strip() and ".pdca/status/issue-104-105.md" not in ln and "step43/" not in ln]
assert not bad, bad
t=open(STATUS,encoding="utf-8").read()
assert "### Step 42\n" in t and "### Step 43\n" not in t
assert "Step 42 closed N=42/r=1/n=2/3" in t
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:240])
    t=t.replace(old,new,cnt)
rep("credited: pending (authorized NOT opened; критерии 105-CALLBACK-TIME-1..3 по plan-step43-boundary.md sha256 "+PLAN_SHA+";",
    f"credited: pending (opened N=43/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding affc3577… pair); критерии 105-CALLBACK-TIME-1..3 по plan-step43-boundary.md sha256 {PLAN_SHA};")
rep("→ evidence: .pdca/issue-104-105/rv1/step43/ (planned successor locator; overlay pdca-dotnet)",
    "→ evidence: .pdca/issue-104-105/rv1/step43/ (candidate in progress; overlay pdca-dotnet)")
rep("Current step: 43 (authorized, NOT opened by outgoing Step 42 writer "+OUTGOING+"; boundary ACT record advances N=42→43 before fresh-executor opening;",
    f"Current step: 43 (opened N=43/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; outgoing Step 42 writer {OUTGOING} idle/manual, no live handles; boundary ACT advance N=42→43 recorded by outgoing Step 42 writer before opening;")
rep("   Phase: DO   Cycle: 42   Plan revision: r1   Attempt: 2/3 (Step 42 corrective DO at n=2 started",
    f"   Phase: DO   Cycle: 43   Plan revision: r1   Attempt: 1/3 (Step 43 opened at n=1 by fresh sole writer {SES} under N=43/r=1/n=1/3, manual; Step 42 corrective DO at n=2 started")
assert t.count("шаг 43 authorized NOT opened;")>=1
t=t.replace("шаг 43 authorized NOT opened;", f"шаг 43 opened N=43/r=1/n=1/3 by fresh sole writer {SES};",1)
section=f"""### Step 43

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-dotnet`
- mode: `autonomous`
- cycle: `N=43` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=42→43 записан outgoing writer'ом шага 42 до открытия; Step 42 closed N=42/r=1/n=2/3 принят только как парная серия forced-GC/native-progress — 51206 строго внутренних marks в 425/444 окон, медиана строгой нижней границы 27392 итерации/паузу, managed-контроль 0/449, сопоставимые интервалы без forced GC; точные числа итераций и работа у краёв пауз не установлены, задержка входа в callback не измерялась: цепочка шага 40 подтверждена только функционально, разница +5.943 нс/вызов шага 41 не является замером reverse P/Invoke; #105 целиком не принят, кампания не done; Steps 1–42 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 43 — одна парная серия 105-S2: измерить задержку от нативной попытки reverse P/Invoke до первого наблюдаемого входа в managed callback, с forced blocking GC и без неё (105-CALLBACK-TIME-1..3); в обеих сериях одна и та же сгенерированная из Kolt цепочка managed → native → managed → native → managed с одинаковой нагрузкой и проверенным результатом, native-вход ordinary P/Invoke без SuppressGCTransition, измеряемый callback — реальный reverse P/Invoke, отличия от методики #62 явно; в forced-серии подтверждённая фактическая blocking collection и хотя бы одна попытка reverse P/Invoke внутри подтверждённой managed-паузы, попытка и первый вход в managed callback связаны с одним callback и окном паузы на общей либо откалиброванной временной шкале, границы вызова GC.Collect не заменяют границы паузы, попытки на неопределённых краях окна не засчитываются как подтверждённое перекрытие (105-CALLBACK-TIME-2); для обоих режимов задержка в нс на callback с подтверждённым входом от отметки непосредственно перед reverse P/Invoke до первой наблюдаемой отметки в managed callback, с числом пригодных наблюдений, разбросом, погрешностью сопоставления часов и вкладом измерительной обвязки, работа внутри callback и возврат из него не входят в интервал, неразличимый эффект отмечается как неубедительный, а не нулевой (105-CALLBACK-TIME-3); повторные серии после прогрева на одной сборке с одинаковыми границами измерения и входами, компиляция/startup/подготовка вне измеряемого вызова исключены, контроль без принудительной GC не объявляется свободным от обычной GC, порога задержки/ускорения нет; отдельная оценка transition overhead, batch crossover, lend/lend mutable, eligibility, containment исключений на отказных путях, безопасность конкурентного cleanup под GC и ABA не засчитываются; только изолированный эксперимент и свидетельства, без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; #105 не завершён` · status path: `.pdca/status/issue-104-105.md`
- goal: One paired 105-S2 series measuring the delay from the native reverse-P/Invoke attempt to first observable entry into the managed callback, under forced blocking GC versus a no-forced-GC control, on the same Kolt-generated managed→native→managed→native→managed chain with identical workload and verified result, attempts correlated to confirmed pause windows on a common or calibrated timeline (105-CALLBACK-TIME-1..3; вердикт принадлежит CHECK, DO его не предрешает)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 43 DO, fresh sole writer {SES}; outgoing writer шага 42 {OUTGOING} idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step43-boundary.md` (sha256 {PLAN_SHA}; критерии 105-CALLBACK-TIME-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK; полные оригиналы #104/#105), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 42 @{HEAD}, PRIMARY ATTESTATION step-43 boundary checkpoint pair (transition N=42→N=43) sha256 {BA} (uncommitted source /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md, external /home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md; identical on both copies, primary-computed; cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding affc3577… pair; git HEAD e1cf6e623 step 42 ACT closed, local-only, ahead 12 of origin/experiment/104-105-native-async; ls-remote = 2b7842d99 step 30 — steps 31–42 unpushed; push needs fresh user show+approve)
- criteria: `105-CALLBACK-TIME-1`, `105-CALLBACK-TIME-2`, `105-CALLBACK-TIME-3` — точный текст в boundary PLAN шага 43, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 43)

.pdca/issue-104-105/rv1/plan-step43-boundary.md — полный дословный оригинал PLAN шага 43 (sha256 {PLAN_SHA}; overlay pdca-dotnet, наследует pdca-coder; критерии 105-CALLBACK-TIME-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 43: N=43/r=1/n=1/3 (advance N=42→43 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (только изолированный эксперимент и свидетельства; без изменений артефактов #104, production-кода, штатной сборки или существующих тестовых контрактов; baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4: make verify-frontend exit 0, 32 passed, не full gate). Governing clause дословно: “Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics.”

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step43/).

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

- .pdca/status/issue-104-105.md → открытие шага 43 (память/координаты/Checkpoint/Step 43 record/Progress log); история шагов 1–42, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 43 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 42; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking/GitHub-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 43, cycle 43, r1, attempt 1).

"""
marker="\n## Campaign outcome\n"
assert marker in t and "### Step 43\n" not in t
t=t.replace(marker,"\n"+section+"## Campaign outcome\n",1)
row=f"{NOW} | DO | r1 | n=1 | DO started: Step 43 opened as fresh sole writer {SES} (N=43/r=1/n=1/3, manual, no elected adapters, overlay pdca-dotnet inheriting pdca-coder); plan ready (Step 43 boundary PLAN, criteria 105-CALLBACK-TIME-1..3, overlay pdca-dotnet; planner ses_d495c549affeIGzUPdT19y8OjG) logged at boundary; root confirmed /home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD {HEAD}, branch experiment/104-105-native-async before first status write; boundary pair attested pre-open sha256 {BA} (cmp exit 0, {SIZE}/{SIZE}; mtimes {MT}; superseding affc3577… pair); outgoing Step 42 writer {OUTGOING} idle/manual, no live handles; Step 42 closed N=42/r=1/n=2/3 preserved (accepted only the paired forced-GC/native-progress series — 51206 strictly-internal marks in 425/444 windows, median strict lower bound 27392 iterations/pause, managed control 0/449, comparable control intervals; exact iteration counts and pause-edge work not established; callback entry delay not measured: Step 40 chain confirmed functionally only and Step 41 +5.943 ns/call is not a reverse P/Invoke measurement; #105 whole not accepted, campaign not done); callback-delay path: one paired 105-S2 series measuring delay from the native attempt at reverse P/Invoke to first observable entry into the managed callback, with forced blocking GC and without it; both series execute the same Kolt-generated managed → native → managed → native → managed chain with identical workload and verified result, native entry ordinary P/Invoke without SuppressGCTransition, measured callback a real reverse P/Invoke, differences from #62 methodology stated; forced series confirms an actual blocking collection and at least one reverse-P/Invoke attempt inside a confirmed managed pause, attempt and entry correlated to the same callback and pause window on a common or calibrated timeline, GC.Collect call boundaries do not replace pause boundaries, attempts at uncertain window edges not counted as confirmed overlap; both modes report delay in ns per callback with confirmed entry, measured from the mark immediately before reverse P/Invoke to the first observable mark inside the managed callback, callback body work and return excluded; repeated post-warmup series on one build with identical measurement boundaries and inputs, compilation/startup/preparation outside the measured call excluded, usable observation counts/spread/clock-matching error/instrumentation contribution reported, indistinguishable effect marked inconclusive not zero, no-forced-GC control not declared free of ordinary GC, no delay/speedup threshold; no claim for separate transition overhead, batch crossover, lend/lend mutable, eligibility, failure-path exception containment, concurrent cleanup safety under GC, or ABA; accepted #104 and Steps 26–42 artifacts preserved; pinned user-local LLVM14 absolute paths with LD_LIBRARY_PATH/rpath caveat, existing .NET 10, no provisioning/downloads/sudo; no commit before acceptance, no push/PR/fetch/tracking changes/publication | .pdca/status/issue-104-105.md (§Step 43); plan-step43-boundary.md (sha256 {PLAN_SHA})\n"
if not t.endswith("\n"):
    t+="\n"
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"opened step43 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
