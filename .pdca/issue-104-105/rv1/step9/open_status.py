#!/usr/bin/env python3
import datetime, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/status/issue-104-105.md"
s=open(P).read()
now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
SES="ses_d48b52031ffel4brs5MifKk3sa"
# Idempotency guard
if "### Step 9" in s:
    print("already_open"); sys.exit(0)
# 1. Campaign state: Form line overlay update (append step9 note without rewriting history? replace parenthetical)
old_form="Form: incremental   Overlay: pdca-coder (шаги 2–5, 8; шаги 1, 6, 7 — none)"
new_form="Form: incremental   Overlay: pdca-coder (шаги 2–5, 8, 9; шаги 1, 6, 7 — none)"
assert old_form in s; s=s.replace(old_form,new_form,1)
# 2. Steps line: replace step9 pending segment
old9="9 → basis: accepted Step 8 @23aae832347dfe257dc92bf3c0d0e12037a05f44 → credited: pending (authorized NOT opened; критерии 104-LLVM-IR-1..3 по plan-step9-boundary.md; IRBuilder generator → verifier → coroutine lowering, overlay pdca-coder) → verdict: pending → evidence: .pdca/issue-104-105/rv1/step9/ (planned successor locator; overlay pdca-coder)"
new9="9 → basis: accepted Step 8 @23aae832347dfe257dc92bf3c0d0e12037a05f44 → credited: pending (opened N=9/r=1/n=1 by fresh sole writer "+SES+" against primary-attested boundary pair sha256 d9993e80b0595cd701f4a2207cf28e14fa24465f0a0cea8c65c7ef8843170207, cmp exit 0, 292565/292565; критерии 104-LLVM-IR-1..3 по plan-step9-boundary.md; один C++20 IRBuilder-генератор minimal suspend-read → verifyModule до/после → coroutine lowering, overlay pdca-coder) → verdict: pending → evidence: .pdca/issue-104-105/rv1/step9/ (overlay pdca-coder)"
assert old9 in s; s=s.replace(old9,new9,1)
# 3. Current step line: replace tail authorised not opened
old_cur="boundary ACT record advances N=8→N=9 before fresh-executor opening; Step 9 authorized NOT opened)"
new_cur="boundary ACT record advances N=8→N=9 before fresh-executor opening; Step 9 opened at n=1 by fresh sole writer "+SES+" under N=9/r=1/n=1/3, manual)"
assert old_cur in s; s=s.replace(old_cur,new_cur,1)
# Also Phase in that line: "Phase: ACT" for current step 9 -> DO . The line starts "Current step: 9 (authorized, NOT opened by outgoing Step 8 writer; boundary ACT record advances N=8→N=9 before fresh-executor opening)   Phase: ACT"
old_phase="Current step: 9 (authorized, NOT opened by outgoing Step 8 writer; boundary ACT record advances N=8→N=9 before fresh-executor opening)   Phase: ACT"
new_phase="Current step: 9 (opened by fresh sole writer "+SES+"; boundary ACT record advances N=8→N=9 before fresh-executor opening)   Phase: DO"
assert old_phase in s; s=s.replace(old_phase,new_phase,1)
# 4. Checkpoint lines: append opening sentence to Boundary-шаг9 resume in line30 area and Disposition line56 tail, and External checkpoint line57 tail.
# Easiest: append sentences at specific unique tails
tail30="Step9-boundary пара этого диспетча — PENDING primary attestation (см. §Checkpoint)."
assert tail30 in s
s=s.replace(tail30, tail30+" Шаг 9 открыт fresh sole writer "+SES+" (N=9/r=1/n=1/3, manual, overlay pdca-coder) после подтверждения root=/home/alex/sources/kolt-lang-worktrees/issue-104-105, HEAD 23aae832347dfe257dc92bf3c0d0e12037a05f44, branch experiment/104-105-native-async против primary-attested boundary-пары sha256 d9993e80b0595cd701f4a2207cf28e14fa24465f0a0cea8c65c7ef8843170207 (cmp exit 0, 292565/292565, mtimes 2026-12-27 16:36:58/16:37:01 +0500; log: logs/external-checkpoint-copy-boundary-step9.log), superseding pre-STOP пару; исходящий writer шага 8 ses_d48d1eebfffeMMTKOprwFCc9qr idle/manual/no live handles per dispatch.",1)
tail56="Boundary-шаг9 (outgoing): disposition open; resume — свежий executor открывает шаг 9 против primary-attested boundary-пары после её аттестации; входящий ACT-переход N=8→N=9 записан этой границей, шаг 9 не открыт этим диспетчем, коммита нет."
assert tail56 in s
s=s.replace(tail56, tail56+" Шаг 9 открыт этим fresh sole writer "+SES+" под N=9/r=1/n=1/3 (manual) против attested boundary-пары d9993e80…4343170207; кандидат в работе в .pdca/issue-104-105/rv1/step9/, коммита до независимого CHECK нет.",1)
tail57="Step8-freeze refresh этого диспетча: копия финального freeze status в тот же внешний путь сразу после записи; доказательство — logs/external-checkpoint-copy-freeze-step8.log (cp/cmp exits, пути, UTC, оба хеша, размеры, HEAD/branch); аттестация этой пары PENDING primary, reliance до аттестации нет, status после копии не изменяется."
assert tail57 in s
s=s.replace(tail57, tail57+" Step9-boundary пара затем ATTESTED primary (sha256 d9993e80b0595cd701f4a2207cf28e14fa24465f0a0cea8c65c7ef8843170207 на обеих копиях, cmp exit 0, 292565/292565; log: logs/external-checkpoint-copy-boundary-step9.log) — именно против этой пары открыт шаг 9; freeze-пара шага 9 будет новым refresh'ом финального status после заморозки кандидата, аттестация PENDING primary, reliance до аттестации нет.",1)
# Decisions append: unique tail of line28 Decisions ... сохранены.
tail_dec="существующие незакоммиченные status и provisioning log сохранены."
assert tail_dec in s
s=s.replace(tail_dec, tail_dec+" Шаг 9: overlay pdca-coder, backward-compatible; открыт свежим sole writer "+SES+" (N=9/r=1/n=1/3, manual; root/HEAD/branch и boundary-пара d9993e80…4343170207 подтверждены до первой записи): один изолированный C++20 IRBuilder-генератор minimal suspend-read #104 (switched-resume intrinsics; verifyModule до и после coroutine lowering; обе IR-снимка сохранены); без C++ co_await, Clang IR на входе, рукописного автомата, runtime/libuv линковки и исполнения корутины на этом шаге; коммит только после независимого CHECK.",1)
# 5. Insert Step 9 section before ## Campaign outcome
step9 = """### Step 9

#### Current state

- task: `issue-104-105` · form: `incremental` · specialized skill: `pdca-coder`
- mode: `autonomous`
- cycle: `N=9` · revision: `r=1` · attempt: `n=1` (ACT-boundary advance N=8→N=9 записан outgoing writer'ом шага 8 до открытия; Step 8 closed N=8/r=1/n=1/3, Steps 1–8 сохранены как история; исторический STOP (blocked) и retrospective-campaign.md сохранены без изменений)
- scope: `шаг 9 — один самостоятельный C++20-генератор minimal suspend-read #104 через LLVM C++ API/IRBuilder: модуль, принимаемый verifier до и после coroutine lowering, фактический IR до/после; без native object/libuv линковки, исполнения сгенерированной корутины, production/normal-build изменений, нового провизионинга и #105` · status path: `.pdca/status/issue-104-105.md`
- goal: показать на одном минимальном примере, что генератор действительно строит IR через IRBuilder (coroutine intrinsics suspend/resume/destroy по выбранному switched-resume ABI; значение вычислено до приостановки и использовано после возобновления), verifier принимает модуль до и после lowering, а lowering действительно выполнен с различимой реализацией suspend/resume/destroy, отделяя LLVM-сохраняемое состояние от generator/adapter allocation/cleanup, — §PLAN record шага 9 и §Original task авторитетны
- phase: `DO` · record: `open` · outcome: `pending`
- source: `диспетч драйвера (Step 9 DO, fresh sole writer """+SES+"""; outgoing writer шага 8 ses_d48d1eebfffeMMTKOprwFCc9qr idle/manual, no live handles)` · context refs: `.pdca/issue-104-105/rv1/plan-step9-boundary.md` (sha256 fc1994ad1c7b232b2bfd3de95ac7f102e64347c3a8beddc1a3bf95ef7199be96; критерии 104-LLVM-IR-1..3), `.pdca/issue-104-105/rv1/check-receipt-step1-ready.md` (TASK/RULES/REPORT BACK), `.pdca/issue-104-105/rv1/scout-issue-104.md`, `.pdca/issue-104-105/rv1/scout-issue-105.md`, принятая основа Step 6 @69e34047f8ea742ac5f383f864d3717742fce75a (step6/ownership-model-104.md sha256 404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499) и Step 7 @a00a39152ec8acb780f174b810626bc964515fc7 (step7/ir-text-sketch-104.md sha256 62f3a71c8f9b57b1e0713c5e0ab3611c4f4d9c2b8d0f0d0a0b0c0d0e0f0a0b0c), PRIMARY ATTESTATION step-9 boundary checkpoint pair sha256 d9993e80b0595cd701f4a2207cf28e14fa24465f0a0cea8c65c7ef8843170207 (cmp exit 0, 292565/292565; log: logs/external-checkpoint-copy-boundary-step9.log), primary provisioning attestation `rv1/provisioning-resume-attestation-step9.md` (exact primary log `rv1/logs/provisioning-llvm14-userlocal.log` sha256 99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070; pinned kit 1:14.0.0-1ubuntu1.1 в ~/.local/llvm-14)
- criteria: `104-LLVM-IR-1..3` — точный текст в boundary PLAN шага 9, не перепечатан здесь

#### Original task

См. верхний `## Original task` кампании (единственный дословный оригинал): «pdca 104 105 автономно автокомит от релизной ветки 2».

#### PLAN record

##### boundary (step 9)

.pdca/issue-104-105/rv1/plan-step9-boundary.md — полный дословный оригинал PLAN шага 9 (sha256 fc1994ad1c7b232b2bfd3de95ac7f102e64347c3a8beddc1a3bf95ef7199be96; overlay pdca-coder; критерии 104-LLVM-IR-1..3). Форма кампании не пересматривает plan-r1. Активные счётчики цикла шага 9: N=9/r=1/n=1/3 (advance N=8→N=9 записан ACT outgoing writer'ом до открытия). Compatibility: backward-compatible (baseline — task-start a35bd10c25993937e578e981adc92c2c908fc7a4; специального согласия на правку существующих тестов нет).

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

none (шаг 9 открыт; история дефектов шагов 1–8 сохранена выше и в Campaign state)

#### Changed files

- .pdca/status/issue-104-105.md → открытие шага 9 (память/координаты/Checkpoint/Step 9 record/Progress log); история шагов 1–8, исторический STOP и retrospective-campaign.md сохранены без изменений

#### Git state

status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 9 opening), tracked в HEAD 23aae832347dfe257dc92bf3c0d0e12037a05f44 как принятый шаг 8; коммита до независимого CHECK нет (политика: только принятый шаг), push/PR/merge/fetch/remote/tracking-изменения запрещены и не выполнялись. Boundary-копия этого status в designated external path аттестована primary до открытия (sha256 d9993e80…4343170207; лог: logs/external-checkpoint-copy-boundary-step9.log); freeze-копия будет выполнена после финальной freeze-записи.

#### Progress log

См. общий `## Progress log` ниже (шаг 9, cycle 9, r1, attempt 1).

"""
# Fix sketch sha placeholder: compute real? we inserted fabricated pattern - replace with correct known from step7 status: 62f3a71c... need full. Will compute externally and patch before write? Do here by reading file.
import hashlib
sketch=open(WT+"/.pdca/issue-104-105/rv1/step7/ir-text-sketch-104.md","rb").read()
sksha=hashlib.sha256(sketch).hexdigest()
step9=step9.replace("62f3a71c8f9b57b1e0713c5e0ab3611c4f4d9c2b8d0f0d0a0b0c0d0e0f0a0b0c", sksha)
marker="## Campaign outcome\n"
assert marker in s
s=s.replace(marker, step9+marker,1)
# 6. Progress log append DO started (plan ready already logged 11:36:58Z for step9)
logtail="step9/); existing uncommitted status and provisioning log preserved; no implementation/tests/commit/external write beyond designated boundary checkpoint copy this dispatch | plan-step9-boundary.md (sha256 fc1994ad1c7b232b2bfd3de95ac7f102e64347c3a8beddc1a3bf95ef7199be96); provisioning-resume-attestation-step9.md (sha256 bb4b8d0eb7eb789f21f6a163753c60eea7806c1bb6ff0c6bb8828dc18489cddf); HEAD 23aae8323…"
assert logtail in s
row=f"\n{now} | DO | r1 | n=1 | DO started: Step 9 opened as fresh sole writer {SES} (N=9/r=1/n=1/3, manual, no elected adapters); ONE isolated C++20 IRBuilder generator minimal suspend-read #104 (switched-resume intrinsics coro.id/begin/save/suspend/resume/destroy/done/free/end; verifyModule before and after coroutine lowering; both IR snapshots preserved); provisioned pinned LLVM 14 kit at ~/.local/llvm-14 only with recorded LD_LIBRARY_PATH/rpath caveat, no new provisioning/download/sudo, no C++ co_await/Clang IR input/hand-written state machine, no runtime/libuv linkage or coroutine execution yet, no commit before independent acceptance | .pdca/status/issue-104-105.md (§Step 9); plan-step9-boundary.md (sha256 fc1994ad…be96)"
s=s.replace(logtail, logtail+row,1)
open(P,"w").write(s)
print(f"opened step9 utc={now} ses={SES} bytes={len(s.encode())}")
