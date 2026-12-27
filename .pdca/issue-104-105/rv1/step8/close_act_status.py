#!/usr/bin/env python3
"""Step 8 ACT closure status write (single writer, one update): pins the
retrospective reference, fills ACT record + Lessons learned, marks the
Step 8 record completed/accepted, aligns resume/checkpoint coherently,
and appends the closure event — all in this single write. Counters
N=8/r=1/n=1/3 and all prior history preserved; no new step opened, no
N advance, no external refresh, no commit here (the separately authorized
local autocommit executes immediately after this write via
commit_local.py; no post-commit status edit). Every replacement asserted
unique; aborts without writing on mismatch.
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
RETRO_SES = "ses_d48cc37c6ffeBtQLkf7RaO7wAs"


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


def append_line(lines, prefix, suffix, label):
    hits = [i for i, ln in enumerate(lines) if ln.startswith(prefix)]
    if len(hits) != 1:
        print(f"MISMATCH {label}: predicate hits={len(hits)}")
        sys.exit(1)
    lines[hits[0]] = lines[hits[0]].rstrip("\n") + suffix + "\n"


def main():
    rc_top, top = git(["rev-parse", "--show-toplevel"])
    rc_head, head = git(["rev-parse", "HEAD"])
    assert rc_top == 0 and top == WT
    assert rc_head == 0 and head == HEAD
    assert sha(STEP8 + "/src/host.cpp") == HOST_SHA

    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    retro_sha = sha(STEP8 + "/retrospective-step8.md")
    verdict_sha = sha(STEP8 + "/check-report-step8-accepted.md")

    text = open(STATUS).read()

    # Steps index: ACT open -> closed.
    text = uniq(
        text,
        "→ ACT open (record OPEN pending retrospective) → evidence: .pdca/issue-104-105/rv1/step8/ (do-report-step8.md; check-receipt-step8-ready.md; check-report-step8-accepted.md; check-independence-actual-runs-step8.md; retrospective-step8-ready.md; logs/*; overlay pdca-coder)",
        f"→ ACT closed accepted (completed; retrospective pinned) → evidence: .pdca/issue-104-105/rv1/step8/ (do-report-step8.md; check-receipt-step8-ready.md; check-report-step8-accepted.md; check-independence-actual-runs-step8.md; retrospective-step8-ready.md; retrospective-step8.md; logs/*; overlay pdca-coder)",
        "steps-index")

    # Phase/record alignment completed/accepted.
    text = uniq(
        text,
        "- phase: `ACT` · record: `open` · outcome: `pending` (accepted outcome recorded; ACT открыт принятым CHECK этой записью, record остаётся OPEN до ретроспективы; поле фазы синхронизировано с фактическим переходом CHECK → ACT по наблюдению CHECK)",
        "- phase: `ACT` · record: `completed` · outcome: `accepted`",
        "phase-field")

    # ACT record open -> closed (unique Step 8 context).
    text = uniq(
        text,
        "Ограничения: момент завершения I/O на worker, статические гарантии владения, сгенерированная корутина, native handoff в обоих порядках, CLR/cross-thread гонки, измерения, остаток #104 (LLVM) и #105 НЕ проверялись и шагом 8 не заявляются. ACT открыт принятым этой записью; record остаётся OPEN до ретроспективы (пакет: step8/retrospective-step8-ready.md sha256 2def14afbeee12da83f9395fca732e28b5fa2adb7d889f5c76a5745c2ae88426); коммита до retrospective closure нет; следующего шага не открыто и не выбрано; внешнего refresh в этом ACT-open диспетче нет; push/PR/merge не выполнялись и этим диспетчем не разрешены.",
        f"Ограничения: момент завершения I/O на worker, статические гарантии владения, сгенерированная корутина, native handoff в обоих порядках, CLR/cross-thread гонки, измерения, sync baseline #62, остаток #104 (LLVM) и #105 НЕ проверялись и шагом 8 не заявляются. Ретроспектива припинована дословно (step8/retrospective-step8.md, sha256 {retro_sha}; сигнал: «Ретроспектива шага 8 завершена») и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: согласованный локальный автокоммит принятого шага 8 выполняется сразу после closure-записи (хэш — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; прежнее одобренное push до шага 5 этот новый коммит не покрывает, push запрещён без свежего show+approve); planner boundary затем выбирает следующий шаг (executor не открывает и не выбирает; исходящие счётчики N=8/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет.",
        "act-record")

    # Lessons learned (Step 8 context).
    text = uniq(
        text,
        "#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 8 открыт;",
        f"#### Lessons learned\n\nРетроспектива: step8/retrospective-step8.md (дословный оригинал {RETRO_SES} — сессия CHECK; пакет: retrospective-step8-ready.md, sha256 2def14afbeee12da83f9395fca732e28b5fa2adb7d889f5c76a5745c2ae88426). Уроки: (1) доказательства исполнения — сохранять общий ID от подачи до cleanup и проверять оба исхода отмены; задержку использовать как способ воспроизвести сценарий, а не как часы рабочего потока; (2) совместимость — включать сравнение с baseline начала задачи уже в первый пакет, даже когда эксперимент изолирован; (3) учёт состояния — при записи перехода синхронизировать заголовок фазы, последнюю запись журнала и точку возобновления до копирования checkpoint. Категории: доказательства исполнения, совместимость, учёт состояния. Пределы: наблюдения относятся к одному сценарию на Linux x86_64/libuv 1.43.0; момент завершения I/O на рабочем потоке, статические гарантии владения, поведение сгенерированной корутины и результаты #105 не устанавливались; новых проверок в ретроспективе не было. Сигнал завершения: «Ретроспектива шага 8 завершена».\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 8 открыт;",
        "lessons")

    # Changed files: add closure artifacts after ACT-open bullet.
    anchor = "- .pdca/issue-104-105/rv1/step8/{check-report-step8-accepted.md, check-independence-actual-runs-step8.md, retrospective-step8-ready.md, build_retro_packet.py, open_act_status.py} → припиненные дословно accepted-вердикт (ses_d48cc37c6ffeBtQLkf7RaO7wAs) + отдельная actual-run независимость + retrospective-ready пакет (только §Retrospective) + сборщики (ACT open, продукт без изменений)\n"
    text = uniq(
        text, anchor,
        anchor +
        f"- .pdca/issue-104-105/rv1/step8/{{retrospective-step8.md, close_act_status.py, commit_local.py}} → припиненная дословно ретроспектива шага 8 (ses_d48cc37c6ffeBtQLkf7RaO7wAs; сигнал «Ретроспектива шага 8 завершена») + closure-запись ACT + локальный автокоммит принятого шага 8 (manifest/hash/exit в отчёте исполнителя; bookkeeping only)\n",
        "changed-files")

    # Git state (Step 8 segment): closing + autocommit-after-write.
    text = uniq(
        text,
        "Freeze-копия этого status в designated external path выполняется сразу после этой записи; status после копии не изменяется до свежей primary attestation freeze-пары (лог: logs/external-checkpoint-copy-freeze-step8.log).",
        "Freeze-копия этого status в designated external path выполнена после freeze-записи и аттестована primary (sha256 701b010e…9159c0173a9; лог: logs/external-checkpoint-copy-freeze-step8.log). ACT closure этого диспетча: ретроспектива припинована дословно и record закрыт принятым этой closure-записью (completed + Lessons learned + closure-событие одновременно); согласованный локальный автокоммит принятого шага 8 выполняется сразу после closure-записи (политика auto; хэш — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; прежнее одобренное push до шага 5 этот новый коммит не покрывает, push запрещён без свежего show+approve). В коммит force-add'ятся только status + checkpoint логи шага 8 из rv1/logs (если не были трекнуты ранее) + step8/пути шага 8 (host, scripts, evidence, пакеты/отчёты, ретроспектива) несмотря на /.pdca/* в .gitignore; build/ и __pycache__/ исключены, скомпилированных бинарников в манифесте нет. Внешнего refresh в этом диспетче нет.",
        "git-state")

    lines = text.splitlines(keepends=True)
    append_line(lines, "Decisions: шаг 1 без overlay",
        f" Ретроспектива затем припинована дословно ({RETRO_SES}; сигнал «Ретроспектива шага 8 завершена»), ACT ЗАКРЫТ принятым этой записью (completed + Lessons learned + closure одной записью); согласованный локальный автокоммит принятого шага 8 — сразу после closure-записи (push запрещён без свежего show+approve; прежнее одобренное push шагов 1–5 этот новый коммит не покрывает); planner boundary выбирает следующий шаг.",
        "decisions")
    append_line(lines, "Disposition: open. Resume: Step 6 открыт",
        " ACT-closure шага 8: ретроспектива припинована дословно и ACT ЗАКРЫТ принятым этой closure-записью (completed + Lessons learned + closure одной записью), локальный автокоммит шага 8 сразу после closure-записи, planner boundary выбирает следующий шаг; шаг 9 не открыт и не выбран, N не продвигается этим диспетчем.",
        "resume")

    text = "".join(lines)
    row = (f"{now} | ACT | r1 | n=1 | retrospective pinned verbatim ({RETRO_SES}; signal: Ретроспектива шага 8 завершена); "
           f"Step 8 ACT CLOSED accepted — record completed with ACT record + Lessons learned + this closure event in one update; "
           f"outgoing counters N=8/r=1/n=1/3 kept, planner boundary decision inputs recorded in §Checkpoint (no step 9 opened/chosen, no N advance); "
           f"local autocommit of accepted Step 8 authorized and executed immediately after this write (status in commit = this snapshot; no post-commit edit, no external refresh this dispatch, no push/PR/publication/fetch) | "
           f"step8/retrospective-step8.md (sha256 {retro_sha}); step8/check-report-step8-accepted.md (sha256 {verdict_sha})\n")
    if not text.endswith("\n"):
        text += "\n"
    text += row
    open(STATUS, "w").write(text)
    print(f"close_act written utc={now} status_sha256={sha(STATUS)} retro={retro_sha}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
