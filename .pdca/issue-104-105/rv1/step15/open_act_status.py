#!/usr/bin/env python3
"""Step 15 ACT-open status write (sole writer): records accepted CHECK
(pre-pinned verbatim + separate independence), opens ACT with outcome
recorded and Step 15 phase DO->ACT aligned, publishes retrospective-ready
ref. Counters N=15/r=1/n=1/3 preserved; candidate untouched; no commit yet
(ACT stays OPEN until retrospective pinned), no external refresh."""
import datetime, hashlib, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
STEP15=WT+"/.pdca/issue-104-105/rv1/step15"
HEAD="508c91a52389efb1ba2b86767f08878df860b7b4"
FREEZE_SHA="626835e2884d4022831ea6321e47b504857eaba56dca0ec4b2a6b3be39573c3e"
HOST_SHA="d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4"
OBJ_SHA="c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9"
CHECK_SES="ses_d48583935ffeNSzLx3QjZtwMZi"
DO_SES="ses_d485fe828ffeRUGDlewkpEtd56"
BOUNDARY_SHA="9637815241f2261b84e3bbfcd9e0286d861eb34be7ad7ba59b24bb7687f97b34"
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
    assert sha(STEP15+"/src/host.cpp")==HOST_SHA
    assert sha(WT+"/.pdca/issue-104-105/rv1/step10/obj/suspend_read_104.o")==OBJ_SHA
    now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    verdict_sha=sha(STEP15+"/check-report-step15-accepted.md")
    indep_sha=sha(STEP15+"/check-independence-actual-runs-step15.md")
    retro_sha=sha(STEP15+"/retrospective-step15-ready.md")
    ready_sha=sha(STEP15+"/check-receipt-step15-ready.md")
    text=open(STATUS).read()
    text=uniq(text,
      "→ credited: FROZEN pending attestation (host sha256 d5017dd8…35f4; runs 001–003 PASS 81/81 всех шести режимов; verify 149/149; opened N=15/r=1/n=1 by fresh sole writer "+DO_SES+" against primary-attested boundary pair sha256 "+BOUNDARY_SHA+", cmp exit 0, 530271/530271; критерии 104-H1..H3 по plan-step15-boundary.md; оба порядка native handoff #104, overlay pdca-coder) → verdict: pending → evidence: .pdca/issue-104-105/rv1/step15/ (overlay pdca-coder)",
      f"→ credited: ACCEPTED both native-handoff orderings through the generated coroutine via native test hook (104-H1..H3 met; критерии из plan-step15-boundary.md; opened N=15/r=1/n=1 by fresh sole writer {DO_SES} against primary-attested boundary pair sha256 {BOUNDARY_SHA}; host sha256 {HOST_SHA}…) → verdict: accepted (CHECK {CHECK_SES} at N=15/r=1/n=1/3) → ACT open (record OPEN pending retrospective) → evidence: .pdca/issue-104-105/rv1/step15/ (do-report-step15.md; check-receipt-step15-ready.md; check-report-step15-accepted.md; check-independence-actual-runs-step15.md; retrospective-step15-ready.md; logs/*; overlay pdca-coder)",
      "steps-index")
    text=uniq(text,
      "- phase: `DO` · record: `open` · outcome: `pending`",
      "- phase: `ACT` · record: `open` · outcome: `pending` (accepted outcome recorded; ACT открыт принятым CHECK этой записью, record остаётся OPEN до ретроспективы; поле фазы синхронизировано с фактическим переходом CHECK → ACT)",
      "phase-field")
    text=uniq(text,
      "not run: candidate FROZEN by DO pending fresh primary attestation of the freeze checkpoint pair; CHECK not run in this dispatch, no ready receipt before attestation",
      f"CHECK выполнен ({CHECK_SES}; припинован дословно: .pdca/issue-104-105/rv1/step15/check-report-step15-accepted.md, sha256 {verdict_sha}): вердикт `accepted` при N=15/r=1/n=1/3 — 104-H1 met (observation связывает с принятым IR/объектом entry points .resume/.destroy, владение и освобождение кадра; различены возврат suspend_read done=0, когда хост узнаёт о yield, и отдельная запись yield_confirmed, разрешающая resume; loop-owner tid и loop-affine операции подтверждены в hook-трассах), 104-H2 met (before: возврат → публикация → подтверждение → recheck found=1 → resume; after: возврат → подтверждение → timer callback → публикация → resume; в обоих случаях ровно один resume того же кадра, геттеры внутри resume, store=true, destroy однократен, LOOP_CLOSE_RC=0; источник HOOK, uv_fs_read не вызван, read callback отсутствует, payload ≠ файл; verify подтверждает оба порядка во всех трёх сериях; reuse в #105 зафиксирован в do-report/observation), 104-H3 met (g++ линковка принятого объекта шага 10 exit 0 в каждой серии; хеш объекта/символы/трассы связывают исполнение со сгенерированной LLVM-корутиной, не с рукописной заменой; GCC 11.4.0, libuv 1.43.0, x86-64, без CLR/Kolt); сквозные ограничения met (81/81 на серию: hook×2 и реальное чтение exit 0, reject/async/cancel expected-negative exit 1; cumulative vs a35bd10c… 548 tracked-путей только в разрешённой области, production/normal-build/базовые тесты без изменений; freeze cmp=0 552368/552368, коммита шага 15 до CHECK нет); подтверждённых дефектов кандидата нет (первый 148/149 — подтверждённый сбой текстовой проверки верификатора, не handoff: сырая трасса found=1 перед resume, исправленный верификатор 149/149 на тех же входах); маршрут CHECK → ACT. Независимость actual-run (записана отдельно literal primary attestation): step15/check-independence-actual-runs-step15.md (sha256 {indep_sha}) — DO {DO_SES} opencode-go/muse-ember-1.1#max (119 records, 0 errors) vs CHECK {CHECK_SES} openai/gpt-6.2-sol#high (7 records, 0 errors), без failover.",
      "check-record")
    text=uniq(text,
      "#### ACT record\n\npending\n\n#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 15 открыт;",
      f"Outcome (шаг 15): ACCEPTED по независимому CHECK (104-H1..H3 met, контроли/совместимость met; scope — только два детерминированных порядка native handoff на loop-потоке через сгенерированную корутину: hook-submit без uv_fs_read (SOURCE=HOOK), публикация hook-исхода либо после фактического возврата ramp done=0 но до yield_confirmed (без resume до подтверждения, recheck found=1 в точке подтверждения), либо после подтверждения через 0ms timer; в каждом порядке ровно один resume того же кадра сгенерированным validate.success, без re-entry и без потерянного пробуждения). Принятый результат: неизменённый CANDIDATE (host sha256 {HOST_SHA}; принятый объект шага 10 sha256 {OBJ_SHA}; три executable байт-идентичны); порядок before: return → publish(yield=0/resume=0) → yield_confirmed → recheck(found=1) → один resume → destroy/close ровно по разу → loop чисто; порядок after: return → yield_confirmed → timer start/callback(frame held, resume=0) → publish(yield=1/resume=0) → один resume → destroy/timer-close/close ровно по разу → loop чисто; hook-события отделены от реального файлового I/O (LIBUV_RC=NOT_CALLED, read callback 0, payload ≠ fixture). Evidence: do-report-step15.md; observation-step15.md; check-report-step15-accepted.md (sha256 {verdict_sha}); check-independence-actual-runs-step15.md (sha256 {indep_sha}); логи runs 001–003 шести режимов/probe-asan/verify(+first-failed)/compat. Ограничения: inline completion до возврата ramp, межпоточные гонки/cross-thread resume (#105, не открыт), статические гарантии владения, замеры/elision/O0-O2, sync baseline #62, полный гейт и остаток #104 (открыт) НЕ проверялись и шагом 15 не заявляются; ASan-проба не инструментирует принятый объект целиком и не даёт статической гарантии владения. ACT открыт принятым этой записью; record остаётся OPEN до ретроспективы (пакет: step15/retrospective-step15-ready.md sha256 {retro_sha}); коммита до retrospective closure нет; следующего шага не открыто и не выбрано; внешнего refresh в этом ACT-open диспетче нет.\n\n#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 15 открыт;",
      "act-record")
    text=uniq(text,
      "- .pdca/issue-104-105/rv1/step15/logs/* → source-bound evidence logs (runs 001–003 PASS всех шести режимов, ASan-проба шести режимов PASS, verify 149/149 + first-failed 148/149, compat/task-start-compat PASS)\n",
      "- .pdca/issue-104-105/rv1/step15/logs/* → source-bound evidence logs (runs 001–003 PASS всех шести режимов, ASan-проба шести режимов PASS, verify 149/149 + first-failed 148/149, compat/task-start-compat PASS)\n"
      f"- .pdca/issue-104-105/rv1/step15/{{check-receipt-step15-ready.md, build_ready_receipt.py}} → ready CHECK receipt после аттестации freeze-пары (sha256 {ready_sha}) + сборщик с HOLD-проверками идентичности (packaging only, кандидат без изменений)\n"
      f"- .pdca/issue-104-105/rv1/step15/{{check-report-step15-accepted.md, check-independence-actual-runs-step15.md, retrospective-step15-ready.md, build_retro_packet.py, readback_retro.py, open_act_status.py}} → припиненные дословно accepted-вердикт ({CHECK_SES}) + отдельная actual-run независимость + retrospective-ready пакет (только §Retrospective, маркер последней строкой) + сборщики/readback (ACT open, продукт без изменений)\n",
      "changed-files")
    lines=text.splitlines(keepends=True)
    hits=[i for i,ln in enumerate(lines) if ln.startswith("Decisions: шаг 1 без overlay")]
    assert len(hits)==1, hits
    lines[hits[0]]=lines[hits[0]].rstrip("\n")+" CHECK затем принял шаг 15 на замороженном кандидате (accepted при N=15/r=1/n=1/3 — 104-H1..H3 met, контроли/совместимость met, дефектов нет; первый 148/149 — подтверждённый сбой верификатора, не продукта; независимость actual-run аттестована отдельно: DO muse-ember-1.1#max 119 records vs CHECK gpt-6.2-sol#high 7 records, 0 errors, no failover); ACT открыт принятым этой записью, record остаётся OPEN до ретроспективы, коммит — только после retrospective closure и обязан включать исходник адаптера и воспроизводимый рецепт (не только status), внешнего refresh в этом диспетче нет."+"\n"
    text="".join(lines)
    rows=[
      f"{now} | CHECK | r1 | n=1 | accepted verdict pinned verbatim ({CHECK_SES}; 104-H1/H2/H3 met, controls/compatibility met; no confirmed candidate defects; first 148/149 confirmed verifier failure not product failure; route CHECK→ACT); actual-run independence pinned separately (DO muse-ember-1.1#max 119 records vs CHECK gpt-6.2-sol#high 7 records, 0 errors, no failover) | step15/check-report-step15-accepted.md (sha256 {verdict_sha}); step15/check-independence-actual-runs-step15.md (sha256 {indep_sha})",
      f"{now} | ACT | r1 | n=1 | ACT opened for Step 15 (accepted outcome recorded; record stays OPEN pending retrospective; Step 15 phase field aligned DO→ACT at the actual transition); retrospective packet ready (only act.md §Retrospective verbatim + exact scope inputs; no candidate check.md/overlay; end marker last line verified); candidate/counters/history preserved, no product change, no next step opened/chosen, no commit yet (later autocommit must include adapter source + reproducible recipe/evidence, not status alone), no external checkpoint refresh this dispatch | step15/retrospective-step15-ready.md (sha256 {retro_sha}); .pdca/status/issue-104-105.md (§Step 15)",
    ]
    if not text.endswith("\n"): text+="\n"
    text+="".join(r+"\n" for r in rows)
    open(STATUS,"w").write(text)
    print(f"open_act written utc={now} status_sha256={sha(STATUS)} verdict={verdict_sha} indep={indep_sha} retro_ready={retro_sha}")
    return 0
if __name__=="__main__": sys.exit(main())
