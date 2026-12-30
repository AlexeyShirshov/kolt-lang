#!/usr/bin/env python3
import datetime, hashlib, os, re, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step39"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="d6c0b47909e047f61903e8e554a44ae569c56eae"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
OBS=sha(STEP+"/observation-step39.md"); DO=sha(STEP+"/do-report-step39.md")
VER=sha(STEP+"/logs/verify-step39.log"); SUM3=sha(STEP+"/logs/round1-n3/round1-n3-summary.log")
vm=re.search(r"RESULT (?:PASS|FAIL) ((\d+)/(\d+))", open(STEP+"/logs/verify-step39.log",encoding="utf-8").read())
assert vm; VCOUNT=vm.group(1); assert VCOUNT=="173/173", VCOUNT
BRIDGE=sha(STEP+"/bridge/bridge.c"); LIB=sha(STEP+"/build/librepeat.so"); COMPILER=sha(STEP+"/compiler/kolt_repeat_native.py")
assert BRIDGE=="b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383", BRIDGE
assert LIB=="b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987", LIB
assert COMPILER=="a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504", COMPILER
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
pre=sha(STATUS)
assert pre=="75f3bd90f017e80b31430b8715264fc0fa55f0900e5e000031c7d4f54fed54e4", pre
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
rep("corrective candidate FROZEN pending recheck attestation (observation-step39.md sha256 04f10dff75a3ed839bbd71de8c5a168bcda15fc32f93a17079a1808a7816522e; do-report-step39.md sha256 e4f5554d724591268b873a9c45af89fb6b92deb3f7ec35e86910d9b6b17ede16; check-packet-step39-pending-attestation-n2.md sha256 0195840cae10d77a2c0e810454ebd65e9b008a98c2b6a6c69ed7819477b9866d, PENDING attestation, not a ready receipt; verify 157/157 PASS, compat PASS, sequential 200+140 and round1-n2 targeted probes confirmed); overlay pdca-dotnet)",
    f"corrective fix-2 candidate FROZEN pending recheck attestation (observation-step39.md sha256 {OBS}; do-report-step39.md sha256 {DO}; check-packet-step39-pending-attestation-n2.md sha256 0195840cae10d77a2c0e810454ebd65e9b008a98c2b6a6c69ed7819477b9866d historical n=2 packet, PENDING attestation, not a ready receipt; verify {VCOUNT} PASS, compat PASS, sequential 200+140 and round1-n3 targeted probes confirmed); overlay pdca-dotnet)")
old_form="corrective candidate FROZEN pending attestation (observation sha256 04f10dff…7816522e; verify 157/157 PASS; compat PASS);"
assert t.count(old_form)==1, t.count(old_form)
t=t.replace(old_form, old_form+f" corrective fix 2 candidate FROZEN pending recheck attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify {VCOUNT} PASS; compat PASS);",1)
pat=re.compile(r"status path: \.pdca/status/issue-104-105\.md — modified this dispatch \(Step 39 opening \+ freeze \+ evidence round 1 freeze \+ corrective n=2 freeze;.*?status после копии не изменяется до свежей аттестации\.", re.S)
m=pat.search(t)
assert m, "git state anchor not found"
new_git=(f"status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 39 opening + freeze + evidence round 1 freeze + corrective n=2 freeze + fix-2 n=3 freeze; "
         f"attested pairs pre-open c762f2c3…/round-1 af3fb6a3…/corrective a9bff48b…, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 38, шаг 39 не закоммичен; "
         f"corrective fix-2 candidate FROZEN pending recheck attestation (observation-step39.md sha256 {OBS}; do-report-step39.md sha256 {DO}; library librepeat.so sha256 {LIB}; packet-n2 historical sha256 0195840c…); "
         f"freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step39-n3.log; "
         f"аттестация пары PENDING primary, до неё reliance нет, ready receipt не выпускается; status после копии не изменяется до свежей аттестации.")
t=t[:m.start()]+new_git+t[m.end():]
i=t.index("\n### Step 39\n"); j=t.index("\n#### Changed files", i)
seg=t[i:j]
old_fix="corrective fix 2 started at n=3 (generation/is_retired query refusal -1 on stale generation, stale-refusal traces no longer print record generation)"
assert seg.count(old_fix)==1
seg=seg.replace(old_fix, old_fix+"; fix 2 applied at n=3 (bridge-only patch_bridge39_n3.py post sha256 "+BRIDGE+"; compiler/hosts unchanged)",1)
old_last="corrective fix 2 at n=3 pending recheck, no escalation)"
assert seg.count(old_last)==1
seg=seg.replace(old_last, "fix 2 applied at n=3 pending recheck, no escalation)",1)
tail="State-changing защиты fix 1 и прямой resume/>128 циклов сохраняются."
assert seg.count(tail)==1, seg.count(tail)
seg=seg.replace(tail, tail+f"""

Кандидат fix 2 (n=3) заморожен pending recheck attestation: observation-step39.md (sha256 {OBS}, §10 fix 2), do-report-step39.md (sha256 {DO}, fix-2 section). Мост bridge/bridge.c sha256 {BRIDGE} (patch_bridge39_n3.py: generation query handle-формы возвращает поколение только при exact совпадении с записью слота, иначе -1; is_retired handle-формы -1 при несовпадении; stale-refusal трейсы без record generation), компилятор неизменён (sha256 {COMPILER}), библиотека build/librepeat.so sha256 {LIB}. Comparable read-регрессия: сохранённые n=2 query-трейсы в logs/round1-n2/ (savedGenObserved=9 для stale 0x8) против post-fix targeted проб в logs/round1-n3/ (stale query -1 без раскрытия текущего поколения/состояния, resume/ack INT_MIN stage13 без мутаций, release 0, close -1; цикл 9 завершается штатно во всех процессах результатом 50, seed1000-query 1043). Основные серии перепроверены: canonical + sequential 200+140 exit 0 с per-cycle cleanup; verifier {VCOUNT} PASS (logs/verify-step39.log sha256 {VER}); compat PASS; шаги 24–38 и production не тронуты, снимки n=1 и n=2 сохранены. Вердикт принадлежит recheck CHECK.""",1)
t=t[:i]+seg+t[j:]
old_bullet="- .pdca/issue-104-105/rv1/step39/logs/round1-n2/* → свидетельства corrective n=2 (identity исправленных хэшей, targeted natural-reuse пробы отказа без изменения состояния, round1-n2-summary); logs/first-failed-round1-n2/ и verify n2 first/second passes в logs/first-failed/ сохранены"
assert t.count(old_bullet)==1, t.count(old_bullet)
rep(old_bullet, old_bullet+f"""
- .pdca/issue-104-105/rv1/step39/{{preserve_n2_39.py, corrective_open2_39.py, patch_bridge39_n3.py, run_round1_probe39_n3.py, patch_verify39_n3.py, fix_verify39_n2_confined.py, fix_verify39_n2_confined2.py, debug_diff39.py, freeze_status39_n3.py, copy_checkpoint_freeze39_n3.py}} → corrective fix 2 (n=3): снимки n=2, открытие n=3, мост-only read/query отказ, targeted runner n3, verifier обновления и freeze-скрипты
- .pdca/issue-104-105/rv1/step39/logs/round1-n3/* → свидетельства fix 2 (identity, 6 targeted-процессов stale-query×2/resume/ack/release/close с read-отказом -1 без раскрытия, round1-n3-summary)
- .pdca/issue-104-105/rv1/step39/{{check-report-step39-r3.md, n2-snapshots/*}} → припиненный recheck CHECK (рекурренс ключа) и сохранённые снимки кандидата n=2 до fix-2 правок""")
row1=f"{NOW} | DO | r1 | n=3 | source-dependent evidence recorded (corrective fix 2; recording-time row; per-log UTC inside logs): opened fix 2 at n=3 against attested corrective pair sha256 a9bff48b… (cmp exit 0); n=2 snapshots preserved before substantive edits (n2-snapshots/manifest.log sha256 b4077a40…, status-n2-frozen.md = attested pair a9bff48b…); fix 2 completed the generation-aware boundary on read/query paths in the isolated prototype bridge only (patch_bridge39_n3.py, bridge sha256 {BRIDGE[:8]}…{BRIDGE[-8:]}): kolt_token_generation_of handle form returns the generation only on exact slot-record match else -1 (never the current generation of a reused slot), token_is_retired handle form returns -1 on generation mismatch, ownership stale-refusal traces no longer print record generation; compiler/hosts unchanged ({COMPILER[:8]}…); corrected library build/librepeat.so sha256 {LIB}; comparable executable read regression preserved: n=2 traces in logs/round1-n2/ show stale query returning generation 9 for old handle 0x8 (savedGenObserved=9, isRetired=0), post-fix targeted probes in logs/round1-n3/ (six isolated processes, saved cycle-1 handle 0x8 gen1/slot0 at live cycle 9 handle 0x48 gen9/slot0 by natural reuse) show stale query refusal -1 with no current generation/state disclosure, resume/ack INT_MIN stage=13 with no mutation, release=0, close=-1, and normal live completion in every process (result 50 seed7 / 1043 seed1000-query, origin=1); preserved paths rerun on fix-2 candidate: canonical fastcompleted/after/obtain exit 0, sequential 200 (seed7) + 140 (seed1000) exit 0 one process each with per-cycle cleanup to zero live/active (stage=13 predecessor/cleanup refusals unchanged); preserved dev failures labelled (n=2 verifier confinement first/second passes logs/first-failed/ — verifier anchors only; no new candidate failures in fix 2, bridge compiled -Werror clean after recorded stdint include from fix 1); final runner exit 0 failures=[]; verify_step39 {VCOUNT} PASS exit 0 (logs/verify-step39.log sha256 {VER}); compat + task-start-compat PASS backward-compatible confined to .pdca/; Steps 24-38 artifacts hash-checked unchanged, production untouched; no new .NET API (probe harness unchanged since n=2), codegraph consulted first for C# in prior rounds (prototype outside production index); pinned LLVM 14.0.0 absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu, DT_TEXTREL non-blocking; no concurrent-ABA/GC-overlap/repeated-completed/speed/mixed claim; #105 whole preserved | step39/logs/round1-n3/round1-n3-summary.log; logs/round1-n2/ (read-disclosure regression baseline); logs/round1/ (n1 interference baseline); logs/seq-summary.log; verify-step39.log; compat-step39.log; task-start-compat-step39.log; observation-step39.md (§10); do-report-step39.md (Fix 2 n=3)\n"
row2=f"{NOW} | DO | r1 | n=3 | Step 39 corrective fix-2 candidate FROZEN pending recheck attestation (observation sha256 {OBS}; do-report sha256 {DO}; library sha256 {LIB}; verify {VCOUNT} PASS, compat PASS, sequential 200+140 and round1-n3 probes confirmed); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; no ready receipt before attestation; recheck CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/GitHub-status | step39/do-report-step39.md; step39/logs/round1-n3/round1-n3-summary.log; logs/external-checkpoint-copy-freeze-step39-n3.log (written at copy)\n"
assert t.endswith("\n")
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"frozen fix2 step39 n=3 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} obs={OBS} do={DO} ver={VER} vcount={VCOUNT}")
