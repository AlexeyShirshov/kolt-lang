#!/usr/bin/env python3
import datetime, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/status/issue-104-105.md"
s=open(P).read()
now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
SES="ses_d485fe828ffeRUGDlewkpEtd56"
HEAD="508c91a52389efb1ba2b86767f08878df860b7b4"
PAIR="9637815241f2261b84e3bbfcd9e0286d861eb34be7ad7ba59b24bb7687f97b34"
PLAN_SHA="9052ef61b6462ad610b57fa264d72eb53dfa106e11ff22543c19a9bb86d543dc"
if "### Step 15\n" in s:
    print("already_open"); sys.exit(0)
def rep(old,new):
    global s
    assert old in s, "missing anchor: "+old[:140]
    assert s.count(old)==1, f"anchor not unique ({s.count(old)}): "+old[:140]
    s=s.replace(old,new,1)
# 1 Steps index step15 segment
rep("15 → basis: accepted Step 14 @508c91a52389efb1ba2b86767f08878df860b7b4 → credited: pending (authorized NOT opened; критерии 104-H1..H3 по plan-step15-boundary.md; оба порядка native handoff #104, overlay pdca-coder) → verdict: pending → evidence: .pdca/issue-104-105/rv1/step15/ (planned successor locator; overlay pdca-coder)",
    "15 → basis: accepted Step 14 @508c91a52389efb1ba2b86767f08878df860b7b4 → credited: pending (opened N=15/r=1/n=1 by fresh sole writer "+SES+" against primary-attested boundary pair sha256 "+PAIR+", cmp exit 0, 530271/530271; критерии 104-H1..H3 по plan-step15-boundary.md; оба порядка native handoff #104, overlay pdca-coder) → verdict: pending → evidence: .pdca/issue-104-105/rv1/step15/ (overlay pdca-coder)")
# 2 Current step phase
rep("Current step: 15 (authorized, NOT opened by outgoing Step 14 writer ses_d486da10fffei97z2Ae5V4T5d1; boundary ACT record advances N=14→N=15 before fresh-executor opening)   Phase: ACT",
    "Current step: 15 (opened by fresh sole writer "+SES+"; boundary ACT record advances N=14→N=15 before fresh-executor opening)   Phase: DO")
# 3 Stop verdict tail (unique long form)
rep("; Step 14 closed N=14/r=1/n=1/3 (ACT completed); boundary ACT advances N=14→N=15; Step 15 authorized NOT opened)",
    "; Step 14 closed N=14/r=1/n=1/3 (ACT completed); boundary ACT advances N=14→N=15; Step 15 opened by fresh sole writer "+SES+" under N=15/r=1/n=1/3)")
# 4 Decisions boundary tail append
tail_dec="шаг 15 authorized NOT opened, successor locator .pdca/issue-104-105/rv1/step15/; кода/тестов/коммита в этом boundary-диспетче нет, дерево чистое на HEAD 508c91a52389efb1ba2b86767f08878df860b7b4 до этой записи, живых handles нет (manual)."
rep(tail_dec, tail_dec+" Шаг 15: overlay pdca-coder, backward-compatible; открыт свежим sole writer "+SES+" (N=15/r=1/n=1/3, manual; root/HEAD/branch и boundary-пара "+PAIR[:8]+"…"+PAIR[-8:]+" подтверждены до первой записи): native test hook поверх принятого объекта шага 10 и successor host шага 14 даёт два отдельных управляемых запуска реально сгенерированной корутины — публикация исхода hook до подтверждения yield (между фактическим возвратом ramp с done=false и записью yield_confirmed, без resume до подтверждения, с повторной проверкой в точке подтверждения) и после подтверждения yield; в каждом запуске исх"
"од потребляется сгенерированным продолжением после ровно одного resume той же frame, без re-entry в активный frame и без потерянного пробуждения; события hook явно помечены HOOK и не выдаются за завершение реального файлового I/O; реальные success/reject/async/cancel контроли шага 14 сохранены в том же бинаре; без CLR/Kolt-интеграции, изменений production/normal-build и открытия #105 (только отметка о переиспользовании его baseline); коммит только после независимого CHECK.")
# 5 Checkpoint tail append
tail_disp="Boundary-шаг15 (outgoing): disposition open; resume — свежий executor открывает шаг 15 против primary-attested boundary-пары после её аттестации; входящий ACT-переход N=14→N=15 записан этой границей, шаг 15 не открыт этим диспетчем, коммита нет."
rep(tail_disp, tail_disp+" Шаг 15 открыт этим fresh sole writer "+SES+" под N=15/r=1/n=1/3 (manual) против attested boundary-пары "+PAIR[:8]+"…"+PAIR[-8:]+" (cmp exit 0, 530271/530271); кандидат в работе в .pdca/issue-104-105/rv1/step15/, коммита до независимого CHECK нет.")
# 6 External checkpoint tail append
tail_ext="Step15-boundary refresh этого диспетча: копия этого финального boundary status в тот же внешний путь сразу после записи; доказательство — logs/external-checkpoint-copy-boundary-step15.log (cp/cmp exits, пути, UTC, оба хеша, размеры, HEAD/branch); аттестация этой пары PENDING primary, до неё reliance нет."
rep(tail_ext, tail_ext+" Step15-boundary пара затем ATTESTED primary (sha256 "+PAIR+" на обеих копиях, cmp exit 0, 530271/530271; mtimes 2026-12-27 18:09:59 +0500 / 18:09:59 +0500; log: logs/external-checkpoint-copy-boundary-step15.log) — именно против этой пары открыт шаг 15, superseding a700e5c4… pair; freeze-пара шага 15 будет новым refresh'ом финального status после заморозки кандидата, аттестация PENDING primary, reliance до аттестации нет.")
# 7 Insert Step 15 section before Campaign outcome
step15="""### Step 15

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-coder`
- mode: `autonomous`
- cycle: `N=15` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=14→N=15 записан outgoing writer'ом шага 14 до открытия; Step 14 closed N=14/r=1/n=1/3, Steps 1–14 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 15 — оба порядка native handoff #104 на принятом объекте шага 10 и successor host: native test hook даёт два отдельных управляемых запуска реально сгенерированной корутины: (before) публикация исхода hook после фактического возврата ramp (done=false, вызывающая сторона знает о yield) но до записи хостом yield_confirmed, без resume в активный frame, с повторной проверкой опубликованного исхода в точке подтверждения; (after) публикация того же hook-исхода после yield_confirmed, пока frame приостановлен в записи операции; в каждом запуске сгенерированное продолжение потребляет опубликованный исход после ровно одного resume той же frame, без re-entry и без потерянного пробуждения, с однократными destroy/cleanup-то'--cleanup-замкнутостью hook-путей и чистым loop; события hook помечены HOOK/SOURCE=HOOK и не выдаются за реальное завершение файлового I/O (read callback libuv в hook-режимах отсутствует, uv_fs_read не вызывается); принятые реальные контроли того же бинаря сохранены: success, инъецированный submit-reject, реальная async-ошибка, реальная отмена принятого чтения; фактические сгенерированные entry points resume/destroy, владение frame и точка yield acknowledgement описаны с привязкой к принятому IR/объекту; отмечено, что переиспользуется в #105 без его открытия; без CLR/Kolt-интеграции, изменений production/normal-build, рукописной замены корутины, статики владения/cross-thread/замеров и #105` · status path: `.pdca/status/issue-104-105.md`
- goal: детерминированно доказать на реально сгенерированной корутине оба порядка публикации исхода относительно подтверждения yield (до и после) с ровно одним resume той же frame в каждом запуске, отсутствием re-entry в активный frame и потерей пробуждения, явным разграничением hook-событий и реального файлового I/O, при сохранении принятых реальных контролей (§PLAN record шага 15 и §Original task авторитетны)
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 15 DO, fresh sole writer """+SES+"""; outgoing writer шага 14 ses_d486da10fffei97z2Ae5V4T5d1 idle/manual/no live jobs)` · context refs: `.pdca/issue-104-105/rv1/plan-step15-boundary.md` (sha256 """+PLAN_SHA+"""; критерии 104-H1..H3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 14 @""" +HEAD+ """ (step14/src/host.cpp sha256 93677b7f3633014040788e9df9e4dce3f09f3a6a80177b817440b63c6b918a6b; step14/check-report-step14-accepted.md sha256 ade19269804ae1de3a127f1d1c5054c7bee14748ec0a913df98e364173791e78; step14/retrospective-step14.md sha256 c2bdd64f7e6fc3ceabf25584e6f59d5156bab1b33919599921091923206a1de7; step10/obj/suspend_read_104.o sha256 c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9; step9/ir/post-lowering.ll sha256 7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df; step9/src/gen.cpp sha256 8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3; step6 ownership-model acceptance), PRIMARY ATTESTATION step-15 boundary checkpoint pair sha256 """+PAIR+""" (cmp exit 0, 530271/530271; mtimes 2026-12-27 18:09:59 +0500 / 18:09:59 +0500; log: logs/external-checkpoint-copy-boundary-step15.log), primary provisioning attestation `rv1/provisioning-resume-attestation-step9.md` (exact primary log `rv1/logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070; pinned kit 1:14.0.0-1ubuntu1.1 в ~/.local/llvm-14)`
- criteria: `104-H1..H3` — точный текст в boundary PLAN шага 15, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 15)

.pdca/issue-104-105/rv1/plan-step15-boundary.md — полный дословный оригинал PLAN шага 15 (sha256 """+PLAN_SHA+"""; overlay pdca-coder; критерии 104-H1..H3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 15: N=15/r=1/n=1/3 (advance N=14→N=15 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4; специального согласия на правку существующих тестов нет).

#### Approval record

not applicable: autonomous mode

#### DO result

pending (DO in progress; candidate not yet frozen)

#### CHECK record

not run: DO candidate not yet frozen

#### ACT record

pending

#### Lessons learned

pending: retrospective not yet conducted

#### Revision history

none

#### Defect history

none (шаг 15 открыт; история дефектов шагов 1–14 сохранена выше и в Campaign state)

#### Changed files

- .pdca/status/issue-104-105.md → открытие шага 15 (память/координаты/Checkpoint/Step 15 record/Progress log); история шагов 1–14, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 15 opening), tracked в HEAD """+HEAD+""" как принятый шаг 14; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking-изменения запрещены и не выполнялись. Boundary-копия этого status в designated external path аттестована primary до открытия (sha256 """+PAIR+"""; лог: logs/external-checkpoint-copy-boundary-step15.log); freeze-копия будет выполнена после финальной freeze-записи.

#### Progress log

См. общий `## Progress log` ниже (шаг 15, cycle 15, r1, attempt 1).

"""
marker="## Campaign outcome\n"
assert s.count(marker)==1
s=s.replace(marker,step15+marker,1)
# 8 Progress log append DO started after last existing row tail
logtail="no Step 15 implementation/tests/commit/external write beyond designated boundary checkpoint copy this dispatch | plan-step15-boundary.md (sha256 9052ef61b6462ad610b57fa264d72eb53dfa106e11ff22543c19a9bb86d543dc); HEAD 508c91a52…"
rep(logtail, logtail+f"\n{now} | DO | r1 | n=1 | DO started: Step 15 opened as fresh sole writer {SES} (N=15/r=1/n=1/3, manual, no elected adapters); BOTH native-handoff orderings on the GENERATED coroutine from the accepted Step 10 object (sha256 c1f72e3d…a39d9) linked with a successor adapter/host based on the accepted Step 14 host: a native test hook publishes a hook outcome (SOURCE=HOOK, no uv_fs_read, no real read callback, explicitly not real file-I/O completion) in one run BEFORE yield confirmation (after the generated ramp actually returned done=false — the real yield-acknowledgement point — but before the host records yield_confirmed; no resume into the still-unconfirmed frame, host rechecks the published outcome in the confirmation serialization point so no wakeup is lost) and in a separate run AFTER yield_confirmation (frame held suspended in the operation record while the loop runs, hook publishes then claims the single transition); in each run exactly one resume of the same generated frame consumes the published outcome, no re-entry, no lost wakeup, destroy exactly once, loop clean; accepted real success / injected submit-reject / real async-error / real cancel controls retained in the same binary; actual generated resume/destroy entry points, frame ownership and yield-acknowledgement point documented from accepted IR/object; #105 reuse noted without opening #105; no hand-written coroutine replacement, no CLR/Kolt/production/normal-build changes, no commit before independent acceptance | .pdca/status/issue-104-105.md (§Step 15); plan-step15-boundary.md (sha256 9052ef61…43dc)")
open(P,"w").write(s)
print(f"opened step15 utc={now} ses={SES} bytes={len(s.encode())}")
