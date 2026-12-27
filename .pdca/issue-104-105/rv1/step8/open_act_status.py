#!/usr/bin/env python3
"""Step 8 ACT-open status write (single writer): records the accepted CHECK
(pre-pinned verbatim + separate independence), opens ACT with the outcome
recorded and the Step 8 phase field aligned DO->ACT at the actual
transition, publishes the retrospective-ready packet reference. Counters
N=8/r=1/n=1/3 and all prior history preserved; candidate untouched; no
commit/external refresh (ACT stays OPEN until the retrospective is pinned).
Every replacement is asserted unique; aborts without writing on mismatch.
"""
import datetime
import hashlib
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
STEP8 = WT + "/.pdca/issue-104-105/rv1/step8"
HEAD = "a00a39152ec8acb780f174b810626bc964515fc7"
HOST_SHA = "1e134196f877d4f2d2d5a35d4920c0e03ce1ddbec38c5bbf014abcc8e74c6b24"
CHECK_SES = "ses_d48cc37c6ffeBtQLkf7RaO7wAs"


def git(args):
    p = subprocess.run(["git"] + args, cwd=WT, capture_output=True, text=True)
    return p.returncode, p.stdout.strip()


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def uniq(text, old, new, label):
    n = text.count(old)
    if n != 1:
        print(f"MISMATCH {label}: found={n}")
        sys.exit(1)
    return text.replace(old, new)


def main():
    rc_top, top = git(["rev-parse", "--show-toplevel"])
    rc_head, head = git(["rev-parse", "HEAD"])
    assert rc_top == 0 and top == WT
    assert rc_head == 0 and head == HEAD
    assert sha(STEP8 + "/src/host.cpp") == HOST_SHA

    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    verdict_sha = sha(STEP8 + "/check-report-step8-accepted.md")
    indep_sha = sha(STEP8 + "/check-independence-actual-runs-step8.md")
    retro_sha = sha(STEP8 + "/retrospective-step8-ready.md")

    text = open(STATUS).read()

    # 1. Steps index: credited/verdict pending -> accepted.
    text = uniq(
        text,
        f"→ credited: pending (candidate FROZEN pending attestation — host.cpp sha256 {HOST_SHA}…) → verdict: pending → evidence: .pdca/issue-104-105/rv1/step8/ (host.cpp; do-report-step8.md; check-packet-step8-pending-attestation.md; logs/*; overlay pdca-coder)",
        f"→ credited: ACCEPTED real late cancellation refusal before callback (104-HOST-LATE-CANCEL-1..3 met; критерии из plan-step8-boundary.md; opened N=8/r=1/n=1 by fresh sole writer ses_d48d1eebfffeMMTKOprwFCc9qr against primary-attested boundary pair sha256 8f90529c…f728f386; host.cpp sha256 {HOST_SHA}…) → verdict: accepted (CHECK {CHECK_SES} at N=8/r=1/n=1/3) → ACT open (record OPEN pending retrospective) → evidence: .pdca/issue-104-105/rv1/step8/ (do-report-step8.md; check-receipt-step8-ready.md; check-report-step8-accepted.md; check-independence-actual-runs-step8.md; retrospective-step8-ready.md; logs/*; overlay pdca-coder)",
        "steps-index")

    # 2. Step 8 phase field alignment DO -> ACT (actual transition; record stays open).
    text = uniq(
        text,
        "- phase: `DO` · record: `open` · outcome: `pending`",
        "- phase: `ACT` · record: `open` · outcome: `pending` (accepted outcome recorded; ACT открыт принятым CHECK этой записью, record остаётся OPEN до ретроспективы; поле фазы синхронизировано с фактическим переходом CHECK → ACT по наблюдению CHECK)",
        "phase-field")

    # 3. CHECK record placeholder -> accepted record.
    text = uniq(
        text,
        "CHECK: not run (DO ещё не завершён; вердикт принадлежит независимому CHECK после заморозки кандидата и primary attestation пары).",
        f"CHECK выполнен ({CHECK_SES}; припинован дословно: .pdca/issue-104-105/rv1/step8/check-report-step8-accepted.md, sha256 {verdict_sha}): вердикт `accepted` при N=8/r=1/n=1/3 — 104-HOST-LATE-CANCEL-1 met (реальный uv_fs_read принят rc=0 без инъекции; uv_cancel того же запроса вернул UV_EBUSY=-16 до read callback в трёх прогонах 24/24, адрес запроса совпадает), 104-HOST-LATE-CANCEL-2 met (ровно один callback исходного чтения, 20 байт == fixture, единственный RESULT=OK), 104-HOST-LATE-CANCEL-3 met (callback → exactly-once cleanup 1/1/1 → reuse буфера → close; LOOP_ALIVE_AFTER_RUN=0, LOOP_CLOSE_RC=0; прежние success/reject/async/cancel пути на том же кандидате подтверждены, ASan 40/40 без диагностик); изоляция/backward-compatible met (243 tracked-путей только под .pdca/, от HEAD изменён только status); Git/checkpoint met (коммита шага 8 нет; freeze-пара sha256 701b010e…9159c0173a9 аттестована primary, cmp exit 0); дефектов кандидата не подтверждено; одно неблокирующее наблюдение учёта (поле фазы) закрыто этой ACT-записью; маршрут CHECK → ACT. Независимость actual-run (записана отдельно literal primary attestation): step8/check-independence-actual-runs-step8.md (sha256 {indep_sha}) — DO ses_d48d1eebfffeMMTKOprwFCc9qr opencode-go/muse-ember-1.1#max (95 records, 0 errors) vs CHECK {CHECK_SES} openai/gpt-6.2-sol#high (7 records, 0 errors), без failover: разные модели на фактических прогонах, подмены нет.",
        "check-record")

    # 4. ACT record placeholder (Step 8 context) -> ACT open.
    text = uniq(
        text,
        "#### ACT record\n\npending\n\n#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 8 открыт;",
        f"Outcome (шаг 8): ACCEPTED по независимому CHECK (104-HOST-LATE-CANCEL-1..3 met, изоляция/backward-compatible met, Git/checkpoint met; scope — только один наблюдаемый сценарий поздней отмены принятого uv_fs_read в изолированном libuv host). Принятый результат: на неизменённом кандидате (host.cpp sha256 {HOST_SHA}) реальный отказ libuv в отмене уже принятого запроса до callback подтверждён трассами трёх прогонов; request/buffer удерживались до callback, освобождение exactly-once, прежние пути сохранены. Evidence: do-report-step8.md; check-report-step8-accepted.md (sha256 {verdict_sha}); check-independence-actual-runs-step8.md (sha256 {indep_sha}); логи runs 001–003/asan/compat в step8/logs. Ограничения: момент завершения I/O на worker, статические гарантии владения, сгенерированная корутина, native handoff в обоих порядках, CLR/cross-thread гонки, измерения, остаток #104 (LLVM) и #105 НЕ проверялись и шагом 8 не заявляются. ACT открыт принятым этой записью; record остаётся OPEN до ретроспективы (пакет: step8/retrospective-step8-ready.md sha256 {retro_sha}); коммита до retrospective closure нет; следующего шага не открыто и не выбрано; внешнего refresh в этом ACT-open диспетче нет; push/PR/merge не выполнялись и этим диспетчем не разрешены.\n\n#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 8 открыт;",
        "act-record")

    # 5. Changed files: append Step 8 ACT-open artifacts after the logs bullet.
    text = uniq(
        text,
        "- .pdca/issue-104-105/rv1/step8/logs/* → source-bound evidence logs (run-001/002/003 по пяти сценариям, probe-asan, compat, task-start-compat, пробы блокировки/повторов)\n",
        "- .pdca/issue-104-105/rv1/step8/logs/* → source-bound evidence logs (run-001/002/003 по пяти сценариям, probe-asan, compat, task-start-compat, пробы блокировки/повторов)\n"
        f"- .pdca/issue-104-105/rv1/step8/{{check-receipt-step8-ready.md, build_ready_receipt.py, verify_ready.py}} → ready CHECK receipt после аттестации freeze-пары + сборщик/верификатор read-back идентичности (packaging only, кандидат без изменений)\n"
        f"- .pdca/issue-104-105/rv1/step8/{{check-report-step8-accepted.md, check-independence-actual-runs-step8.md, retrospective-step8-ready.md, build_retro_packet.py, open_act_status.py}} → припиненные дословно accepted-вердикт (ses_d48cc37c6ffeBtQLkf7RaO7wAs) + отдельная actual-run независимость + retrospective-ready пакет (только §Retrospective) + сборщики (ACT open, продукт без изменений)\n",
        "changed-files")

    # 6. Decisions append (unique line predicate).
    lines = text.splitlines(keepends=True)
    hits = [i for i, ln in enumerate(lines) if ln.startswith("Decisions: шаг 1 без overlay")]
    assert len(hits) == 1, hits
    lines[hits[0]] = lines[hits[0]].rstrip("\n") + (
        f" CHECK затем принял шаг 8 на замороженном кандидате (accepted при N=8/r=1/n=1/3 — 104-HOST-LATE-CANCEL-1..3 met, изоляция/совместимость met, Git/checkpoint met; независимость actual-run аттестована отдельно: DO ses_d48d1eebfffeMMTKOprwFCc9qr muse-ember-1.1#max 95 records vs CHECK {CHECK_SES} gpt-6.2-sol#high 7 records, 0 errors, no failover; дефектов кандидата нет; неблокирующее наблюдение о поле фазы закрыто этой записью); ACT открыт принятым этой записью, record остаётся OPEN до ретроспективы, коммит — только после retrospective closure, внешнего refresh в этом диспетче нет."
    ) + "\n"
    text = "".join(lines)

    rows = [
        f"{now} | CHECK | r1 | n=1 | accepted verdict pinned verbatim ({CHECK_SES}; 104-HOST-LATE-CANCEL-1/2/3 met, isolation/backward-compatible met, Git/checkpoint met; no confirmed candidate defects; non-blocking phase-field accounting observation aligned at this ACT write; route CHECK→ACT); actual-run independence pinned separately (DO muse-ember-1.1#max 95 records vs CHECK gpt-6.2-sol#high 7 records, 0 errors, no failover) | step8/check-report-step8-accepted.md (sha256 {verdict_sha}); step8/check-independence-actual-runs-step8.md (sha256 {indep_sha})",
        f"{now} | ACT | r1 | n=1 | ACT opened for Step 8 (accepted outcome recorded; record stays OPEN pending retrospective; Step 8 phase field aligned DO→ACT at the actual transition); retrospective packet ready (only act.md §Retrospective verbatim + exact scope inputs; no candidate check.md/overlay); candidate/counters/history preserved, no product change, no next step opened/chosen, no commit yet, no external checkpoint refresh this dispatch | step8/retrospective-step8-ready.md (sha256 {retro_sha}); .pdca/status/issue-104-105.md (§Step 8)",
    ]
    if not text.endswith("\n"):
        text += "\n"
    text += "".join(r + "\n" for r in rows)
    open(STATUS, "w").write(text)
    print(f"open_act written utc={now} status_sha256={sha(STATUS)} verdict={verdict_sha} indep={indep_sha} retro_ready={retro_sha}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
