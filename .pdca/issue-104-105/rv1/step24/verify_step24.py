#!/usr/bin/env python3
"""Step 24 verifier: recompute report assertions from logs, hashes and sources.
Writes logs/verify-step24.log; exit 0 iff all checks pass."""
import datetime, hashlib, os, re, subprocess, sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step24"
LOGS = STEP + "/logs"
CHECKS = []

def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'} {name} {detail}".rstrip())

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def read(p):
    return open(p, encoding="utf-8").read()

def git(*args):
    p = subprocess.run(["git", *args], cwd=WT, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr

obs = read(STEP + "/observation-step24.md")

# --- governing clause + criteria presence in report
check("report governing clause verbatim",
      "Do not introduce a second production ownership implementation in FIR or require arbitrary Kotlin compatibility for newly specified Kolt semantics." in obs)
for cid in ["105-BASE-1", "105-BASE-2", "105-BASE-3"]:
    check(f"report mentions {cid}", cid in obs)
check("report labels binder outcome PREDICTED not observed", "PREDICTED" in obs and "не объявляются проверенными" in obs)

# --- sample hashes (recomputed) appear truncated in report
expected_samples = {
    "a-obtain-task": "70a5a511b1178975f0f9579696df1f03567d2ddf796ed33e13b8b301236ce290",
    "b-await-seed": "722d633ea20cd3a63ee1b3191748f38606a8fdf94d897fa9228f1c71bca5d83c",
    "b2-await-member": "5c9e66a55304acfca8ebb39f9a54d51967dbd4ed7bb67f9123dd029e10b26053",
    "c-direct-caller": "e6b68741f3a40d14d67660d6e979bce2c80e384b795a004fca5889bd8081a3d4",
    "d-generic-task-type": "841772d529ec781c2cfff6ea0a5a4c3945bb9002f3af12b7f7a61c2bd4a0c6f0",
    "e-suspend-modifier": "b09c0b1f361c631076f82d0fd44fd88fbd03f12919f7184aa871aebbda10e979",
    "p-proposed-syntax": "543f77c007b83d5b3acb8326bdf7a80f0a9682785165dd78c7a54348074479f9",
}
for stem, want in expected_samples.items():
    got = sha(f"{STEP}/samples/{stem}.kolt")
    check(f"sample hash {stem}", got == want, got[:12])
    check(f"report truncated hash {stem}", (want[:8] in obs and want[-6:] in obs))

# --- fixture dll identity
dll = STEP + "/fixture/out/InteropProbe.dll"
check("fixture dll exists", os.path.isfile(dll))
check("fixture dll hash", sha(dll) == "6dbcaf7a2b0357824750612957ec27c61b319bd36a9570e163cdeae485e5c7c4" and "6dbcaf7a2b0357824750612957ec27c61b319bd36a9570e163cdeae485e5c7c4" in obs)

# --- metadata decode from inspector2 log
meta = read(LOGS + "/metadata-inspector2.log")
m = re.search(r"SignatureBlobHex=([0-9A-F]+)", meta)
blob = bytes.fromhex(m.group(1)) if m else b""
check("metadata blob present", len(blob) == 7, m.group(1) if m else "none")
dec_ok = (len(blob) == 7 and blob[0] == 0x00 and blob[1] == 0x00 and blob[2] == 0x15
          and blob[3] == 0x12 and blob[5] == 0x01 and blob[6] == 0x08)
coded = blob[4] if len(blob) > 4 else -1
tag = coded & 3
row = coded >> 2
check("blob conv/params/genericinst/class/argc/i4", dec_ok, f"bytes={list(blob)}")
check("blob coded index = TypeRef row 14 (Task`1)", tag == 1 and row == 14, f"coded=0x{coded:02x} tag={tag} row={row}")
check("inspector TypeRefRow14 is System.Threading.Tasks Task`1",
      "TypeRefRow=14 Name=Task`1 Namespace=System.Threading.Tasks" in meta)
for token in ["AssemblyName=InteropProbe", "Type=InteropProbe.Reader",
              "MethodAttributes=Public, Static, HideBySig", "MethodGenericParameterCount=0",
              "FoundMethod=True"]:
    check(f"metadata log has {token}", token in meta)

# --- frontend summary: 21 runs, expected exits per sample (all modes equal)
expected_exit = {"a-obtain-task": 0, "b-await-seed": 1, "b2-await-member": 0,
                 "c-direct-caller": 1, "d-generic-task-type": 1, "e-suspend-modifier": 1,
                 "p-proposed-syntax": 1}
summary = read(LOGS + "/frontend-summary.log")
rows = re.findall(r"sample=(\S+) mode=(\S+) exit=(\d+)", summary)
check("frontend summary has 21 rows", len(rows) == 21, f"rows={len(rows)}")
for stem, mode, rc in rows:
    check(f"exit {stem}/{mode}", int(rc) == expected_exit[stem], f"exit={rc}")

# --- per-sample check diagnostics
def checklog(stem):
    return read(f"{LOGS}/run-frontend-check-{stem}.log")

expect_diag = {
    "b-await-seed": ["b-await-seed.kolt(5,27): error KFE0002: call on a non-name expression"],
    "c-direct-caller": ["c-direct-caller.kolt(5,27): error KFE0002: call on a non-name expression"],
    "d-generic-task-type": ["d-generic-task-type.kolt(3,20): error KFE0002: generic type arguments"],
    "e-suspend-modifier": ["e-suspend-modifier.kolt(3,1): error KFE0002: function modifier or annotation",
                           "e-suspend-modifier.kolt(5,27): error KFE0002: call on a non-name expression"],
    "p-proposed-syntax": ["p-proposed-syntax.kolt(4,32): error KFE0002: call on a non-name expression",
                          "p-proposed-syntax.kolt(5,27): error KFE0002: call on a non-name expression"],
}
for stem, toks in expect_diag.items():
    text = checklog(stem)
    for tok in toks:
        check(f"diag {stem}: {tok[:60]}", tok in text)
for stem in ["a-obtain-task", "b2-await-member"]:
    text = checklog(stem)
    check(f"accepted {stem}", "accepted for the executable path (1 function(s), 1 import(s))" in text and "error KFE" not in text)

# AST shape evidence for a and b2
asta = read(LOGS + "/run-frontend-ast-a-obtain-task.log")
check("AST a call ReadAsync simple-name", '"callee": "ReadAsync"' in asta and '"kind": "call"' in asta)
astb2 = read(LOGS + "/run-frontend-ast-b2-await-member.log")
check("AST b2 member await", '"kind": "member"' in astb2 and '"member": "await"' in astb2)

# --- environment / compiler identity
jlog = read(LOGS + "/env-java-version.log")
check("java -version exit 127 recorded", "exit=127" in jlog and "No such file or directory: 'java'" in jlog)
check("semantic dll absent recorded", "semantic_core_dll_exists=False" in read(LOGS + "/env-compiler-identity.log"))
fe = WT + "/src/compiler/frontend-cli/bin/Release/net10.0/kolt-frontend.dll"
check("frontend dll hash matches report", sha(fe) == "906965ce6df28d8bf16a2b326b3a8066fee91180a4eeb5a5e1963f5c2fa022f2")
rc, out, _ = git("diff", "--name-only", "a35bd10c25993937e578e981adc92c2c908fc7a4", "HEAD", "--",
                 "src/compiler/frontend", "src/compiler/frontend-cli", "src/compiler/semantic-core")
check("frontend/semantic sources unchanged since task-start", rc == 0 and out.strip() == "")

# --- source anchors for PREDICTED binder claims
def src_contains(rel, token):
    return token in read(WT + "/" + rel)

check("AstBuilder call-on-non-name anchor", src_contains("src/compiler/frontend/Syntax/AstBuilder.cs", "call on a non-name expression"))
check("AstBuilder generic-args anchor", src_contains("src/compiler/frontend/Syntax/AstBuilder.cs", "generic type arguments"))
check("AstBuilder function-modifier anchor", src_contains("src/compiler/frontend/Syntax/AstBuilder.cs", "function modifier or annotation"))
check("ClrMetadata Int32 decode anchor", src_contains("src/compiler/semantic-core/src/Kolt/Semantic/ClrMetadata.kt", "System.Int32"))
check("AstBinder KSE0017 anchor", src_contains("src/compiler/semantic-core/src/Kolt/Semantic/AstBinder.kt", "KSE0017"))
check("AstBinder KSE0008 anchor", src_contains("src/compiler/semantic-core/src/Kolt/Semantic/AstBinder.kt", "no applicable public static CLR member"))
check("AstBinder supported-gate anchor", src_contains("src/compiler/semantic-core/src/Kolt/Semantic/AstBinder.kt", "candidate.supported"))
check("semantic build.sh stage0 anchor", src_contains("src/compiler/semantic-core/build.sh", "need_kotc"))
check("dll2klib AddAwaitBridge anchor", src_contains("src/compiler/dll2klib/Program.cs", "AddAwaitBridge"))
check("bir2cir Awaitable anchor", src_contains("src/compiler/bir2cir/Metadata/ReferenceMetadataIndex/ReferenceMetadataIndex.Awaitable.cs", "A type is awaitable IFF it has a `GetAwaiter()`"))
check("foundation coroutines out-of-scope anchor", src_contains("docs/kolt/frontend-foundation.md", "coroutines"))
check("KoltFrontend check = parse+ownership anchor", src_contains("src/compiler/frontend/KoltFrontend.cs", "CheckExecutable"))

# --- cumulative tracked delta vs task-start confined to .pdca/
rc, out, _ = git("diff", "--name-only", "a35bd10c25993937e578e981adc92c2c908fc7a4", "HEAD")
paths = [ln for ln in out.splitlines() if ln.strip()]
check("cumulative delta nonempty and all .pdca/", len(paths) > 0 and all(p.startswith(".pdca/") for p in paths), f"count={len(paths)}")

passed = sum(1 for _, ok, _ in CHECKS if ok)
verdict = "PASS" if passed == len(CHECKS) else "FAIL"
ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
with open(LOGS + "/verify-step24.log", "w", encoding="utf-8") as fh:
    fh.write(f"# verify step24 recorded_utc={ts}\n")
    for name, ok, detail in CHECKS:
        fh.write(f"{'PASS' if ok else 'FAIL'} {name} {detail}\n")
    fh.write(f"TOTAL {passed}/{len(CHECKS)} {verdict}\n")
print(f"TOTAL {passed}/{len(CHECKS)} {verdict}")
sys.exit(0 if verdict == "PASS" else 1)
