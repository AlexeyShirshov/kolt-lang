#!/usr/bin/env python3
import datetime, hashlib, os, re, subprocess
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS=WT+"/.pdca/status/issue-104-105.md"
STEP=WT+"/.pdca/issue-104-105/rv1/step40"
SES=os.environ.get("OPENCODE_SESSION_ID","")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HEAD="df7a33ec421ab4e999a5d5b9a81466f342266e24"
BA="10e278df2d58a7ca0ceb16f2da60e996d4f362c28b7918a530a0bbbdc2a2e643"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert SES.startswith("ses_"), SES
OBS=sha(STEP+"/observation-step40.md"); DO=sha(STEP+"/do-report-step40.md"); PKT=sha(STEP+"/check-packet-step40-n2-pending-attestation.md")
assert OBS=="18ab846c9336e304ae1a8163c79c70753cb6e57e3595e6949545db71ab3626f1", OBS
assert DO=="1306533bc6c2fe098071571fec200c18974fc1e7d3cf7b53b5d0502ca1db5729", DO
assert PKT=="ec4b504e5c7f6c0d6341fc5c7af01ac16ae214137d856d28ba7dd992ddfd6efe", PKT
VER=sha(STEP+"/logs/verify-step40.log")
vm=re.search(r"RESULT (?:PASS|FAIL) ((\d+)/(\d+))", open(STEP+"/logs/verify-step40.log",encoding="utf-8").read())
assert vm, "verify RESULT line"
VCOUNT=vm.group(1)
assert VCOUNT=="150/150", VCOUNT
COMPILER=sha(STEP+"/compiler/kolt_mixed_native2.py")
GENCS=sha(STEP+"/build/generated/ManagedCaller.cs")
SAMPLE=sha(STEP+"/samples/mixedsync.kolt")
IR=sha(STEP+"/build/mixedsync.ll")
LIB=sha(STEP+"/build/libmixedsync.so")
HOST=sha(STEP+"/host/Program.cs")
assert COMPILER=="96fd24b2b1a7e6284ceab3cc602e4d95012945c358506ffc6962bdd37fa1fc69", COMPILER
assert GENCS=="364008d964dbd543f84de380cd64fbe3fd01b6e3fe0fd6ae8f0d3605db33f35c", GENCS
assert SAMPLE=="cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb", SAMPLE
assert IR=="fb852305db7b3995d0707851346f5f62be1db12445df2466fdde01b7d2599aa7", IR
assert LIB=="c43a509e1701718386627f0bb61db4c00a3046983b227979e47a3cf08f0da9a4", LIB
assert HOST=="86527959c4c4814a05c033b65c36fb7fc1527dd68b3719fa55b297abbc83c701", HOST
head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
assert head==HEAD, head
t=open(STATUS,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)>=cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
OBS1="64aaeab3287065df6d4c8366c7211c2ec0da7d2d28e884504905a3c1de56b040"
DO1="ae15c2ec5a030c705b58754654bdcb7fa8af91fb15034dc49e0c5763c330bcd3"
PKT1="724a9887ebf2afe9bb57b48ccee1e9076f1ede6cc2eb905e9c43f0cba960f556"
rep(f"→ evidence: .pdca/issue-104-105/rv1/step40/ (candidate FROZEN pending primary attestation (observation-step40.md sha256 {OBS1}; do-report-step40.md sha256 {DO1}; check-packet-step40-pending-attestation.md sha256 {PKT1}, PENDING attestation, not a ready receipt; verify 113/113 PASS, compat PASS, two single-call runs seed7/seed1000 confirmed); overlay pdca-dotnet)",
    f"→ evidence: .pdca/issue-104-105/rv1/step40/ (corrective candidate FROZEN pending recheck attestation (observation-step40.md sha256 {OBS}; do-report-step40.md sha256 {DO}; check-packet-step40-n2-pending-attestation.md sha256 {PKT}, PENDING attestation, not a ready receipt; verify {VCOUNT} PASS, compat PASS, two single-call runs through the Kolt-generated caller seed7/seed1000 confirmed; CHECK r1 not accepted at n=1 keys 105-mixed-sync-managed-caller-not-from-kolt + 105-mixed-sync-boundary-dllimport-mismatch, n=1 snapshots preserved); overlay pdca-dotnet)")
anchor="corrective DO at n=2 started, n=1 snapshots preserved (n1-snapshots/manifest.log sha256 020bc7f0…);"
assert t.count(anchor)==1, t.count(anchor)
t=t.replace(anchor, anchor+f" Step 40 corrective candidate FROZEN pending recheck attestation (observation sha256 {OBS[:8]}…{OBS[-8:]}; verify {VCOUNT} PASS; compat PASS);",1)
sec_start=t.index("### Step 40\n")
sec=t[sec_start:]
pat=re.compile(r"status path: \.pdca/status/issue-104-105\.md — modified this dispatch \(Step 40 opening \+ freeze;.*?не изменяется до свежей аттестации\.", re.S)
m=pat.search(sec)
assert m, "git state anchor not found in Step 40"
new_git=(f"status path: .pdca/status/issue-104-105.md — modified this dispatch (Step 40 opening + corrective n=2 + freeze; "
         f"n=1 freeze pair attested pre-correction sha256 {BA[:8]}…{BA[-8:]}, cmp exit 0), tracked в HEAD {HEAD} как принятый шаг 39; "
         f"Step 40 corrective candidate FROZEN pending recheck attestation (observation-step40.md sha256 {OBS}; do-report-step40.md sha256 {DO}; check-packet-step40-n2-pending-attestation.md sha256 {PKT}, PENDING attestation); "
         f"freeze-копия этого status в designated external path выполняется после этой финальной записи; доказательство — logs/external-checkpoint-copy-freeze-step40-n2.log; "
         f"аттестация пары PENDING primary, до неё reliance нет, ready receipt не выпускается; status после копии не изменяется до свежей аттестации.")
sec=sec[:m.start()]+new_git+sec[m.end():]
old_tail="против post-fix IL/трасс через сгенерированный caller."
assert sec.count(old_tail)==1
sec=sec.replace(old_tail, old_tail+
f"\n\nCorrective кандидат заморожен pending recheck attestation: observation-step40.md (sha256 {OBS}); do-report-step40.md (sha256 {DO}); check-packet-step40-n2-pending-attestation.md (sha256 {PKT}, PENDING). Двухрегионный образец samples/mixedsync.kolt (sha256 {SAMPLE}): @native kernel (Adjust, mid*2+5) и @managed managedCaller (whole-return kernel(seed)). Successor-компилятор compiler/kolt_mixed_native2.py (sha256 {COMPILER}) генерирует обе стороны: LLVM IR build/mixedsync.ll (sha256 {IR}, stub/setter, порядок transition->continuation(mid)->mul->add) и managed caller build/generated/ManagedCaller.cs (sha256 {GENCS}) -> MixedGenerated.managedCaller IL вызывает Native_kernel P/Invoke (EntryPoint=kernel, Cdecl + CallConvCdecl, без suppress callconv и без заявляемого отсутствующего аргумента). Рукописный хост host/Program.cs (sha256 {HOST}) только загружает/вызывает generated entry и регистрирует adapter callback (в IL хоста нет NativeCaller/kernel EntryPoint). Библиотека build/libmixedsync.so sha256 {LIB}. Прогоны через generated caller: seed7 7->22->49, seed1000 1000->3001->6007, один процесс/один OS-поток, callback/fixture по 1, traceCalls=5. Boundary-документ исправлен точно по metadata. Пробы 8/8 exit1 без IR/managed output. Первая неудача n=2 (logs/first-failed-n2/: NETSDK1022 Compile-дубль generated csproj + пин) исправлена fix_n2_first40.py. Финальный runner exit 0 failures=[]; verifier {VCOUNT} PASS (logs/verify-step40.log sha256 {VER}); compat PASS. Дефекты n=1 закрыты в кандидате на уровне generated caller и описания перехода; вердикт — recheck CHECK.",1)
t=t[:sec_start]+sec
# Changed files additions in Step 40 section
i=t.index("\n### Step 40\n"); j=t.index("\n#### Git state", i)
seg=t[i:j]
add_anchor="- .pdca/issue-104-105/rv1/step40/logs/*"
assert seg.count(add_anchor)==1
seg=seg.replace(add_anchor,
"- .pdca/issue-104-105/rv1/step40/check-report-step40-r1.md → дословный CHECK r1 (not accepted at n=1) с двумя подтверждёнными ключами\n"
"- .pdca/issue-104-105/rv1/step40/n1-snapshots/ → сохранённые снимки кандидата n=1 до corrective правок (manifest.log)\n"
"- .pdca/issue-104-105/rv1/step40/{samples/mixedsync.kolt, samples/u-*.kolt, compiler/kolt_mixed_native2.py, build/generated/, build/generated-out/} → двухрегионный образец и пробы, successor-компилятор, сгенерированные ManagedCaller.cs/csproj и MixedGenerated.dll\n"
"- .pdca/issue-104-105/rv1/step40/{run_step40_n2.py, verify_step40_n2.py, build_packet40_n2.py, corrective_open40_n2.py, preserve_n1_40.py, fix_n2_first40.py} → corrective runner/verifier/packet и bookkeeping\n"
+add_anchor,1)
t=t[:i]+seg+t[j:]
row1=f"{NOW} | DO | r1 | n=2 | source-dependent evidence recorded (corrective n=2; recording-time row; per-log UTC inside logs): opened corrective n=2 against attested n=1 freeze pair sha256 {BA[:8]}…{BA[-8:]} (cmp exit 0, 1898061/1898061); n=1 snapshots preserved before substantive edits (n1-snapshots/manifest.log); two-region Kolt sample samples/mixedsync.kolt sha256 {SAMPLE[:8]}…{SAMPLE[-8:]} (@native kernel Adjust->mid*2+5; @managed managedCaller whole-return kernel(seed)) compiled by successor compiler compiler/kolt_mixed_native2.py sha256 {COMPILER[:8]}…{COMPILER[-8:]} generating BOTH LLVM IR build/mixedsync.ll sha256 {IR[:8]}…{IR[-8:]} (@kernel + generated transition stub/setter, order transition-return -> stage-2 continuation(mid) -> mul -> add) AND C# managed caller build/generated/ManagedCaller.cs sha256 {GENCS[:8]}…{GENCS[-8:]} -> MixedGenerated.ManagedCaller.managedCaller (DllImport EntryPoint=kernel CallingConvention=Cdecl + UnmanagedCallConv CallConvCdecl, no suppress-GC-transition callconv in source or IL, no absent DllImport argument claimed); library build/libmixedsync.so sha256 {LIB[:8]}…{LIB[-8:]} with unchanged logging-only bridge; handwritten host/Program.cs sha256 {HOST[:8]}…{HOST[-8:]} is loader+adapter only (no kernel P/Invoke/NativeCaller in source or IL; invokes only the generated entry and registers the rooted reverse callback via the generated setter); Adjust binding via inspector descriptor blob 00010808 unchanged; 8 expected-negative probes exit 1 with no IR and no generated managed source (u-await/u-unknown-managed/u-no-import/u-unannotated/u-managed-adjust/u-managed-nontail/tampered/no descriptor); runtime through the Kolt-generated caller: seed7 (LOADER->LINK1 generated seed7 -> kernel-enter/transition 7 -> LINK3 callback arg7 mid22 -> transition-return 22 -> native continuation 22 -> kernel 49 -> LINK5 generated 49 -> LOADER) and seed1000 (1000->3001->6007), one process/one OS thread each, callback=1 fixture=1 traceCalls=5; boundary doc corrected to exact executed metadata (verbatim generated declaration quoted; DllImportAttribute has no SuppressGCTransition named argument and none is claimed); preserved n=2 first-attempt failure (logs/first-failed-n2/: NETSDK1022 duplicate Compile items in generated csproj + 63-char pin transcription; fixed by fix_n2_first40.py EnableDefaultCompileItems=false + programmed pin, generated C# unchanged); final runner exit 0 failures=[]; verify_step40 {VCOUNT} PASS exit 0 (logs/verify-step40.log sha256 {VER}); compat + task-start-compat PASS backward-compatible confined to .pdca/; Steps 38-39 artifacts, #104/#105 originals and n=1 snapshots hash-checked unchanged; packet verified complete by build_packet40_n2 (full check.md + coder/dotnet sections + PLAN verbatim + end marker, 102 pins, exit 0); Context7 re-consulted for reused P/Invoke/callconv/delegate APIs; codegraph CLI absent from PATH (recorded), no production C# touched, semantic facts via inspector on both assemblies; pinned LLVM 14.0.0 absolute tools with recorded LD_LIBRARY_PATH caveat, dotnet 10.0.401, gcc 11.4.0, target x86_64-pc-linux-gnu; no claim for #62 timing, lend, eligibility, exception containment, concurrent ABA, or forced-GC cleanup; #105 whole preserved | step40/logs/mixed-summary.log; run-mixed-seed7.log; run-mixed-seed1000.log; generated-managed-source.log; il-inspector-generated.log; il-inspector-host.log; metadata-inspector-generated.log; unsupported-summary.log; verify-step40.log; compat-step40.log; task-start-compat-step40.log; observation-step40.md; check-report-step40-r1.md; n1-snapshots/manifest.log\n"
row2=f"{NOW} | DO | r1 | n=2 | Step 40 corrective candidate FROZEN pending recheck attestation (observation sha256 {OBS}; do-report sha256 {DO}; check-packet-n2 sha256 {PKT} — PENDING, not a ready receipt; verify {VCOUNT} PASS, compat PASS, generated-caller chains seed7/seed1000 confirmed); final status written BEFORE external checkpoint copy this dispatch; status unchanged after copy until fresh primary attestation; no ready receipt before attestation; recheck CHECK not run in this dispatch; no commit/push/PR/fetch/provisioning/GitHub-status | step40/do-report-step40.md; step40/check-packet-step40-n2-pending-attestation.md; logs/external-checkpoint-copy-freeze-step40-n2.log (written at copy)\n"
assert t.endswith("\n")
t=t+row1+row2
open(STATUS,"w",encoding="utf-8").write(t)
print(f"frozen corrective step40 n=2 ses={SES} utc={NOW} post_sha={sha(STATUS)} size={os.path.getsize(STATUS)} obs={OBS} do={DO} pkt={PKT} ver={VER} vcount={VCOUNT}")
