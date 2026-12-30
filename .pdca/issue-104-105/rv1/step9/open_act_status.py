#!/usr/bin/env python3
"""Step 9 ACT-open status write (sole writer): records accepted CHECK
(pre-pinned verbatim + separate independence), opens ACT with outcome
recorded and Step 9 phase DO->ACT aligned, publishes retrospective-ready
ref. Counters N=9/r=1/n=1/3 preserved; candidate untouched; no commit yet
(ACT stays OPEN until retrospective pinned), no external refresh."""
import datetime, hashlib, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP9=WT+"/.pdca/issue-104-105/rv1/step9"
HEAD="23aae832347dfe257dc92bf3c0d0e12037a05f44"
GEN_SHA="8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3"
PRE_SHA="9981efbd43798b5a5d0e2ff35f37c20dde65b3de3b289cc117e6356c803ea18e"
POST_SHA="7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df"
CHECK_SES="ses_d48adba0fffeMJ3CEYOFxIjD3T"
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
    assert sha(STEP9+"/src/gen.cpp")==GEN_SHA and sha(STEP9+"/ir/pre-lowering.ll")==PRE_SHA and sha(STEP9+"/ir/post-lowering.ll")==POST_SHA
    now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    verdict_sha=sha(STEP9+"/check-report-step9-accepted.md")
    indep_sha=sha(STEP9+"/check-independence-actual-runs-step9.md")
    retro_sha=sha(STEP9+"/retrospective-step9-ready.md")
    text=open(STATUS).read()
    text=uniq(text,
      "→ credited: FROZEN pending attestation (gen.cpp sha256 8f0a9693…eca3; pre-lowering IR sha256 9981efbd…18e; post-lowering IR sha256 7f7fbbc1…50df; runs 005/006 PASS cmp 0; verify 49/49) → verdict: pending → evidence: .pdca/issue-104-105/rv1/step9/ (overlay pdca-coder)",
      f"→ credited: ACCEPTED IRBuilder generator with verified IR before/after actual coroutine lowering (104-LLVM-IR-1..3 met; критерии из plan-step9-boundary.md; opened N=9/r=1/n=1 by fresh sole writer ses_d48b52031ffel4brs5MifKk3sa against primary-attested boundary pair sha256 d9993e80…4343170207; gen.cpp sha256 {GEN_SHA}…) → verdict: accepted (CHECK {CHECK_SES} at N=9/r=1/n=1/3) → ACT open (record OPEN pending retrospective) → evidence: .pdca/issue-104-105/rv1/step9/ (do-report-step9.md; check-receipt-step9-ready.md; check-report-step9-accepted.md; check-independence-actual-runs-step9.md; retrospective-step9-ready.md; logs/*; overlay pdca-coder)",
      "steps-index")
    text=uniq(text,
      "- phase: `DO` · record: `open` · outcome: `pending`",
      "- phase: `ACT` · record: `open` · outcome: `pending` (accepted outcome recorded; ACT открыт принятым CHECK этой записью, record остаётся OPEN до ретроспективы; поле фазы синхронизировано с фактическим переходом CHECK → ACT)",
      "phase-field")
    text=uniq(text,
      "not run: candidate FROZEN by DO pending fresh primary attestation of the freeze checkpoint pair; CHECK not run in this dispatch, no ready receipt before attestation",
      f"CHECK выполнен ({CHECK_SES}; припинован дословно: .pdca/issue-104-105/rv1/step9/check-report-step9-accepted.md, sha256 {verdict_sha}): вердикт `accepted` при N=9/r=1/n=1/3 — 104-LLVM-IR-1 met (свежие сборки/запуски 005/006 exit 0/0, генерация через IRBuilder, suspend/resume/destroy intrinsics, поток %expected до suspend и на resume-ветви, без Clang IR/co_await/ручного lowering), 104-LLVM-IR-2 met (VERIFY_PRE_OK+VERIFY_POST_OK в обоих прогонах, внешний opt -passes=verify exit 0 по каждому снимку, хеши совпадают), 104-LLVM-IR-3 met (frame + outlined .resume/.destroy/.cleanup, resume/destroy через слоты frame, LLVM сохраняет seed и rematerialize-ит %expected, malloc/free из формы генератора; отличается от run-004 без split; снимки 005/006 побайтно совпали cmp 0/0, команды/LLVM 14.0.0/GCC 11.4.0/target x86_64-pc-linux-gnu записаны); изоляция/совместимость/Git/checkpoint met (291 tracked-путь от task-start только в разрешённой области, от HEAD 23aae832… изменён только status, freeze-пара a1d9bf90…054b07f9e28b cmp 0 308568/308568, коммита шага 9 до CHECK нет); подтверждённых дефектов нет, исключений не потребовалось; маршрут CHECK → ACT. Независимость actual-run (записана отдельно literal primary attestation): step9/check-independence-actual-runs-step9.md (sha256 {indep_sha}) — DO ses_d48b52031ffel4brs5MifKk3sa opencode-go/muse-ember-1.1#max (118 records, 0 errors) vs CHECK {CHECK_SES} openai/gpt-6.2-sol#high (6 records, 0 errors), без failover.",
      "check-record")
    text=uniq(text,
      "#### ACT record\n\npending\n\n#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 9 открыт;",
      f"Outcome (шаг 9): ACCEPTED по независимому CHECK (104-LLVM-IR-1..3 met, изоляция/совместимость/Git/checkpoint met; scope — только изолированный генератор с верифицируемым IR до и после фактического coroutine lowering). Принятый результат: неизменённый CANDIDATE (gen.cpp sha256 {GEN_SHA}; pre {PRE_SHA}; post {POST_SHA}); lowering наблюдаемо построил frame и resume/destroy/cleanup, malloc/free остались генераторной формой, adapter-вызовы не линковались и не исполнялись. Evidence: do-report-step9.md; observation-step9.md; check-report-step9-accepted.md (sha256 {verdict_sha}); check-independence-actual-runs-step9.md (sha256 {indep_sha}); логи runs 005/006/optverify/verify/compat. Ограничения: сгенерированная корутина не исполнялась; native object, libuv линковка, фактический resume, оба порядка handoff, замеры/elision/O0-O2, sync baseline #62, полный гейт, остаток #104 и #105 НЕ проверялись и шагом 9 не заявляются. ACT открыт принятым этой записью; record остаётся OPEN до ретроспективы (пакет: step9/retrospective-step9-ready.md sha256 {retro_sha}); коммита до retrospective closure нет (последующий автокоммит обязан включать принятый исходник генератора и воспроизводимые свидетельства, не только status); следующего шага не открыто и не выбрано; внешнего refresh в этом ACT-open диспетче нет.\n\n#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 9 открыт;",
      "act-record")
    text=uniq(text,
      "- .pdca/issue-104-105/rv1/step9/logs/* → source-bound evidence logs (runs 001–006 включая упавшие, probe-v1plain/textbook/opt/optverify, verify 49/49 + first-failed, compat/task-start-compat PASS)\n",
      "- .pdca/issue-104-105/rv1/step9/logs/* → source-bound evidence logs (runs 001–006 включая упавшие, probe-v1plain/textbook/opt/optverify, verify 49/49 + first-failed, compat/task-start-compat PASS)\n"
      f"- .pdca/issue-104-105/rv1/step9/{{check-receipt-step9-ready.md, build_ready_receipt.py}} → ready CHECK receipt после аттестации freeze-пары (sha256 098d6af7…6e551) + сборщик с HOLD-проверками идентичности (packaging only, кандидат без изменений)\n"
      f"- .pdca/issue-104-105/rv1/step9/{{check-report-step9-accepted.md, check-independence-actual-runs-step9.md, retrospective-step9-ready.md, build_retro_packet.py, open_act_status.py}} → припиненные дословно accepted-вердикт ({CHECK_SES}) + отдельная actual-run независимость + retrospective-ready пакет (только §Retrospective) + сборщики (ACT open, продукт без изменений)\n",
      "changed-files")
    lines=text.splitlines(keepends=True)
    hits=[i for i,ln in enumerate(lines) if ln.startswith("Decisions: шаг 1 без overlay")]
    assert len(hits)==1, hits
    lines[hits[0]]=lines[hits[0]].rstrip("\n")+" CHECK затем принял шаг 9 на замороженном кандидате (accepted при N=9/r=1/n=1/3 — 104-LLVM-IR-1..3 met, изоляция/совместимость/Git/checkpoint met, дефектов нет, исключений не потребовалось; независимость actual-run аттестована отдельно: DO ses_d48b52031ffel4brs5MifKk3sa muse-ember-1.1#max 118 records vs CHECK "+CHECK_SES+" gpt-6.2-sol#high 6 records, 0 errors, no failover); ACT открыт принятым этой записью, record остаётся OPEN до ретроспективы, коммит — только после retrospective closure и обязан включать исходник генератора и воспроизводимые свидетельства (не только status), внешнего refresh в этом диспетче нет."+"\n"
    text="".join(lines)
    rows=[
      f"{now} | CHECK | r1 | n=1 | accepted verdict pinned verbatim ({CHECK_SES}; 104-LLVM-IR-1/2/3 met, isolation/compatibility/Git/checkpoint met; no confirmed candidate defects, no exceptions; route CHECK→ACT); actual-run independence pinned separately (DO muse-ember-1.1#max 118 records vs CHECK gpt-6.2-sol#high 6 records, 0 errors, no failover) | step9/check-report-step9-accepted.md (sha256 {verdict_sha}); step9/check-independence-actual-runs-step9.md (sha256 {indep_sha})",
      f"{now} | ACT | r1 | n=1 | ACT opened for Step 9 (accepted outcome recorded; record stays OPEN pending retrospective; Step 9 phase field aligned DO→ACT at the actual transition); retrospective packet ready (only act.md §Retrospective verbatim + exact scope inputs; no candidate check.md/overlay); candidate/counters/history preserved, no product change, no next step opened/chosen, no commit yet (later autocommit must include generator source + reproducible evidence, not status alone), no external checkpoint refresh this dispatch | step9/retrospective-step9-ready.md (sha256 {retro_sha}); .pdca/status/issue-104-105.md (§Step 9)",
    ]
    if not text.endswith("\n"): text+="\n"
    text+="".join(r+"\n" for r in rows)
    open(STATUS,"w").write(text)
    print(f"open_act written utc={now} status_sha256={sha(STATUS)} verdict={verdict_sha} indep={indep_sha} retro_ready={retro_sha}")
    return 0
if __name__=="__main__": sys.exit(main())
