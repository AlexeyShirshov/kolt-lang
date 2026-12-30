#!/usr/bin/env python3
"""Step 8 freeze status write: updates only Step 8-owned fragments of the
campaign status (DO result, Changed files, Git state, Steps index entry,
Decisions/Checkpoint resume appends, Progress log tail). Every replacement
is asserted unique; line appends target lines by unique startswith
predicates. Aborts without writing on any mismatch. Run once, before the
external checkpoint copy; nothing is edited after that copy.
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


def git(args):
    p = subprocess.run(["git"] + args, cwd=WT, capture_output=True, text=True)
    return p.returncode, p.stdout.strip()


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def uniq_replace(text, old, new, label):
    n = text.count(old)
    if n != 1:
        print(f"MISMATCH {label}: found={n}")
        sys.exit(1)
    return text.replace(old, new)


def append_to_line(lines, prefix, suffix, label):
    hits = [i for i, ln in enumerate(lines) if ln.startswith(prefix)]
    if len(hits) != 1:
        print(f"MISMATCH {label}: predicate {prefix[:40]!r} hits={len(hits)}")
        sys.exit(1)
    lines[hits[0]] = lines[hits[0]].rstrip("\n") + suffix + "\n"


def main():
    rc_top, top = git(["rev-parse", "--show-toplevel"])
    rc_head, head = git(["rev-parse", "HEAD"])
    assert rc_top == 0 and top == WT, (rc_top, top)
    assert rc_head == 0 and head == HEAD, (rc_head, head)

    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    do_sha = sha(STEP8 + "/do-report-step8.md")
    pkt_sha = sha(STEP8 + "/check-packet-step8-pending-attestation.md")
    cp_sha = sha(STEP8 + "/copy_checkpoint.py")
    bp_sha = sha(STEP8 + "/build_packet.py")
    rn_sha = sha(STEP8 + "/run_host.py")

    text = open(STATUS).read()

    # 1. Steps index entry (line 19 fragment)
    text = uniq_replace(
        text,
        "→ verdict: pending → evidence: .pdca/issue-104-105/rv1/step8/ (successor locator; overlay pdca-coder)",
        f"→ credited: pending (candidate FROZEN pending attestation — host.cpp sha256 {HOST_SHA}…) → verdict: pending → evidence: .pdca/issue-104-105/rv1/step8/ (host.cpp; do-report-step8.md; check-packet-step8-pending-attestation.md; logs/*; overlay pdca-coder)",
        "steps-index")

    # 2. DO result (opening placeholder -> frozen candidate)
    do_result = (
        f"Кандидат заморожен (pending attestation + CHECK): .pdca/issue-104-105/rv1/step8/do-report-step8.md (sha256 {do_sha}). "
        f"Продукт: step8/src/host.cpp (sha256 {HOST_SHA}; successor принятого host шага 5: сохранены success/inject/async/cancel-accepted пути, новый late-путь `--late-cancel-read` — реальная подача принята (rc=0, LIBUV), управляемая задержка 100 мс внутри open callback на loop-потоке, затем `uv_cancel` того же запроса, на который libuv реально отказывает `CANCEL_RC=-16`/`UV_EBUSY` до доставки callback; ровно один реальный callback с успехом исходного чтения (20 байт == fixture), отказ не второй исход, buffer reuse только после callback+exactly-once cleanup, cleanup 1/1/1, чистый loop close; host exit 0 = исход чтения), "
        f"step8/run_host.py (sha256 {rn_sha}; пять сценариев отдельными логами: success 23, reject 24, async 26, cancel 27, late 24 проверок), "
        f"step8/probe_asan.py (logs/probe-asan-step8.log exit 0, 40/40), step8/collect_compat.py + logs/compat-step8.log (exit 0 PASS vs HEAD {HEAD[:9]}…), "
        f"step8/collect_task_start_compat.py + logs/task-start-compat-step8.log (exit 0 PASS от task-start a35bd10c…: 7 коммитов шагов 1–7, 243 tracked-путей только под .pdca/, незакоммичен tracked только статус, ignored входы step8/ — 34). "
        f"Пробы выбора сценария (не формальные прогоны): probe_blocking.py (pread FIFO/PTY — ESPIPE), probe_late_repeat.py (5/5 EBUSY+успех), probe-late-run.log. "
        f"CHECK-пакет: check-packet-step8-pending-attestation.md (sha256 {pkt_sha}; complete check.md + pdca-coder секции дословно; PENDING attestation, не ready receipt). "
        f"Context7 /libuv/libuv перед новым использованием uv_cancel: отказывает исполняющемуся/завершившему исполнение запросу; результат отказа записан из фактического возврата и сверен с -errno.EBUSY. "
        f"Момент окончания I/O на worker не выводится; generated resume/destroy, native handoff и #105 не заявляются. Без LLVM-провизионинга, production/normal-build изменений и коммита до независимого CHECK.")
    text = uniq_replace(
        text,
        "not reached: DO шага 8 только что открыт этой записью; кандидат появится в successor locator .pdca/issue-104-105/rv1/step8/.",
        do_result,
        "do-result")

    # 3. Changed files (Step 8 bullet)
    text = uniq_replace(
        text,
        "- .pdca/status/issue-104-105.md → открытие шага 8 (память/координаты/Checkpoint/Step 8 record/Progress log); история шагов 1–7 сохранена без изменений\n",
        "- .pdca/status/issue-104-105.md → открытие+freeze шага 8 (память/координаты/Checkpoint/Step 8 record/Progress log); история шагов 1–7 сохранена без изменений\n"
        f"- .pdca/issue-104-105/rv1/step8/src/host.cpp → successor host шага 8 (новый late-cancel сценарий; прежние пути сохранены)\n"
        f"- .pdca/issue-104-105/rv1/step8/{{run_host.py, probe_asan.py, collect_compat.py, collect_task_start_compat.py, probe_blocking.py, probe_late_repeat.py, adapt_scripts.py, freeze_status.py, copy_checkpoint.py (sha256 {cp_sha}), build_packet.py (sha256 {bp_sha}), README.md, do-report-step8.md, check-packet-step8-pending-attestation.md}} → runner/пробы/compat/копировщик/сборщик пакета/DO-отчёт/CHECK-пакет (pending attestation; bookkeeping only)\n"
        "- .pdca/issue-104-105/rv1/step8/logs/* → source-bound evidence logs (run-001/002/003 по пяти сценариям, probe-asan, compat, task-start-compat, пробы блокировки/повторов)\n",
        "changed-files")

    # 4. Git state (Step 8 segment)
    text = uniq_replace(
        text,
        "status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 8 opening), tracked в HEAD a00a39152ec8acb780f174b810626bc964515fc7 как принятый шаг 7; коммита до независимого CHECK нет (политика: только принятый шаг; прежнее одобренное push до b856e3110 этот шаг не покрывает), push/PR/merge/fetch/remote/tracking-изменения запрещены.",
        f"status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 8 opening+freeze), tracked в HEAD {HEAD} как принятый шаг 7; коммита до независимого CHECK нет (политика: только принятый шаг; прежнее одобренное push до b856e3110 этот шаг не покрывает), push/PR/merge/fetch/remote/tracking-изменения запрещены. Freeze-копия этого status в designated external path выполняется сразу после этой записи; status после копии не изменяется до свежей primary attestation freeze-пары (лог: logs/external-checkpoint-copy-freeze-step8.log).",
        "git-state")

    lines = text.splitlines(keepends=True)

    append_to_line(lines,
        "Decisions: шаг 1 без overlay",
        f" Шаг 8 открыт свежим sole writer ses_d48d1eebfffeMMTKOprwFCc9qr (N=8/r=1/n=1/3, manual; root /home/alex/sources/kolt-lang-worktrees/issue-104-105 и HEAD {HEAD} подтверждены до первой записи; boundary-пара аттестована primary, sha256 8f90529c…f728f386, cmp exit 0 — против неё открыто): successor host в step8/ сохраняет success/inject/async/cancel-accepted пути шага 5, новый late-путь — реальная подача принята (rc=0), управляемая задержка 100 мс внутри open callback, `uv_cancel` того же запроса отклонён libuv (UV_EBUSY=-16) до callback, ровно один callback успеха исходного чтения, reuse буфера только после callback+cleanup; без LLVM/производственных изменений, коммит только после независимого CHECK. Шаг 8 заморожен pending attestation: successor host (sha256 {HOST_SHA}) сохраняет прежние пути; late-путь (runs 001–003 late 24/24; пробы 5/5) — submit rc=0 LIBUV, cancel rc=-16 EBUSY, callback result=20 байты fixture, один RESULT=OK, cleanup 1/1/1; freeze-пара — свежий refresh после финальной записи status, ready receipt только после primary attestation пары.",
        "decisions")

    append_to_line(lines,
        "Checkpoint: disposition:",
        f" Шаг 8 открыт fresh sole writer ses_d48d1eebfffeMMTKOprwFCc9qr (overlay pdca-coder) после подтверждения root + HEAD {HEAD} против primary-attested boundary пары 8f90529c…f728f386 под N=8/r=1/n=1; кандидат заморожен в evidence — .pdca/issue-104-105/rv1/step8/; критерии 104-HOST-LATE-CANCEL-1..3 дословно в plan-step8-boundary.md. Freeze-пара шага 8 — свежий refresh финального status в designated external path сразу после финальной записи status, затем свежая primary attestation пары; ready CHECK receipt — только после аттестации, CHECK в DO-диспетче не запускался, коммита нет.",
        "checkpoint-field")

    append_to_line(lines,
        "Current: Steps 1–6 closed/accepted (Step 1",
        f" Шаг 8 открыт fresh sole writer ses_d48d1eebfffeMMTKOprwFCc9qr (N=8/r=1/n=1/3, manual, pdca-coder) против primary-attested boundary пары sha256 8f90529c…f728f386 (cmp exit 0, 242038/242038); кандидат шага 8 FROZEN pending attestation (host.cpp sha256 {HOST_SHA}; do-report-step8.md {do_sha[:12]}…; check-packet-step8-pending-attestation.md {pkt_sha[:12]}…, PENDING attestation); freeze-пара — свежий refresh финального status после этой записи, ready CHECK receipt только после primary attestation пары, CHECK не запускался, коммита нет.",
        "campaign-current")

    append_to_line(lines,
        "Disposition: open. Resume: Step 6 открыт",
        " Boundary-шаг8 (DO freeze): свежий executor (overlay pdca-coder) подтверждает root=/home/alex/sources/kolt-lang-worktrees/issue-104-105 и HEAD a00a39152ec8acb780f174b810626bc964515fc7, открыл Step 8 по boundary PLAN (.pdca/issue-104-105/rv1/plan-step8-boundary.md, sha256 54a8eb34…32bb5) в successor evidence locator .pdca/issue-104-105/rv1/step8/ под уже записанным ACT-переходом N=7→N=8 (n=1); outgoing writer шаг 8 НЕ открывал. Step8-boundary пара ATTESTED primary (полный sha256 8f90529c02f9a93a88957a0aa32cec8b941a92e6c1d693f308c1fc7fb728f386 на обеих копиях, cmp exit 0, 242038/242038; log: logs/external-checkpoint-copy-boundary-step8.log). Кандидат FROZEN pending attestation (host.cpp sha256 1e134196…6b24; runs 001–003 late 24/24 EBUSY→успех; ASan 40/40; compat+task-start PASS); freeze-пара — refresh после этой записи, ready receipt до неё не выпускается, коммита нет.",
        "resume-line")

    append_to_line(lines,
        "External checkpoint (вне worktree):",
        " Step8-freeze refresh этого диспетча: копия финального freeze status в тот же внешний путь сразу после записи; доказательство — logs/external-checkpoint-copy-freeze-step8.log (cp/cmp exits, пути, UTC, оба хеша, размеры, HEAD/branch); аттестация этой пары PENDING primary, reliance до аттестации нет, status после копии не изменяется.",
        "external-checkpoint")

    text = "".join(lines)

    rows = [
        f"{now} | DO | r1 | n=1 | runs recorded (recording-time row; per-run UTC windows inside logs): step8-run-001 (success 23/23 host 0; reject 24/24 host 1 expected-negative; async 26/26 host 1; cancel 27/27 host 1; late 24/24 host 0 — submit rc=0 LIBUV, delay 100ms, cancel_rc=-16 UV_EBUSY same req_ptr before callback, callback result=20 fixture bytes, single RESULT=OK, cleanup 1/1/1); step8-run-002 and run-003 same counts/order all five scenarios; probe-asan 40/40 exit 0; compat-step8 exit 0 PASS vs HEAD a00a3915…; task-start-compat-step8 exit 0 PASS from a35bd10c… (7 commits, 243 tracked paths confined to .pdca/, uncommitted tracked=status only, ignored step8 inputs 34); exploratory probes probe-blocking (FIFO/PTY pread ESPIPE), probe-late-repeat 5/5, probe-late-run preserved | step8/logs/run-run-001-*.log; run-run-002-*.log; run-run-003-*.log; probe-asan-step8.log; compat-step8.log; task-start-compat-step8.log",
        f"{now} | DO | r1 | n=1 | Step 8 candidate FROZEN pending attestation (src/host.cpp sha256 {HOST_SHA}; do-report-step8.md sha256 {do_sha}; check-packet-step8-pending-attestation.md sha256 {pkt_sha} — complete check.md + pdca-coder sections verbatim, NOT a ready receipt; runs 001–003 green all five scenarios, ASan 40/40, compat + task-start-compat PASS confined to .pdca/); final status written BEFORE external checkpoint refresh at this dispatch; status unchanged after copy until fresh primary attestation; CHECK not run; no commit/push/PR/fetch/remote/tracking changes | step8/do-report-step8.md; step8/check-packet-step8-pending-attestation.md; logs/external-checkpoint-copy-freeze-step8.log (written at copy)",
    ]
    if not text.endswith("\n"):
        text += "\n"
    text += "".join(r + "\n" for r in rows)
    open(STATUS, "w").write(text)
    print(f"freeze_status written utc={now} status_sha256={sha(STATUS)} do_sha256={do_sha} packet_sha256={pkt_sha}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
