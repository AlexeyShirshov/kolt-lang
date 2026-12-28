#!/usr/bin/env python3
import datetime, hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
PLAN=WT+"/.pdca/issue-104-105/rv1/plan-step21-boundary.md"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d47dac4a5ffehHM0Rg3BpDJpVd")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
BA="902370f69ca3a691ace46fea841fc7f95fe7a836f3ab773ac6864de7231802c1"
PLAN_SHA="37932025858f803ea59fe223e7e3494f59f6c5d54a5d9c1a6f6a099ae604aa59"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(STATUS); plan=sha(PLAN)
assert pre==BA, pre
assert plan==PLAN_SHA, plan
assert SES!="ses_d47ebe0bdffe3nyH6tkkxyjWyr", SES
t=open(STATUS).read()
def rep(old,new,cnt=1):
    global t
    assert old in t, old[:160]
    t=t.replace(old,new,cnt)
# 1) Steps index line (step 21 segment)
rep("credited: pending (authorized NOT opened; критерии 104-LOC-1, 104-WORKER-1 по plan-step21-boundary.md sha256 37932025858f803ea59fe223e7e3494f59f6c5d54a5d9c1a6f6a099ae604aa59; handwritten LOC генератора IR и runtime glue раздельно (физические непустые не-комментарные строки одной принятой версии) + объяснение, как libuv worker-pool file I/O ограничивает интерпретацию, overlay нет)",
    f"credited: pending (opened N=21/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA} (cmp exit 0, 799897/799897; mtimes 2026-12-27 20:35:22 +0500 / 20:35:27 +0500; log: .pdca/issue-104-105/rv1/logs/external-checkpoint-copy-boundary-step21.log; superseding c692ecd5… pair); критерии 104-LOC-1, 104-WORKER-1 по plan-step21-boundary.md sha256 {PLAN_SHA}; handwritten LOC генератора IR и runtime glue раздельно (физические непустые не-комментарные строки одной принятой версии) + объяснение, как libuv worker-pool file I/O ограничивает интерпретацию, overlay нет)")
rep("(planned successor locator; overlay нет)","(candidate in progress; overlay нет)")
# 2) Current step line
rep("Current step: 21 (authorized, NOT opened by outgoing Step 20 writer ses_d47ebe0bdffe3nyH6tkkxyjWyr; boundary ACT record advances N=20→N=21 before fresh-executor opening; Step 20 closed N=20/r=1/n=1/3 preserved;",
    f"Current step: 21 (opened N=21/r=1/n=1 by fresh sole writer {SES} against primary-attested boundary pair sha256 {BA}; boundary ACT advance N=20→N=21 recorded by outgoing Step 20 writer ses_d47ebe0bdffe3nyH6tkkxyjWyr before opening; Step 20 closed N=20/r=1/n=1/3 preserved;")
rep("   Phase: ACT   Cycle: 20   Plan revision: r1   Attempt: 1/3 (",
    "   Phase: DO   Cycle: 21   Plan revision: r1   Attempt: 1/3 (Step 21 opened at n=1 by fresh sole writer "+SES+" under N=21/r=1/n=1/3, manual; ")
rep("; Step 21 authorized NOT opened)\nNext-step seed:",
    f"; Step 20 closed N=20/r=1/n=1/3 (ACT completed); boundary ACT record advances N=20→N=21 before fresh-executor opening; Step 21 opened N=21/r=1/n=1/3 by fresh sole writer {SES})\nNext-step seed:")
# 3) Overlay line
rep("Overlay: pdca-coder (шаги 2–5, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20; шаги 1, 6, 7 — none)",
    "Overlay: pdca-coder (шаги 2–5, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20; шаги 1, 6, 7, 21 — none)")
# 4) Stop verdict ending
rep("boundary ACT advances N=20→N=21; Step 21 authorized NOT opened)",
    f"boundary ACT advances N=20→N=21; Step 21 opened N=21/r=1/n=1/3 by fresh sole writer {SES})")
# 5) Checkpoint anchor
anchor="Step21-boundary refresh этого диспетча: копия этого финального boundary status в тот же внешний путь сразу после записи; доказательство — logs/external-checkpoint-copy-boundary-step21.log (cp/cmp exits, пути, UTC, оба хеша, размеры, HEAD/branch); аттестация этой пары PENDING primary, до неё reliance нет."
assert anchor in t
t=t.replace(anchor, anchor+f" Boundary-пара затем ATTESTED primary (sha256 {BA} на обеих копиях, cmp exit 0, 799897/799897; mtimes 2026-12-27 20:35:22 +0500 / 20:35:27 +0500; log: logs/external-checkpoint-copy-boundary-step21.log) — superseding c692ecd5… pair; Step 21 opened at n=1 by fresh sole writer {SES} под N=21/r=1/n=1/3 против этой пары.",1)
section=f"""### Step 21

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `none`
- mode: `autonomous`
- cycle: `N=21` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=20→N=21 записан outgoing writer'ом шага 20 до открытия; Step 20 closed N=20/r=1/n=1/3, Steps 1–20 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 21 — один воспроизводимый документальный отчёт по 104-E4: раздельный объём рукописного кода одной явно указанной принятой версии standalone async-эксперимента #104 — handwritten LOC генератора IR и handwritten LOC runtime glue (единица — физическая непустая строка кода; строки только с комментариями исключены; сгенерированный IR, машинный код и сторонний код не входят; общие строки и копии артефактов не считаются дважды; вспомогательный код и измерительная обвязка явно включены, исключены либо показаны отдельно) — и объяснение worker-pool caveat: как работа libuv worker pool ограничивает интерпретацию (возврат до callback не доказывает отсутствие блокирующего файлового вызова на worker и не даёт его задержки; управляемый suspend/resume без uv_fs_read не выдаётся за время реального чтения; неизмеренные очередь/задержка/вклад worker pool не обозначаются нулём и не приписываются LLVM); без новых сборок/тестов продукта, без #62 lookup (для шага 21 данные #62 не нужны), без #105, без provisioning и без правок production/normal build/существующих тестов` · status path: `.pdca/status/issue-104-105.md`
- goal: one reproducible report (104-E4): separated handwritten LOC for the IR generator and for the runtime glue of one explicitly specified accepted version of the standalone async experiment #104 (physical non-empty non-comment-only lines; generated IR/machine/third-party excluded; no double counting; helpers included/excluded/shown separately), plus an explanation separating coroutine-lowering effects from libuv worker-pool file I/O anchored to accepted real-read and hook traces (§PLAN record шага 21 и §Original task авторитетны)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 21 DO, fresh sole writer {SES}; outgoing writer шага 20 ses_d47ebe0bdffe3nyH6tkkxyjWyr idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step21-boundary.md` (sha256 {PLAN_SHA}; критерии 104-LOC-1, 104-WORKER-1), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 20 @7980b0696388473d53adccffede357255027e049 и Steps 17/18/19/20 (step17/src/gen17.cpp sha256 8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638; step17/ir/post-lowering.ll sha256 8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551; step17/src/host.cpp sha256 bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d; step18/src/host.cpp sha256 8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9; step20/src/host20.cpp sha256 3512ecf517f620ad58182fc5e4588993863bd67a019dab4153fc199471f86ea7), PRIMARY ATTESTATION step-21 boundary checkpoint pair sha256 {BA} (cmp exit 0, 799897/799897; mtimes 2026-12-27 20:35:22 +0500 / 20:35:27 +0500; log: .pdca/issue-104-105/rv1/logs/external-checkpoint-copy-boundary-step21.log), primary provisioning attestation `rv1/provisioning-resume-attestation-step9.md` (exact primary log `rv1/logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070; pinned kit 1:14.0.0-1ubuntu1.1 в ~/.local/llvm-14)`
- criteria: `104-LOC-1`, `104-WORKER-1` — точный текст в boundary PLAN шага 21, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 21)

.pdca/issue-104-105/rv1/plan-step21-boundary.md — полный дословный оригинал PLAN шага 21 (sha256 {PLAN_SHA}; overlay нет; критерии 104-LOC-1, 104-WORKER-1). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 21: N=21/r=1/n=1/3 (advance N=20→N=21 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4; специального согласия на правку существующих тестов нет).

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step21/).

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

- .pdca/status/issue-104-105.md → открытие шага 21 (память/координаты/Checkpoint/Step 21 record/Progress log); история шагов 1–20, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 21 opening; boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD 7980b0696388473d53adccffede357255027e049 как принятый шаг 20; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking-изменения запрещены и не выполнялись.

#### Progress log

См. общий `## Progress log` ниже (шаг 21, cycle 21, r1, attempt 1).

"""
marker="\n## Campaign outcome\n"
assert marker in t and "### Step 21\n" not in t
t=t.replace(marker,"\n"+section+"## Campaign outcome\n",1)
row=f"{NOW} | DO | r1 | n=1 | DO started: Step 21 opened as fresh sole writer {SES} (N=21/r=1/n=1/3, manual, no elected adapters, overlay none); one reproducible documentary report on 104-E4: source-pinned separated handwritten LOC (IR generator vs runtime glue, physical non-empty non-comment-only lines, explicit exclusions/dedup, exact root-relative manifests) for one accepted coherent async configuration plus explanatory libuv worker-pool caveat anchored to accepted real-read traces (Steps 17/20) and hook traces (Steps 15/18) and documented libuv facts (Context7 before library API facts); source vs emitted IR distinguished, normalized build/probe/measurement helpers excluded or shown separately, completion delivery distinguished from I/O latency, unmeasured effects not stated; DO chooses counting/format means, CHECK judges proof; no new build/test of product, no #62 lookup (not needed for this step), no #105 work, no provisioning, accepted evidence unchanged, no production/normal-build/existing-test changes; no commit before acceptance, no push/PR/fetch/publication | .pdca/status/issue-104-105.md (§Step 21); plan-step21-boundary.md (sha256 {PLAN_SHA})\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w").write(t)
print(f"opened step21 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
