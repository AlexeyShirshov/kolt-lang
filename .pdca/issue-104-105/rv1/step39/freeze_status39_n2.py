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
OBS=sha(STEP+"/observation-step39.md"); DO=sha(STEP+"/do-report-step39.md"); PKT=sha(STEP+"/check-packet-step39-pending-attestation-n2.md")
VER=sha(STEP+"/logs/verify-step39.log"); SUM2=sha(STEP+"/logs/round1-n2/round1-n2-summary.log")
assert PKT=="0195840cae10d77a2c0e810454ebd65e9b008a98c2b6a6c69ed7819477b9866d", PKT
vm=re.search(r"RESULT (?:PASS|FAIL) ((\d+)/(\d+))", open(STEP+"/logs/verify-step39.log",encoding="utf-8").read())
assert vm; VCOUNT=vm.group(1); assert VCOUNT=="157/157", VCOUNT
COMPILER=sha(STEP+"/compiler/kolt_repeat_native.py"); BRIDGE=sha(STEP+"/bridge/bridge.c"); LIB=sha(STEP+"/build/librepeat.so")
assert COMPILER=="a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504", COMPILER
assert BRIDGE=="f5a600811a0bb4bd960fcfe52781ae97880fe2eb57dc4894b5929fec65ace510", BRIDGE
assert LIB=="7c117c0663f675d7eedd4192d8cf3d1cc052500d46be255e14ba459cd35f7666", LIB
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
pre=sha(STATUS)
assert pre=="e853a248b3061aae10363c44181f051e14d2932836015100d2733e5219165008", pre
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
EV_OLD=sha(STEP+"/repeat-stale-token-natural-reuse-round1.md"); SUM_OLD=sha(STEP+"/logs/round1/round1-summary.log")
rep(f"evidence round 1 frozen pending recheck attestation (repeat-stale-token-natural-reuse-round1.md sha256 {EV_OLD}; logs/round1/round1-summary.log sha256 {SUM_OLD}; candidate/library/counters unchanged, n=1/3); overlay pdca-dotnet)",
    f"corrective candidate FROZEN pending recheck attestation (observation-step39.md sha256 {OBS}; do-report-step39.md sha256 {DO}; check-packet-step39-pending-attestation-n2.md sha256 {PKT}, PENDING attestation, not a ready receipt; verify {VCOUNT} PASS, compat PASS, sequential 200+140 and round1-n2 targeted probes confirmed); overlay pdca-dotnet)")
old_form="corrective DO at n=2 started, n=1 snapshots preserved (n1-snapshots/manifest.log sha256 c51a5644…);"
assert t.count(old_form)==1
t=t.replace(old_form, old_form+f" corrective candidate FROZEN pending attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify {VCOUNT} PASS; compat PASS);",1)
pat=re.compile(r"status path: \.pdca/status/issue-104-105\.md — modified this dispatch \(Step 39 opening \+ freeze \+ evidence round 1 freeze;.*?status после копии не изменяется до свежей аттестации\.", re.S)
m=pat.search(t)
assert m, "git state anchor not found"
new_git=(f"status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 39 opening + freeze + evidence round 1 freeze + corrective n=2 freeze; "
         f"attested pairs pre-open c762f2c3…/round-1 af3fb6a3…, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 38, шаг 39 не закоммичен; "
         f"corrective candidate FROZEN pending recheck attestation (observation-step39.md sha256 {OBS}; do-report-step39.md sha256 {DO}; check-packet-step39-pending-attestation-n2.md sha256 {PKT}, PENDING attestation; library librepeat.so sha256 {LIB}); "
         f"freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step39-n2.log; "
         f"аттестация пары PENDING primary, до неё reliance нет, ready receipt не выпускается; status после копии не изменяется до свежей аттестации.")
t=t[:m.start()]+new_git+t[m.end():]
i=t.index("\n### Step 39\n"); j=t.index("\n#### Changed files", i)
seg=t[i:j]
old_fix="fixes applied: 0 at CHECK; corrective DO round started at n=2 (fix 1, generation-aware supported opaque-token boundary)"
assert seg.count(old_fix)==1
seg=seg.replace(old_fix, "fixes applied: 1 at n=2 (fix 1: generation-aware handle (generation<<3)|slot, resolve-before-access stage13 in generated resume/ack, generation validation in host bridge entries release/getters/retired/ownership; verifier confinement anchor fixes not counted)",1)
old_last="last recurrence: none (first occurrence, no prior fix, no escalation)"
assert seg.count(old_last)==1
seg=seg.replace(old_last, "last recurrence: none (fix 1 applied at n=2 pending recheck; first occurrence at n=1, no prior fix, no escalation)",1)
tail="со штатным завершением цикла 9."
assert seg.count(tail)==1, seg.count(tail)
seg=seg.replace(tail, tail+f"""

Кандидат n=2 заморожен pending recheck attestation: observation-step39.md (sha256 {OBS}, §9 corrective), do-report-step39.md (sha256 {DO}, corrective section), check-packet-step39-pending-attestation-n2.md (sha256 {PKT}, PENDING, не ready receipt). Компилятор compiler/kolt_repeat_native.py sha256 {COMPILER} (патч patch_compiler39_n2.py: generated resume/ack разрешают handle до ownership, stage13 при несовпадении), мост bridge/bridge.c sha256 {BRIDGE} (patch_bridge39_n2.py + fix include stdint: handle decode/encode, resolve/stale-trace экспорты, поколение-валидация во всех host-предъявляемых записях), библиотека build/librepeat.so sha256 {LIB}; pre-IR отличается от шага 38 ровно entry-прологами (verifier confinement). Post-fix targeted пробы logs/round1-n2/ (runner run_round1_probe39_n2.py exit 0): сохранённый handle цикла 1 (0x8 gen1 slot0) на живом цикле 9 (0x48 gen9 slot0) отказывается без изменения состояния — resume/ack INT_MIN stage13, release 0, close -1, query gen9≠1 — и цикл 9 завершается штатно (50, seed1000-query 1043); сохранённая регрессия n=1 в logs/round1/ (вмешательство на старой библиотеке e6e04e0b…) не переписывалась. Основные серии на исправленном кандидате: canonical fastcompleted/after/obtain exit 0, sequential 200+140 exit 0 с per-cycle cleanup к нулю live/active; compat + task-start PASS; verifier {VCOUNT} PASS (logs/verify-step39.log sha256 {VER}); шаги 24–38 и production не тронуты, n=1 снимки сохранены. Вердикт принадлежит recheck CHECK.""",1)
t=t[:i]+seg+t[j:]
old_bullet="- .pdca/issue-104-105/rv1/step39/logs/round1/* → свидетельства раунда 1 (identity замороженных хэшей до действий, build probe-хоста, 6 targeted-процессов stale-query×2/resume/ack/release/close, round1-summary с точными ABI-входами и состоянием до/после)"
assert t.count(old_bullet)==1, t.count(old_bullet)
rep(old_bullet, old_bullet+f"""
- .pdca/issue-104-105/rv1/step39/{{preserve_n1_39.py, corrective_open39.py, patch_bridge39_n2.py, fix_bridge_n2_include39.py, patch_compiler39_n2.py, patch_runner39_n2.py, fix_probe_postfix39.py, run_round1_probe39_n2.py, fix_round1n2_runner39.py, patch_verify39_n2.py, fix_verify39_n2_confined.py, fix_verify39_n2_confined2.py, debug_diff39.py, build_packet39_n2.py, freeze_status39_n2.py, copy_checkpoint_freeze39_n2.py}} → corrective n=2: снимки n=1, открытие n=2, generation-aware патчи моста/компилятора, runner/verifier обновления, post-fix probe-хост и freeze-скрипты
- .pdca/issue-104-105/rv1/step39/logs/round1-n2/* → свидетельства corrective n=2 (identity исправленных хэшей, targeted natural-reuse пробы отказа без изменения состояния, round1-n2-summary); logs/first-failed-round1-n2/ и verify n2 first/second passes в logs/first-failed/ сохранены
- .pdca/issue-104-105/rv1/step39/{{check-report-step39-r2.md, n1-snapshots/*}} → припиненный recheck CHECK not accepted и сохранённые снимки кандидата n=1 до corrective правок""")
row1=f"{NOW} | DO | r1 | n=2 | source-dependent evidence recorded (corrective n=2; recording-time row; per-log UTC inside logs): opened corrective n=2 against attested round-1 pair sha256 af3fb6a3… (cmp exit 0); n=1 snapshots preserved before substantive edits (n1-snapshots/manifest.log); implemented generation-aware supported opaque-token boundary in the isolated Step 39 prototype only: host-presented handle (generation<<3|slot) instead of raw pool pointer (token_create still returns raw struct for generated internal protocol; last_token/register forwarding present handle), generated resume/ack first resolve via kolt_clr_token_resolve_handle (stage=13 INT_MIN on stale/retired/unknown before ownership/frame/token access), every host-presented bridge entry (getters, token_release, retired queries, ownership close/wait/state, generation) validates presented generation against the slot record before dereference/state change (patch_bridge39_n2.py sha256 {BRIDGE[:8]}…{BRIDGE[-8:]} post-fix bridge, patch_compiler39_n2.py compiler sha256 {COMPILER[:8]}…{COMPILER[-8:]}); corrected library build/librepeat.so sha256 {LIB}; pre-IR differs from Step 38 only in the two entry prologues + declarations (verifier confinement diff); comparable regression preserved: n=1 round-1 traces in logs/round1/ show interference on the old library e6e04e0b… (resume mutated outcome + premature resume INT_MIN+seed, ack mutated acked, release/close terminated cycle 9), post-fix targeted probes in logs/round1-n2/ (six isolated processes, saved cycle-1 handle 0x8 gen1/slot0 at live cycle 9 handle 0x48 gen9/slot0 by natural round-robin reuse, no forcing) show refusal with no state change — resume/ack INT_MIN stage=13 (outcome/acked/claim stay 0), release=0 (liveTokens stays 1), close=-1 (ownership stays OPEN), query generation 9!=saved 1 — followed by normal cycle-9 completion (result 50 seed7 / 1043 seed1000-query, origin=1); preserved paths rerun on corrected candidate: canonical fastcompleted/after/obtain exit 0, sequential 200 (seed7) + 140 (seed1000) exit 0 one process each with per-cycle cleanup to zero live/active (predecessor/cleanup refusals now stage=13 INT_MIN); preserved dev failures labelled (n=1 first-failed*, round-1 first-failed-round1/, n=2 targeted-runner expectation first pass logs/first-failed-round1-n2/ handles-must-differ + seed1000 arithmetic, verifier n=2 confinement first/second passes logs/first-failed/ — verifier/report anchors and probe expectations only, candidate bridge/compiler unchanged by those fixes after first canonical success except stdint include recorded in fix_bridge_n2_include39.py before any candidate run); final runner exit 0 failures=[]; verify_step39 {VCOUNT} PASS exit 0 (logs/verify-step39.log sha256 {VER}); compat + task-start-compat PASS backward-compatible confined to .pdca/; Steps 24-38 artifacts hash-checked unchanged, production untouched; packet verified complete by build_packet39_n2 (full check.md + coder/dotnet sections + PLAN verbatim + end marker, 172 pins, exit 0); no new .NET API beyond accepted host usage (no separate Context7 required), codegraph consulted first for C# (RunSequential not in index, .pdca prototype outside production index); pinned LLVM 14.0.0 absolute tools with recorded LD_LIBRARY_PATH, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu, DT_TEXTREL non-blocking; no concurrent-ABA/GC-overlap/repeated-completed/speed/mixed claim; #105 whole preserved | step39/logs/round1-n2/round1-n2-summary.log; logs/round1/ (n1 regression baseline); logs/seq-summary.log; run-sequential-200-seed7.log; run-sequential-140-seed1000.log; verify-step39.log; compat-step39.log; task-start-compat-step39.log; observation-step39.md (§9); do-report-step39.md (Corrective n=2)\n"
row2=f"{NOW} | DO | r1 | n=2 | Step 39 corrective candidate FROZEN pending recheck attestation (observation sha256 {OBS}; do-report sha256 {DO}; check-packet-n2 sha256 {PKT} — PENDING, not a ready receipt; verify {VCOUNT} PASS, compat PASS, sequential 200+140 + round1-n2 probes confirmed); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; no ready receipt before attestation; recheck CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/GitHub-status | step39/do-report-step39.md; step39/check-packet-step39-pending-attestation-n2.md; logs/external-checkpoint-copy-freeze-step39-n2.log (written at copy)\n"
assert t.endswith("\n")
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"frozen corrective step39 n=2 ses={SES} utc={NOW} pre_sha={pre} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} obs={OBS} do={DO} pkt={PKT} ver={VER} vcount={VCOUNT}")
