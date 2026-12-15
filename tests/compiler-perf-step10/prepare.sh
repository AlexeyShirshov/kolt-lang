#!/usr/bin/env bash
# Preparation for the issue-61 step-10 compiler-cost baseline (NOT measured).
#
# Builds, outside every measurement bound:
#   - the Kolt semantic core + BIR bridge via the inherited stage-0 toolchain
#     (src/compiler/semantic-core/build.sh, Java/koltc allowed here only),
#   - the existing bir2cir / ilemit backend tools,
#   - the ordinary CLR target fixture (ref + runtime twins) and the exact
#     SDK/MSBuild-selected compile-reference list via the existing
#     DumpSemanticCompileRefs target (same steps as tests/semantic-core/run-stage1.sh),
#   - the InProcessRunner measurement host (tests/compiler-perf-step10/inprocess-runner).
# Usage: bash tests/compiler-perf-step10/prepare.sh <compile-refs-output-file>
set -euo pipefail
SOURCE="${BASH_SOURCE[0]:-$0}"
ROOT="$(cd -- "$(dirname -- "$SOURCE")/../.." && pwd -P)"
REFS_OUT="${1:?usage: prepare.sh <compile-refs-output-file>}"
# MSBuild resolves SemanticCompileRefsFile relative to the project directory, so
# absolutize the output path before invoking it (run-stage1.sh passes absolute paths).
mkdir -p "$(dirname -- "$REFS_OUT")"
REFS_OUT="$(cd -- "$(dirname -- "$REFS_OUT")" && pwd -P)/$(basename -- "$REFS_OUT")"

echo "== compiler-perf-step10 prepare (excluded from measurement bounds) =="
echo "root=$ROOT"
echo "compile_refs_out=$REFS_OUT"
date -u +"started_utc=%Y-%m-%dT%H:%M:%SZ"
dotnet --version
dotnet --list-runtimes || true
uname -a
nproc || true

if [[ -n "${JAVA_HOME:-}" && -x "$JAVA_HOME/bin/java" ]]; then
	export PATH="$JAVA_HOME/bin:$PATH"
elif ! command -v java >/dev/null 2>&1; then
	echo "compiler-perf prepare: stage-0 build needs JAVA_HOME or java on PATH" >&2
	exit 1
fi

echo "cmd: timeout 1200 bash $ROOT/src/compiler/semantic-core/build.sh"
timeout 1200 bash "$ROOT/src/compiler/semantic-core/build.sh"

echo "cmd: dotnet build src/compiler/bir2cir -c Release -o build/bir2cir-bin -v q --nologo"
dotnet build "$ROOT/src/compiler/bir2cir" -c Release -o "$ROOT/build/bir2cir-bin" -v q --nologo
echo "cmd: dotnet build src/compiler/ilemit -c Release -o build/ilemit-bin -v q --nologo"
dotnet build "$ROOT/src/compiler/ilemit" -c Release -o "$ROOT/build/ilemit-bin" -v q --nologo

CORE_OUT="$ROOT/build/semantic-core"
CLR_WORK="$CORE_OUT/clr-fixture"
HERE="$ROOT/tests/semantic-core"
rm -rf "$CLR_WORK"
mkdir -p "$CLR_WORK/ref" "$CLR_WORK/runtime" "$(dirname -- "$REFS_OUT")"
dotnet build "$HERE/clr-library/ref/TargetLibrary.Ref.csproj" -c Release -o "$CLR_WORK/ref" -v q --nologo \
	-p:BaseIntermediateOutputPath="$CLR_WORK/obj/ref/" -p:BaseOutputPath="$CLR_WORK/bin/ref/"
dotnet build "$HERE/clr-library/runtime/TargetLibrary.Runtime.csproj" -c Release -o "$CLR_WORK/runtime" -v q --nologo \
	-p:BaseIntermediateOutputPath="$CLR_WORK/obj/runtime/" -p:BaseOutputPath="$CLR_WORK/bin/runtime/"
CLR_REF_DLL="$CLR_WORK/ref/TargetLibrary.dll"
CLR_RUNTIME_DLL="$CLR_WORK/runtime/TargetLibrary.dll"
[[ -s "$CLR_REF_DLL" && -s "$CLR_RUNTIME_DLL" ]] || { echo "target CLR fixtures were not built" >&2; exit 1; }
TARGET_CONTEXT_PROPS=(
	-p:TargetLibraryRef="$CLR_REF_DLL"
	-p:BaseIntermediateOutputPath="$CLR_WORK/obj/context/"
	-p:BaseOutputPath="$CLR_WORK/bin/context/"
)
dotnet restore "$HERE/clr-library/TargetContext.ktproj" "${TARGET_CONTEXT_PROPS[@]}" -v q --nologo
dotnet msbuild "$HERE/clr-library/TargetContext.ktproj" -nologo -t:DumpSemanticCompileRefs \
	-p:SemanticCompileRefsFile="$REFS_OUT" \
	-p:IncludeTargetLibrary=true "${TARGET_CONTEXT_PROPS[@]}"
grep -Fqx "$CLR_REF_DLL" "$REFS_OUT" || { echo "compile references did not include the target reference assembly" >&2; exit 1; }
if grep -Fqx "$CLR_RUNTIME_DLL" "$REFS_OUT"; then
	echo "compile references unexpectedly included the runtime twin" >&2; exit 1
fi
echo "target_compile_refs: count=$(wc -l < "$REFS_OUT") sha256=$(sha256sum "$REFS_OUT" | awk '{print $1}') target_ref=$CLR_REF_DLL runtime_twin=$CLR_RUNTIME_DLL"

echo "cmd: dotnet build tests/compiler-perf-step10/inprocess-runner -c Release -o build/compiler-perf-step10-runner"
dotnet build "$ROOT/tests/compiler-perf-step10/inprocess-runner" -c Release \
	-o "$ROOT/build/compiler-perf-step10-runner" -v q --nologo
echo "cmd: dotnet build tests/compiler-perf-step10/semantic-runner -c Release -o build/compiler-perf-step10-semantic-runner"
dotnet build "$ROOT/tests/compiler-perf-step10/semantic-runner" -c Release \
	-o "$ROOT/build/compiler-perf-step10-semantic-runner" -v q --nologo

echo "prepared tools:"
sha256sum "$CORE_OUT/Kolt.Semantic.dll" "$ROOT/build/bir2cir-bin/bir2cir.dll" \
	"$ROOT/build/ilemit-bin/ilemit.dll" "$ROOT/build/compiler-perf-step10-runner/InProcessRunner.dll" \
	"$ROOT/build/compiler-perf-step10-semantic-runner/SemanticRunner.dll"
ls -l "$CORE_OUT/Kolt.Semantic.dll" "$ROOT/build/bir2cir-bin/bir2cir.dll" "$ROOT/build/ilemit-bin/ilemit.dll"
date -u +"finished_utc=%Y-%m-%dT%H:%M:%SZ"
echo "PREPARE_DONE"
