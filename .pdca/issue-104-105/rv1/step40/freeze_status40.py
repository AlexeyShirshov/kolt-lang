#!/usr/bin/env python3
import datetime, hashlib, os, re, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step40"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="df7a33ec421ab4e999a5d5b9a81466f342266e24"
BA="1c60c0e6196da734ae78899338b3e2cf8cc7b2a45b320473c4ef0f92d0da48d3"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
OBS=sha(STEP+"/observation-step40.md"); DO=sha(STEP+"/do-report-step40.md"); PKT=sha(STEP+"/check-packet-step40-pending-attestation.md")
assert OBS=="64aaeab3287065df6d4c8366c7211c2ec0da7d2d28e884504905a3c1de56b040", OBS
assert DO=="ae15c2ec5a030c705b58754654bdcb7fa8af91fb15034dc49e0c5763c330bcd3", DO
assert PKT=="724a9887ebf2afe9bb57b48ccee1e9076f1ede6cc2eb905e9c43f0cba960f556", PKT
VER=sha(STEP+"/logs/verify-step40.log")
vm=re.search(r"RESULT (?:PASS|FAIL) ((\d+)/(\d+))", open(STEP+"/logs/verify-step40.log",encoding="utf-8").read())
assert vm, "verify RESULT line"
VCOUNT=vm.group(1)
assert VCOUNT=="113/113", VCOUNT
COMPILER=sha(STEP+"/compiler/kolt_mixed_native.py")
BRIDGE=sha(STEP+"/bridge/bridge.c")
HOST=sha(STEP+"/host/Program.cs")
FIXTURE=sha(STEP+"/fixture/SyncProbe.cs")
SAMPLE=sha(STEP+"/samples/mixedsync.kolt")
IR=sha(STEP+"/build/mixedsync.ll")
LIB=sha(STEP+"/build/libmixedsync.so")
assert COMPILER=="82f54207abb5e00f09806e9088c2eff1ddb13e709c72b613842a3f8c1aaa6868", COMPILER
assert BRIDGE=="4580f1c26a462129db84bca7dbcbde01972d5492313e51616465a5ff37fdbcea", BRIDGE
assert HOST=="81d9571312cc01411d24a883324f29f58b960a072b94bd38e70ea794c1ab5996", HOST
assert FIXTURE=="8ab9ff16b2a6b3e49680bcc5e1d3be9cd1568743c8248e3c9da846eb720a76d5", FIXTURE
assert SAMPLE=="2928a6c093a2c87a084d3fdfb816d169cdfedb5987326184bc267b1f195a6374", SAMPLE
assert IR=="5001f963304feafd3181c5d035ed7d744b2e84c577f8876a58988d3499ff3950", IR
assert LIB=="ab9b351373d2d2f001cb6d857fe329c9691cabf1ada509e55137c1f3acbd10ee", LIB
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
rep("→ evidence: .pdca/issue-104-105/rv1/step40/ (candidate in progress; overlay pdca-dotnet)",
    f"→ evidence: .pdca/issue-104-105/rv1/step40/ (candidate FROZEN pending primary attestation (observation-step40.md sha256 {OBS}; do-report-step40.md sha256 {DO}; check-packet-step40-pending-attestation.md sha256 {PKT}, PENDING attestation, not a ready receipt; verify {VCOUNT} PASS, compat PASS, two single-call runs seed7/seed1000 confirmed); overlay pdca-dotnet)")
old_form=f"шаг 40 opened N=40/r=1/n=1/3 by fresh sole writer {SES};"
assert t.count(old_form)==1, t.count(old_form)
t=t.replace(old_form, old_form+f" Step 40 candidate FROZEN pending attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify {VCOUNT} PASS; compat PASS);")
# Git state inside Step 40 section only
sec_start=t.index("### Step 40\n")
sec=t[sec_start:]
pat=re.compile(r"status path: \.pdca/status/issue-104-105\.md — modified this dispatch \(Step 40 opening;.*?не выполнялись\.", re.S)
m=pat.search(sec)
assert m, "git state anchor not found in Step 40"
new_git=(f"status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 40 opening + freeze; "
         f"boundary pair attested pre-open sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 39; "
         f"Step 40 candidate FROZEN pending attestation (observation-step40.md sha256 {OBS}; do-report-step40.md sha256 {DO}; check-packet-step40-pending-attestation.md sha256 {PKT}, PENDING attestation); "
         f"freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step40.log; "
         f"аттестация пары PENDING primary, до неё reliance нет, ready receipt не выпускается; status после копии не изменяется до свежей аттестации.")
sec=sec[:m.start()]+new_git+sec[m.end():]
t=t[:sec_start]+sec
rep("pending (DO started at n=1; candidate in progress under .pdca/issue-104-105/rv1/step40/).",
    f"Кандидат заморожен pending primary attestation + CHECK: .pdca/issue-104-105/rv1/step40/observation-step40.md (sha256 {OBS}); do-report-step40.md (sha256 {DO}); check-packet-step40-pending-attestation.md (sha256 {PKT}, PENDING attestation, не ready receipt). Один исполняемый образец из фактического Kolt-исходника samples/mixedsync.kolt (sha256 {SAMPLE}): kernel вызывает SyncProbe.Adjust(seed) и возвращает mid*2+5, caller — whole-return tail call. Новый изолированный компилятор compiler/kolt_mixed_native.py (sha256 {COMPILER}) с metadata-binding к InteropProbe.SyncProbe.Adjust(int):int (blob 00010808 из фактической InteropProbe.dll инспектором); принятые компиляторы шагов 26–39 не тронуты. Generated LLVM IR build/mixedsync.ll (sha256 {IR}): @kernel/@caller + сгенерированные @kolt_mixed_adjust_transition (stub: загружает и вызывает зарегистрированный callback) и @kolt_mixed_set_adjust_callback; порядок kernel: transition -> continuation trace stage2 с mid -> mul -> add -> ret. Библиотека build/libmixedsync.so sha256 {LIB} с logging-only мостом bridge/bridge.c (sha256 {BRIDGE}: trace/begin/end, без арифметики ядра и без определения stub). Generated IL managed caller (logs/il-inspector-host.log): Main IL вызывает P/Invoke NativeCaller (DllImport EntryPoint=caller, UnmanagedCallConv CallConvCdecl, CallConvSuppressGCTransition отсутствует в IL и исходнике), регистрирует callback через Marshal.GetFunctionPointerForDelegate + generated setter; OnAdjustCallback IL вызывает InteropProbe.SyncProbe.Adjust. Хост host/Program.cs (sha256 {HOST}) и фикстура fixture/SyncProbe.cs (sha256 {FIXTURE}, только Adjust(x)=3x+1) — среда исполнения, ядро и связка сгенерированы. Два прогона по одному синхронному вызову на свежий процесс, один OS-поток: seed7 LINK1(7)->native(7)->LINK3 callback arg7/mid22->native continuation 22->final49->LINK5 результат49; seed1000 аналогично 1000->3001->6007; callback/fixture по 1, traceCalls=7. Граница native-региона и adapter-only операции явно описаны в native-region-boundary.md (образец, не общий partitioner). Сохранённые dev-неудачи n=1 (logs/first-failed/: DllImport-свойство SuppressGCTransition + inspector API; first-failed2/: blob 4 байта + IL-null атрибуты; first-failed3/: pre-expand копии; first-failed4/: первый verifier 110/113) — исправлены записанными fix_*40.py. Финальный runner exit 0 failures=[]; verifier {VCOUNT} PASS exit 0 (logs/verify-step40.log sha256 {VER}); compat + task-start-compat PASS backward-compatible только .pdca/. Шаги 38–39 и оригиналы #104/#105 hash-checked неизменны. Не заявляются: #62 timing с/без forced blocking GC, lend/lend mutable, полная eligibility, exception containment на отказных путях, конкурентный ABA, cleanup-безопасность под forced GC; #105 целиком сохранён открыт. Вердикт принадлежит CHECK.")
old_cf="- .pdca/status/issue-104-105.md → открытие шага 40 (память/координаты/Checkpoint/Step 40 record/Progress log); история шагов 1–39, исторический STOP и retrospective-campaign.md сохранены без изменений"
assert old_cf in t
rep(old_cf, old_cf+f"""
- .pdca/issue-104-105/rv1/step40/observation-step40.md → отчёт шага 40 (105-MIXED-SYNC-1..3): фактический Kolt-образец и binding, generated IL/IR/stubs и их связь с программой, две пятизвенные runtime-цепочки с значениями, граница native-региона, сохранённые неудачи, среда/совместимость и не-заявки
- .pdca/issue-104-105/rv1/step40/{{samples/*.kolt, compiler/kolt_mixed_native.py, bridge/bridge.c, native-region-boundary.md}} → фактические образцы (mixedsync + 3 отклоняемых), новый синхронный компилятор, logging-мост и описание границы региона
- .pdca/issue-104-105/rv1/step40/{{fixture/, host/, inspector-il/}} → фикстура SyncProbe (среда), managed caller/host с ordinary P/Invoke и reverse-callback (среда), семантический inspector IL/метаданных
- .pdca/issue-104-105/rv1/step40/{{do-report-step40.md, check-packet-step40-pending-attestation.md}} → DO-отчёт, CHECK-пакет pending attestation (полный check.md + выбранные секции pdca-coder/pdca-dotnet дословно + PLAN дословно; не ready receipt)
- .pdca/issue-104-105/rv1/step40/{{run_step40.py, verify_step40.py, collect_compat40.py, open_status40.py, fix_*40.py, build_packet40.py, freeze_status40.py, copy_checkpoint_freeze40.py}} → runner/verifier/compat и bookkeeping-скрипты
- .pdca/issue-104-105/rv1/step40/logs/* → свидетельства (env/tool-identity с пинами шагов 38–39, metadata/IL инспекторы+descriptor+capability, compile/opt-verify/llc/nm/objdump/link, два mixed-прогона seed7/seed1000, usage expected-negative, 5 binding/region проб, first-failed* сохранения, verify {VCOUNT}, compat + task-start PASS, external-checkpoint copy log)""")
row1=f"{NOW} | DO | r1 | n=1 | source-dependent evidence recorded (recording-time row; per-log UTC inside logs): opened Step 40 against primary-attested boundary pair sha256 {BA[:8]}…{BA[-8:]} (cmp exit 0, 1873216/1873216); one executable sample from actual Kolt source samples/mixedsync.kolt sha256 {SAMPLE[:8]}…{SAMPLE[-8:]} (kernel: Adjust(seed) then mid*2+5; caller tail-calls kernel) compiled by NEW isolated compiler compiler/kolt_mixed_native.py sha256 {COMPILER[:8]}…{COMPILER[-8:]} with inspector-produced metadata descriptor binding InteropProbe.SyncProbe.Adjust(int):int blob 00010808 from the actual fixture DLL (tampered/missing descriptor refused exit 1 no output); generated LLVM IR build/mixedsync.ll sha256 {IR[:8]}…{IR[-8:]} (opt verify exit 0) defines kernel/caller plus generated transition stub @kolt_mixed_adjust_transition and setter @kolt_mixed_set_adjust_callback, kernel order transition-return -> stage-2 continuation trace(mid) -> mul -> add -> ret; library build/libmixedsync.so sha256 {LIB[:8]}…{LIB[-8:]} linked with logging-only bridge bridge.c sha256 {BRIDGE[:8]}…{BRIDGE[-8:]} (no kernel arithmetic, no stub definition); generated IL for the managed caller (logs/il-inspector-host.log): Main IL calls P/Invoke NativeCaller once (DllImport EntryPoint=caller, UnmanagedCallConv CallConvCdecl, no CallConvSuppressGCTransition in IL or source), registers the reverse-P/Invoke callback via Marshal.GetFunctionPointerForDelegate rooted in a static field through the generated setter, OnAdjustCallback IL calls InteropProbe.SyncProbe.Adjust; host host/Program.cs sha256 {HOST[:8]}…{HOST[-8:]} and fixture fixture/SyncProbe.cs sha256 {FIXTURE[:8]}…{FIXTURE[-8:]} (Adjust(x)=3x+1 only) are execution environment, not the kernel or linkage; runtime: two one-call fresh processes, one OS thread each, same callId/pid/osTid across LINK1->native caller/kernel/transition->LINK3 callback (seed7 arg7 mid22; seed1000 arg1000 mid3001)->fixture->transition-return->native continuation stage2(mid)->kernel result (49; 6007) computed in generated native code->LINK5 managed caller observes the final value; callback=1 fixture=1 traceCalls=7 per run, stderr empty; admissible native-region boundary and adapter-only managed operations described in native-region-boundary.md (sample boundary, not a general automatic partitioner); preserved pre-freeze dev failures at n=1 (logs/first-failed/: DllImport SuppressGCTransition nonexistent property + inspector MetadataTokens/ImplMap API, fixed per Context7 to DllImport-Cdecl + CallConvCdecl-no-suppress and reflection attribute/IL evidence via fix_first_attempt40.py; logs/first-failed2/: signature blob is 00010808 (4 bytes) + P/Invoke IL-null attribute printing order, fix_second_attempt40.py; logs/first-failed3/: pre-expansion green copies, fix_ilattr40.py nested CallConvs printing; logs/first-failed4/: first verifier 110/113 pin-transcription/boundary-wrap/bridge-comment, fix_verify40.py+fix_pin40.py); final runner exit 0 failures=[] (2 mixed runs + 2 declared usage exit-2 negatives + 5 binding probes exit 1); verify_step40 {VCOUNT} PASS exit 0 (logs/verify-step40.log sha256 {VER}); compat + task-start-compat PASS backward-compatible confined to .pdca/; Steps 38-39 artifacts and #104/#105 originals hash-checked unchanged (runner pins + verifier); packet verified complete by build_packet40 (full check.md + coder/dotnet sections + PLAN verbatim + end marker, 83 pins, exit 0); Context7 consulted before P/Invoke/callconv and delegate-rooting changes; code-graph-mcp CLI absent from PATH (recorded in env-tool-identity), no production C# touched, prototype C# facts via semantic inspector (System.Reflection.Metadata + reflection IL tokens); pinned LLVM 14.0.0 absolute tools with recorded LD_LIBRARY_PATH caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no claim for #62 timing with/without forced blocking GC, lend/lend mutable, full eligibility, exception containment on failure paths, concurrent ABA, or cleanup safety under forced GC; #105 whole preserved | step40/logs/mixed-summary.log; run-mixed-seed7.log; run-mixed-seed1000.log; run-usage-noargs.log; run-usage-badseed.log; first-failed/; first-failed2/; first-failed3/; first-failed4/; metadata-inspector-fixture.log; metadata-inspector-host.log; il-inspector-host.log; unsupported-summary.log; verify-step40.log; compat-step40.log; task-start-compat-step40.log; observation-step40.md\n"
row2=f"{NOW} | DO | r1 | n=1 | Step 40 candidate FROZEN pending attestation (observation sha256 {OBS}; do-report sha256 {DO}; check-packet sha256 {PKT} — PENDING, not a ready receipt; verify {VCOUNT} PASS, compat PASS, two single-call chains seed7/seed1000 confirmed); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; no ready receipt before attestation; CHECK not run; no commit/push/PR/fetch/provisioning/GitHub-status | step40/do-report-step40.md; step40/check-packet-step40-pending-attestation.md; logs/external-checkpoint-copy-freeze-step40.log (written at copy)\n"
assert t.endswith("\n")
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"frozen step40 ses={SES} utc={NOW} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} obs={OBS} do={DO} pkt={PKT} ver={VER} vcount={VCOUNT}")
