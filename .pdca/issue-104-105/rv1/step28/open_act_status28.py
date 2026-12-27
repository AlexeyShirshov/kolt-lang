#!/usr/bin/env python3
"""Step 28 ACT-open bookkeeping (accepted at regression recheck n=2/3;
candidate unchanged). Pins accepted CHECK + separate independence,
aligns Step 28 phase DO->ACT, keeps record OPEN pending the mandatory
retrospective (packet ready), preserves counters/defect history/candidate.
No Step 29 opening, no commit, no external refresh in this dispatch."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step28"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="69ac3dd47789e5d2e92dfcd783ee03547cb8465c"
PAIR="27b97b703a38639759ca81fd0afdbc8d9d3718498d4becc3f307bc2a442f7b32"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
ACC=sha(STEP+"/check-report-step28-accepted.md")
IND=sha(STEP+"/check-independence-actual-runs-step28.md")
RETRO=sha(STEP+"/retrospective-step28-ready.md")
OBS="83f59fc41ca4599ad962bd4152f1f9924c002675d68b1baee86720e37f9180b6"
DO="40fd4060b4c10dd421762c77c03ff97a5f46b6c29c44e7710ddf4a616c764a80"
PKT="d3710c5b046b2d25bd9d3805ebae7dc792f598346e9fa4a2d5ab234e47f92781"
assert SES=="ses_d4745dc82ffepUc9HpVyMiTQq8", SES
assert sha(STATUS)==PAIR, sha(STATUS)
assert sha(STEP+"/observation-step28.md")==OBS
assert sha(STEP+"/compiler/kolt_pending_native.py")=="eec333fcf239a250906c2f16b07d4668e9d403669426ed55871b04b45e7f3387"
assert sha(STEP+"/host/Program.cs")=="ee5a54e12394a39807c89b9031fe3da953cb53162e8d06134e8ac7104399d118"
assert sha(STEP+"/check-receipt-step28-regression-recheck-ready.md")=="249ccdcf14d0e76f398553f28985ad09339a57a08c74fb3b50cf0975059b4e3a"
assert sha(STEP+"/check-packet-step28-pending-attestation.md")==PKT
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, old[:220]
    t=t.replace(old,new,cnt)
# 1 Steps index
rep("red exit 1 missing dispatch, green 5x exit 0; candidate unchanged, no builds/reruns); overlay pdca-dotnet)",
    "red exit 1 missing dispatch, green 5x exit 0; candidate unchanged, no builds/reruns); CHECK accepted on regression recheck (ses_d473c3ed5ffed37RVyXbXnDzwj at N=28/r=1/n=2/3; 105-PENDING-1..4 met; defect step28-pending-loop-dispatch-absent fixed by fix 1, not reproduced); ACT opened accepted, record OPEN pending retrospective; overlay pdca-dotnet)")
# 2 Current step tail
rep(f"; Step 28 candidate FROZEN pending attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify 134/124 PASS; compat PASS); corrective freeze at n=2 (fix 1 applied for step28-pending-loop-dispatch-absent))\nNext-step seed:" if False else f"; Step 28 candidate FROZEN pending attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify 134/134 PASS; compat PASS); corrective freeze at n=2 (fix 1 applied for step28-pending-loop-dispatch-absent))\nNext-step seed:",
    f"; Step 28 candidate FROZEN pending attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify 134/134 PASS; compat PASS); corrective freeze at n=2 (fix 1 applied for step28-pending-loop-dispatch-absent); regression round FROZEN (regression-summary PASS); CHECK accepted on regression recheck (ses_d473c3ed5ffed37RVyXbXnDzwj; 105-PENDING-1..4 met; defect not reproduced); ACT opened accepted (record OPEN pending retrospective; Step 28 phase aligned DO->ACT at the actual transition))\nNext-step seed:")
# 3 Checkpoint append
anchor="resume для recheck #2 — свежая primary attestation regression-пары, ready receipt только после неё."
assert t.count(anchor)>=1
t=t.replace(anchor, anchor+f" Regression-пара затем ATTESTED primary (sha256 {PAIR} на обеих копиях, cmp exit 0, 1168394/1168394; mtimes 2026-12-27 23:42:41 +0500 / 23:42:45 +0500; log: logs/external-checkpoint-copy-regression-step28.log); CHECK (ses_d473c3ed5ffed37RVyXbXnDzwj) принял шаг 28 на regression recheck — 105-PENDING-1..4 met на неизменённом кандидате при n=2/3 (дефект step28-pending-loop-dispatch-absent подтверждён на исходном и устранён fix 1; A→B миграция не засчитана); независимость actual-run аттестована отдельно (check-independence-actual-runs-step28.md sha256 {IND}); ACT открыт принятым этой записью, record остаётся OPEN до ретроспективы, коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 29 не открыт и не выбран.",1)
# 4-7 Step 28 section scoped edits
marker="### Step 28\n"
idx=t.find(marker)
assert idx>=0 and t.count(marker)==1
head_sec, sec = t[:idx], t[idx:]
def srep(old,new):
    global sec
    assert sec.count(old)>=1, old[:220]
    sec=sec.replace(old,new,1)
srep("- phase: `DO` · record: `open` · outcome: `pending`",
     "- phase: `ACT` · record: `open` · outcome: `accepted`")
srep("\n#### ACT record\n", f"""
CHECK accepted выполнен (ses_d473c3ed5ffed37RVyXbXnDzwj; припинен дословно accepted verdict: .pdca/issue-104-105/rv1/step28/check-report-step28-accepted.md, sha256 {ACC}): вердикт `accepted` при N=28/r=1/n=2/3 — принят первый реальный pending await с loop dispatch, не #105 целиком; 105-PENDING-1 met (реальный CLR Task pending после регистрации и возврата frames; поток-владелец выполнил три независимые работы с artifact-сверенными результатами после yield и до gate; один и тот же regression-тест без переключения режима отклоняет исходную трассу exit 1 именно за отсутствие dispatch (0 вместо 3) и принимает все пять исправленных exit 0), 105-PENDING-2 met (CLR continuation напрямую вызывает C ABI trampoline тем же токеном; те же frames возобновляются не через очередь цикла; повтор отклонён без нового resume), 105-PENDING-3 met (lowered IR: seed-frame spill/reload; из того же Task извлечено 35; пять прогонов 7→42×3, 0→35, 10→45), 105-PENDING-4 met (корень снят один раз; после trampoline поток-владелец уничтожил обе frames по одному разу, затем токен освобождён; команды/exits/версии/target зафиксированы); дефект step28-pending-loop-dispatch-absent подтверждён на исходном варианте и устранён первым исправлением (fix 1 при n=2), нового дефекта нет; контролы Task-only/completed fast path прошли; миграция A→B, раннее/inline completion, гонки, ошибки, отмена, GC-стресс, измерения и смешанный синхронный прототип не засчитаны; маршрут CHECK→ACT. Независимость actual-run (отдельно, literal primary attestation): step28/check-independence-actual-runs-step28.md (sha256 {IND}) — Executor ses_d4745dc82ffepUc9HpVyMiTQq8 pdca-executor opencode-go/muse-ember-1.1#max 203 assistant records, 0 errors vs CHECK ses_d473c3ed5ffed37RVyXbXnDzwj pdca-check openai/gpt-6.2-sol#high 22 records, 0 errors; no alternate model/variant or failover in either session.

#### ACT record
""")
srep("\n#### ACT record\n\npending\n",
     f"\n#### ACT record\n\nACT открыт принятым CHECK (accepted при N=28/r=1/n=2/3 на regression recheck; corrective attempt n=2, fix 1 применён, дефект не воспроизводится). Record остаётся OPEN pending retrospective; пакет retrospective-step28-ready.md (sha256 {RETRO}) содержит только §Retrospective act.md дословно + exact scope inputs. Кандидат/счётчики/история дефектов сохранены, замороженный кандидат без изменений, шаг 29 НЕ открыт/выбран, кампания не done, коммит — только после retrospective closure (поздний автокоммит обязан включать observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-completed/fixture-pending/host/host-completed/host-pending/inspector источники, red/green+regression свидетельства, scripts/logs/reports incl. все CHECK-вердикты r1/recheck/corrective accepted+independence+retrospective, plan/checkpoint refs, не status в одиночку), внешнего refresh в этом диспетче нет.\n")
cf_anchor="- .pdca/issue-104-105/rv1/step28/{check-report-step28-corrective-recheck.md, regression_loop_dispatch28.py, run_regression_receipt28.py, regression_status28.py}"
assert cf_anchor in sec
i2=sec.index(cf_anchor); j2=sec.index("\n", i2)
add=(f"\n- .pdca/issue-104-105/rv1/step28/{{check-report-step28-accepted.md, check-independence-actual-runs-step28.md}} → припиненные дословно accepted вердикт CHECK (ses_d473c3ed5ffed37RVyXbXnDzwj) + отдельная actual-run независимость (bookkeeping, кандидат без изменений)\n"
     f"- .pdca/issue-104-105/rv1/step28/{{retrospective-step28-ready.md, build_retro_packet28.py, make_retro28.py, open_act_status28.py}} → retrospective-ready пакет (только §Retrospective act.md дословно + scope inputs) + сборщик/открытие ACT (record OPEN, продукт без изменений)")
sec=sec[:j2]+add+sec[j2:]
srep("Corrective freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step28.log; прежний freeze-лог сохранён как step28/logs/external-checkpoint-copy-freeze-step28-r1.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается.",
     f"Corrective freeze-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-freeze-step28.log; прежний freeze-лог сохранён как step28/logs/external-checkpoint-copy-freeze-step28-r1.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready receipt до неё не выпускается. Corrective-пара затем ATTESTED primary (sha256 d9e7d7b519c80b9d1c42ba0ebc79996cbcca96a4c6e62ee13582f23673302fb1, cmp exit 0, 1159798/1159798); regression-пара затем ATTESTED primary (sha256 {PAIR}, cmp exit 0, 1168394/1168394); CHECK accepted при regression recheck (n=2/3), ACT открыт принятым этой записью (record OPEN pending retrospective; phase DO->ACT aligned); коммита до retrospective closure нет (политика: только принятый шаг, автокоммит отдельным ACT-диспетчем после ретроспективы); внешнего refresh в этом диспетче нет; шаг 29 не открыт.")
t=head_sec+sec
row_check=f"{NOW} | CHECK | r1 | n=2 | accepted verdict pinned verbatim (ses_d473c3ed5ffed37RVyXbXnDzwj; step-28 pending-await slice incl. loop dispatch accepted at N=28/r=1/n=2/3 — 105-PENDING-1 met (real pending Task after registration/yield; owner thread processed 3 independent artifact-verified works after yield ACK and before gate; same regression test without mode switching rejects original trace exit 1 for missing dispatch (0 vs 3) and accepts all five corrected traces exit 0), 105-PENDING-2 met (CLR continuation directly calls C ABI trampoline with same token; same frames resume not via loop queue; repeat rejected stage 9), 105-PENDING-3 met (lowered IR ties seed save/restore to same frame; 35 from same Task; five runs 7->42 x3, 0->35, 10->45), 105-PENDING-4 met (root released once; owner thread destroyed both frames once each after trampoline return, then released token; commands/exits/versions/target recorded); defect step28-pending-loop-dispatch-absent confirmed on original and eliminated by first fix, no new defect; Task-only/completed controls pass; A->B migration/early-inline completion/races/failure/cancel/GC-stress/measurements/mixed prototype uncredited; route CHECK->ACT); actual-run independence pinned separately (DO ses_d4745dc82ffepUc9HpVyMiTQq8 muse-ember-1.1#max 203 records 0 errors vs CHECK ses_d473c3ed5ffed37RVyXbXnDzwj gpt-6.2-sol#high 22 records 0 errors, no failover) | step28/check-report-step28-accepted.md (sha256 {ACC}); step28/check-independence-actual-runs-step28.md (sha256 {IND})\n"
row_act=f"{NOW} | ACT | r1 | n=2 | ACT opened for Step 28 (accepted pending-await+loop-dispatch scope recorded: 105-PENDING-1..4 met incl. corrective fix 1 at n=2 and regression receipt; record stays OPEN pending retrospective; Step 28 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md Retrospective section verbatim + exact scope inputs; no candidate-check contract/overlay; end marker last line verified); candidate/counters/defect history preserved, frozen candidate unchanged, no product change, Step 29 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-completed/fixture-pending/host/host-completed/host-pending/inspector sources, red/green+regression evidence, scripts/logs/reports incl. all CHECK verdicts r1/recheck/corrective/accepted+independence+retrospective, plan/checkpoint refs, not status alone), no external checkpoint refresh this dispatch | step28/retrospective-step28-ready.md (sha256 {RETRO}); .pdca/status/issue-104-105.md (§Step 28)\n"
assert t.endswith("\n")
t=t+row_check+row_act
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT opened step28 ses={SES} utc={NOW} acc_sha={ACC} ind_sha={IND} retro_sha={RETRO} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
