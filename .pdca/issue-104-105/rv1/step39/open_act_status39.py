#!/usr/bin/env python3
import datetime, hashlib, os, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step39"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="d6c0b47909e047f61903e8e554a44ae569c56eae"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
ACC=sha(STEP+"/check-report-step39-accepted.md"); IND=sha(STEP+"/check-independence-actual-runs-step39.md"); PKT=sha(STEP+"/retrospective-step39-ready.md")
assert ACC=="8f9d6d454384467c6e4181a76f7b4ddfbefa4488a8c9b15a45c47dacf0e15124", ACC
assert PKT=="802810b376be216c424ae081e0aeb2c89c24d72aaa57c2c95a199b00d35e4ba8", PKT
pre=sha(STATUS)
assert pre=="0a9bf1a2f6c9f91e1cd4d652f2d0a1e1f2dc35f2ae4b49d37a110c8eac202246", pre
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
i=t.index("\n### Step 39\n"); j=t.index("\n#### Changed files", i)
seg=t[i:j]
old_phase="- phase: `DO` · record: `open` · outcome: `pending`"
assert seg.count(old_phase)==1
seg=seg.replace(old_phase, "- phase: `ACT` · record: `open` · outcome: `accepted`",1)
anchor_act="\n#### ACT record\n"
assert seg.count(anchor_act)==1
accepted_text=("\nCHECK финальный выполнен (ses_d4681baf1ffeGIixtb8FD6g7nT; припинен accepted verdict: .pdca/issue-104-105/rv1/step39/check-report-step39-accepted.md, sha256 "+ACC+"): вердикт `accepted` при N=39/r=1/n=3/3 — принят только repeat-cycles срез #105, #105 целиком не принят; 105-REPEAT-1 met (200+140 циклов в одном процессе на серию, один прямой resume той же frame после подтверждённого yield, проверенный результат на цикл), 105-REPEAT-2 met (340/340 cleanup frame/rooted/token до следующего цикла, live/active к нулю, удержанное ограничено 8 слотами), 105-REPEAT-3 met (stale handle после естественного reuse слота: query отказ -1 без раскрытия текущего поколения 9, resume/ack/release/close без изменения состояния, живая операция завершается штатно во всех шести targeted-процессах); дефект 105-repeat3-stale-token-alias-on-natural-reuse закрыт в проверенном последовательном сценарии (fix 1 n=2 закрыл state-changing интерференцию, fix 2 n=3 закрыл read/query раскрытие); verifier 173/173; сравнения с baseline без изменений production/штатной сборки/существующих тестов; уверенность только для данного стенда — конкурентный ABA, forced GC и смешанный прототип не подтверждаются; маршрут CHECK→ACT. Независимость actual-run (отдельно, literal primary attestation из host DB): step39/check-independence-actual-runs-step39.md (sha256 "+IND+").\n")
seg=seg.replace(anchor_act, accepted_text+anchor_act,1)
old_act="\n#### ACT record\n\npending\n"
assert seg.count(old_act)==1
seg=seg.replace(old_act, "\n#### ACT record\n\nACT открыт принятым вердиктом этой записью, record остаётся OPEN до ретроспективы; коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 40 не открыт.\n",1)
t=t[:i]+seg+t[j:]
row=f"{NOW} | ACT | r1 | n=3 | ACT opened for Step 39 (accepted repeat-cycles scope recorded: 105-REPEAT-1..3 met at n=3/3 on final recheck, defect key 105-repeat3-stale-token-alias-on-natural-reuse closed in the sequential scenario after fix 1 (n=2, state-changing) and fix 2 (n=3, read/query); frozen candidate unchanged; record stays OPEN pending retrospective; Step 39 phase field aligned DO->ACT at the actual transition); retrospective packet ready (only act.md Retrospective section verbatim + exact Step 39 scope inputs; no check.md/overlay; end marker last line verified); candidate/counters/history preserved, frozen candidate unchanged, no product change, Step 40 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/compiler/bridge/hosts/fixtures/inspector/repeat+round1+round1-n2+round1-n3 evidence/scripts/logs/reports incl. accepted verdict+independence+retrospective+ready/packet receipts, plan/checkpoint refs, not status alone; temporary executables/shared libraries/dotnet build caches excluded), no external checkpoint refresh this dispatch | step39/retrospective-step39-ready.md (sha256 {PKT}); step39/check-report-step39-accepted.md (sha256 {ACC}); step39/check-independence-actual-runs-step39.md (sha256 {IND}); .pdca/status/issue-104-105.md (§Step 39)\n"
assert t.endswith("\n")
t=t+row
open(STATUS,"w",encoding="utf-8").write(t)
print(f"ACT opened step39 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} pkt={PKT} acc={ACC} ind={IND}")
