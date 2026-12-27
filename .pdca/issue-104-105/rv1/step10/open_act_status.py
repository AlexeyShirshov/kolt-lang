#!/usr/bin/env python3
"""Step 10 ACT-open status write (sole writer): records accepted CHECK
(pre-pinned verbatim + separate independence), opens ACT with outcome
recorded and Step 10 phase DO->ACT aligned, publishes retrospective-ready
ref. Counters N=10/r=1/n=1/3 preserved; candidate untouched; no commit yet
(ACT stays OPEN until retrospective pinned), no external refresh."""
import datetime, hashlib, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
STEP10=WT+"/.pdca/issue-104-105/rv1/step10"
HEAD="bea13d7e87eb610e4cdf2949517d09c17ffd1ab4"
FREEZE_SHA="0a5f8bcd7d30d8d368761d7ae5bf0ebbc486599c09c51ec44592eb2389e6fa86"
OBJ_SHA="c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9"
IR_SHA="7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df"
CHECK_SES="ses_d48a0a252ffeESQ6LZtvR1bc3B"
DO_SES="ses_d48a54ddbffeinH6B1QvhWbLX9"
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
    assert sha(STEP10+"/obj/suspend_read_104.o")==OBJ_SHA
    assert sha(WT+"/.pdca/issue-104-105/rv1/step9/ir/post-lowering.ll")==IR_SHA
    now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    verdict_sha=sha(STEP10+"/check-report-step10-accepted.md")
    indep_sha=sha(STEP10+"/check-independence-actual-runs-step10.md")
    retro_sha=sha(STEP10+"/retrospective-step10-ready.md")
    text=open(STATUS).read()
    text=uniq(text,
      "→ credited: FROZEN pending attestation (obj sha256 c1f72e3d…a39d9; runs 001–003 PASS cmp 0; verify 56/56) → verdict: pending → evidence: .pdca/issue-104-105/rv1/step10/ (overlay pdca-coder)",
      f"→ credited: ACCEPTED deterministic relocatable x86-64 object from accepted lowered IR (104-NATIVE-OBJ-1..3 met; критерии из plan-step10-boundary.md; opened N=10/r=1/n=1 by fresh sole writer {DO_SES} against primary-attested boundary pair sha256 c394f790…467083d7; obj sha256 {OBJ_SHA}…) → verdict: accepted (CHECK {CHECK_SES} at N=10/r=1/n=1/3) → ACT open (record OPEN pending retrospective) → evidence: .pdca/issue-104-105/rv1/step10/ (do-report-step10.md; check-receipt-step10-ready.md; check-report-step10-accepted.md; check-independence-actual-runs-step10.md; retrospective-step10-ready.md; logs/*; overlay pdca-coder)",
      "steps-index")
    text=uniq(text,
      "- phase: `DO` · record: `open` · outcome: `pending`",
      "- phase: `ACT` · record: `open` · outcome: `pending` (accepted outcome recorded; ACT открыт принятым CHECK этой записью, record остаётся OPEN до ретроспективы; поле фазы синхронизировано с фактическим переходом CHECK → ACT)",
      "phase-field")
    text=uniq(text,
      "not run: candidate FROZEN by DO pending fresh primary attestation of the freeze checkpoint pair; CHECK not run in this dispatch, no ready receipt before attestation",
      f"CHECK выполнен ({CHECK_SES}; припинован дословно: .pdca/issue-104-105/rv1/step10/check-report-step10-accepted.md, sha256 {verdict_sha}): вердикт `accepted` при N=10/r=1/n=1/3 — 104-NATIVE-OBJ-1 met (три запуска закреплённого llc на входе с SHA-256 принятого IR exit 0; ELF64 ET_REL/EM_X86_64, .text 1047 байт; дизассемблирование: 40 в malloc, поля кадра, .resume seed с 32 и +41), 104-NATIVE-OBJ-2 met (llvm-nm/llvm-readobj exit 0; 3 глобальных + 3 локальных .resume/.destroy/.cleanup с релокациями resumers, ровно 9 undefined — malloc/free + 7 adapter_*, все 23 PLT32 на эти символы; внешние adapter не выданы за реализованные), 104-NATIVE-OBJ-3 met (объект сохранён 3624 байта sha256 c1f72e3d…a39d9; три журнала с входным хешем/LLVM 14.0.0/LD_LIBRARY_PATH/точным argv llc и exit 0; побайтовое совпадение, verify 56/56 exit 0); изоляция/совместимость/Git/checkpoint met (367 tracked-путей от task-start в разрешённой области, от HEAD bea13d7e… изменён только status, freeze-пара 0a5f8bcd…89e6fa86 cmp 0 343761/343761, коммита шага 10 до CHECK нет); подтверждённых дефектов нет, исключений не потребовалось (51/56 — дефект верификаторного парсера, не объекта; SIGSEGV — отдельная pre-lowering проба); маршрут CHECK → ACT. Независимость actual-run (записана отдельно literal primary attestation): step10/check-independence-actual-runs-step10.md (sha256 {indep_sha}) — DO {DO_SES} opencode-go/muse-ember-1.1#max (64 records, 0 errors) vs CHECK {CHECK_SES} openai/gpt-6.2-sol#high (7 records, 0 errors), без failover.",
      "check-record")
    text=uniq(text,
      "#### ACT record\n\npending\n\n#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 10 открыт;",
      f"Outcome (шаг 10): ACCEPTED по независимому CHECK (104-NATIVE-OBJ-1..3 met, изоляция/совместимость/Git/checkpoint met; scope — только детерминированный relocatable x86-64 объект из принятого lowered IR и рецепт его воспроизведения). Принятый результат: неизменённый CANDIDATE (obj sha256 {OBJ_SHA}, 3624 bytes; входной post-lowering IR sha256 {IR_SHA}); три эмиссии байт-идентичны, машинный код корутины присутствует, 9 внешних зависимостей записаны как undefined, adapter_* не выданы за реализованные. Evidence: do-report-step10.md; observation-step10.md; check-report-step10-accepted.md (sha256 {verdict_sha}); check-independence-actual-runs-step10.md (sha256 {indep_sha}); логи runs 001–003/verify/probe/compat. Ограничения: линковка с libuv/адаптером и исполнение корутины не выполнялись; фактический resume, оба порядка handoff, замеры/elision/O0-O2, sync baseline #62, полный гейт, остаток #104 и #105 НЕ проверялись и шагом 10 не заявляются; объект игнорируется Git — последующий автокоммит обязан сохранить принятый объект и рецепт, не только status. ACT открыт принятым этой записью; record остаётся OPEN до ретроспективы (пакет: step10/retrospective-step10-ready.md sha256 {retro_sha}); коммита до retrospective closure нет; следующего шага не открыто и не выбрано; внешнего refresh в этом ACT-open диспетче нет.\n\n#### Lessons learned\n\npending: retrospective not yet conducted\n\n#### Revision history\n\nnone\n\n#### Defect history\n\nnone (шаг 10 открыт;",
      "act-record")
    text=uniq(text,
      "- .pdca/issue-104-105/rv1/step10/logs/* → source-bound evidence logs (runs 001–003 PASS, probe pre-lowering llc -11, verify 56/56 + first-failed 51/56, compat/task-start-compat PASS)\n",
      "- .pdca/issue-104-105/rv1/step10/logs/* → source-bound evidence logs (runs 001–003 PASS, probe pre-lowering llc -11, verify 56/56 + first-failed 51/56, compat/task-start-compat PASS)\n"
      "- .pdca/issue-104-105/rv1/step10/{check-receipt-step10-ready.md, build_ready_receipt.py} → ready CHECK receipt после аттестации freeze-пары (sha256 5fee55684d02f2fa9972bd32e79c7b8e51a0e5834c8fb3fca31a5cc988203e35) + сборщик с HOLD-проверками идентичности (packaging only, кандидат без изменений)\n"
      f"- .pdca/issue-104-105/rv1/step10/{{check-report-step10-accepted.md, check-independence-actual-runs-step10.md, retrospective-step10-ready.md, build_retro_packet.py, open_act_status.py}} → припиненные дословно accepted-вердикт ({CHECK_SES}) + отдельная actual-run независимость + retrospective-ready пакет (только §Retrospective) + сборщики (ACT open, продукт без изменений)\n",
      "changed-files")
    lines=text.splitlines(keepends=True)
    hits=[i for i,ln in enumerate(lines) if ln.startswith("Decisions: шаг 1 без overlay")]
    assert len(hits)==1, hits
    lines[hits[0]]=lines[hits[0]].rstrip("\n")+" CHECK затем принял шаг 10 на замороженном кандидате (accepted при N=10/r=1/n=1/3 — 104-NATIVE-OBJ-1..3 met, изоляция/совместимость/Git/checkpoint met, дефектов нет, исключений не потребовалось; независимость actual-run аттестована отдельно: DO "+DO_SES+" muse-ember-1.1#max 64 records vs CHECK "+CHECK_SES+" gpt-6.2-sol#high 7 records, 0 errors, no failover); ACT открыт принятым этой записью, record остаётся OPEN до ретроспективы, коммит — только после retrospective closure и обязан включать принятый объект и воспроизводимый рецепт (не только status), внешнего refresh в этом диспетче нет."+"\n"
    text="".join(lines)
    rows=[
      f"{now} | CHECK | r1 | n=1 | accepted verdict pinned verbatim ({CHECK_SES}; 104-NATIVE-OBJ-1/2/3 met, isolation/compatibility/Git/checkpoint met; no confirmed candidate defects, no exceptions; route CHECK→ACT); actual-run independence pinned separately (DO muse-ember-1.1#max 64 records vs CHECK gpt-6.2-sol#high 7 records, 0 errors, no failover) | step10/check-report-step10-accepted.md (sha256 {verdict_sha}); step10/check-independence-actual-runs-step10.md (sha256 {indep_sha})",
      f"{now} | ACT | r1 | n=1 | ACT opened for Step 10 (accepted outcome recorded; record stays OPEN pending retrospective; Step 10 phase field aligned DO→ACT at the actual transition); retrospective packet ready (only act.md §Retrospective verbatim + exact scope inputs; no candidate check.md/overlay); candidate/counters/history preserved, no product change, no next step opened/chosen, no commit yet (later autocommit must include accepted object + reproducible recipe, not status alone), no external checkpoint refresh this dispatch | step10/retrospective-step10-ready.md (sha256 {retro_sha}); .pdca/status/issue-104-105.md (§Step 10)",
    ]
    if not text.endswith("\n"): text+="\n"
    text+="".join(r+"\n" for r in rows)
    open(STATUS,"w").write(text)
    print(f"open_act written utc={now} status_sha256={sha(STATUS)} verdict={verdict_sha} indep={indep_sha} retro_ready={retro_sha}")
    return 0
if __name__=="__main__": sys.exit(main())
