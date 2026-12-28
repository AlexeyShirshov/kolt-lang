#!/usr/bin/env python3
"""Step 10 ACT closure status write (sole writer, one update): ACT record +
Lessons learned + closure event together, record completed/accepted.
Counters N=10/r=1/n=1/3 preserved; no new step, no N advance, no external
refresh, no commit in this script (authorized local autocommit runs
immediately after via commit_local.py; no post-commit status edit)."""
import datetime, hashlib, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP10=WT+"/.pdca/issue-104-105/rv1/step10"
HEAD="bea13d7e87eb610e4cdf2949517d09c17ffd1ab4"
OBJ_SHA="c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9"
RETRO_SES="ses_d48a0a252ffeESQ6LZtvR1bc3B"
RETRO_READY_SHA="a876797b7dd763f42e3d75c6c99676d07c24be82212596b1291e35b0490ab221"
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
    assert sha(STEP10+"/obj/suspend_read_104.o")==OBJ_SHA
    assert sha(STEP10+"/retrospective-step10-ready.md")==RETRO_READY_SHA
    now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    retro_sha=sha(STEP10+"/retrospective-step10.md")
    verdict_sha=sha(STEP10+"/check-report-step10-accepted.md")
    text=open(STATUS).read()
    text=uniq(text,
      "→ ACT open (record OPEN pending retrospective) → evidence: .pdca/issue-104-105/rv1/step10/ (do-report-step10.md; check-receipt-step10-ready.md; check-report-step10-accepted.md; check-independence-actual-runs-step10.md; retrospective-step10-ready.md; logs/*; overlay pdca-coder)",
      "→ ACT closed accepted (completed; retrospective pinned) → evidence: .pdca/issue-104-105/rv1/step10/ (do-report-step10.md; check-receipt-step10-ready.md; check-report-step10-accepted.md; check-independence-actual-runs-step10.md; retrospective-step10-ready.md; retrospective-step10.md; logs/*; overlay pdca-coder)",
      "steps-index")
    text=uniq(text,
      "- phase: `ACT` · record: `open` · outcome: `pending` (accepted outcome recorded; ACT открыт принятым CHECK этой записью, record остаётся OPEN до ретроспективы; поле фазы синхронизировано с фактическим переходом CHECK → ACT)",
      "- phase: `ACT` · record: `completed` · outcome: `accepted`",
      "phase-field")
    text=uniq(text,
      f"ACT открыт принятым этой записью; record остаётся OPEN до ретроспективы (пакет: step10/retrospective-step10-ready.md sha256 {RETRO_READY_SHA}); коммита до retrospective closure нет; следующего шага не открыто и не выбрано; внешнего refresh в этом ACT-open диспетче нет.",
      f"Ретроспектива припинована дословно (step10/retrospective-step10.md, sha256 {retro_sha}; сигнал: «Ретроспектива шага 10 завершена») и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 10 выполняется сразу после closure-записи узким манифестом, включающим принятый объект obj/suspend_read_104.o (force-add, несмотря на ignore; ровно один .o в манифесте, дубли obj/run-001/ и obj/run-002/ исключены), рецепт эмиссии и воспроизводимые свидетельства, plan/boundary+freeze ссылки, provisioning log и этот status — не status в одиночку; core dumps, credentials и посторонние пути в манифест не входят (хэш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve); planner boundary затем выбирает следующий шаг (executor не открывает и не выбирает; исходящие счётчики N=10/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет.",
      "act-record")
    text=uniq(text,
      "#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 10 открыт;",
      f"#### Lessons learned\n\nРетроспектива: step10/retrospective-step10.md (дословный оригинал {RETRO_SES} — сессия CHECK; пакет: retrospective-step10-ready.md, sha256 {RETRO_READY_SHA}). Уроки: (1) инструменты проверки — при первом сбое собственного парсера сверять спорные поля с сырым выводом штатного инструмента на том же артефакте и сохранять оба результата, чтобы было видно, что изменилось: объект или проверка; (2) граница эксперимента — для шагов кодогенерации сохранять цепочку «хеш входа → точная команда и окружение → хеш выхода → наблюдаемые инструкции и релокации», она подтверждает больше, чем exit code или совпадение имён, но не заменяет запуск; (3) сохранность результата — при упаковке явно отмечать, какие артефакты игнорирует Git (здесь один status не сохранил бы ни принятый .o, ни рецепт). Категории: проверка инструментов, граница эксперимента, сохранность результата. Пределы: выводы относятся к одному модулю, LLVM 14, x86_64-pc-linux-gnu и рецепту -O0/PIC; линковка, исполнение, handoff, оптимизации, измерения и #105 не проверялись; новых проверок в ретроспективе не было. Сигнал завершения: «Ретроспектива шага 10 завершена».\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 10 открыт;",
      "lessons")
    anchor=f"- .pdca/issue-104-105/rv1/step10/{{check-report-step10-accepted.md, check-independence-actual-runs-step10.md, retrospective-step10-ready.md, build_retro_packet.py, open_act_status.py}} → припиненные дословно accepted-вердикт ({RETRO_SES}) + отдельная actual-run независимость + retrospective-ready пакет (только §Retrospective) + сборщики (ACT open, продукт без изменений)\n"
    text=uniq(text,anchor,anchor+
      f"- .pdca/issue-104-105/rv1/step10/{{retrospective-step10.md, close_act_status.py, commit_local.py}} → припиненная дословно ретроспектива шага 10 ({RETRO_SES}; сигнал «Ретроспектива шага 10 завершена») + closure-запись ACT + локальный автокоммит принятого шага 10 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)\n",
      "changed-files")
    text=uniq(text,
      "freeze-копия этого status в designated external path выполняется после этой финальной freeze-записи (лог: logs/external-checkpoint-copy-freeze-step10.log); status после копии не изменяется до свежей primary attestation freeze-пары; ready CHECK receipt только после аттестации.",
      "Freeze-копия этого status в designated external path выполнена после freeze-записи и аттестована primary (sha256 0a5f8bcd7d30d8d368761d7ae5bf0ebbc486599c09c51ec44592eb2389e6fa86; лог: logs/external-checkpoint-copy-freeze-step10.log). ACT closure этого диспетча: ретроспектива припинована дословно и record закрыт принятым этой closure-записью (completed + Lessons learned + closure-событие одновременно); авторизованный локальный автокоммит принятого шага 10 выполняется сразу после closure-записи узким явным манифестом (политика auto; хэш — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve). В коммит force-add'ятся только: этот status + plan-step10-boundary.md + provisioning log + boundary/freeze checkpoint логи из rv1/logs + step10/пути шага 10 (принятый obj/suspend_read_104.o — ровно один .o в манифесте; скрипты emit/verify/probe/compat/open/freeze/packet/receipt/retro/close/commit, observation/do-report/пакеты/отчёты/ретроспектива, логи) несмотря на /.pdca/* и *.o в .gitignore; дублирующие obj/run-001/ и obj/run-002/, пустой probes/, core dumps и посторонние пути исключены. Внешнего refresh в этом диспетче нет.",
      "git-state")
    lines=text.splitlines(keepends=True)
    append_line(lines,"Decisions: шаг 1 без overlay",
      f" Ретроспектива затем припинована дословно ({RETRO_SES}; сигнал «Ретроспектива шага 10 завершена»), ACT ЗАКРЫТ принятым этой записью (completed + Lessons learned + closure одной записью); авторизованный локальный автокоммит принятого шага 10 — сразу после closure-записи узким манифестом с принятым объектом и воспроизводимым рецептом (push запрещён без свежего show+approve); planner boundary выбирает следующий шаг.",
      "decisions")
    append_line(lines,"Disposition: open. Resume: Step 6 открыт",
      " ACT-closure шага 10: ретроспектива припинована дословно и ACT ЗАКРЫТ принятым этой closure-записью (completed + Lessons learned + closure одной записью), локальный автокоммит шага 10 сразу после closure-записи, planner boundary выбирает следующий шаг; шаг 11 не открыт и не выбран, N не продвигается этим диспетчем.",
      "resume")
    text="".join(lines)
    row=(f"{now} | ACT | r1 | n=1 | retrospective pinned verbatim ({RETRO_SES}; signal: Ретроспектива шага 10 завершена); "
         f"Step 10 ACT CLOSED accepted — record completed with ACT record + Lessons learned + this closure event in one update; "
         f"outgoing counters N=10/r=1/n=1/3 kept, planner boundary decision inputs recorded in §Checkpoint (no step 11 opened/chosen, no N advance); "
         f"local autocommit of accepted Step 10 authorized and executed immediately after this write with narrow explicit manifest incl. accepted obj/suspend_read_104.o (sole .o, force-added despite ignore) + reproducible recipe/scripts/logs + plan/provisioning/boundary+freeze refs (status in commit = this snapshot; duplicate per-run objects/core/unrelated excluded; no post-commit edit, no external refresh this dispatch, no push/PR/publication/fetch) | "
         f"step10/retrospective-step10.md (sha256 {retro_sha}); step10/check-report-step10-accepted.md (sha256 {verdict_sha})\n")
    if not text.endswith("\n"): text+="\n"
    text+=row
    open(STATUS,"w").write(text)
    print(f"close_act written utc={now} status_sha256={sha(STATUS)} retro={retro_sha} verdict={verdict_sha}")
    return 0
if __name__=="__main__": sys.exit(main())
