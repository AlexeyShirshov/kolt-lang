#!/usr/bin/env python3
"""Step 15 ACT closure status write (sole writer, one update): ACT record +
Lessons learned + closure event together, record completed/accepted.
Counters N=15/r=1/n=1/3 preserved; no new step, no N advance, no external
refresh, no commit in this script (authorized local autocommit runs
immediately after via commit_local.py; no post-commit status edit)."""
import datetime, hashlib, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP15=WT+"/.pdca/issue-104-105/rv1/step15"
HEAD="508c91a52389efb1ba2b86767f08878df860b7b4"
HOST_SHA="d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4"
RETRO_SES="ses_d48583935ffeNSzLx3QjZtwMZi"
RETRO_READY_SHA="cbfdf7fe15f208ad137add127a3e1f10e58f27a7ff128ec8901ea0217e8918cc"
FREEZE_SHA="626835e2884d4022831ea6321e47b504857eaba56dca0ec4b2a6b3be39573c3e"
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
    assert sha(STEP15+"/src/host.cpp")==HOST_SHA
    assert sha(STEP15+"/retrospective-step15-ready.md")==RETRO_READY_SHA
    now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    retro_sha=sha(STEP15+"/retrospective-step15.md")
    verdict_sha=sha(STEP15+"/check-report-step15-accepted.md")
    text=open(STATUS).read()
    text=uniq(text,
      "→ ACT open (record OPEN pending retrospective) → evidence: .pdca/issue-104-105/rv1/step15/ (do-report-step15.md; check-receipt-step15-ready.md; check-report-step15-accepted.md; check-independence-actual-runs-step15.md; retrospective-step15-ready.md; logs/*; overlay pdca-coder)",
      "→ ACT closed accepted (completed; retrospective pinned) → evidence: .pdca/issue-104-105/rv1/step15/ (do-report-step15.md; check-receipt-step15-ready.md; check-report-step15-accepted.md; check-independence-actual-runs-step15.md; retrospective-step15-ready.md; retrospective-step15.md; logs/*; overlay pdca-coder)",
      "steps-index")
    text=uniq(text,
      "- phase: `ACT` · record: `open` · outcome: `pending` (accepted outcome recorded; ACT открыт принятым CHECK этой записью, record остаётся OPEN до ретроспективы; поле фазы синхронизировано с фактическим переходом CHECK → ACT)",
      "- phase: `ACT` · record: `completed` · outcome: `accepted`",
      "phase-field")
    text=uniq(text,
      f"ACT открыт принятым этой записью; record остаётся OPEN до ретроспективы (пакет: step15/retrospective-step15-ready.md sha256 {RETRO_READY_SHA}); коммита до retrospective closure нет; следующего шага не открыто и не выбрано; внешнего refresh в этом ACT-open диспетче нет.",
      f"Ретроспектива припинована дословно (step15/retrospective-step15.md, sha256 {retro_sha}; сигнал: «ретроспектива завершена») и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 15 выполняется сразу после closure-записи узким манифестом, включающим исходник адаптера src/host.cpp и воспроизводимый рецепт со свидетельствами (скрипты, отчёты, логи, retrospective-ready пакет), plan/boundary+freeze ссылки, provisioning log (уже tracked, только hash-check), этот status — не status в одиночку; сгенерированные executable (build/, probes/), дубли, core dumps, credentials и посторонние пути в манифест не входят; принятый объект шага 10 остаётся без изменений и в манифест шага 15 повторно не добавляется (хэш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve); planner boundary затем выбирает следующий шаг (executor не открывает и не выбирает; исходящие счётчики N=15/r=1/n=1/3 сохранены). Внешнего refresh в этом closure-диспетче нет.",
      "act-record")
    text=uniq(text,
      "#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 15 открыт;",
      f"#### Lessons learned\n\nРетроспектива: step15/retrospective-step15.md (дословный оригинал {RETRO_SES} — сессия CHECK; пакет: retrospective-step15-ready.md sha256 {RETRO_READY_SHA}). Уроки: (1) проектирование тестов — выделять фактический возврат и подтверждение yield в отдельные события и проверять, кто получает право на resume в каждом порядке; публикацию между этими событиями не называть inline completion до возврата; (2) надёжность проверок — ограничивать текстовые проверки нужной функцией или веткой, а порядок исполнения подтверждать по трассе; сохранять сырые логи, чтобы исправление парсера не требовало повторного эксперимента. Категории: проектирование тестов handoff, надёжность проверок. Пределы: наблюдения относятся к одному кадру, одному loop-потоку и проверенной среде; не доказывают корректность межпоточных гонок или статические гарантии владения; ASan/UBSan не инструментировал сгенерированный объект целиком. Сигнал завершения: «ретроспектива завершена».\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 15 открыт;",
      "lessons")
    anchor=f"- .pdca/issue-104-105/rv1/step15/{{check-report-step15-accepted.md, check-independence-actual-runs-step15.md, retrospective-step15-ready.md, build_retro_packet.py, readback_retro.py, open_act_status.py}} → припиненные дословно accepted-вердикт ({RETRO_SES}) + отдельная actual-run независимость + retrospective-ready пакет (только §Retrospective, маркер последней строкой) + сборщики/readback (ACT open, продукт без изменений)\n"
    text=uniq(text,anchor,anchor+
      f"- .pdca/issue-104-105/rv1/step15/{{retrospective-step15.md, close_act_status.py, commit_local.py}} → припиненная дословно ретроспектива шага 15 ({RETRO_SES}; сигнал «ретроспектива завершена») + closure-запись ACT + локальный автокоммит принятого шага 15 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)\n",
      "changed-files")
    text=uniq(text,
      "freeze-копия этого status в designated external path выполняется после этой финальной freeze-записи (лог: logs/external-checkpoint-copy-freeze-step15.log); status после копии не изменяется до свежей primary attestation freeze-пары; ready CHECK receipt только после аттестации.",
      f"Freeze-копия этого status в designated external path выполнена после freeze-записи и аттестована primary (sha256 {FREEZE_SHA}; лог: logs/external-checkpoint-copy-freeze-step15.log). ACT closure этого диспетча: ретроспектива припинована дословно и record закрыт принятым этой closure-записью (completed + Lessons learned + closure-событие одновременно); авторизованный локальный автокоммит принятого шага 15 выполняется сразу после closure-записи узким явным манифестом (политика auto; хэш — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve). В коммит force-add'ятся только: этот status + plan-step15-boundary.md + boundary/freeze checkpoint логи из rv1/logs + step15/пути шага 15 (исходник адаптера src/host.cpp; скрипты run/probe/verify/compat/open/freeze/packet/receipt/retro/readback/close/commit, observation/do-report/пакеты/отчёты/ретроспектива, логи) несмотря на /.pdca/* в .gitignore; provisioning log уже tracked в HEAD и только hash-check'ится, принятый объект шага 10 в манифест не добавляется; сгенерированные executable в build/ и probes/, дубли, core dumps и посторонние пути исключены. Внешнего refresh в этом диспетче нет.",
      "git-state")
    lines=text.splitlines(keepends=True)
    append_line(lines,"Decisions: шаг 1 без overlay",
      f" Ретроспектива затем припинована дословно ({RETRO_SES}; сигнал «ретроспектива завершена»), ACT ЗАКРЫТ принятым этой записью (completed + Lessons learned + closure одной записью); авторизованный локальный автокоммит принятого шага 15 — сразу после closure-записи узким манифестом с исходником адаптера и воспроизводимым рецептом (push запрещён без свежего show+approve); planner boundary выбирает следующий шаг.",
      "decisions")
    append_line(lines,"Disposition: open. Resume: Step 6 открыт",
      " ACT-closure шага 15: ретроспектива припинована дословно и ACT ЗАКРЫТ принятым этой closure-записью (completed + Lessons learned + closure одной записью), локальный автокоммит шага 15 сразу после closure-записи, planner boundary выбирает следующий шаг; шаг 16 не открыт и не выбран, N не продвигается этим диспетчем.",
      "resume")
    text="".join(lines)
    row=(f"{now} | ACT | r1 | n=1 | retrospective pinned verbatim ({RETRO_SES}; signal: ретроспектива завершена); "
         f"Step 15 ACT CLOSED accepted — record completed with ACT record + Lessons learned + this closure event in one update; "
         f"outgoing counters N=15/r=1/n=1/3 kept, planner boundary decision inputs recorded in §Checkpoint (no step 16 opened/chosen, no N advance); "
         f"local autocommit of accepted Step 15 authorized and executed immediately after this write with narrow explicit manifest incl. adapter source src/host.cpp + reproducible recipe/scripts/logs/reports + plan/provisioning(hash-check only)/boundary+freeze refs (status in commit = this snapshot; generated executables/probes/duplicates/core/secrets and Step 10 object excluded; no post-commit edit, no external refresh this dispatch, no push/PR/publication/fetch) | "
         f"step15/retrospective-step15.md (sha256 {retro_sha}); step15/check-report-step15-accepted.md (sha256 {verdict_sha})\n")
    if not text.endswith("\n"): text+="\n"
    text+=row
    open(STATUS,"w").write(text)
    print(f"close_act written utc={now} status_sha256={sha(STATUS)} retro={retro_sha} verdict={verdict_sha}")
    return 0
if __name__=="__main__": sys.exit(main())
