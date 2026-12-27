#!/usr/bin/env python3
"""Step 38 ACT-open bookkeeping (accepted at n=3/3 after two report-only
corrective rounds; candidate unchanged). Pins accepted CHECK + separate
actual-run independence, aligns Step 38 phase DO->ACT, keeps record OPEN
pending the mandatory retrospective (packet ready), preserves
counters/candidate/history. No Step 39 opening, no commit, no external
refresh here."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step38"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="3d3f70aeffffb5a791ba7bd175c7a718d532781f"
PAIR="0753132c0f151edb3b8a2890097edb11584a74186d9813aa74d55a07ff49c3e5"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
ACC=sha(STEP+"/check-report-step38-accepted.md")
IND=sha(STEP+"/check-independence-actual-runs-step38.md")
RETRO=sha(STEP+"/retrospective-step38-ready.md")
OBS="bc794f6779746c5fed8b38cb7c0cde41fac6a302992b7b367c8bcd14db3c4d18"
DOREP="8241b30abaed6ea58586e2fc15e6ef9dd98da70c2b773ff85962d822c7a8138e"
PKT="f4d63290074a1d2e9316e28d43330d16f64eb7182651b2201d8bb2ee0f476262"
READY="fd915b34725824480ec89475817a98366740d43e2b0b464c5d5e4868db1372f3"
assert SES.startswith("ses_"), SES
assert sha(STATUS)==PAIR, sha(STATUS)
assert sha(STEP+"/observation-step38.md")==OBS
assert sha(STEP+"/do-report-step38.md")==DOREP
assert sha(STEP+"/check-packet-step38-pending-attestation.md")==PKT
assert sha(STEP+"/check-receipt-step38-final-recheck-ready.md")==READY
assert sha(STEP+"/compiler/kolt_cost_native.py")=="7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d"
assert sha(STEP+"/bridge/bridge.c")=="b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490"
assert sha(STEP+"/host/Program.cs")=="00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0"
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:220])
    t=t.replace(old,new,cnt)
rep("n=1/n=2 snapshots preserved); overlay pdca-dotnet)",
    "n=1/n=2 snapshots preserved); CHECK accepted (ses_d4699acb6ffeKV3uBieiqQOv9K at N=38/r=1/n=3/3; 105-AWAIT-COST-1..3 + 105-E3 met; independence attested separately); ACT opened accepted, record OPEN pending retrospective; overlay pdca-dotnet)")
marker="### Step 38\n"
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
CHECK финальный выполнен (ses_d4699acb6ffeKV3uBieiqQOv9K; припинен accepted verdict: .pdca/issue-104-105/rv1/step38/check-report-step38-accepted.md, sha256 {ACC}): вердикт `accepted` при N=38/r=1/n=3/3 — принят только await-cost срез #105, #105 целиком не принят; 105-AWAIT-COST-1 met (оба канонических запуска exit 0 с результатом 42; completed без приостановки, pending с подтверждённым yield/ack и одним прямым CLR → native resume), 105-AWAIT-COST-2 met (по 200/200 успешных операций в каждой из четырёх серий; разница managed-медиан относительно obtain-only баз 0/+248 Б; по 160 запрошенных native байт на await; §3 явно оставляет аллокации отдельных callback’ов неизвестными, а не нулевыми), 105-AWAIT-COST-3 met (на обоих путях создан и освобождён 1 rooted handle, пик 1, после cleanup 0; токен отдельно; ABI-входы native→managed 4/7, managed→native 1/2 на generated-пути и 7/9 в протоколе хоста), 105-E3 met (§9 связывает измерения с осуществимостью обоих путей на стенде и оставшейся работой над жизненным циклом токена, completed-путём и регистрацией продолжения; не выдаётся за доказательство производительности или многократной работы в одном процессе). Оба замечания закрыты (step38-e3-feasibility-and-remaining-work при n=2 recheck; step38-await-cost-2/pending-callback-zero-attribution при финальном recheck); исправленный §3 согласуется с трассой (is_completed до yield, процессный счётчик не выделяет аллокации группы после resume); verifier по сохранённым данным 83/83 PASS; сравнения с baseline не выявили изменений production-кода, штатной сборки или существующих тестов; новых замеров не потребовалось; уверенность высокая только для данного стенда — приёмка не подтверждает скорость, безопасность повторного использования токена или перекрытие с forced GC; маршрут CHECK→ACT. Независимость actual-run (отдельно, literal primary attestation из host DB): step38/check-independence-actual-runs-step38.md (sha256 {IND}) — Executor ses_d46a1dfe8ffeYyEiumVDQtxLoW pdca-executor opencode-go/muse-ember-1.1#max 183 assistant records, 0 errors vs CHECK ses_d4699acb6ffeKV3uBieiqQOv9K pdca-check openai/gpt-6.2-sol#high 26 records (initial + 2 corrective rechecks), 0 errors; no alternate model/variant or failover in either session, independence satisfied on actuals incl. both corrective attempts.

#### ACT record
""")
srep("\n#### ACT record\n\npending\n",
     f"\n#### ACT record\n\nACT открыт принятым CHECK (accepted при N=38/r=1/n=3/3 после двух report-only corrective rounds при неизменных source/IR/raw замерах; оба дефекта отчёта закрыты, блокирующих дефектов кандидата в срезе нет). Record остаётся OPEN pending retrospective; пакет retrospective-step38-ready.md (sha256 {RETRO}) содержит только §Retrospective act.md дословно + exact Step 38 scope inputs (без check.md/overlay). Кандидат/счётчики/история сохранены, замороженный кандидат без изменений, шаг 39 НЕ открыт/выбран, кампания не done, коммит — только после retrospective closure (поздний автокоммит обязан включать observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-completed/fixture-pending/fixture-cancel/host/host-completed/host-cancel/costhost/host-cost-completed/host-cost-pending/inspector источники, canonical/cost-runs/first-failed свидетельства, scripts/logs/reports incl. все CHECK verdicts r1/r2/accepted + independence + transport blocker + retrospective + ready/packet receipts, plan/checkpoint refs, не status в одиночку; временные исполняемые файлы/shared libraries/dotnet caches исключаются), внешнего refresh в этом диспетче нет.\n")
cf_anchor="external-checkpoint copy log)"
assert cf_anchor in sec, "changed-files anchor"
srep(cf_anchor, cf_anchor+f"""
- .pdca/issue-104-105/rv1/step38/{{check-report-step38-accepted.md, check-independence-actual-runs-step38.md, check-receipt-step38-final-recheck-ready.md}} → припиненные accepted вердикт CHECK (ses_d4699acb6ffeKV3uBieiqQOv9K) + отдельная actual-run независимость + final ready receipt после аттестации freeze-пары (bookkeeping, кандидат без изменений)
- .pdca/issue-104-105/rv1/step38/{{retrospective-step38-ready.md, build_retro_packet38.py, open_act_status38.py}} → retrospective-ready пакет (только §Retrospective act.md дословно + scope inputs) + сборщики retro/ACT-open (record OPEN, продукт без изменений)""")
srep("status после копии не изменяется до свежей аттестации.",
     f"status после копии не изменяется до свежей аттестации. Freeze-пара затем ATTESTED primary (sha256 {PAIR} на обеих копиях, cmp exit 0, 1762111/1762111; mtimes 2026-12-28 02:35:30 +0500 / 02:35:30 +0500; log: step38/logs/external-checkpoint-copy-freeze-step38.log); final ready receipt check-receipt-step38-final-recheck-ready.md sha256 {READY} собран packaging-only после аттестации; CHECK (ses_d4699acb6ffeKV3uBieiqQOv9K) принял шаг 38 — 105-AWAIT-COST-1..3 + 105-E3 met на замороженном кандидате при n=3/3 (принята только await-cost срез на принятых completed/pending путях: медианные managed-разницы 0/+248 Б, 160 native Б на await, 1 rooted handle при пике 1, ABI 4/7 native→managed; исправленный §3 не атрибутирует ноль pending callback’ам; скорость, token-reuse безопасность и forced-GC overlap не подтверждены); независимость actual-run аттестована отдельно (check-independence-actual-runs-step38.md sha256 {IND}); ACT открыт принятым этой записью, record остаётся OPEN до ретроспективы, коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 39 не открыт и не выбран.")
t=head_sec+sec
row_check=f"{NOW} | CHECK | r1 | n=3 | accepted verdict pinned (ses_d4699acb6ffeKV3uBieiqQOv9K; step-38 await-cost slice accepted at N=38/r=1/n=3/3 after two report-only corrective rounds — accepted only the cost comparison on the already accepted completed vs pending paths with identical computation/result (managed-median differences 0/+248 B vs obtain-only, 160 requested native B per await, 1 rooted handle peak 1, ABI entries 4/7 native->managed and 1/2 generated-path managed->native plus 7/9 host protocol; corrected §3 does NOT attribute zero allocations to pending callbacks; #105 whole preserved); criteria: 105-AWAIT-COST-1 met (both canonical runs exit 0 result 42; completed without suspension, pending confirmed yield/ack + one direct CLR -> native resume), 105-AWAIT-COST-2 met (200/200 confirmed per series; median differences 0/+248 B, 160 native B per await; §3 leaves individual callback allocations unknown not zero), 105-AWAIT-COST-3 met (1 rooted handle created/released, peak 1, 0 after cleanup; token separate; ABI 4/7 and 1/2+7/9), 105-E3 met (§9 feasibility + remaining token-lifecycle/completed-path/registration work, not a performance or repeated-in-process proof); both prior remarks closed (E3 key at n=2 recheck, attribution key at final recheck, neither a recurrence); corrected §3 agrees with trace (is_completed before yield, process counter does not isolate post-resume group allocations); verifier over saved data 83/83 PASS; baseline comparisons confined to .pdca/; high confidence for this stand only (speed, token-reuse safety, forced-GC overlap not confirmed); route CHECK->ACT; actual-run independence pinned separately (Executor ses_d46a1dfe8ffeYyEiumVDQtxLoW pdca-executor muse-ember-1.1#max 183 records 0 errors vs CHECK ses_d4699acb6ffeKV3uBieiqQOv9K pdca-check gpt-6.2-sol#high 26 records 0 errors, incl. both corrective attempts, no alternate model/variant or failover) | step38/check-report-step38-accepted.md (sha256 {ACC}); step38/check-independence-actual-runs-step38.md (sha256 {IND})\n"
row_act=f"{NOW} | ACT | r1 | n=3 | ACT opened for Step 38 (accepted await-cost scope recorded: 105-AWAIT-COST-1..3 + 105-E3 met at n=3/3 after two report-only corrective rounds, no product-code corrective attempts, source/IR/raw measurements unchanged throughout; frozen candidate unchanged; record stays OPEN pending retrospective; Step 38 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md Retrospective section verbatim + exact Step 38 scope inputs; no check.md/overlay; end marker last line verified); candidate/counters/history preserved, frozen candidate unchanged, no product change, Step 39 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/compiler/bridge/samples/IR/objects/lib, fixture-completed/fixture-pending/fixture-cancel/host/host-completed/host-cancel/costhost/host-cost-completed/host-cost-pending/inspector sources, canonical/cost-runs/first-failed-loop/first-failed evidence, scripts/logs/reports incl. CHECK r1/r2/accepted verdicts + transport blocker + independence + retrospective + ready/packet receipts, plan/checkpoint refs, not status alone; temporary executables/shared libraries/dotnet build caches excluded), no external checkpoint refresh this dispatch | step38/retrospective-step38-ready.md (sha256 {RETRO}); .pdca/status/issue-104-105.md (§Step 38)\n"
assert t.endswith("\n")
t=t+row_check+row_act
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT opened step38 ses={SES} utc={NOW} acc_sha={ACC} ind_sha={IND} retro_sha={RETRO} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
