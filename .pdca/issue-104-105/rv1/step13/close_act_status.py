#!/usr/bin/env python3
"""Step 13 ACT closure status write (sole writer, one update): ACT record +
Lessons learned + closure event together, record completed/accepted.
Counters N=13/r=1/n=1/3 preserved; no new step, no N advance, no external
refresh, no commit in this script (authorized local autocommit runs
immediately after via commit_local.py; no post-commit status edit)."""
import datetime, hashlib, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP13=WT+"/.pdca/issue-104-105/rv1/step13"
HEAD="e06c06e0ef79569ed3dea6467b2d25c168ad498a"
HOST_SHA="7c0433e1dcea4624db1e98f5c5c6f5cb9b37880a395ac45f2d63cdcc6ee0aab7"
RETRO_SES="ses_d4876781effev9sv9zcmmwhkZU"
RETRO_READY_SHA="8ac750d591a26710b79f4e68fa8a557ccbded60f59b015706c420697eba9924a"
RETRO_V2_SHA="c3c9bb0b599d63a4f84c5bb4ea8f39fdd71c90137be9f8b236421cfe674b420a"
FREEZE_SHA="3b1c00622484e95c26ee35405822aeaa9438a6d6fcebe569e8c6ca609147a486"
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
    assert sha(STEP13+"/src/host.cpp")==HOST_SHA
    assert sha(STEP13+"/retrospective-step13-ready.md")==RETRO_READY_SHA
    assert sha(STEP13+"/retrospective-step13-ready-v2.md")==RETRO_V2_SHA
    now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    retro_sha=sha(STEP13+"/retrospective-step13.md")
    verdict_sha=sha(STEP13+"/check-report-step13-accepted.md")
    text=open(STATUS).read()
    text=uniq(text,
      "→ ACT open (record OPEN pending retrospective) → evidence: .pdca/issue-104-105/rv1/step13/ (do-report-step13.md; check-receipt-step13-ready.md; check-report-step13-accepted.md; check-independence-actual-runs-step13.md; retrospective-step13-ready.md; logs/*; overlay pdca-coder)",
      "→ ACT closed accepted (completed; retrospective pinned) → evidence: .pdca/issue-104-105/rv1/step13/ (do-report-step13.md; check-receipt-step13-ready.md; check-report-step13-accepted.md; check-independence-actual-runs-step13.md; retrospective-step13-ready.md; retrospective-step13-ready-v2.md; retrospective-step13.md; logs/*; overlay pdca-coder)",
      "steps-index")
    text=uniq(text,
      "- phase: `ACT` · record: `open` · outcome: `pending` (accepted outcome recorded; ACT открыт принятым CHECK этой записью, record остаётся OPEN до ретроспективы; поле фазы синхронизировано с фактическим переходом CHECK → ACT)",
      "- phase: `ACT` · record: `completed` · outcome: `accepted`",
      "phase-field")
    text=uniq(text,
      f"ACT открыт принятым этой записью; record остаётся OPEN до ретроспективы (пакет: step13/retrospective-step13-ready.md sha256 {RETRO_READY_SHA}); коммита до retrospective closure нет; следующего шага не открыто и не выбрано; внешнего refresh в этом ACT-open диспетче нет.",
      f"Ретроспектива припинована дословно (step13/retrospective-step13.md, sha256 {retro_sha}; сигнал: «ретроспектива завершена») и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Пакет ретроспективы: исходный retrospective-step13-ready.md (sha256 {RETRO_READY_SHA}) имел transport-сбой — отсутствовал завершающий маркер; по нему ретроспектива не заявлялась, продукт не перезапускался; fresh ready `retrospective-step13-ready-v2.md` (sha256 {RETRO_V2_SHA}) с тем же содержимым плюс маркер был readback-верифицирован (9/9) и использован для диспетча. Далее: авторизованный локальный автокоммит принятого шага 13 выполняется сразу после closure-записи узким манифестом, включающим исходник адаптера src/host.cpp и воспроизводимый рецепт со свидетельствами (скрипты, отчёты, логи, включая оба retrospective-ready файла и repair-скрипт), plan/boundary+freeze ссылки, provisioning log (уже tracked, только hash-check), этот status — не status в одиночку; сгенерированные executable (build/), дубли, core dumps, credentials и посторонние пути в манифест не входят; принятый объект шага 10 остаётся без изменений и в манифест шага 13 повторно не добавляется (хэш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve); planner boundary затем выбирает следующий шаг (executor не открывает и не выбирает; исходящие счётчики N=13/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет.",
      "act-record")
    text=uniq(text,
      "#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 13 открыт;",
      f"#### Lessons learned\n\nРетроспектива: step13/retrospective-step13.md (дословный оригинал {RETRO_SES} — сессия CHECK; пакеты: retrospective-step13-ready.md sha256 {RETRO_READY_SHA} (transport-сбой: отсутствовал завершающий маркер, сохранён как история) и retrospective-step13-ready-v2.md sha256 {RETRO_V2_SHA} (fresh ready с маркером, readback 9/9)). Уроки: (1) проверка поведения — для асинхронных отказов сохранять ID запроса и кадра, порядок событий и действие внутри продолжения; запускать соседние контрольные сценарии на том же бинарнике: код выхода сам по себе не различает отказ до ожидания и ошибку после возобновления; (2) передача между фазами — при формировании пакета проверять наличие завершающего маркера после всех входных данных; если пропущен только маркер, исправлять передачу, не трогая замороженный кандидат. Категории: проверка поведения, передача между фазами. Пределы: наблюдения относятся к одному сценарию UV_EISDIR на x86-64; проба ASan/UBSan инструментировала хост, а не весь сгенерированный объект, и не доказывает статическую безопасность владения; отмена, гонки и перенос между потоками шагом не проверялись; продуктовые проверки при transport-repair не повторялись. Сигнал завершения: «ретроспектива завершена».\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 13 открыт;",
      "lessons")
    anchor=f"- .pdca/issue-104-105/rv1/step13/{{check-report-step13-accepted.md, check-independence-actual-runs-step13.md, retrospective-step13-ready.md, build_retro_packet.py, open_act_status.py}} → припиненные дословно accepted-вердикт ({RETRO_SES}) + отдельная actual-run независимость + retrospective-ready пакет (только §Retrospective) + сборщики (ACT open, продукт без изменений)\n"
    text=uniq(text,anchor,anchor+
      f"- .pdca/issue-104-105/rv1/step13/{{retrospective-step13-ready-v2.md, repair_retro_marker.py, retrospective-step13.md, close_act_status.py, commit_local.py}} → transport-repair пакета ретроспективы (v2 с завершающим маркером, readback 9/9, исходный файл сохранён) + припиненная дословно ретроспектива шага 13 ({RETRO_SES}; сигнал «ретроспектива завершена») + closure-запись ACT + локальный автокоммит принятого шага 13 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)\n",
      "changed-files")
    text=uniq(text,
      "freeze-копия этого status в designated external path выполняется после этой финальной freeze-записи (лог: logs/external-checkpoint-copy-freeze-step13.log); status после копии не изменяется до свежей primary attestation freeze-пары; ready CHECK receipt только после аттестации.",
      f"Freeze-копия этого status в designated external path выполнена после freeze-записи и аттестована primary (sha256 {FREEZE_SHA}; лог: logs/external-checkpoint-copy-freeze-step13.log). ACT closure этого диспетча: ретроспектива припинована дословно и record закрыт принятым этой closure-записью (completed + Lessons learned + closure-событие одновременно); авторизованный локальный автокоммит принятого шага 13 выполняется сразу после closure-записи узким явным манифестом (политика auto; хэш — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve). В коммит force-add'ятся только: этот status + plan-step13-boundary.md + boundary/freeze checkpoint логи из rv1/logs + step13/пути шага 13 (исходник адаптера src/host.cpp; скрипты run/probe/verify/compat/open/freeze/packet/receipt/readback/retro/repair/close/commit, observation/do-report/пакеты/отчёты/ретроспектива в обоих ready-вариантах, логи) несмотря на /.pdca/* в .gitignore; provisioning log уже tracked в HEAD и только hash-check'ится, принятый объект шага 10 в манифест не добавляется; сгенерированные executable в build/, дубли, core dumps и посторонние пути исключены. Внешнего refresh в этом диспетче нет.",
      "git-state")
    lines=text.splitlines(keepends=True)
    append_line(lines,"Decisions: шаг 1 без overlay",
      f" Ретроспектива затем припинована дословно ({RETRO_SES}; сигнал «ретроспектива завершена»), ACT ЗАКРЫТ принятым этой записью (completed + Lessons learned + closure одной записью); авторизованный локальный автокоммит принятого шага 13 — сразу после closure-записи узким манифестом с исходником адаптера и воспроизводимым рецептом (push запрещён без свежего show+approve); planner boundary выбирает следующий шаг.",
      "decisions")
    append_line(lines,"Disposition: open. Resume: Step 6 открыт",
      " ACT-closure шага 13: ретроспектива припинована дословно и ACT ЗАКРЫТ принятым этой closure-записью (completed + Lessons learned + closure одной записью), локальный автокоммит шага 13 сразу после closure-записи, planner boundary выбирает следующий шаг; шаг 14 не открыт и не выбран, N не продвигается этим диспетчем.",
      "resume")
    text="".join(lines)
    row=(f"{now} | ACT | r1 | n=1 | retrospective pinned verbatim ({RETRO_SES}; signal: ретроспектива завершена); "
         f"Step 13 ACT CLOSED accepted — record completed with ACT record + Lessons learned + this closure event in one update; "
         f"outgoing counters N=13/r=1/n=1/3 kept, planner boundary decision inputs recorded in §Checkpoint (no step 14 opened/chosen, no N advance); "
         f"local autocommit of accepted Step 13 authorized and executed immediately after this write with narrow explicit manifest incl. adapter source src/host.cpp + reproducible recipe/scripts/logs/reports (incl. both retrospective-ready variants + repair script) + plan/provisioning(hash-check only)/boundary+freeze refs (status in commit = this snapshot; generated executables/duplicates/core/secrets and Step 10 object excluded; no post-commit edit, no external refresh this dispatch, no push/PR/publication/fetch) | "
         f"step13/retrospective-step13.md (sha256 {retro_sha}); step13/check-report-step13-accepted.md (sha256 {verdict_sha})\n")
    if not text.endswith("\n"): text+="\n"
    text+=row
    open(STATUS,"w").write(text)
    print(f"close_act written utc={now} status_sha256={sha(STATUS)} retro={retro_sha} verdict={verdict_sha}")
    return 0
if __name__=="__main__": sys.exit(main())
