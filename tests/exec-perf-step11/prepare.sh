#!/usr/bin/env bash
# Preparation for the issue-61 step-11 generated-program execution measurement
# (NOT measured; compilation/bootstrap/orchestration are outside every timing bound).
#
# Builds, outside every measurement bound:
#   - stage-1 path: Kolt semantic core + BIR bridge via the inherited stage-0
#     toolchain (src/compiler/semantic-core/build.sh, Java allowed here only),
#     bir2cir, ilemit, the ordinary CLR target fixture (ref + runtime twins)
#     and the exact SDK/MSBuild-selected compile-reference list via the existing
#     DumpSemanticCompileRefs target (same steps as tests/semantic-core/run-stage1.sh),
#     then compiles the tracked fib.kolt / sum-squares.kolt fixtures to
#     FibProgram.dll / SumSquaresProgram.dll (ilemit --runtime-refs = runtime twin);
#   - legacy path (#46 optimized backend/stdlib at this HEAD): scripts/kolt.sh
#     (koltc -> BIR -> bir2cir -> ilemit, default settings, no extra flags —
#     the same invocation shape as benchmarks/run.sh) on cases-legacy/*.kt;
#   - C# path: direct csc.dll /optimize+ /debug- /nostdlib with the identical
#     170-entry compile-reference list (same protocol as the accepted Step 10
#     compiler-cost baseline). C# case sources are read-only referenced from
#     tests/compiler-perf-step10/cases/ (accepted Step 10 RECORD-ONLY reference
#     data; those paths are never modified, copied or staged by Step 11);
#   - the ExecRunner timed host (tests/exec-perf-step11/exec-runner).
# Usage: bash tests/exec-perf-step11/prepare.sh <artifacts-output-dir>
set -euo pipefail
SOURCE="${BASH_SOURCE[0]:-$0}"
ROOT="$(cd -- "$(dirname -- "$SOURCE")/../.." && pwd -P)"
OUT="${1:?usage: prepare.sh <artifacts-output-dir>}"
mkdir -p "$OUT"
OUT="$(cd -- "$OUT" && pwd -P)"

echo "== exec-perf-step11 prepare (excluded from measurement bounds) =="
echo "root=$ROOT"
echo "artifacts_out=$OUT"
date -u +"started_utc=%Y-%m-%dT%H:%M:%SZ"
dotnet --version
dotnet --list-runtimes || true
uname -a
nproc || true
grep -m1 'model name' /proc/cpuinfo 2>/dev/null || true

# Stage-0 toolchain needs a JDK for compilation only (never inside timing).
if [[ -z "${JAVA_HOME:-}" || ! -x "${JAVA_HOME:-}/bin/java" ]]; then
	for cand in "$HOME/.local/share/jdk-25-dl" "$HOME/.local/share/jdk-21" /usr/lib/jvm/java-25-openjdk /usr/lib/jvm/java-21-openjdk; do
		if [[ -x "$cand/bin/java" ]]; then JAVA_HOME="$cand"; break; fi
	done
fi
if [[ -n "${JAVA_HOME:-}" && -x "$JAVA_HOME/bin/java" ]]; then
	export JAVA_HOME
	export PATH="$JAVA_HOME/bin:$PATH"
else
	echo "exec-perf prepare: stage-0/legacy build needs JAVA_HOME or a JDK under ~/.local/share/jdk-*" >&2
	exit 1
fi
echo "java_home=$JAVA_HOME"
java -version 2>&1 | head -n 3 || true

echo "cmd: timeout 1200 bash $ROOT/src/compiler/semantic-core/build.sh"
timeout 1200 bash "$ROOT/src/compiler/semantic-core/build.sh"

echo "cmd: dotnet build src/compiler/bir2cir -c Release -o build/bir2cir-bin -v q --nologo"
dotnet build "$ROOT/src/compiler/bir2cir" -c Release -o "$ROOT/build/bir2cir-bin" -v q --nologo
echo "cmd: dotnet build src/compiler/ilemit -c Release -o build/ilemit-bin -v q --nologo"
dotnet build "$ROOT/src/compiler/ilemit" -c Release -o "$ROOT/build/ilemit-bin" -v q --nologo

CORE_OUT="$ROOT/build/semantic-core"
CLR_WORK="$CORE_OUT/clr-fixture"
HERE="$ROOT/tests/semantic-core"
REFS_OUT="$OUT/compile-refs.txt"
rm -rf "$CLR_WORK"
mkdir -p "$CLR_WORK/ref" "$CLR_WORK/runtime" "$OUT"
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
REFS_ARG="$(paste -sd ';' "$REFS_OUT")"
echo "target_compile_refs: count=$(wc -l < "$REFS_OUT") sha256=$(sha256sum "$REFS_OUT" | awk '{print $1}') target_ref=$CLR_REF_DLL runtime_twin=$CLR_RUNTIME_DLL"

TFM_MONIKER=".NETCoreApp,Version=v10.0"

compile_stage1() { # <stem> <source> <assembly-name>
	local stem="$1" src="$2" asm="$3"
	local work="$OUT/stage1-$stem"
	mkdir -p "$work/app"
	echo "cmd: dotnet $CORE_OUT/Kolt.Semantic.dll $src --compile-refs <refs> --emit-bir $work/$stem.bir.json"
	dotnet "$CORE_OUT/Kolt.Semantic.dll" "$src" --compile-refs "$REFS_ARG" --emit-bir "$work/$stem.bir.json"
	echo "cmd: dotnet build/bir2cir-bin/bir2cir.dll $work/cir --compile-refs <refs> $work/$stem.bir.json"
	dotnet "$ROOT/build/bir2cir-bin/bir2cir.dll" "$work/cir" --compile-refs "$REFS_ARG" "$work/$stem.bir.json"
	echo "cmd: dotnet build/ilemit-bin/ilemit.dll $work/app $asm --compile-refs <refs> --runtime-refs $CLR_RUNTIME_DLL --target-framework-moniker $TFM_MONIKER $work/cir/*.cir.json"
	dotnet "$ROOT/build/ilemit-bin/ilemit.dll" "$work/app" "$asm" --compile-refs "$REFS_ARG" \
		--runtime-refs "$CLR_RUNTIME_DLL" --target-framework-moniker "$TFM_MONIKER" "$work"/cir/*.cir.json
	[[ -s "$work/app/$asm.dll" ]] || { echo "stage1 emit missing $work/app/$asm.dll" >&2; exit 1; }
}

compile_stage1 "fib" "$HERE/fixtures/positive/fib.kolt" "FibProgram"
compile_stage1 "sum-squares" "$HERE/fixtures/positive/sum-squares.kolt" "SumSquaresProgram"

echo "cmd: bash scripts/kolt.sh --exe -o LegacyFib -d $OUT/legacy-fib cases-legacy/Fib.kt"
bash "$ROOT/scripts/kolt.sh" --exe -o LegacyFib -d "$OUT/legacy-fib" "$ROOT/tests/exec-perf-step11/cases-legacy/Fib.kt"
echo "cmd: bash scripts/kolt.sh --exe -o LegacySumSquares -d $OUT/legacy-sumSquares cases-legacy/SumSquares.kt"
bash "$ROOT/scripts/kolt.sh" --exe -o LegacySumSquares -d "$OUT/legacy-sumSquares" "$ROOT/tests/exec-perf-step11/cases-legacy/SumSquares.kt"
[[ -s "$OUT/legacy-fib/LegacyFib.dll" && -s "$OUT/legacy-sumSquares/LegacySumSquares.dll" ]] \
	|| { echo "legacy emit missing" >&2; exit 1; }

CSC_DLL="$(dotnet --list-sdks >/dev/null 2>&1; ls "$HOME/.dotnet/sdk"/*/Roslyn/bincore/csc.dll 2>/dev/null | sort -V | tail -n1)"
# Pin the SDK that `dotnet --version` reports (10.0.401 on this host), not merely the newest folder.
SDK_VER="$(dotnet --version)"
CSC_DLL="$HOME/.dotnet/sdk/$SDK_VER/Roslyn/bincore/csc.dll"
[[ -s "$CSC_DLL" ]] || CSC_DLL="$(ls "$(dirname "$(command -v dotnet)")"/sdk/*/Roslyn/bincore/csc.dll 2>/dev/null | sort -V | tail -n1)"
[[ -s "$CSC_DLL" ]] || { echo "csc.dll not found" >&2; exit 1; }
echo "csc=$CSC_DLL sdk=$SDK_VER"

compile_csharp() { # <stem> <source> <assembly-name>
	local stem="$1" src="$2" asm="$3"
	local work="$OUT/csharp-$stem"
	mkdir -p "$work"
	local -a refargs=()
	while IFS= read -r r; do refargs+=("/reference:$r"); done < "$REFS_OUT"
	echo "cmd: dotnet $CSC_DLL /nologo /target:library /out:$work/$asm.dll /nostdlib /optimize+ /debug- <170 refs> $src"
	dotnet "$CSC_DLL" /nologo /target:library "/out:$work/$asm.dll" /nostdlib /optimize+ /debug- \
		"${refargs[@]}" "$src"
	[[ -s "$work/$asm.dll" ]] || { echo "csc emit missing $work/$asm.dll" >&2; exit 1; }
}

# Read-only Step 10 reference inputs (never modified/copied/staged by Step 11).
compile_csharp "fib" "$ROOT/tests/compiler-perf-step10/cases/Fib.cs" "FibCSharp"
compile_csharp "sumSquares" "$ROOT/tests/compiler-perf-step10/cases/SumSquares.cs" "SumSquaresCSharp"

echo "cmd: dotnet build tests/exec-perf-step11/exec-runner -c Release -o build/exec-perf-step11-runner"
dotnet build "$ROOT/tests/exec-perf-step11/exec-runner" -c Release \
	-o "$ROOT/build/exec-perf-step11-runner" -v q --nologo

echo "prepared artifacts:"
sha256sum "$OUT/stage1-fib/app/FibProgram.dll" "$OUT/stage1-sum-squares/app/SumSquaresProgram.dll" \
	"$OUT/legacy-fib/LegacyFib.dll" "$OUT/legacy-sumSquares/LegacySumSquares.dll" \
	"$OUT/csharp-fib/FibCSharp.dll" "$OUT/csharp-sumSquares/SumSquaresCSharp.dll" \
	"$CORE_OUT/Kolt.Semantic.dll" "$ROOT/build/bir2cir-bin/bir2cir.dll" \
	"$ROOT/build/ilemit-bin/ilemit.dll" "$ROOT/build/exec-perf-step11-runner/ExecRunner.dll" "$CSC_DLL"
ls -l "$OUT/stage1-fib/app/FibProgram.dll" "$OUT/stage1-sum-squares/app/SumSquaresProgram.dll" \
	"$OUT/legacy-fib/LegacyFib.dll" "$OUT/legacy-sumSquares/LegacySumSquares.dll" \
	"$OUT/csharp-fib/FibCSharp.dll" "$OUT/csharp-sumSquares/SumSquaresCSharp.dll"
date -u +"finished_utc=%Y-%m-%dT%H:%M:%SZ"
echo "PREPARE_DONE"
