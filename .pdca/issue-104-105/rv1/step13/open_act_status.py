#!/usr/bin/env python3
"""Step 13 ACT-open status write (sole writer): records accepted CHECK
(pre-pinned verbatim + separate independence), opens ACT with outcome
recorded and Step 13 phase DO->ACT aligned, publishes retrospective-ready
ref. Counters N=13/r=1/n=1/3 preserved; candidate untouched; no commit yet
(ACT stays OPEN until retrospective pinned), no external refresh."""
import datetime, hashlib, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
STEP13=WT+"/.pdca/issue-104-105/rv1/step13"
HEAD="e06c06e0ef79569ed3dea6467b2d25c168ad498a"
FREEZE_SHA="3b1c00622484e95c26ee35405822aeaa9438a6d6fcebe569e8c6ca609147a486"
HOST_SHA="7c0433e1dcea4624db1e98f5c5c6f5cb9b37880a395ac45f2d63cdcc6ee0aab7"
OBJ_SHA="c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9"
CHECK_SES="ses_d4876781effev9sv9zcmmwhkZU"
DO_SES="ses_d487bb17fffeQ94hmZwQWM1D4J"
BOUNDARY_SHA="0f6781fd6b0a2b6583378a3d3b90a75d7bfbe940fb439ed2bb40d43cb892f277"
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
    assert sha(STEP13+"/src/host.cpp")==HOST_SHA
    assert sha(WT+"/.pdca/issue-104-105/rv1/step10/obj/suspend_read_104.o")==OBJ_SHA
    now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    verdict_sha=sha(STEP13+"/check-report-step13-accepted.md")
    indep_sha=sha(STEP13+"/check-independence-actual-runs-step13.md")
    retro_sha=sha(STEP13+"/retrospective-step13-ready.md")
    ready_sha=sha(STEP13+"/check-receipt-step13-ready.md")
    text=open(STATUS).read()
    text=uniq(text,
      "→ credited: FROZEN pending attestation (host sha256 7c0433e1…0aab7; runs 001–003 PASS 42/42 всех трёх режимов; verify 87/87) → verdict: pending → evidence: .pdca/issue-104-105/rv1/step13/ (overlay pdca-coder)",
      f"→ credited: ACCEPTED real async uv_fs_read error after accepted submission handled by the generated coroutine (104-NATIVE-ASYNC-1..3 met; критерии из plan-step13-boundary.md; opened N=13/r=1/n=1 by fresh sole writer {DO_SES} against primary-attested boundary pair sha256 {BOUNDARY_SHA}; host sha256 {HOST_SHA}…) → verdict: accepted (CHECK {CHECK_SES} at N=13/r=1/n=1/3) → ACT open (record OPEN pending retrospective) → evidence: .pdca/issue-104-105/rv1/step13/ (do-report-step13.md; check-receipt-step13-ready.md; check-report-step13-accepted.md; check-independence-actual-runs-step13.md; retrospective-step13-ready.md; logs/*; overlay pdca-coder)",
      "steps-index")
    text=uniq(text,
      "- phase: `DO` · record: `open` · outcome: `pending`",
      "- phase: `ACT` · record: `open` · outcome: `pending` (accepted outcome recorded; ACT открыт принятым CHECK этой записью, record остаётся OPEN до ретроспективы; поле фазы синхронизировано с фактическим переходом CHECK → ACT)",
      "phase-field")
    text=uniq(text,
      "not run: candidate FROZEN by DO pending fresh primary attestation of the freeze checkpoint pair; CHECK not run in this dispatch, no ready receipt before attestation",
      f"CHECK выполнен ({CHECK_SES}; припинован дословно: .pdca/issue-104-105/rv1/step13/check-report-step13-accepted.md, sha256 {verdict_sha}): вердикт `accepted` при N=13/r=1/n=1/3 — 104-NATIVE-ASYNC-1 met (во всех трёх трассах реальная подача rc=0 без инъекции; корутина вернула управление done=0 до единственного callback -21; адрес запроса совпадает при подаче и в callback, handle — при возврате и единственном resume, события на потоке-владельце loop), 104-NATIVE-ASYNC-2 met (трасса связывает callback -21 с публикацией tag=2/error_rc=-21; внутри resume сгенерированное продолжение читает tag=2 и записывает false через validate.failure; порядок и отсутствие геттеров успешного результата отличают путь от исходного false, немедленного отказа и провала seed; один терминальный неуспех без байтов, exit 1), 104-NATIVE-ASYNC-3 met (один cleanup после callback; после resume — reuse-точка буфера и один destroy того же кадра, позднего доступа нет, uv_loop_close=0; три сборки exit 0 по 42/42; success-контроль прочитал 20 байт exit 0, инъецированный отказ exit 1 без callback/resume; ASan/UBSan 10/10); изоляция/совместимость/Git/checkpoint met (476 tracked-путей от task-start только в разрешённой области, от HEAD e06c06e0… изменён только status, freeze-пара 3b1c0062…147a486 cmp 0 463660/463660, коммита шага 13 до CHECK нет); подтверждённых дефектов и исключений нет; маршрут CHECK → ACT. Независимость actual-run (записана отдельно literal primary attestation): step13/check-independence-actual-runs-step13.md (sha256 {indep_sha}) — DO {DO_SES} opencode-go/muse-ember-1.1#max (76 records, 0 errors) vs CHECK {CHECK_SES} openai/gpt-6.2-sol#high (6 records, 0 errors), без failover.",
      "check-record")
    text=uniq(text,
      "#### ACT record\n\npending\n\n#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 13 открыт;",
      f"Outcome (шаг 13): ACCEPTED по независимому CHECK (104-NATIVE-ASYNC-1..3 met, изоляция/совместимость/Git/checkpoint met; scope — только один воспроизводимый сценарий реальной async-ошибки: uv_fs_read принял запрос, сгенерированная корутина уступила управление, затем ровно один resume того же кадра обработал настоящую UV_EISDIR (-21) из callback; числовой код остался в адаптере, продолжение получило признак неуспеха через существующий ABI; успех и инъецированный reject подтверждены в тех же бинарниках). Принятый результат: неизменённый CANDIDATE (host sha256 {HOST_SHA}; принятый объект шага 10 sha256 {OBJ_SHA}; три executable байт-идентичны); callback → cleanup → publish tag=2/error_rc → один resume → сгенерированный validate.failure (tag=2 → store false) → destroy/cleanup/close ровно по разу, loop чисто, ровно один терминальный неуспех без успешного результата. Evidence: do-report-step13.md; observation-step13.md; check-report-step13-accepted.md (sha256 {verdict_sha}); check-independence-actual-runs-step13.md (sha256 {indep_sha}); логи runs 001–003 трёх режимов/probe-asan/verify/compat. Ограничения: другие коды ошибок libuv, отмена через сгенерированную корутину, гонки и оба порядка handoff, cross-thread resume, замеры/elision/O0-O2, sync baseline #62, полный гейт, остаток #104 (открыт) и #105 НЕ проверялись и шагом 13 не заявляются; ASan-проба не инструментирует принятый объект целиком и не даёт статической гарантии владения. ACT открыт принятым этой записью; record остаётся OPEN до ретроспективы (пакет: step13/retrospective-step13-ready.md sha256 {retro_sha}); коммита до retrospective closure нет; следующего шага не открыто и не выбрано; внешнего refresh в этом ACT-open диспетче нет.\n\n#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 13 открыт;",
      "act-record")
    text=uniq(text,
      "- .pdca/issue-104-105/rv1/step13/logs/* → source-bound evidence logs (runs 001–003 PASS всех трёх режимов, ASan-проба трёх режимов PASS, verify 87/87, compat/task-start-compat PASS)\n",
      "- .pdca/issue-104-105/rv1/step13/logs/* → source-bound evidence logs (runs 001–003 PASS всех трёх режимов, ASan-проба трёх режимов PASS, verify 87/87, compat/task-start-compat PASS)\n"
      f"- .pdca/issue-104-105/rv1/step13/{{check-receipt-step13-ready.md, build_ready_receipt.py, readback_ready.py}} → ready CHECK receipt после аттестации freeze-пары (sha256 {ready_sha}) + сборщик с HOLD-проверками идентичности и read-back (packaging only, кандидат без изменений)\n"
      f"- .pdca/issue-104-105/rv1/step13/{{check-report-step13-accepted.md, check-independence-actual-runs-step13.md, retrospective-step13-ready.md, build_retro_packet.py, open_act_status.py}} → припиненные дословно accepted-вердикт ({CHECK_SES}) + отдельная actual-run независимость + retrospective-ready пакет (только §Retrospective) + сборщики (ACT open, продукт без изменений)\n",
      "changed-files")
    lines=text.splitlines(keepends=True)
    hits=[i for i,ln in enumerate(lines) if ln.startswith("Decisions: шаг 1 без overlay")]
    assert len(hits)==1, hits
    lines[hits[0]]=lines[hits[0]].rstrip("\n")+" CHECK затем принял шаг 13 на замороженном кандидате (accepted при N=13/r=1/n=1/3 — 104-NATIVE-ASYNC-1..3 met, изоляция/совместимость/Git/checkpoint met, дефектов нет, исключений не потребовалось; независимость actual-run аттестована отдельно: DO muse-ember-1.1#max 76 records vs CHECK gpt-6.2-sol#high 6 records, 0 errors, no failover); ACT открыт принятым этой записью, record остаётся OPEN до ретроспективы, коммит — только после retrospective closure и обязан включать исходник адаптера и воспроизводимый рецепт (не только status), внешнего refresh в этом диспетче нет."+"\n"
    text="".join(lines)
    rows=[
      f"{now} | CHECK | r1 | n=1 | accepted verdict pinned verbatim ({CHECK_SES}; 104-NATIVE-ASYNC-1/2/3 met, isolation/compatibility/Git/checkpoint met; no confirmed candidate defects, no exceptions; route CHECK→ACT); actual-run independence pinned separately (DO muse-ember-1.1#max 76 records vs CHECK gpt-6.2-sol#high 6 records, 0 errors, no failover) | step13/check-report-step13-accepted.md (sha256 {verdict_sha}); step13/check-independence-actual-runs-step13.md (sha256 {indep_sha})",
      f"{now} | ACT | r1 | n=1 | ACT opened for Step 13 (accepted outcome recorded; record stays OPEN pending retrospective; Step 13 phase field aligned DO→ACT at the actual transition); retrospective packet ready (only act.md §Retrospective verbatim + exact scope inputs; no candidate check.md/overlay); candidate/counters/history preserved, no product change, no next step opened/chosen, no commit yet (later autocommit must include adapter source + reproducible recipe/evidence, not status alone), no external checkpoint refresh this dispatch | step13/retrospective-step13-ready.md (sha256 {retro_sha}); .pdca/status/issue-104-105.md (§Step 13)",
    ]
    if not text.endswith("\n"): text+="\n"
    text+="".join(r+"\n" for r in rows)
    open(STATUS,"w").write(text)
    print(f"open_act written utc={now} status_sha256={sha(STATUS)} verdict={verdict_sha} indep={indep_sha} retro_ready={retro_sha}")
    return 0
if __name__=="__main__": sys.exit(main())
