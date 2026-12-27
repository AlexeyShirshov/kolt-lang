#!/usr/bin/env python3
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step19-boundary.md"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d47fd0cfdffe1kkEOxFOcoOW9v")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA="11525daf447c36bad0467cbb15164a31c7fea66b5c9a0ef787f26b1053e31314"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(STATUS); plan=sha(PLAN)
assert pre==BA, pre
assert plan=="b328a03ba9ccaa4e1024845c4ec07700f8e1fd173be0817b8f0fbf32a76550d8", plan
assert SES!="ses_d481fa8eeffecjHp6uiqWj3o46", SES
t=open(STATUS).read()
def rep(old,new,cnt=1):
    global t
    assert old in t, old[:160]
    t=t.replace(old,new,cnt)
# 1) Steps index line (step 19 segment)
rep("credited: pending (authorized NOT opened; критерии 104-STACK-1..3 по plan-step19-boundary.md sha256 b328a03ba9ccaa4e1024845c4ec07700f8e1fd173be0817b8f0fbf32a76550d8; native stack для entry/resume/destroy на восьми вариантах матрицы, overlay pdca-coder)",
    f"credited: pending (opened N=19/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, 729015/729015; mtimes 2026-12-27 19:57:47 +0500 / 19:57:58 +0500; log: .pdca/issue-104-105/rv1/logs/external-checkpoint-copy-boundary-step19.log; superseding 79b67a07… pair); критерии 104-STACK-1..3 по plan-step19-boundary.md sha256 b328a03ba9ccaa4e1024845c4ec07700f8e1fd173be0817b8f0fbf32a76550d8; native stack для entry/resume/destroy на восьми вариантах матрицы, overlay pdca-coder")
rep("(planned successor locator; overlay pdca-coder)","(candidate in progress; overlay pdca-coder)")
# 2) Current step line
rep("Current step: 19 (authorized, NOT opened by outgoing Step 18 writer ses_d481fa8eeffecjHp6uiqWj3o46; boundary ACT record advances N=18→N=19 before fresh-executor opening; Step 18 closed N=18/r=1/n=3/3 preserved;",
    f"Current step: 19 (opened N=19/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; boundary ACT advance N=18→N=19 recorded by outgoing Step 18 writer ses_d481fa8eeffecjHp6uiqWj3o46 before opening; Step 18 closed N=18/r=1/n=3/3 preserved;")
rep("   Phase: ACT   Cycle: 18   Plan revision: r1   Attempt: 3/3 (",
    "   Phase: DO   Cycle: 19   Plan revision: r1   Attempt: 1/3 (Step 19 opened at n=1 by fresh sole writer "+SES+" under N=19/r=1/n=1/3, manual; ")
rep("; Step 19 authorized NOT opened)\nNext-step seed:",
    f"; Step 18 closed N=18/r=1/n=3/3 (ACT completed); boundary ACT record advances N=18→N=19 before fresh-executor opening; Step 19 opened N=19/r=1/n=1/3 by fresh sole writer {SES})\nNext-step seed:")
# 3) Overlay line
rep("Overlay: pdca-coder (шаги 2–5, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18; шаги 1, 6, 7 — none)",
    "Overlay: pdca-coder (шаги 2–5, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19; шаги 1, 6, 7 — none)")
# 4) Stop verdict ending
rep("boundary ACT advances N=18→N=19; Step 19 authorized NOT opened)",
    f"boundary ACT advances N=18→N=19; Step 19 opened N=19/r=1/n=1/3 by fresh sole writer {SES})")
# 5) Checkpoint anchor
anchor="Step19-boundary refresh этого диспетча: копия этого финального boundary status в тот же внешний путь сразу после записи; доказательство — logs/external-checkpoint-copy-boundary-step19.log (cp/cmp exits, пути, UTC, оба хеша, размеры, HEAD/branch); аттестация этой пары PENDING primary, до неё reliance нет."
assert anchor in t
t=t.replace(anchor, anchor+f" Boundary-пара затем ATTESTED primary (sha256 {BA} на обеих копиях, cmp exit 0, 729015/729015; mtimes 2026-12-27 19:57:47 +0500 / 19:57:58 +0500; log: logs/external-checkpoint-copy-boundary-step19.log) — superseding 79b67a07… pair; Step 19 opened at n=1 by fresh sole writer {SES} под N=19/r=1/n=1/3 против этой пары.",1)
section=f"""### Step 19

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-coder`
- mode: `autonomous`
- cycle: `N=19` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=18→N=19 записан outgoing writer'ом шага 18 до открытия; Step 18 closed N=18/r=1/n=3/3, Steps 1–18 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 19 — один сравнительный отчёт по native stack для entry, resume и destroy сгенерированной корутины на восьми ячейках O0/O2 × direct/runtime-indirect × small/large с сопоставимым управляемым завершением без файлового I/O: фактически исполнены entry до приостановленного возврата, resume до возврата продолжения и destroy в каждой ячейке, lowering в обоих уровнях, косвенный входной вызов остаётся косвенным в измеряемом коде; отдельно статические оценки по фазам с границей анализа и явными неизвестными верхними границами (не ноль), отдельно наблюдённые пики дополнительной глубины native stack относительно исходного уровня перед вызовом на том же потоке для каждой фазы и ячейки; persistent frame 40/72 B alignment 8 B указан отдельно и не подменяет stack; наблюдаемый пик не является доказанным worst case; неизвестные вклады помечаются явно, не как ноль; compilation/startup/wait между фазами и стеки других потоков вне области; выводы ограничены проверенным x86_64-pc-linux-gnu стендом; без production/normal-build/существующих тестов` · status path: `.pdca/status/issue-104-105.md`
- goal: per-phase static estimates and observed same-thread extra native-stack depth for entry/resume/destroy × all eight cells separately from persistent frame, phase baselines and run success bound to generated executable artifact, scope and uncertainty (incl. nested calls, possible below-SP/red-zone use, measurement overhead, unknown max not 0) (§PLAN record шага 19 и §Original task авторитетны)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 19 DO, fresh sole writer {SES}; outgoing writer шага 18 ses_d481fa8eeffecjHp6uiqWj3o46 idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step19-boundary.md` (sha256 b328a03ba9ccaa4e1024845c4ec07700f8e1fd173be0817b8f0fbf32a76550d8; критерии 104-STACK-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 18 @0cac535ee3db86f8ab8969e720f68cd8e31b8f04 и Step 17 (step17/src/gen17.cpp sha256 8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638; step17/ir/post-lowering.ll sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551; step18/src/host.cpp sha256 8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9 как контролируемый hook-хост-преемник), PRIMARY ATTESTATION step-19 boundary checkpoint pair sha256 {BA} (cmp exit 0, 729015/729015; mtimes 2026-12-27 19:57:47 +0500 / 19:57:58 +0500; log: .pdca/issue-104-105/rv1/logs/external-checkpoint-copy-boundary-step19.log), primary provisioning attestation `rv1/provisioning-resume-attestation-step9.md` (exact primary log `rv1/logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070; pinned kit 1:14.0.0-1ubuntu1.1 в ~/.local/llvm-14)`
- criteria: `104-STACK-1..3` — точный текст в boundary PLAN шага 19, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 19)

.pdca/issue-104-105/rv1/plan-step19-boundary.md — полный дословный оригинал PLAN шага 19 (sha256 b328a03ba9ccaa4e1024845c4ec07700f8e1fd173be0817b8f0fbf32a76550d8; overlay pdca-coder; критерии 104-STACK-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 19: N=19/r=1/n=1/3 (advance N=18→N=19 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4; специального согласия на правку существующих тестов нет).

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step19/).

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

- .pdca/status/issue-104-105.md → открытие шага 19 (память/координаты/Checkpoint/Step 19 record/Progress log); история шагов 1–18, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 19 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD 0cac535ee3db86f8ab8969e720f68cd8e31b8f04 как принятый шаг 18; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 19, cycle 19, r1, attempt 1).

"""
marker="\n## Campaign outcome\n"
assert marker in t and "### Step 19\n" not in t
t=t.replace(marker,"\n"+section+"## Campaign outcome\n",1)
row=f"{NOW} | DO | r1 | n=1 | DO started: Step 19 opened as fresh sole writer {SES} (N=19/r=1/n=1/3, manual, no elected adapters); one comparative native-stack report for entry/resume/destroy on the same eight generated matrix variants with controlled completion without file I/O; DO owns static/dynamic methods: per-phase static estimates bound to generated machine code with explicit uncovered/unknown contributions (never recorded as zero), separately observed same-thread extra native-stack depth peaks relative to pre-call baseline per phase/cell bound to generated executable artifacts, persistent frame 40/72B align 8 kept separate, nested calls/below-SP-red-zone/measurement overhead/unknown-max scope stated, observed peak not claimed worst case; prove actual lowering + indirect ENTRY in measured code, entry to suspended return, resume to continuation return and destroy per cell; pinned LLVM14 1:14.0.0-1ubuntu1.1 user-local absolute paths (LD_LIBRARY_PATH caveat for extracted opt/llvm-config, rpath for own binaries), no provisioning/downloads/sudo; accepted Step 17/18 artifacts preserved, no production/normal-build/existing-test changes; no commit before acceptance, no push/PR/fetch/publication | .pdca/status/issue-104-105.md (§Step 19); plan-step19-boundary.md (sha256 b328a03ba9ccaa4e1024845c4ec07700f8e1fd173be0817b8f0fbf32a76550d8)\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w").write(t)
print(f"opened step19 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
