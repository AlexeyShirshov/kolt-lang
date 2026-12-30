#!/usr/bin/env python3
"""Step 9 ACT closure status write (sole writer, one update): ACT record +
Lessons learned + closure event together, record completed/accepted.
Counters N=9/r=1/n=1/3 preserved; no new step, no N advance, no external
refresh, no commit in this script (authorized local autocommit runs
immediately after via commit_local.py; no post-commit status edit)."""
import datetime, hashlib, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP9=WT+"/.pdca/issue-104-105/rv1/step9"
HEAD="23aae832347dfe257dc92bf3c0d0e12037a05f44"
GEN_SHA="8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3"
RETRO_SES="ses_d48adba0fffeMJ3CEYOFxIjD3T"
RETRO_READY_SHA="a316ecee532495d308e04eeff607ef932270e90febf8bc00df6365a03e3162de"
def git(a):
    p=subprocess.run(["git"]+a,cwd=WT,capture_output=True,text=True); return p.returncode,p.stdout.strip()
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def uniq(text,old,new,label):
    n=text.count(old)
    if n!=1: print(f"MISMATCH {label}: found={n}"); sys.exit(1)
    return text.replace(old,new,1)
def append_line(lines,prefix,suffix,label):
    hits=[i for i,ln in enumerate(lines) if ln.startswith(prefix)]
    if len(hits)!=1: print(f"MISMATCH {label}: hits={len(hits)}"); sys.exit(1)
    lines[hits[0]]=lines[hits[0]].rstrip("\n")+suffix+"\n"
def main():
    rc_top,top=git(["rev-parse","--show-toplevel"]); rc_head,head=git(["rev-parse","HEAD"])
    assert rc_top==0 and top==WT and rc_head==0 and head==HEAD
    assert sha(STEP9+"/src/gen.cpp")==GEN_SHA
    now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    retro_sha=sha(STEP9+"/retrospective-step9.md")
    verdict_sha=sha(STEP9+"/check-report-step9-accepted.md")
    text=open(STATUS).read()
    text=uniq(text,
      "→ ACT open (record OPEN pending retrospective) → evidence: .pdca/issue-104-105/rv1/step9/ (do-report-step9.md; check-receipt-step9-ready.md; check-report-step9-accepted.md; check-independence-actual-runs-step9.md; retrospective-step9-ready.md; logs/*; overlay pdca-coder)",
      "→ ACT closed accepted (completed; retrospective pinned) → evidence: .pdca/issue-104-105/rv1/step9/ (do-report-step9.md; check-receipt-step9-ready.md; check-report-step9-accepted.md; check-independence-actual-runs-step9.md; retrospective-step9-ready.md; retrospective-step9.md; logs/*; overlay pdca-coder)",
      "steps-index")
    text=uniq(text,
      "- phase: `ACT` · record: `open` · outcome: `pending` (accepted outcome recorded; ACT открыт принятым CHECK этой записью, record остаётся OPEN до ретроспективы; поле фазы синхронизировано с фактическим переходом CHECK → ACT)",
      "- phase: `ACT` · record: `completed` · outcome: `accepted`",
      "phase-field")
    text=uniq(text,
      f"ACT открыт принятым этой записью; record остаётся OPEN до ретроспективы (пакет: step9/retrospective-step9-ready.md sha256 {RETRO_READY_SHA}); коммита до retrospective closure нет (последующий автокоммит обязан включать принятый исходник генератора и воспроизводимые свидетельства, не только status); следующего шага не открыто и не выбрано; внешнего refresh в этом ACT-open диспетче нет.",
      f"Ретроспектива припинована дословно (step9/retrospective-step9.md, sha256 {retro_sha}; сигнал: «Ретроспектива шага 9 завершена») и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 9 выполняется сразу после closure-записи узким манифестом, включающим исходник генератора (force-add, несмотря на ignore), обе IR-снимка, воспроизводимые скрипты/логи, plan/boundary+freeze ссылки, provisioning log и этот status — не status в одиночку; сгенерированные бинарники, core dumps, credentials и посторонние пути в манифест не входят (хэш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve); planner boundary затем выбирает следующий шаг (executor не открывает и не выбирает; исходящие счётчики N=9/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет.",
      "act-record")
    text=uniq(text,
      "#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 9 открыт;",
      f"#### Lessons learned\n\nРетроспектива: step9/retrospective-step9.md (дословный оригинал {RETRO_SES} — сессия CHECK; пакет: retrospective-step9-ready.md, sha256 {RETRO_READY_SHA}). Уроки: (1) проверка преобразований — проверять валидность IR и эффект прохода раздельно; сохранённый отрицательный контроль run-004 показывает, что зелёного verifier недостаточно, нужны структурные признаки ожидаемого преобразования; (2) совместимость инструментов — сверять сигнатуры и поведение intrinsics с закреплённой версией LLVM на минимальном примере до сборки полного генератора, документация текущей версии такую проверку не заменяет; (3) воспроизводимость поставки — заранее проверять правила Git для путей исходников и обязательных свидетельств (здесь gen.cpp игнорируется Git, чистый git status не показывает, что исходник войдёт в поставку). Категории: проверка преобразований, совместимость инструментов, воспроизводимость поставки. Пределы: наблюдения относятся к генерации и lowering одного модуля на LLVM 14.0.0/x86_64-pc-linux-gnu; нативный объект, линковка с libuv, фактическое возобновление, оба порядка handoff и измерения не проверялись; новых проверок в ретроспективе не было. Сигнал завершения: «Ретроспектива шага 9 завершена».\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 9 открыт;",
      "lessons")
    anchor=f"- .pdca/issue-104-105/rv1/step9/{{check-report-step9-accepted.md, check-independence-actual-runs-step9.md, retrospective-step9-ready.md, build_retro_packet.py, open_act_status.py}} → припиненные дословно accepted-вердикт ({RETRO_SES}) + отдельная actual-run независимость + retrospective-ready пакет (только §Retrospective) + сборщики (ACT open, продукт без изменений)\n"
    text=uniq(text,anchor,anchor+
      f"- .pdca/issue-104-105/rv1/step9/{{retrospective-step9.md, close_act_status.py, commit_local.py}} → припиненная дословно ретроспектива шага 9 ({RETRO_SES}; сигнал «Ретроспектива шага 9 завершена») + closure-запись ACT + локальный автокоммит принятого шага 9 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)\n",
      "changed-files")
    text=uniq(text,
      "freeze-копия этого status в designated external path выполняется после этой финальной freeze-записи (лог: logs/external-checkpoint-copy-freeze-step9.log); status после копии не изменяется до свежей primary attestation freeze-пары; ready CHECK receipt только после аттестации.",
      "Freeze-копия этого status в designated external path выполнена после freeze-записи и аттестована primary (sha256 a1d9bf9006a01f21db521bb5058ae192433b8e2b8d6da9dc982d054b07f9e28b; лог: logs/external-checkpoint-copy-freeze-step9.log). ACT closure этого диспетча: ретроспектива припинована дословно и record закрыт принятым этой closure-записью (completed + Lessons learned + closure-событие одновременно); авторизованный локальный автокоммит принятого шага 9 выполняется сразу после closure-записи узким явным манифестом (политика auto; хэш — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve). В коммит force-add'ятся только: этот status + plan-step9-boundary.md + provisioning log + boundary/freeze checkpoint логи из rv1/logs + step9/пути шага 9 (src/gen.cpp, обе IR-снимка, скрипты, observation/do-report/пакеты/отчёты/ретроспектива, логи и probe-источники/IR) несмотря на /.pdca/* в .gitignore; сгенерированные бинарники `gen`, дублирующий каталог ir/run-006/, core dumps и посторонние пути исключены. Внешнего refresh в этом диспетче нет.",
      "git-state")
    lines=text.splitlines(keepends=True)
    append_line(lines,"Decisions: шаг 1 без overlay",
      f" Ретроспектива затем припинована дословно ({RETRO_SES}; сигнал «Ретроспектива шага 9 завершена»), ACT ЗАКРЫТ принятым этой записью (completed + Lessons learned + closure одной записью); авторизованный локальный автокоммит принятого шага 9 — сразу после closure-записи узким манифестом с исходником генератора и воспроизводимыми свидетельствами (push запрещён без свежего show+approve); planner boundary выбирает следующий шаг.",
      "decisions")
    append_line(lines,"Disposition: open. Resume: Step 6 открыт",
      " ACT-closure шага 9: ретроспектива припинована дословно и ACT ЗАКРЫТ принятым этой closure-записью (completed + Lessons learned + closure одной записью), локальный автокоммит шага 9 сразу после closure-записи, planner boundary выбирает следующий шаг; шаг 10 не открыт и не выбран, N не продвигается этим диспетчем.",
      "resume")
    text="".join(lines)
    row=(f"{now} | ACT | r1 | n=1 | retrospective pinned verbatim ({RETRO_SES}; signal: Ретроспектива шага 9 завершена); "
         f"Step 9 ACT CLOSED accepted — record completed with ACT record + Lessons learned + this closure event in one update; "
         f"outgoing counters N=9/r=1/n=1/3 kept, planner boundary decision inputs recorded in §Checkpoint (no step 10 opened/chosen, no N advance); "
         f"local autocommit of accepted Step 9 authorized and executed immediately after this write with narrow explicit manifest incl. generator source + both IR snapshots + reproducible scripts/logs + plan/provisioning/boundary+freeze refs (status in commit = this snapshot; no binaries/core/unrelated; no post-commit edit, no external refresh this dispatch, no push/PR/publication/fetch) | "
         f"step9/retrospective-step9.md (sha256 {retro_sha}); step9/check-report-step9-accepted.md (sha256 {verdict_sha})\n")
    if not text.endswith("\n"): text+="\n"
    text+=row
    open(STATUS,"w").write(text)
    print(f"close_act written utc={now} status_sha256={sha(STATUS)} retro={retro_sha} verdict={verdict_sha}")
    return 0
if __name__=="__main__": sys.exit(main())
