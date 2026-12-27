#!/usr/bin/env python3
"""Step 14 ACT-open status write (sole writer): records accepted CHECK
(pre-pinned verbatim + separate independence), opens ACT with outcome
recorded and Step 14 phase DO->ACT aligned, publishes retrospective-ready
ref. Counters N=14/r=1/n=1/3 preserved; candidate untouched; no commit yet
(ACT stays OPEN until retrospective pinned), no external refresh."""
import datetime, hashlib, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
STEP14=WT+"/.pdca/issue-104-105/rv1/step14"
HEAD="7c7e49ae8640cb577481efbc0d816bb303047769"
FREEZE_SHA="a700e5c41e9b86e0f66e52b7f22cf0413e40be8bfeae008de09740bdd0a6d5f4"
HOST_SHA="93677b7f3633014040788e9df9e4dce3f09f3a6a80177b817440b63c6b918a6b"
OBJ_SHA="c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9"
CHECK_SES="ses_d4867ed66ffeYJEjKFq9tcOeDj"
DO_SES="ses_d486da10fffei97z2Ae5V4T5d1"
BOUNDARY_SHA="71c1b90665edebd8a0401f7009dce69423640dab88315cf7bf7b3394526d4dea"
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
    assert sha(STEP14+"/src/host.cpp")==HOST_SHA
    assert sha(WT+"/.pdca/issue-104-105/rv1/step10/obj/suspend_read_104.o")==OBJ_SHA
    now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    verdict_sha=sha(STEP14+"/check-report-step14-accepted.md")
    indep_sha=sha(STEP14+"/check-independence-actual-runs-step14.md")
    retro_sha=sha(STEP14+"/retrospective-step14-ready.md")
    ready_sha=sha(STEP14+"/check-receipt-step14-ready.md")
    text=open(STATUS).read()
    text=uniq(text,
      "→ credited: FROZEN pending attestation (host sha256 93677b7f…a6b; runs 001–003 PASS 54/54 всех четырёх режимов; verify 103/103) → verdict: pending → evidence: .pdca/issue-104-105/rv1/step14/ (overlay pdca-coder)",
      f"→ credited: ACCEPTED real cancellation of an accepted not-yet-started uv_fs_read handled by the generated coroutine (104-NATIVE-CANCEL-1..3 met; критерии из plan-step14-boundary.md; opened N=14/r=1/n=1 by fresh sole writer {DO_SES} against primary-attested boundary pair sha256 {BOUNDARY_SHA}; host sha256 {HOST_SHA}…) → verdict: accepted (CHECK {CHECK_SES} at N=14/r=1/n=1/3) → ACT open (record OPEN pending retrospective) → evidence: .pdca/issue-104-105/rv1/step14/ (do-report-step14.md; check-receipt-step14-ready.md; check-report-step14-accepted.md; check-independence-actual-runs-step14.md; retrospective-step14-ready.md; logs/*; overlay pdca-coder)",
      "steps-index")
    text=uniq(text,
      "- phase: `DO` · record: `open` · outcome: `pending`",
      "- phase: `ACT` · record: `open` · outcome: `pending` (accepted outcome recorded; ACT открыт принятым CHECK этой записью, record остаётся OPEN до ретроспективы; поле фазы синхронизировано с фактическим переходом CHECK → ACT)",
      "phase-field")
    text=uniq(text,
      "not run: candidate FROZEN by DO pending fresh primary attestation of the freeze checkpoint pair; CHECK not run in this dispatch, no ready receipt before attestation",
      f"CHECK выполнен ({CHECK_SES}; припинован дословно: .pdca/issue-104-105/rv1/step14/check-report-step14-accepted.md, sha256 {verdict_sha}): вердикт `accepted` при N=14/r=1/n=1/3 — 104-NATIVE-CANCEL-1 met (во всех трёх трассах единственный поток пула занят до подачи; реальный uv_fs_read возвращает 0, корутина возвращает управление done=0, затем uv_cancel возвращает 0; один callback того же req_ptr доставляет UV_ECANCELED (-125) на потоке-владельце loop), 104-NATIVE-CANCEL-2 met (callback публикует tag=2/error_rc=-125; тот же кадр возобновляется один раз на loop-потоке; между resume_begin и resume_end(done=1) продолжение читает tag=2 и записывает false; вместе с привязкой к принятому IR это отличает исполнение validate.failure от начального false, отказа при подаче и ошибки проверки seed; корутина использует существующий канал исхода и не читает сам код -125), 104-NATIVE-CANCEL-3 met (принятие отмены не освобождает ресурсы: cleanup запроса происходит один раз после callback, буфер можно переиспользовать только после cleanup и возврата из resume, кадр уничтожается один раз; во всех трёх запусках uv_loop_close=0); контроли и совместимость met (три свежие линковки exit 0; cancel exit 1 expected-negative, успешное чтение exit 0, инъецированный отказ exit 1 без callback/resume, реальная async-ошибка exit 1 с UV_EISDIR и одним resume; 54/54 на прогон, повторный разбор 103/103; сравнение с baseline a35bd10c… не выявило изменений существующих тестов/production/штатной сборки); подтверждённых дефектов продукта нет (первый 102/103 — сбой текстовой проверки верификатора, не отказ продукта); маршрут CHECK → ACT. Независимость actual-run (записана отдельно literal primary attestation): step14/check-independence-actual-runs-step14.md (sha256 {indep_sha}) — DO {DO_SES} opencode-go/muse-ember-1.1#max (89 records, 0 errors) vs CHECK {CHECK_SES} openai/gpt-6.2-sol#high (7 records, 0 errors), без failover.",
      "check-record")
    text=uniq(text,
      "#### ACT record\n\npending\n\n#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 14 открыт;",
      f"Outcome (шаг 14): ACCEPTED по независимому CHECK (104-NATIVE-CANCEL-1..3 met, контроли/совместимость met; scope — только один контролируемый сценарий реальной отмены принятого, ещё не начавшегося чтения через сгенерированную корутину: blocker занимает единственный поток пула до подачи, uv_fs_read реально принимает запрос (rc=0), корутина уступает управление, затем uv_cancel принят (rc=0; принятие ≠ завершение), один callback того же запроса доставляет UV_ECANCELED (-125), продолжение того же кадра ровно одним resume обрабатывает отменённый исход через существующий ABI; frame/request/buffer сохраняются до фактического завершения). Принятый результат: неизменённый CANDIDATE (host sha256 {HOST_SHA}; принятый объект шага 10 sha256 {OBJ_SHA}; три executable байт-идентичны); submit → return → принятие отмены → callback(UV_ECANCELED) → cleanup → publish tag=2/error_rc=-125 → один resume → сгенерированный validate.failure (tag=2 → store false) → reuse-точка после callback+cleanup+resume → destroy/cleanup/close ровно по разу, loop чисто, ровно один терминальный неуспех без успешного результата. Evidence: do-report-step14.md; observation-step14.md; check-report-step14-accepted.md (sha256 {verdict_sha}); check-independence-actual-runs-step14.md (sha256 {indep_sha}); логи runs 001–003 четырёх режимов/probe-asan/verify(+first-failed)/compat. Ограничения: поздний отказ в отмене через сгенерированную корутину, гонки и оба порядка handoff, cross-thread resume, другие коды ошибок libuv, замеры/elision/O0-O2, sync baseline #62, полный гейт, остаток #104 (открыт) и #105 НЕ проверялись и шагом 14 не заявляются; ASan-проба не инструментирует принятый объект целиком и не даёт статической гарантии владения. ACT открыт принятым этой записью; record остаётся OPEN до ретроспективы (пакет: step14/retrospective-step14-ready.md sha256 {retro_sha}); коммита до retrospective closure нет; следующего шага не открыто и не выбрано; внешнего refresh в этом ACT-open диспетче нет.\n\n#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 14 открыт;",
      "act-record")
    text=uniq(text,
      "- .pdca/issue-104-105/rv1/step14/logs/* → source-bound evidence logs (runs 001–003 PASS всех четырёх режимов, ASan-проба четырёх режимов PASS, verify 103/103 + first-failed 102/103, compat/task-start-compat PASS)\n",
      "- .pdca/issue-104-105/rv1/step14/logs/* → source-bound evidence logs (runs 001–003 PASS всех четырёх режимов, ASan-проба четырёх режимов PASS, verify 103/103 + first-failed 102/103, compat/task-start-compat PASS)\n"
      f"- .pdca/issue-104-105/rv1/step14/{{check-receipt-step14-ready.md, build_ready_receipt.py, readback_ready.py}} → ready CHECK receipt после аттестации freeze-пары (sha256 {ready_sha}) + сборщик с HOLD-проверками идентичности и read-back (packaging only, кандидат без изменений)\n"
      f"- .pdca/issue-104-105/rv1/step14/{{check-report-step14-accepted.md, check-independence-actual-runs-step14.md, retrospective-step14-ready.md, build_retro_packet.py, readback_retro.py, open_act_status.py}} → припиненные дословно accepted-вердикт ({CHECK_SES}) + отдельная actual-run независимость + retrospective-ready пакет (только §Retrospective, маркер последней строкой) + сборщики/readback (ACT open, продукт без изменений)\n",
      "changed-files")
    lines=text.splitlines(keepends=True)
    hits=[i for i,ln in enumerate(lines) if ln.startswith("Decisions: шаг 1 без overlay")]
    assert len(hits)==1, hits
    lines[hits[0]]=lines[hits[0]].rstrip("\n")+" CHECK затем принял шаг 14 на замороженном кандидате (accepted при N=14/r=1/n=1/3 — 104-NATIVE-CANCEL-1..3 met, контроли/совместимость met, дефектов нет; первый 102/103 — сбой верификатора, не продукта; независимость actual-run аттестована отдельно: DO muse-ember-1.1#max 89 records vs CHECK gpt-6.2-sol#high 7 records, 0 errors, no failover); ACT открыт принятым этой записью, record остаётся OPEN до ретроспективы, коммит — только после retrospective closure и обязан включать исходник адаптера и воспроизводимый рецепт (не только status), внешнего refresh в этом диспетче нет."+"\n"
    text="".join(lines)
    rows=[
      f"{now} | CHECK | r1 | n=1 | accepted verdict pinned verbatim ({CHECK_SES}; 104-NATIVE-CANCEL-1/2/3 met, controls/compatibility met; no confirmed candidate defects; first 102/103 confirmed verifier failure not product failure; route CHECK→ACT); actual-run independence pinned separately (DO muse-ember-1.1#max 89 records vs CHECK gpt-6.2-sol#high 7 records, 0 errors, no failover) | step14/check-report-step14-accepted.md (sha256 {verdict_sha}); step14/check-independence-actual-runs-step14.md (sha256 {indep_sha})",
      f"{now} | ACT | r1 | n=1 | ACT opened for Step 14 (accepted outcome recorded; record stays OPEN pending retrospective; Step 14 phase field aligned DO→ACT at the actual transition); retrospective packet ready (only act.md §Retrospective verbatim + exact scope inputs; no candidate check.md/overlay; end marker last line verified 9/9 readback); candidate/counters/history preserved, no product change, no next step opened/chosen, no commit yet (later autocommit must include adapter source + reproducible recipe/evidence, not status alone), no external checkpoint refresh this dispatch | step14/retrospective-step14-ready.md (sha256 {retro_sha}); .pdca/status/issue-104-105.md (§Step 14)",
    ]
    if not text.endswith("\n"): text+="\n"
    text+="".join(r+"\n" for r in rows)
    open(STATUS,"w").write(text)
    print(f"open_act written utc={now} status_sha256={sha(STATUS)} verdict={verdict_sha} indep={indep_sha} retro_ready={retro_sha}")
    return 0
if __name__=="__main__": sys.exit(main())
