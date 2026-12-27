#!/usr/bin/env python3
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step18-boundary.md"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d481fa8eeffecjHp6uiqWj3o46")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA="ba186918094c986c0ae5c576acd9d35689af8e026f185e4218328d571e126020"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(STATUS); plan=sha(PLAN)
assert pre==BA, pre
assert plan=="a5618298c22c74a7f11a7879b6383287f6ab87867134b3a643de8d140a0e82f3", plan
t=open(STATUS).read()
def rep(old,new,cnt=1):
    global t
    assert old in t, old[:160]
    t=t.replace(old,new,cnt)
# 1) Steps index line (step 18 segment)
rep("credited: pending (authorized NOT opened;",
    f"credited: pending (opened N=18/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, 669564/669564; mtimes 2026-12-27 19:20:06 +0500 / 19:20:06 +0500; log: .pdca/issue-104-105/rv1/logs/external-checkpoint-copy-boundary-step18.log);")
rep("(planned successor locator; overlay pdca-coder)","(candidate in progress; overlay pdca-coder)")
# 2) Current step line: phase/cycle/attempt + opening note at end of parenthetical
rep("Current step: 18 (authorized, NOT opened by outgoing Step 17 writer ses_d48382fb1ffeEfaJUO1xwf6Hh3; boundary ACT record advances N=17→N=18 before fresh-executor opening; Step 17 closed N=17/r=1/n=2/3 preserved;",
    f"Current step: 18 (opened N=18/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; boundary ACT advance N=17→N=18 recorded by outgoing Step 17 writer ses_d48382fb1ffeEfaJUO1xwf6Hh3 before opening; Step 17 closed N=17/r=1/n=2/3 preserved;")
rep("   Phase: ACT   Cycle: 17   Plan revision: r1   Attempt: 2/3 (",
    "   Phase: DO   Cycle: 18   Plan revision: r1   Attempt: 1/3 (Step 18 opened at n=1 by fresh sole writer "+SES+" under N=18/r=1/n=1/3, manual; ")
rep("; Step 18 authorized NOT opened)\nNext-step seed:",
    f"; Step 17 closed N=17/r=1/n=2/3 (ACT completed); boundary ACT record advances N=17→N=18 before fresh-executor opening; Step 18 opened N=18/r=1/n=1/3 by fresh sole writer {SES})\nNext-step seed:")
# 3) Form overlay line add step 18
rep("Overlay: pdca-coder (шаги 2–5, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17; шаги 1, 6, 7 — none)",
    "Overlay: pdca-coder (шаги 2–5, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18; шаги 1, 6, 7 — none)")
# 4) Stop verdict ending
rep("boundary ACT advances N=17→N=18; Step 18 authorized NOT opened)",
    f"boundary ACT advances N=17→N=18; Step 18 opened N=18/r=1/n=1/3 by fresh sole writer {SES})")
# 5) Checkpoint anchor: boundary pair attested + opened
anchor="Step18-boundary refresh этого диспетча: копия этого финального boundary status в тот же внешний путь сразу после записи; доказательство — logs/external-checkpoint-copy-boundary-step18.log (cp/cmp exits, пути, UTC, оба хеша, размеры, HEAD/branch); аттестация этой пары PENDING primary, до неё reliance нет."
assert anchor in t
t=t.replace(anchor, anchor+f" Boundary-пара затем ATTESTED primary (sha256 {BA} на обеих копиях, cmp exit 0, 669564/669564; mtimes 2026-12-27 19:20:06 +0500 / 19:20:06 +0500; log: logs/external-checkpoint-copy-boundary-step18.log) — superseding 2c1a6a57… pair; Step 18 opened at n=1 by fresh sole writer {SES} под N=18/r=1/n=1/3 против этой пары.",1)
section=f"""### Step 18

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-coder`
- mode: `autonomous`
- cycle: `N=18` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=17→N=18 записан outgoing writer'ом шага 17 до открытия; Step 17 closed N=17/r=1/n=2/3, Steps 1–17 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 18 — одна сопоставимая серия измерений времени suspend/resume на восьми вариантах принятой матрицы шага 17 (O0/O2 × прямой/runtime-indirect × две ABI-совместимые цели) с управляемым завершением вместо файлового I/O: тот же контролируемый сценарий (корутина уступает, подготовленный исход публикуется после подтверждения yield, та же frame возобновляется один раз с проверенным результатом), фактический coroutine lowering в обоих уровнях, runtime-indirect остаётся косвенным в измеряемом коде; время на подтверждённую пару = интервал от вызова entry до возврата приостановленной корутины хосту плюс интервал от вызова resume до возврата из продолжения, промежуток ожидания между ними исключён; публикация исхода — hook без uv_fs_read и без ожидания libuv worker pool; native stack, полный учёт затрат на чтение и #105 вне области; без production/normal-build/существующих тестов` · status path: `.pdca/status/issue-104-105.md`
- goal: измерить entry→suspended-return и resume-call→continuation-return на восьми вариантах с одинаковыми границами/входом/порядком completion и условиями запуска, с прогревоом, сырыми наблюдениями, знаменателями подтверждённых пар и пределом различимости; результат не называется временем одной инструкции и не выдаётся за задержку реального чтения (§PLAN record шага 18 и §Original task авторитетны)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 18 DO, fresh sole writer {SES}; outgoing writer шага 17 ses_d48382fb1ffeEfaJUO1xwf6Hh3 idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step18-boundary.md` (sha256 a5618298c22c74a7f11a7879b6383287f6ab87867134b3a643de8d140a0e82f3; критерии 104-ISO-TIME-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 17 @89882b0c507611050b570f3dcdaafe3db48c3c90 (step17/src/gen17.cpp sha256 8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638; step17/ir/post-lowering.ll sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551; step17/src/host.cpp sha256 bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d; step15 hook-хост sha256 d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4), PRIMARY ATTESTATION step-18 boundary checkpoint pair sha256 {BA} (cmp exit 0, 669564/669564; mtimes 2026-12-27 19:20:06 +0500 / 19:20:06 +0500; log: .pdca/issue-104-105/rv1/logs/external-checkpoint-copy-boundary-step18.log), primary provisioning attestation `rv1/provisioning-resume-attestation-step9.md` (exact primary log `rv1/logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070; pinned kit 1:14.0.0-1ubuntu1.1 в ~/.local/llvm-14)`
- criteria: `104-ISO-TIME-1..3` — точный текст в boundary PLAN шага 18, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 18)

.pdca/issue-104-105/rv1/plan-step18-boundary.md — полный дословный оригинал PLAN шага 18 (sha256 a5618298c22c74a7f11a7879b6383287f6ab87867134b3a643de8d140a0e82f3; overlay pdca-coder; критерии 104-ISO-TIME-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 18: N=18/r=1/n=1/3 (advance N=17→N=18 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4; специального согласия на правку существующих тестов нет).

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step18/).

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

- .pdca/status/issue-104-105.md → открытие шага 18 (память/координаты/Checkpoint/Step 18 record/Progress log); история шагов 1–17, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 18 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD 89882b0c507611050b570f3dcdaafe3db48c3c90 как принятый шаг 17; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 18, cycle 18, r1, attempt 1).

"""
marker="\n## Campaign outcome\n"
assert marker in t and "### Step 18\n" not in t
t=t.replace(marker,"\n"+section+"## Campaign outcome\n",1)
row=f"{NOW} | DO | r1 | n=1 | DO started: Step 18 opened as fresh sole writer {SES} (N=18/r=1/n=1/3, manual, no elected adapters); one comparable suspend/resume timing series on the same eight generated matrix variants with controlled completion after acknowledgement instead of file I/O; prove actual resume and retained indirect ENTRY at the measured site, separate hook from file/libuv worker I/O; measure entry->suspended return and resume call->continuation return excluding inter-interval wait/completion prep and separate destroy, inclusions defined precisely, confirmed-pair denominator, warmup, repeatability/raw observations and practical resolution/noise limits, no performance threshold; native stack/total read costs/#105 out of scope; accepted Step 17/15 artifacts preserved, no production/normal-build changes; pinned LLVM14 1:14.0.0-1ubuntu1.1 user-local absolute paths (LD_LIBRARY_PATH caveat for extracted opt/llvm-config, rpath for own binaries), no provisioning/downloads/sudo; no commit before acceptance, no push/PR/fetch/publication | .pdca/status/issue-104-105.md (§Step 18); plan-step18-boundary.md (sha256 a5618298c22c74a7f11a7879b6383287f6ab87867134b3a643de8d140a0e82f3)\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w").write(t)
print(f"opened step18 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
