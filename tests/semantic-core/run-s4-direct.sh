#!/usr/bin/env bash
# Step S4: direct SumSquares execution versus the current #61 backend control.
set -euo pipefail
SOURCE="${BASH_SOURCE[0]:-$0}"
ROOT="$(cd -- "$(dirname -- "$SOURCE")/../.." && pwd -P)"
OUT_DIR="${KOLT_SEMANTIC_OUT:-$ROOT/build/semantic-core}"
CORE="$OUT_DIR/Kolt.Semantic.dll"
REFS_FILE="$OUT_DIR/clr-fixture/compile-refs.txt"
BIR2CIR="$ROOT/build/bir2cir-bin/bir2cir.dll"
ILEMIT="$ROOT/build/ilemit-bin/ilemit.dll"
RUNNER_SRC="$ROOT/tests/semantic-core/stage1-runner/Stage1Runner.csproj"
FIXTURE="$ROOT/tests/semantic-core/fixtures/positive/sum-squares.kolt"
[[ -s "$CORE" && -s "$REFS_FILE" ]] || { echo "run-s4-direct: missing stage-0 build or compile refs" >&2; exit 2; }
[[ -s "$BIR2CIR" && -s "$ILEMIT" ]] || { echo "run-s4-direct: missing current #61 control tools" >&2; exit 2; }

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
mkdir -p "$WORK/direct" "$WORK/control"
REFS="$(paste -sd ';' "$REFS_FILE")"
dotnet "$CORE" "$FIXTURE" --compile-refs "$REFS" --experimental-direct-pe "$WORK/direct/SumSquares.dll" > "$WORK/direct.log" 2>&1
grep -Fq 'route=experimental-direct-pe direct=true' "$WORK/direct.log"
grep -Fq 'birConstructed=false cirConstructed=false serializedIr=false bir2cirInvoked=false ilemitInvoked=false legacyExecutableInvoked=false' "$WORK/direct.log"
grep -Fq 'method=sumSquares' "$WORK/direct.log"
grep -Fq 'files=1' "$WORK/direct.log"

# Matched #61 control: live adapter -> BIR -> bir2cir -> CIR -> ilemit.
dotnet "$CORE" "$FIXTURE" --compile-refs "$REFS" --emit-bir "$WORK/control/sum-squares.bir.json" > "$WORK/control-adapter.log" 2>&1
dotnet "$BIR2CIR" "$WORK/control/cir" --compile-refs "$REFS" "$WORK/control/sum-squares.bir.json" > "$WORK/control-bir2cir.log" 2>&1
mapfile -t CIR_FILES < <(find "$WORK/control/cir" -name '*.cir.json' -print | sort)
[[ "${#CIR_FILES[@]}" -gt 0 ]] || { echo "run-s4-direct: zero CIR control files" >&2; exit 1; }
dotnet "$ILEMIT" "$WORK/control/app" SumSquares --compile-refs "$REFS" \
	--runtime-refs "$OUT_DIR/clr-fixture/runtime/TargetLibrary.dll" \
	--target-framework-moniker '.NETCoreApp,Version=v10.0' "${CIR_FILES[@]}" > "$WORK/control-ilemit.log" 2>&1

RUNNER_OUT="$WORK/runner"
dotnet build "$RUNNER_SRC" -c Release -o "$RUNNER_OUT" -v q --nologo \
	-p:BaseIntermediateOutputPath="$WORK/runner-obj/" -p:BaseOutputPath="$WORK/runner-bin/" > "$WORK/runner-build.log" 2>&1
for n in 0 3 10; do
	case "$n" in 0) expected=0 ;; 3) expected=5 ;; 10) expected=285 ;; esac
	dotnet "$RUNNER_OUT/Stage1Runner.dll" run "$WORK/direct" SumSquares.dll SumSquaresKt sumSquares "$expected" "int:$n" > "$WORK/direct-$n.log"
	dotnet "$RUNNER_OUT/Stage1Runner.dll" run "$WORK/control/app" SumSquares.dll SumSquaresKt sumSquares "$expected" "int:$n" > "$WORK/control-$n.log"
	diff -u "$WORK/direct-$n.log" "$WORK/control-$n.log"
done
[[ -s "$WORK/direct/SumSquares.dll" ]]
[[ "$(head -c 2 "$WORK/direct/SumSquares.dll")" == "MZ" ]]
echo "run-s4-direct: GREEN (direct SumSquares + current #61 control; 1 source, 3 inputs each)"
