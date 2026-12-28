#!/usr/bin/env python3
"""Step 11 ACT-open status write (sole writer): records accepted CHECK
(pre-pinned verbatim + separate independence), opens ACT with outcome
recorded and Step 11 phase DO->ACT aligned, publishes retrospective-ready
ref. Counters N=11/r=1/n=1/3 preserved; candidate untouched; no commit yet
(ACT stays OPEN until retrospective pinned), no external refresh."""
import datetime, hashlib, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
STEP11=WT+"/.pdca/issue-104-105/rv1/step11"
HEAD="58bca482b469d0e58052be8b274abf2d73dfb277"
FREEZE_SHA="77a41878aed60ca637295ce5d3da3d0c13a1601e56225a4ebb9e44f596de8c32"
HOST_SHA="fcd6a591d59e9c5b2b4fe91e29cd3a2ef648c0796c98212226f7452a3d711d59"
OBJ_SHA="c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9"
CHECK_SES="ses_d489224bcffecEE1n9y0th2LbN"
DO_SES="ses_d489742c3ffe3sm0TCGgbPhO8W"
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
    assert sha(STEP11+"/src/host.cpp")==HOST_SHA
    assert sha(WT+"/.pdca/issue-104-105/rv1/step10/obj/suspend_read_104.o")==OBJ_SHA
    now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    verdict_sha=sha(STEP11+"/check-report-step11-accepted.md")
    indep_sha=sha(STEP11+"/check-independence-actual-runs-step11.md")
    retro_sha=sha(STEP11+"/retrospective-step11-ready.md")
    text=open(STATUS).read()
    text=uniq(text,
      "→ credited: FROZEN pending attestation (host sha256 fcd6a591…11d59; runs 001–003 PASS 34/34; verify 55/55) → verdict: pending → evidence: .pdca/issue-104-105/rv1/step11/ (overlay pdca-coder)",
      f"→ credited: ACCEPTED one reproducible successful uv_fs_read through the generated coroutine (104-NATIVE-RUN-1..4 met; критерии из plan-step11-boundary.md; opened N=11/r=1/n=1 by fresh sole writer {DO_SES} against primary-attested boundary pair sha256 eaf33cc0…4203badd18605dc1; host sha256 {HOST_SHA}…) → verdict: accepted (CHECK {CHECK_SES} at N=11/r=1/n=1/3) → ACT open (record OPEN pending retrospective) → evidence: .pdca/issue-104-105/rv1/step11/ (do-report-step11.md; check-receipt-step11-ready.md; check-report-step11-accepted.md; check-independence-actual-runs-step11.md; retrospective-step11-ready.md; logs/*; overlay pdca-coder)",
      "steps-index")
    text=uniq(text,
      "- phase: `DO` · record: `open` · outcome: `pending`",
      "- phase: `ACT` · record: `open` · outcome: `pending` (accepted outcome recorded; ACT открыт принятым CHECK этой записью, record остаётся OPEN до ретроспективы; поле фазы синхронизировано с фактическим переходом CHECK → ACT)",
      "phase-field")
    text=uniq(text,
      "not run: candidate FROZEN by DO pending fresh primary attestation of the freeze checkpoint pair; CHECK not run in this dispatch, no ready receipt before attestation",
      f"CHECK выполнен ({CHECK_SES}; припинован дословно: .pdca/issue-104-105/rv1/step11/check-report-step11-accepted.md, sha256 {verdict_sha}): вердикт `accepted` при N=11/r=1/n=1/3 — 104-NATIVE-RUN-1 met (три свежие сборки g++ -std=c++20 -O2 -Wall -Wextra -Werror … -luv с принятым объектом шага 10 и три запуска host input.txt 67 завершились 0/0, по 34/34; хеши, символы и трасса связывают исполненный suspend_read с реальным вызовом libuv), 104-NATIVE-RUN-2 met (submit rc=0 → возврат done=0 → callback того же request → один resume того же frame done=1 на потоке-владельце uv_run; момент окончания I/O на worker не выводится), 104-NATIVE-RUN-3 met (%expected до suspend; LLVM сохраняет seed в frame и после resume восстанавливает то же значение; seed=67 valid=1, seed=68 valid=0 код 1 при тех же 20 байтах; проверка в сгенерированном продолжении, совпадение всех 20 байт подтверждено трассой), 104-NATIVE-RUN-4 met (копирование до read cleanup, переиспользование буфера после cleanup+resume, один destroy того же frame, по одному cleanup open/read/close, uv_loop_close=0; ASan/UBSan проба 5/5 без диагностик); изоляция/совместимость/Git/checkpoint met (401 tracked-путь от task-start только в разрешённой области, от HEAD 58bca482b… изменён только status, freeze-пара 77a41878…8c32 cmp 0 381257/381257, коммита шага 11 до CHECK нет); подтверждённых дефектов нет (run-000 и первый wrong-seed парсер — сбои инструментария, не засчитаны), исключений не потребовалось; маршрут CHECK → ACT. Независимость actual-run (записана отдельно literal primary attestation): step11/check-independence-actual-runs-step11.md (sha256 {indep_sha}) — DO {DO_SES} opencode-go/muse-ember-1.1#max (52 records, 0 errors) vs CHECK {CHECK_SES} openai/gpt-6.2-sol#high (7 records, 0 errors), без failover.",
      "check-record")
    text=uniq(text,
      "#### ACT record\n\npending\n\n#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 11 открыт;",
      f"Outcome (шаг 11): ACCEPTED по независимому CHECK (104-NATIVE-RUN-1..4 met, изоляция/совместимость/Git/checkpoint met; scope — только один воспроизводимый успешный путь: сгенерированная корутина выполнила реальный uv_fs_read, вернула управление хосту до callback и ровно один раз возобновилась на потоке-владельце цикла). Принятый результат: неизменённый CANDIDATE (host sha256 {HOST_SHA}; принятый объект шага 10 sha256 {OBJ_SHA}; три executable байт-идентичны); порядок submit→return→callback→один resume той же frame, проверка байтов сохранённым локальным значением в сгенерированном продолжении (seed=67 pass / seed=68 expected fail контроль), exactly-once cleanup/destroy/close на успешном пути. Evidence: do-report-step11.md; observation-step11.md; check-report-step11-accepted.md (sha256 {verdict_sha}); check-independence-actual-runs-step11.md (sha256 {indep_sha}); логи runs 001–003/probe/verify/compat. Ограничения: отказные/отменённые пути сгенерированной корутины, оба порядка handoff, inline-доставка исхода до yield, cross-thread resume, замеры/elision/O0-O2, sync baseline #62, полный гейт, остаток #104 и #105 НЕ проверялись и шагом 11 не заявляются. ACT открыт принятым этой записью; record остаётся OPEN до ретроспективы (пакет: step11/retrospective-step11-ready.md sha256 {retro_sha}); коммита до retrospective closure нет; следующего шага не открыто и не выбрано; внешнего refresh в этом ACT-open диспетче нет.\n\n#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 11 открыт;",
      "act-record")
    text=uniq(text,
      "- .pdca/issue-104-105/rv1/step11/logs/* → source-bound evidence logs (runs 001–003 PASS, run-000 runner-crash и probe-wrong-seed-first-failed сохранены, пробы final PASS, verify 55/55, compat/task-start-compat PASS)\n",
      "- .pdca/issue-104-105/rv1/step11/logs/* → source-bound evidence logs (runs 001–003 PASS, run-000 runner-crash и probe-wrong-seed-first-failed сохранены, пробы final PASS, verify 55/55, compat/task-start-compat PASS)\n"
      "- .pdca/issue-104-105/rv1/step11/{check-receipt-step11-ready.md, build_ready_receipt.py} → ready CHECK receipt после аттестации freeze-пары (sha256 11c5454c3be8335801e07e2007f5b8e32aea5924dbb0068524be87aa9f34fef9) + сборщик с HOLD-проверками идентичности (packaging only, кандидат без изменений)\n"
      f"- .pdca/issue-104-105/rv1/step11/{{check-report-step11-accepted.md, check-independence-actual-runs-step11.md, retrospective-step11-ready.md, build_retro_packet.py, open_act_status.py}} → припиненные дословно accepted-вердикт ({CHECK_SES}) + отдельная actual-run независимость + retrospective-ready пакет (только §Retrospective) + сборщики (ACT open, продукт без изменений)\n",
      "changed-files")
    lines=text.splitlines(keepends=True)
    hits=[i for i,ln in enumerate(lines) if ln.startswith("Decisions: шаг 1 без overlay")]
    assert len(hits)==1, hits
    lines[hits[0]]=lines[hits[0]].rstrip("\n")+" CHECK затем принял шаг 11 на замороженном кандидате (accepted при N=11/r=1/n=1/3 — 104-NATIVE-RUN-1..4 met, изоляция/совместимость/Git/checkpoint met, дефектов нет, исключений не потребовалось; независимость actual-run аттестована отдельно: DO muse-ember-1.1#max 52 records vs CHECK gpt-6.2-sol#high 7 records, 0 errors, no failover); ACT открыт принятым этой записью, record остаётся OPEN до ретроспективы, коммит — только после retrospective closure и обязан включать исходник адаптера и воспроизводимый рецепт (не только status), внешнего refresh в этом диспетче нет."+"\n"
    text="".join(lines)
    rows=[
      f"{now} | CHECK | r1 | n=1 | accepted verdict pinned verbatim ({CHECK_SES}; 104-NATIVE-RUN-1/2/3/4 met, isolation/compatibility/Git/checkpoint met; no confirmed candidate defects, no exceptions; route CHECK→ACT); actual-run independence pinned separately (DO muse-ember-1.1#max 52 records vs CHECK gpt-6.2-sol#high 7 records, 0 errors, no failover) | step11/check-report-step11-accepted.md (sha256 {verdict_sha}); step11/check-independence-actual-runs-step11.md (sha256 {indep_sha})",
      f"{now} | ACT | r1 | n=1 | ACT opened for Step 11 (accepted outcome recorded; record stays OPEN pending retrospective; Step 11 phase field aligned DO→ACT at the actual transition); retrospective packet ready (only act.md §Retrospective verbatim + exact scope inputs; no candidate check.md/overlay); candidate/counters/history preserved, no product change, no next step opened/chosen, no commit yet (later autocommit must include adapter source + reproducible recipe/evidence, not status alone), no external checkpoint refresh this dispatch | step11/retrospective-step11-ready.md (sha256 {retro_sha}); .pdca/status/issue-104-105.md (§Step 11)",
    ]
    if not text.endswith("\n"): text+="\n"
    text+="".join(r+"\n" for r in rows)
    open(STATUS,"w").write(text)
    print(f"open_act written utc={now} status_sha256={sha(STATUS)} verdict={verdict_sha} indep={indep_sha} retro_ready={retro_sha}")
    return 0
if __name__=="__main__": sys.exit(main())
