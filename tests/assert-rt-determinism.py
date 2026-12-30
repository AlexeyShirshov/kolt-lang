"""Guard: the stdlib runtime emission is byte-deterministic.

The shipped Kolt.Stdlib.dll is re-emitted by several lanes (pack vs lowering/verify)
and byte-compared against packed/suite copies (tests/run-nunit-tests.sh provenance
cmp). ilemit's direct-CLI default emits a wall-clock PE timestamp and a random MVID,
so two emissions of identical CIR differed in exactly those PE-identity fields
(issue-46 Step 16). The production self-build therefore passes --deterministic true.
This assert re-emits the runtime assembly twice from the same CIR with the production
ilemit arguments and requires byte identity; it also requires the wiring to stay
present in scripts/build-stdlib-rt.sh. Pre-fix behavior (no selectable deterministic
mode on the direct CLI) fails both halves.
"""
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

cir_dir, log = map(Path, sys.argv[1:])
root = Path(__file__).resolve().parent.parent
lines = []


def record(text):
    lines.append(text)
    print(text)


def fail(text):
    record(f"FAIL {text}")
    log.write_text("\n".join(lines) + "\n")
    sys.exit(1)


# Wiring half: the production emission must select deterministic mode.
rt_script = (root / "scripts/build-stdlib-rt.sh").read_text()
ilemit_lines = [line for line in rt_script.splitlines() if "ilemit" in line and "Kolt.Stdlib" in line]
if not any("--deterministic true" in line for line in ilemit_lines):
    fail("scripts/build-stdlib-rt.sh ilemit emission does not pass --deterministic true")

# Emission half: two fresh ilemit emissions of the same CIR must be byte-identical.
ilemit_dll = root / "build/ilemit-bin/ilemit.dll"
if not ilemit_dll.is_file():
    fail(f"ilemit tool not built at {ilemit_dll} (run the make toolchain/stdlib prerequisites first)")
cir_files = sorted(str(p) for p in cir_dir.glob("*.cir.json"))
if not cir_files:
    fail(f"no CIR files under {cir_dir} (build the stdlib runtime first)")
refs = subprocess.run(
    ["bash", "-c", 'source scripts/lib.sh; need_dotnet_reference_sets >/dev/null 2>&1; '
                  'printf "%s\\n%s" "$FRAMEWORK_COMPILE_REFS" "$KOLT_TARGET_FRAMEWORK_MONIKER"'],
    cwd=root, capture_output=True, text=True, check=False)
if refs.returncode != 0:
    fail(f"could not resolve framework compile refs via scripts/lib.sh (RC={refs.returncode})")
compile_refs, tfm = refs.stdout.strip().splitlines()[-2:]

digests = []
with tempfile.TemporaryDirectory(prefix="kolt-rt-determinism-") as tmp:
    for i in (1, 2):
        out_dir = Path(tmp) / f"emit{i}"
        out_dir.mkdir()
        run = subprocess.run(
            ["dotnet", str(ilemit_dll), str(out_dir), "Kolt.Stdlib",
             "--compile-refs", compile_refs, "--runtime-refs", "",
             "--target-framework-moniker", tfm,
             "--build-stdlib=runtime", "--deterministic", "true", *cir_files],
            cwd=root, capture_output=True, text=True, check=False)
        if run.returncode != 0:
            fail(f"ilemit emission {i} failed RC={run.returncode}: {(run.stdout + run.stderr)[-500:]}")
        digest = hashlib.sha256((out_dir / "Kolt.Stdlib.dll").read_bytes()).hexdigest()
        digests.append(digest)
        record(f"emission{i} sha256={digest}")

if digests[0] != digests[1]:
    fail(f"two deterministic emissions differ: {digests[0]} != {digests[1]}")

record(f"PASS rt emission deterministic (sha256={digests[0]}, {len(cir_files)} CIR files recompared)")
log.write_text("\n".join(lines) + "\n")
