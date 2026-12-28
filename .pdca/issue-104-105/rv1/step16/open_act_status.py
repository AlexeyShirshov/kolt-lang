#!/usr/bin/env python3
"""Step 16 ACT-open status write (sole writer): records accepted recheck
(pre-pinned verbatim + separate independence), opens ACT with outcome
recorded and Step 16 phase aligned, publishes retrospective-ready ref.
Counters N=16/r=1/n=2/3 preserved; candidate untouched; no commit yet
(ACT stays OPEN until retrospective pinned and closed by a later
dispatch), no external refresh, no next step."""
import datetime, hashlib, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step16"
HEAD="978340b2195bb5cee1ff4d907aa5d6066cce2027"
FREEZE_SHA="f99be59125cb042ead1000c16bc0418e7b716ae55223a2d48baa085cefa8183a"
HOST_SHA="f545ec6473bbc397fa2909042d99c837a621cbfbf30143e5dbbbfdcf0bec781f"
OBS_SHA="d6c95384114898a8059487882614d37ff6f865c43814ff266578d7284aa881e0"
CHECK_SES="ses_d48479016ffendUnZECTlefGF6"
DO_SES="ses_d484ed11affeCbGBy5MbeHk0pF"
BOUNDARY_SHA="dcf4d2a8f5f1aec150ec19acca035f36039e76ec623c49907c0e9b39d73bae42"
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
    assert sha(STATUS)==FREEZE_SHA and sha(EXTERNAL)==FREEZE_SHA, "corrective freeze pair mismatch"
    assert sha(STEP+"/src/host.cpp")==HOST_SHA
    assert sha(STEP+"/observation-step16.md")==OBS_SHA
    now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    verdict_sha=sha(STEP+"/check-report-step16-accepted.md")
    indep_sha=sha(STEP+"/check-independence-actual-runs-step16.md")
    retro_sha=sha(STEP+"/retrospective-step16-ready.md")
    ready_sha=sha(STEP+"/check-receipt-step16-recheck-ready.md")
    text=open(STATUS).read()
    text=uniq(text,
      "→ credited: CORRECTED FROZEN pending attestation (corrective n=2 for 104-DIRECT-OPT-2/free-path-attribution: observation-step16.md corrected sha256 d6c95384…81e0, previous n=1 snapshot 0420a4fa…cdf preserved as observation-step16-n1-superseded.md; product/IR/objects/logs unchanged, no new runs; host sha256 f545ec64…781f; runs 001–003 PASS 118/118; verify 45/45; first CHECK at n=1/3 not accepted DIRECT-OPT-2; opened N=16/r=1/n=1 by fresh sole writer "+DO_SES+" against primary-attested boundary pair sha256 "+BOUNDARY_SHA+", cmp exit 0, 573868/573868; критерии 104-DIRECT-OPT-1..3 по plan-step16-boundary.md; сравнение O0/O2 на прямом вызове #104, overlay pdca-coder) → verdict: pending new CHECK (first CHECK "+CHECK_SES+" not accepted at N=16/r=1/n=1/3; clarification Q2 yes) → evidence: .pdca/issue-104-105/rv1/step16/ (check-report-step16-r1.md; check-clarification-step16-r1.md; overlay pdca-coder)",
      f"→ credited: ACCEPTED corrected O0/O2 direct comparison (104-DIRECT-OPT-1..3 met on recheck; критерии из plan-step16-boundary.md; finding 104-DIRECT-OPT-2/free-path-attribution confirmed at n=1, corrected at n=2, recurrence refuted; opened N=16/r=1/n=1 by fresh sole writer {DO_SES} against primary-attested boundary pair sha256 {BOUNDARY_SHA}; host sha256 {HOST_SHA}; observation corrected sha256 {OBS_SHA}) → verdict: accepted (recheck CHECK {CHECK_SES} at N=16/r=1/n=2/3; first CHECK not accepted at n=1/3, corrective fix 1 applied, no new runs) → ACT open (record OPEN pending retrospective) → evidence: .pdca/issue-104-105/rv1/step16/ (do-report-step16.md; check-receipt-step16-recheck-ready.md; check-report-step16-r1.md; check-clarification-step16-r1.md; check-report-step16-accepted.md; check-independence-actual-runs-step16.md; retrospective-step16-ready.md; logs/*; overlay pdca-coder)",
      "steps-index")
    text=uniq(text,
      "- phase: `DO` · record: `open` · outcome: `pending`",
      "- phase: `ACT` · record: `open` · outcome: `pending` (accepted outcome recorded; ACT открыт принятым recheck'ом этой записью, record остаётся OPEN до ретроспективы; поле фазы синхронизировано с фактическим переходом CHECK → ACT)",
      "phase-field")
    text=uniq(text,
      "Новый CHECK по исправленному кандидату pending; ready receipt до primary attestation corrective freeze-пары не выпускается.",
      f"Новый CHECK по исправленному кандидату pending; ready receipt до primary attestation corrective freeze-пары не выпускается. Recheck выполнен ({CHECK_SES}; припинован дословно: .pdca/issue-104-105/rv1/step16/check-report-step16-accepted.md, sha256 {verdict_sha}): вердикт `accepted` при N=16/r=1/n=2/3 — 104-DIRECT-OPT-1 met (opt/verify/llc/линковка и все шесть запусков exit 0; реальное чтение 20 Б, один resume с проверкой сохранённого seed, один cleanup и один destroy в обоих вариантах), 104-DIRECT-OPT-2 met (IR 17924→5784 Б, .text 1031→293 Б, корутинные символы 935→236 Б; spills сохранены, отдельная .cleanup в O2 отсутствует, аллокация не устранена; уточнение observation:220–231 подтверждено дизассемблированием O0/O2 и событиями измеренной итерации 20), 104-DIRECT-OPT-3 met (100 аллокаций и 4000 запрошенных Б на 100 успешных чтений после 20 прогревочных в каждом прогоне/варианте — 1 аллокация и 40 Б на чтение без разброса; layout 40 Б align 8 отдельно); находка 104-DIRECT-OPT-2/free-path-attribution подтверждена на n=1, исправлена на n=2, повторение на исправленном кандидате опровергнуто (хеши входов и сырых логов совпадают с первой заморозкой, новых запусков и исключений не потребовалось); изоляция/совместимость/Git/checkpoint met; маршрут CHECK → ACT. Независимость actual-run (записана отдельно literal primary attestation): step16/check-independence-actual-runs-step16.md (sha256 {indep_sha}) — DO {DO_SES} opencode-go/muse-ember-1.1#max 136 records (initial + corrective) vs CHECK {CHECK_SES} openai/gpt-6.2-sol#high 18 records (initial + clarification + recheck), 0 errors, no failover.",
      "check-record-recheck")
    text=uniq(text,
      "#### ACT record\n\npending\n\n#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\n`104-DIRECT-OPT-2/free-path-attribution`",
      f"Outcome (шаг 16, corrective attempt): ACCEPTED по независимому recheck (104-DIRECT-OPT-1..3 met; первый CHECK при n=1 `not accepted` только по атрибуции освобождения в обязательном сравнительном отчёте). Принятый результат: исправленный CANDIDATE (host sha256 {HOST_SHA}; observation исправлен sha256 {OBS_SHA}, прежний снимок n=1 observation-step16-n1-superseded.md sha256 0420a4fa…cdf сохранён; продукт/IR/объекты/бинарники/fixture/сырые логи неизменны с первой заморозки, новых прогонов в коррекции нет); прямая пара O0/O2 с фактическим lowering в обоих, одинаковое реальное чтение, успешный результат через seed, сохранённый до suspend; машинный код корутины 935→236 Б; в обоих вариантах 1 frame-аллокация и 40 запрошенных Б на успешное измеренное чтение, layout 40 Б/align 8 отдельно; кадр на измеренном пути освобождается при .destroy того же handle, а не при .resume. Evidence: do-report-step16.md; observation-step16.md (+ n1 superseded snapshot); check-report-step16-r1.md; check-clarification-step16-r1.md; check-report-step16-accepted.md (sha256 {verdict_sha}); check-independence-actual-runs-step16.md (sha256 {indep_sha}); логи runs 001–003/probe/verify(+first-failed)/compat. Ограничения: indirect call, native stack, время suspend/resume отдельно от I/O, полная матрица #104 и #105 НЕ проверялись и шагом 16 не заявляются. ACT открыт принятым этой записью; record остаётся OPEN до ретроспективы (пакет: step16/retrospective-step16-ready.md sha256 {retro_sha}); коммита до retrospective closure нет; следующего шага не открыто и не выбрано; внешнего refresh в этом ACT-open диспетче нет.\n\n#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\n`104-DIRECT-OPT-2/free-path-attribution`",
      "act-record")
    text=uniq(text,
      "last recurrence: none; escalation: n/a (first fix, pending new CHECK)",
      "last recurrence: none — fix CONFIRMED at recheck n=2 (check-report-step16-accepted.md sha256 "+verdict_sha+"), recurrence refuted; escalation: n/a (first fix)",
      "defect-history")
    text=uniq(text,
      "- .pdca/issue-104-105/rv1/step16/logs/* → source-bound evidence logs (runs 001–003 PASS 118/118, verify 45/45 + first-failed 44/45, wrong-seed 20/20 + first-failed 18/20, run first-failed 116/118 ×3, probes opt/smoke recorded, compat/task-start-compat PASS)\n",
      "- .pdca/issue-104-105/rv1/step16/logs/* → source-bound evidence logs (runs 001–003 PASS 118/118, verify 45/45 + first-failed 44/45, wrong-seed 20/20 + first-failed 18/20, run first-failed 116/118 ×3, probes opt/smoke recorded, compat/task-start-compat PASS)\n"
      f"- .pdca/issue-104-105/rv1/step16/{{check-receipt-step16-recheck-ready.md, build_recheck_receipt.py}} → ready RECHECK receipt после аттестации corrective-пары (sha256 {ready_sha}) + сборщик с HOLD-проверками идентичности (packaging only, кандидат без изменений)\n"
      f"- .pdca/issue-104-105/rv1/step16/{{check-report-step16-accepted.md, check-independence-actual-runs-step16.md, retrospective-step16-ready.md, build_retro_packet.py, open_act_status.py}} → припиненные дословно accepted-recheck вердикт ({CHECK_SES}) + отдельная actual-run независимость + retrospective-ready пакет (только §Retrospective, маркер последней строкой) + сборщики (ACT open, продукт без изменений)\n",
      "changed-files")
    lines=text.splitlines(keepends=True)
    hits=[i for i,ln in enumerate(lines) if ln.startswith("Decisions: шаг 1 без overlay")]
    assert len(hits)==1, hits
    lines[hits[0]]=lines[hits[0]].rstrip("\n")+" Recheck затем принял шаг 16 на исправленном кандидате (accepted при N=16/r=1/n=2/3 — 104-DIRECT-OPT-1..3 met; находка 104-DIRECT-OPT-2/free-path-attribution подтверждена на n=1 и исправлена на n=2, повторение опровергнуто; независимость actual-run аттестована отдельно literal primary attestation: DO muse-ember-1.1#max 136 records vs CHECK gpt-6.2-sol#high 18 records, 0 errors, no failover); ACT открыт принятым этой записью, record остаётся OPEN до ретроспективы, коммит — только после retrospective closure и обязан включать исходник хоста, исправленный сравнительный отчёт и воспроизводимый рецепт (не только status), внешнего refresh в этом диспетче нет."+"\n"
    text="".join(lines)
    tail="step16/check-clarification-step16-r1.md; logs/external-checkpoint-copy-corrective-step16.log (written at copy)"
    assert text.count(tail)==1, text.count(tail)
    rows=[
      f"{now} | CHECK | r1 | n=2 | accepted recheck verdict pinned verbatim ({CHECK_SES}; 104-DIRECT-OPT-1/2/3 met, finding free-path-attribution confirmed at n=1 and corrected at n=2 with recurrence refuted on the corrected candidate, executable/raw-log hashes match first freeze so prior runs apply, no new runs/exceptions; route CHECK→ACT); actual-run independence pinned separately (DO muse-ember-1.1#max 136 records incl. corrective vs CHECK gpt-6.2-sol#high 18 records incl. clarification+recheck, 0 errors, no failover) | step16/check-report-step16-accepted.md (sha256 {verdict_sha}); step16/check-independence-actual-runs-step16.md (sha256 {indep_sha})",
      f"{now} | ACT | r1 | n=2 | ACT opened for Step 16 (accepted outcome recorded incl. corrective attempt; record stays OPEN pending retrospective; Step 16 phase field aligned DO→ACT at the actual transition); retrospective packet ready (only act.md §Retrospective verbatim + exact scope inputs; no candidate-check contract/overlay; end marker last line verified); candidate/counters/defect history/superseded n=1 snapshot preserved, no product change, no next step opened/chosen, no commit yet (later autocommit must include host source, corrected comparative report and reproducible recipe/evidence, not status alone), no external checkpoint refresh this dispatch | step16/retrospective-step16-ready.md (sha256 {retro_sha}); .pdca/status/issue-104-105.md (§Step 16)",
    ]
    text=text.replace(tail,tail+"\n"+"\n".join(rows),1)
    if not text.endswith("\n"): text+="\n"
    open(STATUS,"w").write(text)
    print(f"open_act written utc={now} status_sha256={sha(STATUS)} verdict={verdict_sha} indep={indep_sha} retro_ready={retro_sha}")
    return 0
if __name__=="__main__": sys.exit(main())
