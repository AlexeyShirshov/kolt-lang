#!/usr/bin/env python3
"""Step 16 ACT closure status write (sole writer, one update): ACT record +
Lessons learned + closure event together, record completed/accepted.
Counters N=16/r=1/n=2/3 preserved; no new step, no N advance, no external
refresh, no commit in this script (authorized local autocommit runs
immediately after via commit_local.py; no post-commit status edit)."""
import datetime, hashlib, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step16"
HEAD="978340b2195bb5cee1ff4d907aa5d6066cce2027"
FREEZE_SHA="f99be59125cb042ead1000c16bc0418e7b716ae55223a2d48baa085cefa8183a"
ACTOPEN_SHA="d9cc9fe6b1b11153647aad8432f92b30463c5b797dc27bb7f36252fd3dd7502a"
HOST_SHA="f545ec6473bbc397fa2909042d99c837a621cbfbf30143e5dbbbfdcf0bec781f"
RETRO_SES="ses_d48479016ffendUnZECTlefGF6"
RETRO_READY_SHA="2d6de58fd667854813b04343292ebf3fe9b7ce62a7a4671fa84641ce24a8df21"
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
    assert sha(STATUS)==ACTOPEN_SHA, f"status drift: {sha(STATUS)}"
    assert sha(STEP+"/src/host.cpp")==HOST_SHA
    assert sha(STEP+"/retrospective-step16-ready.md")==RETRO_READY_SHA
    now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    retro_sha=sha(STEP+"/retrospective-step16.md")
    verdict_sha=sha(STEP+"/check-report-step16-accepted.md")
    text=open(STATUS).read()
    text=uniq(text,
      "→ ACT open (record OPEN pending retrospective) → evidence: .pdca/issue-104-105/rv1/step16/ (do-report-step16.md; check-receipt-step16-recheck-ready.md; check-report-step16-r1.md; check-clarification-step16-r1.md; check-report-step16-accepted.md; check-independence-actual-runs-step16.md; retrospective-step16-ready.md; logs/*; overlay pdca-coder)",
      "→ ACT closed accepted (completed; retrospective pinned) → evidence: .pdca/issue-104-105/rv1/step16/ (do-report-step16.md; check-receipt-step16-recheck-ready.md; check-report-step16-r1.md; check-clarification-step16-r1.md; check-report-step16-accepted.md; check-independence-actual-runs-step16.md; retrospective-step16-ready.md; retrospective-step16.md; logs/*; overlay pdca-coder)",
      "steps-index")
    text=uniq(text,
      "- phase: `ACT` · record: `open` · outcome: `pending` (accepted outcome recorded; ACT открыт принятым recheck'ом этой записью, record остаётся OPEN до ретроспективы; поле фазы синхронизировано с фактическим переходом CHECK → ACT)",
      "- phase: `ACT` · record: `completed` · outcome: `accepted`",
      "phase-field")
    text=uniq(text,
      f"ACT открыт принятым этой записью; record остаётся OPEN до ретроспективы (пакет: step16/retrospective-step16-ready.md sha256 {RETRO_READY_SHA}); коммита до retrospective closure нет; следующего шага не открыто и не выбрано; внешнего refresh в этом ACT-open диспетче нет.",
      f"Ретроспектива припинована дословно (step16/retrospective-step16.md, sha256 {retro_sha}; сигнал: «Ретроспектива завершена») и record закрыт ЭТОЙ записью (`completed` + Lessons learned + closure-событие в логе одновременно). Далее: авторизованный локальный автокоммит принятого шага 16 выполняется сразу после closure-записи узким манифестом, включающим исходник хоста src/host.cpp, исправленный сравнительный отчёт observation-step16.md (+ прежний снимок n=1 observation-step16-n1-superseded.md), канонические IR/объекты run-001 и воспроизводимый рецепт со свидетельствами (скрипты, отчёты, логи с дизассемблированием/трассами/метриками, retrospective-ready пакет), plan/boundary+freeze+corrective ссылки, provisioning log (уже tracked, только hash-check), этот status — не status в одиночку; сгенерированные executable хостов, дубли run-002/003 объектов, probes-бинарники, core dumps, credentials и посторонние пути в манифест не входят; принятый объект шага 10 остаётся без изменений и в манифест шага 16 повторно не добавляется (хэш коммита — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve); planner boundary затем выбирает следующий шаг (executor не открывает и не выбирает; исходящие счётчики N=16/r=1/n=2/3 сохранены). Внешнего refresh в этом closure-диспетче нет.",
      "act-record")
    text=uniq(text,
      "#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\n`104-DIRECT-OPT-2/free-path-attribution`",
      f"#### Lessons learned\n\nРетроспектива: step16/retrospective-step16.md (дословный оригинал {RETRO_SES} — сессия CHECK; пакет: retrospective-step16-ready.md sha256 {RETRO_READY_SHA}). Уроки: (1) методика — сохранять общий вход и одинаковую нагрузку; размер кода, фактические аллокации и layout кадра показывать отдельно; (2) интерпретация трасс — прежде чем приписать free конкретной функции, сопоставить пройденную ветку в дизассемблировании с событиями для того же handle (наличие вызова в теле не доказывает его исполнение); (3) процесс — в первом CHECK явно различать исправление обязательного результата и обновление свидетельств; новая попытка для отчёта не требует повторять прогоны, если их входы не изменились. Категории: методика сравнений, интерпретация трасс, процесс CHECK→DO. Пределы: выводы относятся к одной прямой паре на одной нагрузке и одном toolchain; косвенный вызов, native stack, задержка suspend/resume отдельно от I/O, полный гейт и #105 не проверялись. Сигнал завершения: «Ретроспектива завершена».\n\n#### Revision history\n\nnone\n\n#### Defect history\n\n`104-DIRECT-OPT-2/free-path-attribution`",
      "lessons")
    anchor=f"- .pdca/issue-104-105/rv1/step16/{{check-report-step16-accepted.md, check-independence-actual-runs-step16.md, retrospective-step16-ready.md, build_retro_packet.py, open_act_status.py}} → припиненные дословно accepted-recheck вердикт ({RETRO_SES}) + отдельная actual-run независимость + retrospective-ready пакет (только §Retrospective, маркер последней строкой) + сборщики (ACT open, продукт без изменений)\n"
    text=uniq(text,anchor,anchor+
      f"- .pdca/issue-104-105/rv1/step16/{{retrospective-step16.md, close_act_status.py, commit_local.py}} → припиненная дословно ретроспектива шага 16 ({RETRO_SES}; сигнал «Ретроспектива завершена») + closure-запись ACT + локальный автокоммит принятого шага 16 узким манифестом (manifest/blob-хеши/exit в отчёте исполнителя; bookkeeping only)\n",
      "changed-files")
    text=uniq(text,
      "ready receipt только после аттестации; коммита шага 16 до принятия новым CHECK нет.",
      f"ready receipt только после аттестации; коммита шага 16 до принятия новым CHECK нет. ACT closure этого диспетча: ретроспектива припинована дословно и record закрыт принятым этой closure-записью (completed + Lessons learned + closure-событие одновременно); авторизованный локальный автокоммит принятого шага 16 выполняется сразу после closure-записи узким явным манифестом (политика auto; хэш — в отчёте исполнителя; в этот файл послекоммитная правка не вносится; push запрещён без свежего show+approve). В коммит force-add'ятся только: этот status + plan-step16-boundary.md + boundary/freeze/corrective checkpoint логи из rv1/logs + step16/пути шага 16 (исходник хоста src/host.cpp; исправленное наблюдение и снимок n=1; канонические build/run-001 IR/объекты/input.txt как durable accepted artifacts; скрипты run/verify/probe/compat/open/freeze/packet/receipt/clarification/recheck/retro/advance/close/commit, observation/do-report/пакеты/отчёты/уточнение/ретроспектива, логи) несмотря на /.pdca/* в .gitignore; provisioning log уже tracked в HEAD и только hash-check'ится, принятый объект шага 10 в манифест не добавляется; сгенерированные executable хостов (build/**/host-*), дубли run-002/003, probes-бинарники, core dumps и посторонние пути исключены. Внешнего refresh в этом диспетче нет.",
      "git-state")
    lines=text.splitlines(keepends=True)
    append_line(lines,"Decisions: шаг 1 без overlay",
      f" Ретроспектива затем припинована дословно ({RETRO_SES}; сигнал «Ретроспектива завершена»), ACT ЗАКРЫТ принятым этой записью (completed + Lessons learned + closure одной записью); авторизованный локальный автокоммит принятого шага 16 — сразу после closure-записи узким манифестом с исходником хоста, исправленным сравнительным отчётом и воспроизводимым рецептом (push запрещён без свежего show+approve); planner boundary выбирает следующий шаг.",
      "decisions")
    append_line(lines,"Disposition: open. Resume: Step 6 открыт",
      " ACT-closure шага 16 (corrective attempt): ретроспектива припинована дословно и ACT ЗАКРЫТ принятым этой closure-записью (completed + Lessons learned + closure одной записью), локальный автокоммит шага 16 сразу после closure-записи, planner boundary выбирает следующий шаг; шаг 17 не открыт и не выбран, N не продвигается этим диспетчем.",
      "resume")
    text="".join(lines)
    row=(f"{now} | ACT | r1 | n=2 | retrospective pinned verbatim ({RETRO_SES}; signal: Ретроспектива завершена); "
         f"Step 16 ACT CLOSED accepted (incl. corrective attempt) — record completed with ACT record + Lessons learned + this closure event in one update; "
         f"outgoing counters N=16/r=1/n=2/3 kept, planner boundary decision inputs recorded in §Checkpoint (no step 17 opened/chosen, no N advance); "
         f"local autocommit of accepted Step 16 authorized and executed immediately after this write with narrow explicit manifest incl. host source src/host.cpp + corrected observation (+ n1 superseded snapshot) + canonical run-001 IR/objects + reproducible recipe/scripts/logs/reports + plan/provisioning(hash-check only)/boundary+freeze+corrective refs (status in commit = this snapshot; generated host executables/duplicate run-002/003 objects/probe binaries/core/secrets and Step 10 object excluded; no post-commit edit, no external refresh this dispatch, no push/PR/publication/fetch) | "
         f"step16/retrospective-step16.md (sha256 {retro_sha}); step16/check-report-step16-accepted.md (sha256 {verdict_sha})\n")
    if not text.endswith("\n"): text+="\n"
    text+=row
    open(STATUS,"w").write(text)
    print(f"close_act written utc={now} status_sha256={sha(STATUS)} retro={retro_sha} verdict={verdict_sha}")
    return 0
if __name__=="__main__": sys.exit(main())
