#!/usr/bin/env python3
"""Step 12 ACT-open status write (sole writer): records accepted CHECK
(pre-pinned verbatim + separate independence), opens ACT with outcome
recorded and Step 12 phase DO->ACT aligned, publishes retrospective-ready
ref. Counters N=12/r=1/n=1/3 preserved; candidate untouched; no commit yet
(ACT stays OPEN until retrospective pinned), no external refresh."""
import datetime, hashlib, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
STEP12=WT+"/.pdca/issue-104-105/rv1/step12"
HEAD="f6abf62f592da1db4dcd8d1cca9b652aaf845290"
FREEZE_SHA="05b6ed49ece468417311ebbd704a7ac19613b3fcf8a8ae4e3992be8d3d978455"
HOST_SHA="2dd57d25f45949904f69cab59f3c36befa8ce1336f34b676ef50463476da0e0c"
OBJ_SHA="c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9"
CHECK_SES="ses_d488441beffeLIbt4em23LS9AE"
DO_SES="ses_d488a04f1ffezWpcbB9vfUwBCN"
BOUNDARY_SHA="b31a1192eec33ab9baa88a34c0135f8f8f3d2d194bc2704354224010ee56688e"
def git(a):
    p=subprocess.run(["git"]+a,cwd=WT,capture_output=True,text=True); return p.returncode,p.stdout.strip()
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def uniq(text,old,new,label):
    n=text.count(old)
    if n!=1: print(f"MISMATCH {label}: found={n}"); sys.exit(1)
    return text.replace(old,new,1)
def main():
    rc_top,top=git(["rev-parse","--show-toplevel"]); rc_head,head=git(["rev-parse","HEAD"])
    assert rc_top==0 and top==WT and rc_head==0 and head==HEAD
    assert sha(STATUS)==FREEZE_SHA and sha(EXTERNAL)==FREEZE_SHA, "freeze pair mismatch"
    assert sha(STEP12+"/src/host.cpp")==HOST_SHA
    assert sha(WT+"/.pdca/issue-104-105/rv1/step10/obj/suspend_read_104.o")==OBJ_SHA
    now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    verdict_sha=sha(STEP12+"/check-report-step12-accepted.md")
    indep_sha=sha(STEP12+"/check-independence-actual-runs-step12.md")
    retro_sha=sha(STEP12+"/retrospective-step12-ready.md")
    ready_sha=sha(STEP12+"/check-receipt-step12-ready.md")
    text=open(STATUS).read()
    text=uniq(text,
      "→ credited: FROZEN pending attestation (host sha256 2dd57d25…0e0c; runs 001–003 PASS 38/38 обоих режимов; verify 77/77) → verdict: pending → evidence: .pdca/issue-104-105/rv1/step12/ (overlay pdca-coder)",
      f"→ credited: ACCEPTED immediate uv_fs_read submission rejection handled inside the generated coroutine (104-NATIVE-REJECT-1..3 met; критерии из plan-step12-boundary.md; opened N=12/r=1/n=1 by fresh sole writer {DO_SES} against primary-attested boundary pair sha256 {BOUNDARY_SHA}; host sha256 {HOST_SHA}…) → verdict: accepted (CHECK {CHECK_SES} at N=12/r=1/n=1/3) → ACT open (record OPEN pending retrospective) → evidence: .pdca/issue-104-105/rv1/step12/ (do-report-step12.md; check-receipt-step12-ready.md; check-report-step12-accepted.md; check-independence-actual-runs-step12.md; retrospective-step12-ready.md; logs/*; overlay pdca-coder)",
      "steps-index")
    text=uniq(text,
      "- phase: `DO` · record: `open` · outcome: `pending`",
      "- phase: `ACT` · record: `open` · outcome: `pending` (accepted outcome recorded; ACT открыт принятым CHECK этой записью, record остаётся OPEN до ретроспективы; поле фазы синхронизировано с фактическим переходом CHECK → ACT)",
      "phase-field")
    text=uniq(text,
      "not run: candidate FROZEN by DO pending fresh primary attestation of the freeze checkpoint pair; CHECK not run in this dispatch, no ready receipt before attestation",
      f"CHECK выполнен ({CHECK_SES}; припинован дословно: .pdca/issue-104-105/rv1/step12/check-report-step12-accepted.md, sha256 {verdict_sha}): вердикт `accepted` при N=12/r=1/n=1/3 — 104-NATIVE-REJECT-1 met (три свежие сборки g++ -std=c++20 -O2 -Wall -Wextra -Werror … -luv с принятым объектом шага 10 код 0; после rc=-22 source=INJECTED libuv_called=0 cleanup, публикация того же -22 и запись false до возврата из suspend_read; ветвь submit.rejected принятого IR, а не отказ хоста после возврата), 104-NATIVE-REJECT-2 met (reject host exit 1 без таймаута; на возврате done=1 yield_confirmed=0; ровно один терминальный отказ, ноль read callback/resume/геттеров/прочитанных байтов; контроль без флага done=0 → callback → один resume), 104-NATIVE-REJECT-3 met (однократный cleanup каждого запроса, один destroy того же frame, переиспользование буфера после destroy, закрытие файла, uv_loop_close=0; контроль прочитал 20 байт valid=1 код 0, три серии 38/38; ASan/UBSan 7/7 без диагностик); изоляция/совместимость/Git/checkpoint met (438 tracked-путей от task-start только в разрешённой области, от HEAD f6abf62f… изменён только status, freeze-пара 05b6ed49…978455 cmp 0 421627/421627, коммита шага 12 до CHECK нет); подтверждённых дефектов нет (первые 37/38 и 75/76 — сбои проверок, не продукта), исключений не потребовалось; маршрут CHECK → ACT. Независимость actual-run (записана отдельно literal primary attestation): step12/check-independence-actual-runs-step12.md (sha256 {indep_sha}) — DO {DO_SES} opencode-go/muse-ember-1.1#max (87 records, 0 errors) vs CHECK {CHECK_SES} openai/gpt-6.2-sol#high (7 records, 0 errors), без failover.",
      "check-record")
    text=uniq(text,
      "#### ACT record\n\npending\n\n#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 12 открыт;",
      f"Outcome (шаг 12): ACCEPTED по независимому CHECK (104-NATIVE-REJECT-1..3 met, изоляция/совместимость/Git/checkpoint met; scope — только один воспроизводимый сценарий инъекции: сгенерированная корутина обработала инъекцию UV_EINVAL (-22) на границе подачи до перехода в ожидание, uv_fs_read в этом режиме не вызывался — это не ошибка, возвращённая libuv; успешное чтение через libuv подтверждено в тех же бинарниках). Принятый результат: неизменённый CANDIDATE (host sha256 {HOST_SHA}; принятый объект шага 10 sha256 {OBJ_SHA}; три executable байт-идентичны); сгенерированная ветвь submit.rejected внутри ramp выполняет cleanup/publish/store до возврата, финальный suspend (done=1) отделён от pending, ровно один терминальный отказ без read callback и без resume, destroy/cleanup/close ровно по разу, контрольный успешный путь в том же бинаре. Evidence: do-report-step12.md; observation-step12.md; check-report-step12-accepted.md (sha256 {verdict_sha}); check-independence-actual-runs-step12.md (sha256 {indep_sha}); логи runs 001–003 обоих режимов/probe-asan/verify/compat (включая сохранённые first-failed). Ограничения: реальный отказ подачи от libuv, async error и отмена через сгенерированную корутину, оба порядка handoff, cross-thread resume, замеры/elision/O0-O2, sync baseline #62, полный гейт, остаток #104 (открыт) и #105 НЕ проверялись и шагом 12 не заявляются; ASan-проба не инструментирует принятый объект целиком и не даёт статической гарантии владения. ACT открыт принятым этой записью; record остаётся OPEN до ретроспективы (пакет: step12/retrospective-step12-ready.md sha256 {retro_sha}); коммита до retrospective closure нет; следующего шага не открыто и не выбрано; внешнего refresh в этом ACT-open диспетче нет.\n\n#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 12 открыт;",
      "act-record")
    text=uniq(text,
      "- .pdca/issue-104-105/rv1/step12/logs/* → source-bound evidence logs (runs 001–003 PASS обоих режимов, первые runner-failed ×3 и verify-first-failed сохранены, ASan-проба обоих режимов PASS, verify 77/77, compat/task-start-compat PASS)\n",
      "- .pdca/issue-104-105/rv1/step12/logs/* → source-bound evidence logs (runs 001–003 PASS обоих режимов, первые runner-failed ×3 и verify-first-failed сохранены, ASan-проба обоих режимов PASS, verify 77/77, compat/task-start-compat PASS)\n"
      f"- .pdca/issue-104-105/rv1/step12/{{check-receipt-step12-ready.md, build_ready_receipt.py, readback_ready.py}} → ready CHECK receipt после аттестации freeze-пары (sha256 {ready_sha}) + сборщик с HOLD-проверками идентичности и read-back (packaging only, кандидат без изменений)\n"
      f"- .pdca/issue-104-105/rv1/step12/{{check-report-step12-accepted.md, check-independence-actual-runs-step12.md, retrospective-step12-ready.md, build_retro_packet.py, open_act_status.py}} → припиненные дословно accepted-вердикт ({CHECK_SES}) + отдельная actual-run независимость + retrospective-ready пакет (только §Retrospective) + сборщики (ACT open, продукт без изменений)\n",
      "changed-files")
    lines=text.splitlines(keepends=True)
    hits=[i for i,ln in enumerate(lines) if ln.startswith("Decisions: шаг 1 без overlay")]
    assert len(hits)==1, hits
    lines[hits[0]]=lines[hits[0]].rstrip("\n")+" CHECK затем принял шаг 12 на замороженном кандидате (accepted при N=12/r=1/n=1/3 — 104-NATIVE-REJECT-1..3 met, изоляция/совместимость/Git/checkpoint met, дефектов нет, исключений не потребовалось; независимость actual-run аттестована отдельно: DO muse-ember-1.1#max 87 records vs CHECK gpt-6.2-sol#high 7 records, 0 errors, no failover); ACT открыт принятым этой записью, record остаётся OPEN до ретроспективы, коммит — только после retrospective closure и обязан включать исходник адаптера и воспроизводимый рецепт (не только status), внешнего refresh в этом диспетче нет."+"\n"
    text="".join(lines)
    rows=[
      f"{now} | CHECK | r1 | n=1 | accepted verdict pinned verbatim ({CHECK_SES}; 104-NATIVE-REJECT-1/2/3 met, isolation/compatibility/Git/checkpoint met; no confirmed candidate defects, no exceptions; first 37/38 and 75/76 confirmed checker failures not product failures; route CHECK→ACT); actual-run independence pinned separately (DO muse-ember-1.1#max 87 records vs CHECK gpt-6.2-sol#high 7 records, 0 errors, no failover) | step12/check-report-step12-accepted.md (sha256 {verdict_sha}); step12/check-independence-actual-runs-step12.md (sha256 {indep_sha})",
      f"{now} | ACT | r1 | n=1 | ACT opened for Step 12 (accepted outcome recorded; record stays OPEN pending retrospective; Step 12 phase field aligned DO→ACT at the actual transition); retrospective packet ready (only act.md §Retrospective verbatim + exact scope inputs; no candidate check.md/overlay); candidate/counters/history preserved, no product change, no next step opened/chosen, no commit yet (later autocommit must include adapter source + reproducible recipe/evidence, not status alone), no external checkpoint refresh this dispatch | step12/retrospective-step12-ready.md (sha256 {retro_sha}); .pdca/status/issue-104-105.md (§Step 12)",
    ]
    if not text.endswith("\n"): text+="\n"
    text+="".join(r+"\n" for r in rows)
    open(STATUS,"w").write(text)
    print(f"open_act written utc={now} status_sha256={sha(STATUS)} verdict={verdict_sha} indep={indep_sha} retro_ready={retro_sha}")
    return 0
if __name__=="__main__": sys.exit(main())
