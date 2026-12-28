#!/usr/bin/env python3
"""Step 60 sole writer ACT opening: pin accepted verdict + actual-run
independence attestation, align Step 60 phase DO->ACT, record stays OPEN
pending retrospective. No external checkpoint refresh in this dispatch;
no next-step opening; no commit."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step60"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="4d27e92b15f1a932bd9c0fc2305a406193eaf0d5"
def sha(p):
    return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
ACC=sha(STEP+"/check-report-step60-accepted.md"); IND=sha(STEP+"/check-independence-actual-runs-step60.md"); RETRO=sha(STEP+"/retrospective-step60-ready.md"); READY=sha(STEP+"/check-receipt-step60-ready.md")
pre=sha(STATUS)
assert pre=="6ebfcfb8b3f0fee5cc30e93550ff1619fa4438b8ca5447dcdacf88c8adcc3c9b", pre
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
top=subprocess.run(["git","rev-parse","--show-toplevel"],cwd=WT,capture_output=True,text=True).stdout.strip()
br=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD and top==WT and br=="experiment/104-105-native-async", (head,top,br)
assert open(STEP+"/retrospective-step60-ready.md",encoding="utf-8").read().splitlines()[-1]=="<!-- end CHECK handoff -->"
t=open(STATUS,encoding="utf-8").read()
i=t.index("\n### Step 60\n"); j=t.index("\n#### Changed files", i)
seg=t[i:j]
old_phase="- phase: `DO` · record: `open` · outcome: `pending`"
assert seg.count(old_phase)==1, seg.count(old_phase)
seg=seg.replace(old_phase,"- phase: `ACT` · record: `open` · outcome: `accepted`",1)
old_check="not run: DO not finished (candidate freeze pending)"
assert seg.count(old_check)==1, seg.count(old_check)
accepted_text=("CHECK выполнен (ses_d4530b5c1ffezibmSV3bGx9SuH; припинен дословно: .pdca/issue-104-105/rv1/step60/check-report-step60-accepted.md (sha256 "+ACC+"): вердикт `accepted` при N=60/r=1/n=1/3 на замороженном кандидате из check-receipt-step60-ready.md sha256 "+READY+" bound to attested freeze pair 6ebfcfb8…adcc3c9b — критерии 105-GC-TEARDOWN-WINS-1 met (Gen2 0→1 внутри overlap после close-win seq=1, пока ни одна попытка не вернулась, оба seed exit 0), -2 met (OPEN→TEARDOWN_CLOSED seq=1 раньше фактического trampoline/refusal seq=2 stage12 INT_MIN; claim=0 resume_count=0, нет извлечения результата и повторного destroy, единственный исход none_closed; IR/bridge подтверждают отказ до разыменования, а не просто отсутствие падения), -3 met (снапшоты до/после GC фиксируют живые frame и rooted handle; затем A уничтожил child/parent по разу и освободил token/handle по разу, повторные проверки no-op; отказ через отдельную TEARDOWN_CLOSED запись после освобождения token/frame; trampoline return, teardown join и liveRoots=0 до выхода); блокирующих дефектов нет; verify 352/352 (первый проход 351/352 только из-за отсутствия снимка собственного первого прохода, кандидат не менялся); совместимость PASS backward-compatible, прямой CLR→native resume контролей сохранён (42/35); вывод ограничен teardown-wins порядком под forced GC, #105 остаётся открытым; маршрут CHECK→ACT с зафиксированной приёмкой, затем предусмотренный PLAN локальный автокоммит без push/PR/публикации. Независимость actual-run (отдельно, literal primary attestation из host DB read-only): step60/check-independence-actual-runs-step60.md (sha256 "+IND+"; Executor ses_d45372638ffeua5EXxavpFSQyJ pdca-executor opencode-go/muse-ember-1.1#max 79 записей 0 ошибок, CHECK ses_d4530b5c1ffezibmSV3bGx9SuH pdca-check openai/gpt-6.2-sol#high 8 записей 0 ошибок; разные модели на фактических прогонах). счётчики N=60/r=1/n=1/3 неизменны")
seg=seg.replace(old_check,accepted_text,1)
old_act="\n#### ACT record\n\npending\n"
assert seg.count(old_act)==1, seg.count(old_act)
seg=seg.replace(old_act,"\n#### ACT record\n\nACT открыт принятым вердиктом этой записью, record остаётся OPEN до ретроспективы; ready retrospective packet: .pdca/issue-104-105/rv1/step60/retrospective-step60-ready.md (sha256 "+RETRO+"); коммит — только после retrospective closure, внешнего refresh и открытия следующего шага в этом диспетче нет.\n",1)
t=t[:i]+seg+t[j:]
row=f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 60 (accepted teardown-wins scope recorded at n=1/3: 105-GC-TEARDOWN-WINS-1..3 met on the frozen candidate bound to attested freeze pair 6ebfcfb8…adcc3c9b — both gc-own-teardown runs exit 0: after the proven yield the registered CLR continuation of the same Task and teardown of the same token/frame entered the protocol on different OS threads; teardown won OPEN->TEARDOWN_CLOSED seq=1 while the callback was entered/held before the trampoline (callbackEnteredSignaled=True, claim never granted); loop-owner A then completed exactly one forced blocking compacting gen2 GC strictly inside the overlap (CollectionCount(2) 0->1 both seeds, retention snapshots identical with ownershipState=2, teardownReturned=0, continuationAfter=0) before any destroy and before callback delivery; A destroyed/released each resource exactly once (per-resource last uses are the GC retention snapshots; after token release only pointer-value bridge queries remain and the CLOSED control record persists separately from the freed token/frames); the delivered callback observed gcCompleted=1 (OWN_CALLBACK_GC_OBSERVED) and was refused by the gate before closed-state access (seq=2 stage12 INT_MIN, no resume/extraction/second outcome, single closure outcome none_closed); both attempts ended and joined before exit (liveRoots=0); verify60 352/352 PASS, compat confined to .pdca/ (first verifier pass 351/352 solely its own preservation check, snapshot preserved, candidate unchanged); conclusion limited to the teardown-wins ordering under forced GC complementing Step 59 — arbitrary GC orderings, concurrent ABA, general registry thread-safety, migration, static ownership and #105 whole not checked/open); route CHECK->ACT: record acceptance, then PLAN-prescribed local autocommit after retrospective closure; actual-run independence pinned separately (DO ses_d45372638ffeua5EXxavpFSQyJ muse-ember-1.1#max 79 records vs CHECK ses_d4530b5c1ffezibmSV3bGx9SuH gpt-6.2-sol#high 8 records, live host DB read-only, 0 errors); frozen candidate unchanged; record stays OPEN pending retrospective; Step 60 phase field aligned DO->ACT at the actual transition; retrospective-ready packet prepared (only act.md Retrospective section verbatim + exact Step 60 scope inputs incl. the pinned accepted verdict and independence attestation; no check contract/overlay; end marker last line verified); candidate/counters/history preserved, no product change, Step 61 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report, corrected sources (compiler/bridge/samples/fixtures/hosts/inspector), scaffold+adapt+open+freeze+copy+run_runner+make_ready scripts, canonical build artifacts (migrationawait ll/lowered/o, libownawait.so, capability, descriptors), logs incl. first-failed, pending packet + ready receipt + their builders, accepted CHECK report and independence pinned, retrospective verdict pinned at closure, retrospective-ready packet and its builder, plan/checkpoint refs, not status alone), no external checkpoint refresh this dispatch | step60/retrospective-step60-ready.md (sha256 {RETRO}); step60/check-report-step60-accepted.md (sha256 {ACC}); step60/check-independence-actual-runs-step60.md (sha256 {IND}); .pdca/status/issue-104-105.md (§Step 60)\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT opened step60 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} retro={RETRO} acc={ACC} ind={IND}")
