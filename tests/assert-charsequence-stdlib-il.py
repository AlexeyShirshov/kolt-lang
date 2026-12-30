"""Strictly verify the actual stdlib implementations behind the text-boundary regressions."""
import os
import re
import subprocess
import sys
from pathlib import Path

assembly, log = map(Path, sys.argv[1:])
verifiers = sorted((Path.home() / ".dotnet").rglob("ILVerify.dll"))
assert verifiers, "install before running the text-boundary gate: dotnet tool install -g dotnet-ilverify --version 10.0.15"
# Shared-framework resolution: DOTNET_ROOT, then /usr/share/dotnet, then ~/.dotnet.
# First root whose shared/Microsoft.NETCore.App exists wins (standard-root precedence
# is preserved when DOTNET_ROOT is unset).
runtimes = []
for _root in (os.environ.get("DOTNET_ROOT"), "/usr/share/dotnet", str(Path.home() / ".dotnet")):
    if _root:
        _shared = Path(_root) / "shared" / "Microsoft.NETCore.App"
        if _shared.is_dir():
            runtimes = [str(path) for path in _shared.iterdir() if path.is_dir()]
            if runtimes:
                break
runtimes = subprocess.run(["sort", "-V"], input="\n".join(runtimes), text=True,
                          stdout=subprocess.PIPE, check=True).stdout.splitlines()
assert runtimes and assembly.is_file(), "missing stdlib runtime or shared framework"
owners = (r"kotlin\.text\.(?:IndentKt|_StringsKt)|kotlin\.time\.Duration|"
          r"kolt\$ClrH_kotlin_text_StringBuilder")
command = ["dotnet", str(verifiers[-1]), str(assembly.resolve()),
           "-r", str(Path(runtimes[-1]) / "*.dll"), "-s", "System.Private.CoreLib",
           "--include", owners, "--statistics", "--verbose"]
result = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
log.write_text(result.stdout)
required = ["kotlin.text.IndentKt.indentWidth", "kotlin.text.IndentKt.replaceIndentByMargin",
            "kotlin.text._StringsKt.filter", "kotlin.time.Duration.appendFractional",
            "kolt$ClrH_kotlin_text_StringBuilder.append", "kolt$ClrH_kotlin_text_StringBuilder.insert"]
for name in required:
    assert f"Verifying [Kolt.Stdlib]{name}\n" in result.stdout, f"stdlib method missing from verification: {name}"
# Narrow [Unverifiable] baseline: exactly the four observed localloc-derived
# findings in StringBuilder.append(int32/int64) -- the localloc and its consuming
# initblk in each stackBuffer<Char>(20) body (StringBuilderClr append(Int):102 /
# append(Long):123). Each entry is the exact method identity plus IL offset; the
# [Unverifiable] kind and the exact finding suffix are required separately. Any
# other finding, method, reason, or offset fails, as does a dead baselined entry:
# the baselined findings in a completed run must be exactly these four, once each.
_baselined_unverifiable = (
    "kolt$ClrH_kotlin_text_StringBuilder::append([S.P.CoreLib]System.Text.StringBuilder, int32)][offset 0x00000037]",
    "kolt$ClrH_kotlin_text_StringBuilder::append([S.P.CoreLib]System.Text.StringBuilder, int32)][offset 0x0000003C]",
    "kolt$ClrH_kotlin_text_StringBuilder::append([S.P.CoreLib]System.Text.StringBuilder, int64)][offset 0x00000036]",
    "kolt$ClrH_kotlin_text_StringBuilder::append([S.P.CoreLib]System.Text.StringBuilder, int64)][offset 0x0000003B]",
)
_findings = re.findall(r"^\[(?:IL|MD)\]: Error .*$", result.stdout, re.MULTILINE)
_matched = []
_unbaselined = []
for _finding in _findings:
    _entry = next((entry for entry in _baselined_unverifiable
                   if _finding.startswith("[IL]: Error [Unverifiable]: [")
                   and _finding.endswith(entry + " Instruction cannot be verified.")), None)
    if _entry is None:
        _unbaselined.append(_finding)
    else:
        _matched.append(_entry)
assert not _unbaselined, f"actual stdlib text bodies fail strict ILVerify; non-baselined findings: {_unbaselined}; see {log} (exit {result.returncode})"
assert sorted(_matched) == sorted(_baselined_unverifiable), f"baselined [Unverifiable] localloc findings must be exactly the four observed append(int32/int64) instances, once each; see {log}"
assert result.returncode == 2, f"actual stdlib text bodies fail strict ILVerify; see {log} (exit {result.returncode})"
assert f"{len(_findings)} Error(s) Verifying {assembly.resolve()}" in result.stdout, "incomplete verification"
print("actual stdlib text owners strictly verified, including all six receiver/join regression methods")
