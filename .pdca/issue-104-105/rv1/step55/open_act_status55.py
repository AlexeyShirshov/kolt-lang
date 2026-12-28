#!/usr/bin/env python3
"""Step 55 sole writer ACT opening: pin accepted recheck verdict + independence,
align Step 55 phase DO->ACT, record stays OPEN pending retrospective."""
import datetime, hashlib, os, subprocess
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS = WT + "/.pdca/status/issue-104-105.md"
STEP = WT + "/.pdca/issue-104-105/rv1/step55"
SES = os.environ.get("OPENCODE_SESSION_ID", "")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD = "340ee364e5071c4224edfe8a66e776a3b8b6746d"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
ACC = sha(STEP + "/check-report-step55-accepted.md"); IND = sha(STEP + "/check-independence-actual-runs-step55.md"); PKT = sha(STEP + "/retrospective-step55-ready.md")
R1 = sha(STEP + "/check-report-step55-r1.md")
pre = sha(STATUS)
assert pre == "a140b794e4d7c69f690d3c073c996ca936442dfe116deebc14fa0f0bf0d0fecb", pre
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=WT, capture_output=True, text=True).stdout.strip()
top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=WT, capture_output=True, text=True).stdout.strip()
br = subprocess.run(["git", "branch", "--show-current"], cwd=WT, capture_output=True, text=True).stdout.strip()
assert head == HEAD and top == WT and br == "experiment/104-105-native-async", (head, top, br)
assert open(STEP + "/retrospective-step55-ready.md", encoding="utf-8").read().splitlines()[-1] == "<!-- end CHECK handoff -->"
t = open(STATUS, encoding="utf-8").read()
i = t.index("\n### Step 55\n"); j = t.index("\n#### Changed files", i)
seg = t[i:j]
old_phase = "- phase: `DO` · record: `open` · outcome: `pending`"
assert seg.count(old_phase) == 1, seg.count(old_phase)
seg = seg.replace(old_phase, "- phase: `ACT` · record: `open` · outcome: `accepted`", 1)
anchor_act = "\n#### ACT record\n"
assert seg.count(anchor_act) == 1
accepted_text = ("\nCHECK финальный (recheck) выполнен ses_d458401ccffeaOyNce8STRQeGC; припинен accepted verdict: .pdca/issue-104-105/rv1/step55/check-report-step55-accepted.md, sha256 " + ACC + "): вердикт `accepted` при N=55/r=1/n=1/3 — принят двухканальный async outcome-протокол: входы ack/resume присваивают outcome/payload раздельно на каждом пути (0 success / 1 deferred / 2 retired, dummy payload 0 вне success), потребитель классифицирует только по outcome; оба sentinel доставлены как успешные payload outcome=0 на нативной границе после одного прямого resume той же frame (seed+gate: -2147483640 + -7 и -2147483648 + 0), ack до gate даёт deferred без resume/терминального результата, после однократного cleanup пробы opaque handle дают retired refusal через проверку поколения до доступа к состоянию со счётчиками без изменений, before/inline порядки сохранены на новом ABI (gate до ack и gate внутри регистрации каждый раз deferred trampoline без resume, затем один ack claim/resume payload 42 outcome=0, cleanup ровно один раз; unchanged библиотека sha совпал до/после); verify55 141/141 и verify_round1 54/54 exit 0; лист 17 PLAN preservation закрыт recheck; backward-compatible подтверждено сравнениями с HEAD и стартовой a35bd10c… (изменения только .pdca/); подтверждённых дефектов кандидата нет; высокая уверенность для проверенных сценариев; extreme в before/inline, concurrent ABA, forced GC и containment других исключений не доказаны; #105 остаётся открытым; маршрут CHECK→ACT; локальный автокоммит после retrospective closure, без публикации. Первый CHECK (`not accepted`, evidence-only пробел before/inline): check-report-step55-r1.md sha256 " + R1 + ". Независимость actual-run (отдельно, literal primary attestation из host DB read-only): step55/check-independence-actual-runs-step55.md (sha256 " + IND + "; DO ses_d45898d3effe9Bap7it3sXWw2z opencode-go/muse-ember-1.1#max 125 записей 0 ошибок, CHECK ses_d458401ccffeaOyNce8STRQeGC openai/gpt-6.2-sol#high 24 записи 0 ошибок — разные модели на фактических прогонах).\n")
seg = seg.replace(anchor_act, accepted_text + anchor_act, 1)
old_act = "\n#### ACT record\n\npending\n"
assert seg.count(old_act) == 1, seg.count(old_act)
seg = seg.replace(old_act, "\n#### ACT record\n\nACT открыт принятым вердиктом этой записью, record остаётся OPEN до ретроспективы; коммит — только после retrospective closure, внешнего refresh в этом диспетче нет, шаг 56 не открыт.\n", 1)
t = t[:i] + seg + t[j:]
row = f"{NOW} | ACT | r1 | n=1 | ACT opened for Step 55 (accepted async outcome scope recorded: 105-ASYNC-OUTCOME-1..3 + PLAN:17 preservation met on recheck at n=1/3 — two-channel ack/resume ABI assigns outcome separate from Int payload on every path (0 success / 1 deferred / 2 retired, dummy payload 0 off success), host classifies only by outcome, no sentinel literals in claim/entry IR; original after runs delivered -2147483647 (seed -2147483640 + gate -7) and -2147483648 (seed -2147483648 + gate 0) as successful trampoline payloads outcome=0 after confirmed yield and exactly one direct CLR continuation -> native trampoline resume of the same frame with saved seed; deferred ack before gate neither resumed nor terminated; post-cleanup opaque-handle probes gave retired refusal via generation resolution before state access with counters unchanged and exactly-once cleanup; first CHECK not accepted evidence-only (before/inline not covered on new ABI, no candidate defect) closed by evidence round 1 on the unchanged library (hash matched before/after): before (publication before ack) and inline (gate inside registration) each deferred via trampoline stage=4 outcome=1 dummy without resume, then ack claimed exactly once origin=2 returning 42 outcome=0, cleanup exactly once; fast/fault/cancel/obtain and direct resume without libuv wakeup/waiting/polling/Kolt scheduler preserved from round 0; verify55 141/141 PASS, verify_round1 54/54 PASS, compat vs HEAD and task-start a35bd10c… exit 0 confined to .pdca/; DO claim-order wording corrected (claim -> extraction -> publication, original in n1-snapshots/); extreme values in before/inline, migration in new scenarios, concurrent ABA, forced-GC cleanup and containment of other exceptions remain uncredited/open, task-start make verify-frontend (32 passed) is not a full gate, #105 remains open); frozen candidate unchanged; record stays OPEN pending retrospective; Step 55 phase field aligned DO->ACT at the actual transition; retrospective packet ready (only act.md Retrospective section verbatim + exact Step 55 scope inputs incl. prior CHECK r1 and round-1 evidence; no check contract/overlay; end marker last line verified); candidate/counters/history preserved, frozen candidate unchanged, no product change, Step 56 NOT opened/chosen, campaign not marked done, no commit yet (later autocommit after retrospective closure must include observation/do-report/sources (compiler, samples incl. probes, bridge, host, inspector, fixtures)/scripts/logs incl. round-1 harness/logs and first-failed logs, pending packets + ready receipts + make_ready scripts, CHECK r1 + accepted reports, independence pinned (retrospective verdict pinned at closure), retrospective-ready packet and its builder, plan/checkpoint refs, n1 snapshots, not status alone; temporary executables/shared libraries/dotnet build caches/obj/bin/out trees/build artifacts handling per prior step practice to be decided at closure manifest), no external checkpoint refresh this dispatch | step55/retrospective-step55-ready.md (sha256 {PKT}); step55/check-report-step55-accepted.md (sha256 {ACC}); step55/check-report-step55-r1.md (sha256 {R1}); step55/check-independence-actual-runs-step55.md (sha256 {IND}); .pdca/status/issue-104-105.md (§Step 55)\n"
assert t.endswith("\n")
t = t + row
open(STATUS, "w", encoding="utf-8").write(t)
print(f"ACT opened step55 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} pkt={PKT} acc={ACC} ind={IND}")
