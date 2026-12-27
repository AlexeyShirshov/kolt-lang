#!/usr/bin/env python3
"""Step 25 ACT-open bookkeeping (accepted on recheck; candidate unchanged).

Pins accepted CHECK + separate independence, aligns Step 25 phase
DO->ACT at the actual transition, keeps record OPEN pending the
mandatory retrospective (packet ready), preserves counters/defect
history/candidate. No Step 26 opening, no commit, no external refresh
in this dispatch."""
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step25"
SES=os.environ.get("OPENCODE_SESSION_ID","ses_d477e6318ffegcJ4HxBXmAsPqQ")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="b013c37a8661c2b0eda5a68e78336282531a1d40"
PAIR="e0ed1a85a6dc1d245c85464cee1a53d39ad1d4781fcc55663a0daea4266f2917"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
ACC=sha(STEP+"/check-report-step25-accepted.md")
IND=sha(STEP+"/check-independence-actual-runs-step25.md")
RETRO=sha(STEP+"/retrospective-step25-ready.md")
EV="6c7dfc320f594e14f9447681ca64b55f0ebc50acfec7a5b359b4dd69c13cd604"
CHK1="f456714d7d6309bf92f533441ecd3ae3c8d8491ba56789f48f89148cbe3d7b51"
assert SES=="ses_d477e6318ffegcJ4HxBXmAsPqQ", SES
assert sha(STATUS)==PAIR, sha(STATUS)
assert sha(STEP+"/observation-step25.md")=="9b0a40c0586ed5d1f9cae090c7a41810b27c04f3c494b63591c75dc4a8ec0a26"
assert sha(STEP+"/compiler/kolt_native.py")=="55ad73d427edc3184211add7496dc5012afb68e660cf7ca1a0c7f4bef74106da"
assert sha(STEP+"/check-report-step25-r1.md")==CHK1
assert sha(STEP+"/step25-body-only-same-path-round1.md")==EV
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=1, old[:220]
    t=t.replace(old,new,cnt)
# 1 Steps index step25 evidence segment tail
rep(f"evidence round1 FROZEN pending primary attestation (step25-body-only-same-path-round1.md sha256 {EV}; check-report-step25-r1.md sha256 {CHK1}); overlay pdca-coder)",
    f"evidence round1 FROZEN pending primary attestation (step25-body-only-same-path-round1.md sha256 {EV}; check-report-step25-r1.md sha256 {CHK1}); CHECK accepted on recheck (ses_d477a064dffedrK3qbAR6ODGyK at N=25/r=1/n=1/3; 105-SRC-NATIVE-1..3 met on unchanged candidate; first CHECK not accepted evidence-only, round 1 same-path proof closed the sole gap); ACT opened accepted, record OPEN pending retrospective; overlay pdca-coder)")
# 2 Current step tail
rep(f"; evidence round1 FROZEN pending attestation (evidence sha256 {EV[:8]}…{EV[-8:]}))\nNext-step seed:",
    f"; evidence round1 FROZEN pending attestation (evidence sha256 {EV[:8]}…{EV[-8:]}); CHECK accepted on recheck (ses_d477a064dffedrK3qbAR6ODGyK; 105-SRC-NATIVE-1..3 met; r1 finding closed, no product defect); ACT opened accepted (record OPEN pending retrospective; Step 25 phase aligned DO->ACT at the actual transition))\nNext-step seed:")
# 3 Checkpoint anchor (round1 freeze sentence tail)
anchor="round1-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-round1-step25.log; аттестация пары PENDING primary, до неё reliance нет и ready recheck receipt не выпускается; status после копии не изменяется до свежей аттестации."
assert t.count(anchor)>=1
t=t.replace(anchor, anchor+f" Round1-пара затем ATTESTED primary (sha256 {PAIR} на обеих копиях, cmp exit 0, 984479/984479; mtimes 2026-12-27 22:25:16 +0500 / 22:25:18 +0500; log: logs/external-checkpoint-copy-round1-step25.log); recheck CHECK (ses_d477a064dffedrK3qbAR6ODGyK) принял шаг 25 — 105-SRC-NATIVE-1..3 met на неизменённом кандидате (round1 same-path закрыл единственный пробел r1); независимость actual-run аттестована отдельно (check-independence-actual-runs-step25.md sha256 {IND}); ACT открыт принятым этой записью, record остаётся OPEN до ретроспективы, коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 26 не открыт и не выбран.",1)
# 4-7 Step 25 section scoped edits
marker="### Step 25\n"
idx=t.find(marker)
assert idx>=0 and t.count(marker)==1
head_sec, sec = t[:idx], t[idx:]
def srep(old,new):
    global sec
    assert sec.count(old)>=1, old[:220]
    sec=sec.replace(old,new,1)
# 4 phase alignment
srep("- phase: `DO` · record: `open` · outcome: `pending`",
     "- phase: `ACT` · record: `open` · outcome: `accepted`")
# 5 CHECK record: append accepted paragraph before ACT record heading
srep("\n#### ACT record\n", f"""
CHECK accepted on recheck выполнен (ses_d477a064dffedrK3qbAR6ODGyK; припинен дословно accepted verdict: .pdca/issue-104-105/rv1/step25/check-report-step25-accepted.md, sha256 {ACC}): вердикт `accepted` при N=25/r=1/n=1/3 — принят только синхронный срез шага 25, не #105 целиком; 105-SRC-NATIVE-1 met (компиляция .kolt, opt -passes=verify, llc -O0, gcc-линковка exit 0; все 13 нативных запусков exit 0 совпали с независимым вычислением), 105-SRC-NATIVE-2 met (round1 same-path: пути входа/выхода, команды, сигнатура, C-хост и аргументы (7, 5) одинаковы; замена только тела изменила операции IR mul3/sub7→mul5/add11 и результат свежей сборки 19→51; все 12 команд exit 0 — имя/путь файла различие не объясняют), 105-SRC-NATIVE-3 met (поднабор/ограничения/рецепт для LLVM 14.0.0 и x86_64-pc-linux-gnu; пять неподдерживаемых входов exit 1 unsupported без .ll); находка r1 закрыта, дефект реализации не подтверждён, журналы совместимости без production/штатных/тестовых изменений; уверенность высокая в пределах проверяемого среза, переполнение не проверялось, Task/await, CLR interop, suspension и межпоточное возобновление остаются открытыми требованиями #105; маршрут CHECK→ACT. Независимость actual-run (отдельно, literal primary attestation): step25/check-independence-actual-runs-step25.md (sha256 {IND}) — DO ses_d477e6318ffegcJ4HxBXmAsPqQ pdca-executor opencode-go/muse-ember-1.1#max 76 assistant records vs CHECK ses_d477a064dffedrK3qbAR6ODGyK pdca-check openai/gpt-6.2-sol#high 12 assistant records (initial check + evidence recheck); 0 errors в обеих сессиях, no alternate model/variant or failover.

#### ACT record
""")
# 6 ACT record pending -> ACT-open text (first occurrence in section)
srep("\n#### ACT record\n\npending\n",
     f"\n#### ACT record\n\nACT открыт принятым CHECK (accepted при N=25/r=1/n=1/3, recheck; первый CHECK r1 not accepted evidence-only, раунд 1 закрыл пробел на неизменённом кандидате, попытка не потрачена). Record остаётся OPEN pending retrospective; пакет retrospective-step25-ready.md (sha256 {RETRO}) содержит только §Retrospective act.md дословно + exact scope inputs. Кандидат/счётчики/история дефектов сохранены, замороженный кандидат без изменений, шаг 26 НЕ открыт/выбран, кампания не done, коммит — только после retrospective closure (поздний автокоммит обязан включать observation/do-report/compiler/samples/IR/objects/hosts, round1 evidence+logs, scripts/logs/reports incl. verdicts r1+accepted+independence+retrospective, plan/checkpoint refs, не status в одиночку), внешнего refresh в этом диспетче нет.\n")
# 7 Changed files append
cf_anchor="- .pdca/issue-104-105/rv1/step25/logs/{round1-bodyonly-*.log, round1-artifact-manifest.log} → свидетельства раунда 1 (12 прогонов argv/exits/raw outputs)"
assert cf_anchor in sec
srep(cf_anchor, cf_anchor+f"""
- .pdca/issue-104-105/rv1/step25/{{check-report-step25-accepted.md, check-independence-actual-runs-step25.md}} → припиненные дословно accepted вердикт recheck CHECK (ses_d477a064dffedrK3qbAR6ODGyK) + отдельная actual-run независимость (bookkeeping, кандидат без изменений)
- .pdca/issue-104-105/rv1/step25/{{retrospective-step25-ready.md, build_retro_packet25.py, open_act_status25.py}} → retrospective-ready пакет (только §Retrospective act.md дословно + scope inputs) + сборщик/открытие ACT (record OPEN, продукт без изменений)""")
# 8 Git state append within Step 25
srep("round1-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-round1-step25.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready recheck receipt до неё не выпускается.",
     "round1-копия этого status в designated external path выполняется после этой финальной записи (лог: logs/external-checkpoint-copy-round1-step25.log); аттестация пары PENDING primary, status после копии не изменяется до свежей аттестации, ready recheck receipt до неё не выпускается. Round1-пара затем ATTESTED primary (sha256 e0ed1a85…daea4266f2917, cmp exit 0, 984479/984479); CHECK accepted on recheck, ACT открыт принятым этой записью (record OPEN pending retrospective; phase DO->ACT aligned); коммита до retrospective closure нет (политика: только принятый шаг, автокоммит отдельным ACT-диспетчем после ретроспективы); внешнего refresh в этом диспетче нет; шаг 26 не открыт.")
t=head_sec+sec
# 9 Progress rows
row_check=f"{NOW} | CHECK | r1 | n=1 | accepted verdict pinned verbatim on recheck (ses_d477a064dffedrK3qbAR6ODGyK; synchronous slice only accepted at N=25/r=1/n=1/3 — 105-SRC-NATIVE-1 met (13 native runs, independent recomputation), 105-SRC-NATIVE-2 met (same-path round1: identical input/output paths, commands, signature, C host and (7, 5); body-only edit changed IR mul3/sub7->mul5/add11 and fresh native 19->51, 12/12 exit 0), 105-SRC-NATIVE-3 met (subset/recipe LLVM 14.0.0 x86_64-pc-linux-gnu, 5 refusals exit1 unsupported no .ll); r1 finding closed, no product defect confirmed, compat logs show no production/normal-build/existing-test changes; overflow not checked, Task/await/CLR/suspension/cross-thread remain open #105 requirements; route CHECK->ACT); actual-run independence pinned separately (DO muse-ember-1.1#max 76 records vs CHECK gpt-6.2-sol#high 12 records, 0 errors, no failover) | step25/check-report-step25-accepted.md (sha256 {ACC}); step25/check-independence-actual-runs-step25.md (sha256 {IND})\n"
row_act=f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 25 (accepted synchronous-slice scope recorded: 105-SRC-NATIVE-1..3 met; record stays OPEN pending retrospective; Step 25 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md Retrospective section verbatim + exact scope inputs; no candidate-check contract/overlay; end marker last line verified); candidate/counters/defect history preserved, frozen candidate unchanged, no product change, Step 26 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/compiler/samples/IR/objects/hosts, round1 evidence, scripts/logs/reports incl. verdicts r1+accepted+independence+retrospective, plan/checkpoint refs, not status alone), no external checkpoint refresh this dispatch | step25/retrospective-step25-ready.md (sha256 {RETRO}); .pdca/status/issue-104-105.md (§Step 25)\n"
assert t.endswith("\n")
t=t+row_check+row_act
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT opened step25 ses={SES} utc={NOW} acc_sha={ACC} ind_sha={IND} retro_sha={RETRO} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)}")
