#!/usr/bin/env python3
import datetime, hashlib, os, re, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step17-boundary.md"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d48382fb1ffeEfaJUO1xwf6Hh3")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(STATUS); plan=sha(PLAN)
assert pre=="2e7e37b4b956fff7b96401cd0cbfd2739568f4acbeb417553c9ee301811cea26", pre
assert plan=="e481311dfa723b90cf8194d81bcbd0af2d089e887418a7741c56846d43b9a588", plan
t=open(STATUS).read()
def rep(old,new,cnt=1):
    global t
    assert old in t, old[:120]
    t=t.replace(old,new,cnt)
rep("credited: pending (authorized NOT opened;",
    f"credited: pending (opened N=17/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 2e7e37b4b956fff7b96401cd0cbfd2739568f4acbeb417553c9ee301811cea26 (cmp exit 0, 626656/626656; mtimes 2026-12-27 18:53:13 +0500 / 18:53:17 +0500; log: .pdca/issue-104-105/rv1/logs/external-checkpoint-copy-boundary-step17.log);")
rep("(planned successor locator; overlay pdca-coder)","(candidate in progress; overlay pdca-coder)")
rep("Current step: 17 (authorized, NOT opened by outgoing Step 16 writer ses_d484ed11affeCbGBy5MbeHk0pF; boundary ACT record advances N=16→N=17 before fresh-executor opening)",
    f"Current step: 17 (opened N=17/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 2e7e37b4b956fff7b96401cd0cbfd2739568f4acbeb417553c9ee301811cea26; boundary ACT advance N=16→N=17 recorded by outgoing Step 16 writer ses_d484ed11affeCbGBy5MbeHk0pF before opening; Step 16 closed N=16/r=1/n=2/3 preserved)")
rep("; Step 17 authorized NOT opened\nNext-step seed:", "; Step 17 opened at n=1 by fresh sole writer "+SES+" under N=17/r=1/n=1/3, manual)\nNext-step seed:")
rep("Step 16 closed N=16/r=1/n=2/3 (ACT completed); boundary ACT advances N=16→N=17; Step 17 authorized NOT opened)",
    f"Step 16 closed N=16/r=1/n=2/3 (ACT completed); boundary ACT advances N=16→N=17; Step 17 opened N=17/r=1/n=1/3 by fresh sole writer {SES})")
anchor="Step17-boundary refresh этого диспетча: копия этого финального boundary status в тот же внешний путь сразу после записи; доказательство — logs/external-checkpoint-copy-boundary-step17.log (cp/cmp exits, пути, UTC, оба хеша, размеры, HEAD/branch); аттестация этой пары PENDING primary, до неё reliance нет."
assert anchor in t
t=t.replace(anchor, anchor+f" Boundary-пара затем ATTESTED primary (sha256 2e7e37b4b956fff7b96401cd0cbfd2739568f4acbeb417553c9ee301811cea26 на обеих копиях, cmp exit 0, 626656/626656; mtimes 2026-12-27 18:53:13 +0500 / 18:53:17 +0500; log: logs/external-checkpoint-copy-boundary-step17.log) — superseding f99be591… pair; Step 17 opened at n=1 by fresh sole writer {SES} под N=17/r=1/n=1/3 против этой пары.",1)
section=f"""### Step 17

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-coder`
- mode: `autonomous`
- cycle: `N=17` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=16→N=17 записан outgoing writer'ом шага 16 до открытия; Step 16 closed N=16/r=1/n=2/3, Steps 1–16 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 17 — матрица O0/O2 × прямой/косвенный вызов × две ABI-совместимые цели на одном успешном чтении: обе цели — один ABI вызова и разный объём live state до suspension, реально нужный после resume; прямой и runtime-selected вызов каждой цели при O0 и O2 с фактическим coroutine lowering в обоих; машинный код сохраняет косвенный входной вызов выбранной цели; storage цели при неизвестной цели; IR/машинный код/размер кода по явной сопоставимой области по ячейкам, retained spills/inlining/elision где наблюдаемы; фактические frame allocations/read и запрошенные frame bytes/read по ячейкам после прогрева, размер/выравнивание persistent frame отдельно; время suspend/resume и native stack не заявляются; без #105, production/normal-build/существующих тестов` · status path: `.pdca/status/issue-104-105.md`
- goal: собрать одну воспроизводимую сравнительную матрицу 8 ячеек с фактическим lowering, runtime-выбором второй цели, косвенным входным вызовом в машинном коде и измеренными frame-аллокациями/байтами на чтение по ячейкам, не выдавая timing/native stack/#105 за доказанные (§PLAN record шага 17 и §Original task авторитетны)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 17 DO, fresh sole writer {SES}; outgoing writer шага 16 ses_d484ed11affeCbGBy5MbeHk0pF idle/manual)` · context refs: `.pdca/issue-104-105/rv1/plan-step17-boundary.md` (sha256 e481311dfa723b90cf8194d81bcbd0af2d089e887418a7741c56846d43b9a588; критерии 104-INDIRECT-MATRIX-1..4), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 16 @708961da585d796a4e87c955e0f006bb785ff450 (step16/src/host.cpp sha256 f545ec6473bbc397fa2909042d99c837a621cbfbf30143e5dbbbfdcf0bec781f; step16/observation-step16.md sha256 d6c95384114898a8059487882614d37ff6f865c43814ff266578d7284aa881e0; step9/src/gen.cpp sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; step9/ir/post-lowering.ll sha256 7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df), PRIMARY ATTESTATION step-17 boundary checkpoint pair sha256 2e7e37b4b956fff7b96401cd0cbfd2739568f4acbeb417553c9ee301811cea26 (cmp exit 0, 626656/626656; mtimes 2026-12-27 18:53:13 +0500 / 18:53:17 +0500; log: .pdca/issue-104-105/rv1/logs/external-checkpoint-copy-boundary-step17.log), primary provisioning attestation `rv1/provisioning-resume-attestation-step9.md` (exact primary log `rv1/logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070; pinned kit 1:14.0.0-1ubuntu1.1 в ~/.local/llvm-14)`
- criteria: `104-INDIRECT-MATRIX-1..4` — точный текст в boundary PLAN шага 17, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 17)

.pdca/issue-104-105/rv1/plan-step17-boundary.md — полный дословный оригинал PLAN шага 17 (sha256 e481311dfa723b90cf8194d81bcbd0af2d089e887418a7741c56846d43b9a588; overlay pdca-coder; критерии 104-INDIRECT-MATRIX-1..4). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 17: N=17/r=1/n=1/3 (advance N=16→N=17 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4; специального согласия на правку существующих тестов нет).

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step17/).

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

- .pdca/status/issue-104-105.md → открытие шага 17 (память/координаты/Checkpoint/Step 17 record/Progress log); история шагов 1–16, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 17 opening; boundary pair attested pre-open sha256 2e7e37b4…811cea26), tracked в HEAD 708961da585d796a4e87c955e0f006bb785ff450 как принятый шаг 16; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 17, cycle 17, r1, attempt 1).

"""
marker="\n## Campaign outcome\n"
assert marker in t and "### Step 17\n" not in t
t=t.replace(marker,"\n"+section+"## Campaign outcome\n",1)
row=f"{NOW} | DO | r1 | n=1 | DO started: Step 17 opened as fresh sole writer {SES} (N=17/r=1/n=1/3, manual, no elected adapters); full 8-cell matrix O0/O2 x direct/runtime-indirect x two same-ABI generated targets with distinct actual live state on the same real read; genuine LLVM lowering in both variants, per-cell execution/resume/cleanup/data and retained indirect entry call (not merely coroutine resumer), explicit comparable code scope and layout/alignment, unknown-target allocation obligations and runtime frame allocations/requested bytes after warmup bound to artifacts/source; no timing/native-stack/#105/unobserved-inlining-elision claims; accepted Step 16 and earlier artifacts preserved, Step 16 control distinguished only if conditions match; pinned LLVM14 1:14.0.0-1ubuntu1.1 user-local, no provisioning/downloads/sudo/production-contract changes; no commit before acceptance, no push/PR/fetch/tracking/publication | .pdca/status/issue-104-105.md (§Step 17); plan-step17-boundary.md (sha256 e481311dfa723b90cf8194d81bcbd0af2d089e887418a7741c56846d43b9a588)\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w").write(t)
print(f"opened step17 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
