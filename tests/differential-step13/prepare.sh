#!/usr/bin/env bash
# Preparation for the issue-61 step-13 differential harness (S-13.1).
#
# Two compiler paths generate equivalent Fib / sumSquares library artifacts
# from byte-identical shared-semantics sources:
#   - stage1: new stage 1 (Kolt.Semantic --emit-bir -> bir2cir -> ilemit),
#     compiled under a sanitized JVM-free environment with java/koltc/gradle/
#     dll2klib tripwires first on PATH (the stage-0 build of the core itself
#     is recorded separately and is the only Java-using segment for stage 1);
#   - legacy (JVM oracle, separate path only): scripts/kolt.sh, whose step 2
#     is the installed koltc (a JVM program launched by the Gradle
#     installDist shell launcher) projecting Kotlin IR to BIR, then the same
#     bir2cir -> ilemit backend. The JVM frontend is an oracle here: it is
#     not part of stage 1 and stage 1 never falls back to it.
# Also builds the shared ExecRunner host (tests/exec-perf-step11/exec-runner,
# reused unchanged) used by run_differential.py to observe both artifacts.
# No timing is performed in preparation; Step 10 paths are never touched.
#
# Usage: bash tests/differential-step13/prepare.sh <artifacts-output-dir>
set -euo pipefail
SOURCE="${BASH_SOURCE[0]:-$0}"
ROOT="$(cd -- "$(dirname -- "$SOURCE")/../.." && pwd -P)"
OUT="${1:?usage: prepare.sh <artifacts-output-dir>}"
mkdir -p "$OUT"
OUT="$(cd -- "$OUT" && pwd -P)"

echo "== differential-step13 prepare (no timing; artifacts only) =="
echo "root=$ROOT"
echo "artifacts_out=$OUT"
date -u +"started_utc=%Y-%m-%dT%H:%M:%SZ"
dotnet --version
dotnet --list-runtimes || true
uname -a

# Stage-0 / JVM-oracle segments need a JDK (recorded, never inside stage-1 compile).
if [[ -z "${JAVA_HOME:-}" || ! -x "${JAVA_HOME:-}/bin/java" ]]; then
	for cand in "$HOME/.local/share/jdk-25-dl" "$HOME/.local/share/jdk-21" /usr/lib/jvm/java-25-openjdk /usr/lib/jvm/java-21-openjdk; do
		if [[ -x "$cand/bin/java" ]]; then JAVA_HOME="$cand"; break; fi
	done
fi
if [[ -n "${JAVA_HOME:-}" && -x "$JAVA_HOME/bin/java" ]]; then
	export JAVA_HOME
	export PATH="$JAVA_HOME/bin:$PATH"
else
	echo "differential-step13 prepare: stage-0/JVM-oracle build needs JAVA_HOME or a JDK under ~/.local/share/jdk-*" >&2
	exit 1
fi
echo "java_home=$JAVA_HOME"
java -version 2>&1 | head -n 3 || true

# Shared-semantics precondition: stage-1 fixtures and legacy cases are byte-identical.
STAGE1_FIB="$ROOT/tests/semantic-core/fixtures/positive/fib.kolt"
STAGE1_SUM="$ROOT/tests/semantic-core/fixtures/positive/sum-squares.kolt"
LEGACY_FIB="$ROOT/tests/exec-perf-step11/cases-legacy/Fib.kt"
LEGACY_SUM="$ROOT/tests/exec-perf-step11/cases-legacy/SumSquares.kt"
cmp "$STAGE1_FIB" "$LEGACY_FIB" || { echo "fib sources differ (shared semantics precondition violated)" >&2; exit 1; }
cmp "$STAGE1_SUM" "$LEGACY_SUM" || { echo "sumSquares sources differ (shared semantics precondition violated)" >&2; exit 1; }
echo "shared_sources_identical: fib sha256=$(sha256sum "$STAGE1_FIB" | awk '{print $1}') sumSquares sha256=$(sha256sum "$STAGE1_SUM" | awk '{print $1}')"

echo "cmd: timeout 1200 bash $ROOT/src/compiler/semantic-core/build.sh  # stage-0 only (Java recorded)"
timeout 1200 bash "$ROOT/src/compiler/semantic-core/build.sh"
echo "cmd: dotnet build src/compiler/bir2cir -c Release -o build/bir2cir-bin -v q --nologo"
dotnet build "$ROOT/src/compiler/bir2cir" -c Release -o "$ROOT/build/bir2cir-bin" -v q --nologo
echo "cmd: dotnet build src/compiler/ilemit -c Release -o build/ilemit-bin -v q --nologo"
dotnet build "$ROOT/src/compiler/ilemit" -c Release -o "$ROOT/build/ilemit-bin" -v q --nologo

CORE_OUT="$ROOT/build/semantic-core"
CLR_WORK="$OUT/clr-fixture"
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
DOTNET_BIN="$(command -v dotnet)"
DOTNET_DIR="$(dirname "$DOTNET_BIN")"

# --- stage-1 segment: sanitized JVM-free environment with tripwires -------------------------
TRIPWIRE="$OUT/tripwire"
TRIPWIRE_LOG="$OUT/tripwire.log"
: > "$TRIPWIRE_LOG"
mkdir -p "$TRIPWIRE"
for tool in java koltc gradle gradlew dll2klib; do
	cat > "$TRIPWIRE/$tool" <<'EOF'
#!/usr/bin/env bash
echo "$(basename "$0") invoked: $*" >> "$KOLT_DIFFERENTIAL_TRIPWIRE"
exit 127
EOF
	chmod +x "$TRIPWIRE/$tool"
done
SAN_PATH="$TRIPWIRE:$DOTNET_DIR:/usr/bin:/bin"
for tool in java koltc gradle dll2klib; do
	resolved="$(env -i PATH="$SAN_PATH" HOME="$HOME" /bin/bash -c "command -v $tool")"
	[[ "$resolved" == "$TRIPWIRE/$tool" ]] || { echo "$tool tripwire not first on sanitized PATH (got $resolved)" >&2; exit 1; }
done
echo "stage1_segment: sanitized PATH with tripwires; JAVA_HOME unset; java/koltc/gradle/dll2klib resolve to tripwires"

run_stage1() { # <argv...> with stdout+stderr to caller log
	timeout 300 env -i \
		PATH="$SAN_PATH" \
		HOME="$HOME" \
		DOTNET_ROOT="$DOTNET_DIR" \
		DOTNET_CLI_TELEMETRY_OPTOUT=1 \
		DOTNET_NOLOGO=1 \
		KOLT_DIFFERENTIAL_TRIPWIRE="$TRIPWIRE_LOG" \
		"$DOTNET_BIN" "$@"
}

compile_stage1() { # <stem> <source> <assembly-name>
	local stem="$1" src="$2" asm="$3"
	local work="$OUT/stage1-$stem"
	mkdir -p "$work/app"
	echo "cmd(stage1,sanitized): dotnet $CORE_OUT/Kolt.Semantic.dll $src --compile-refs <refs> --emit-bir $work/$stem.bir.json"
	run_stage1 "$CORE_OUT/Kolt.Semantic.dll" "$src" --compile-refs "$REFS_ARG" --emit-bir "$work/$stem.bir.json"
	echo "cmd(stage1,sanitized): dotnet build/bir2cir-bin/bir2cir.dll $work/cir --compile-refs <refs> $work/$stem.bir.json"
	run_stage1 "$ROOT/build/bir2cir-bin/bir2cir.dll" "$work/cir" --compile-refs "$REFS_ARG" "$work/$stem.bir.json"
	echo "cmd(stage1,sanitized): dotnet build/ilemit-bin/ilemit.dll $work/app $asm --compile-refs <refs> --runtime-refs $CLR_RUNTIME_DLL --target-framework-moniker $TFM_MONIKER $work/cir/*.cir.json"
	# shellcheck disable=SC2086
	run_stage1 "$ROOT/build/ilemit-bin/ilemit.dll" "$work/app" "$asm" --compile-refs "$REFS_ARG" \
		--runtime-refs "$CLR_RUNTIME_DLL" --target-framework-moniker "$TFM_MONIKER" "$work"/cir/*.cir.json
	[[ -s "$work/app/$asm.dll" ]] || { echo "stage1 emit missing $work/app/$asm.dll" >&2; exit 1; }
}

compile_stage1 "fib" "$STAGE1_FIB" "FibProgram"
compile_stage1 "sum-squares" "$STAGE1_SUM" "SumSquaresProgram"
if [[ -s "$TRIPWIRE_LOG" ]]; then
	echo "stage1 segment invoked a tripwired JVM tool (see $TRIPWIRE_LOG):" >&2
	cat "$TRIPWIRE_LOG" >&2
	exit 1
fi
echo "stage1_segment_tripwire: clean (no java/koltc/gradle/dll2klib invocations)"

# --- JVM-oracle segment: existing JVM frontend (koltc) via scripts/kolt.sh -------------------
KOTC_BIN="$ROOT/src/compiler/koltc/build/install/koltc/bin/koltc"
[[ -x "$KOTC_BIN" ]] || { echo "JVM oracle koltc launcher missing: $KOTC_BIN" >&2; exit 1; }
echo "jvm_oracle_koltc: $KOTC_BIN sha256=$(sha256sum "$KOTC_BIN" | awk '{print $1}')"
head -n 1 "$KOTC_BIN" || true

echo "cmd(jvm-oracle): bash scripts/kolt.sh --exe -o LegacyFib -d $OUT/legacy-fib cases-legacy/Fib.kt"
bash "$ROOT/scripts/kolt.sh" --exe -o LegacyFib -d "$OUT/legacy-fib" "$LEGACY_FIB"
echo "cmd(jvm-oracle): bash scripts/kolt.sh --exe -o LegacySumSquares -d $OUT/legacy-sumSquares cases-legacy/SumSquares.kt"
bash "$ROOT/scripts/kolt.sh" --exe -o LegacySumSquares -d "$OUT/legacy-sumSquares" "$LEGACY_SUM"
[[ -s "$OUT/legacy-fib/LegacyFib.dll" && -s "$OUT/legacy-sumSquares/LegacySumSquares.dll" ]] \
	|| { echo "legacy emit missing" >&2; exit 1; }
if [[ -s "$TRIPWIRE_LOG" ]]; then
	echo "tripwire log non-empty after JVM-oracle segment (unexpected; oracle uses real PATH):" >&2
	cat "$TRIPWIRE_LOG" >&2
	exit 1
fi
echo "stage1_segment_tripwire_after_oracle: clean"

echo "cmd: dotnet build tests/exec-perf-step11/exec-runner -c Release -o $OUT/exec-runner (step-11 prepare form; project obj/ is gitignored)"
dotnet build "$ROOT/tests/exec-perf-step11/exec-runner" -c Release \
	-o "$OUT/exec-runner" -v q --nologo

echo "prepared artifacts:"
sha256sum "$OUT/stage1-fib/app/FibProgram.dll" "$OUT/stage1-sum-squares/app/SumSquaresProgram.dll" \
	"$OUT/legacy-fib/LegacyFib.dll" "$OUT/legacy-sumSquares/LegacySumSquares.dll" \
	"$CORE_OUT/Kolt.Semantic.dll" "$ROOT/build/bir2cir-bin/bir2cir.dll" \
	"$ROOT/build/ilemit-bin/ilemit.dll" "$OUT/exec-runner/ExecRunner.dll"
ls -l "$OUT/stage1-fib/app/FibProgram.dll" "$OUT/stage1-sum-squares/app/SumSquaresProgram.dll" \
	"$OUT/legacy-fib/LegacyFib.dll" "$OUT/legacy-sumSquares/LegacySumSquares.dll"
date -u +"finished_utc=%Y-%m-%dT%H:%M:%SZ"
echo "PREPARE_DONE"
