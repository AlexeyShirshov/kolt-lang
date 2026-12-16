#!/usr/bin/env bash
# Focused issue-93 Step S3 gate: explicit in-process direct Fib CIL/PE emission slice
# (S3.1 route/provenance, S3.2 executable Fib contract on the direct output, S3.3 default
# preservation and explicit failure for unsupported/incomplete/incompatible selection).
#
# Requires the already-built stage-0 semantic core (or builds it with JAVA_HOME when
# missing) and the MSBuild-selected target compile-reference set. Stage-1 CLI runs execute
# JVM-free under a sanitized environment with tripwires for legacy/foreign tools.
set -euo pipefail
SOURCE="${BASH_SOURCE[0]:-$0}"
ROOT="$(cd -- "$(dirname -- "$SOURCE")/../.." && pwd -P)"
source "$ROOT/scripts/lib.sh"

HERE="$ROOT/tests/semantic-core"
FIXTURES="$HERE/fixtures"
OUT_DIR="${KOLT_SEMANTIC_OUT:-$ROOT/build/semantic-core}"
CORE_DLL="$OUT_DIR/Kolt.Semantic.dll"
CLR_WORK="$OUT_DIR/clr-fixture"

if [[ ! -s "$CORE_DLL" ]]; then
	if [[ -n "${JAVA_HOME:-}" && -x "$JAVA_HOME/bin/java" ]]; then
		export PATH="$JAVA_HOME/bin:$PATH"
	elif ! command -v java >/dev/null 2>&1; then
		die "semantic-core build needs JAVA_HOME or java on PATH (koltc requires a JDK 25 runtime)"
	fi
	echo "semantic-core not built at $CORE_DLL; running stage-0 build"
	timeout 1200 bash "$ROOT/src/compiler/semantic-core/build.sh"
fi
[[ -s "$CORE_DLL" ]] || die "stage-0 semantic core did not produce $CORE_DLL"

if [[ ! -f "$CLR_WORK/compile-refs.txt" || ! -s "$CLR_WORK/ref/TargetLibrary.dll" ]]; then
	mkdir -p "$CLR_WORK/ref" "$CLR_WORK/runtime"
	dotnet build "$HERE/clr-library/ref/TargetLibrary.Ref.csproj" -c Release -o "$CLR_WORK/ref" -v q --nologo \
		-p:BaseIntermediateOutputPath="$CLR_WORK/obj/ref/" -p:BaseOutputPath="$CLR_WORK/bin/ref/"
	dotnet build "$HERE/clr-library/runtime/TargetLibrary.Runtime.csproj" -c Release -o "$CLR_WORK/runtime" -v q --nologo \
		-p:BaseIntermediateOutputPath="$CLR_WORK/obj/runtime/" -p:BaseOutputPath="$CLR_WORK/bin/runtime/"
	CLR_REF_DLL="$CLR_WORK/ref/TargetLibrary.dll"
	[[ -s "$CLR_REF_DLL" ]] || die "target CLR fixture was not built"
	TARGET_CONTEXT_PROJ="$HERE/clr-library/TargetContext.ktproj"
	TARGET_CONTEXT_PROPS=(
		-p:TargetLibraryRef="$CLR_REF_DLL"
		-p:BaseIntermediateOutputPath="$CLR_WORK/obj/context/"
		-p:BaseOutputPath="$CLR_WORK/bin/context/"
	)
	dotnet restore "$TARGET_CONTEXT_PROJ" "${TARGET_CONTEXT_PROPS[@]}" -v q --nologo
	dotnet msbuild "$TARGET_CONTEXT_PROJ" -nologo -t:DumpSemanticCompileRefs \
		-p:SemanticCompileRefsFile="$CLR_WORK/compile-refs.txt" \
		-p:IncludeTargetLibrary=true "${TARGET_CONTEXT_PROPS[@]}"
fi
[[ -s "$CLR_WORK/compile-refs.txt" ]] || die "missing MSBuild-selected compile-refs set at $CLR_WORK/compile-refs.txt"
CLR_COMPILE_REFS="$(paste -sd ';' "$CLR_WORK/compile-refs.txt")"

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
TRIPWIRE="$WORK/tripwire"
TRIPWIRE_LOG="$WORK/tripwire.log"
: > "$TRIPWIRE_LOG"
mkdir -p "$TRIPWIRE"
for tool in java koltc gradle gradlew dll2klib bir2cir ilemit; do
	cat > "$TRIPWIRE/$tool" <<'EOF'
#!/usr/bin/env bash
echo "$(basename "$0") invoked: $*" >> "$KOLT_SEMANTIC_TRIPWIRE"
exit 127
EOF
	chmod +x "$TRIPWIRE/$tool"
done

DOTNET_BIN="$(command -v dotnet)"
DOTNET_DIR="$(dirname "$DOTNET_BIN")"
SAN_PATH="$TRIPWIRE:$DOTNET_DIR:/usr/bin:/bin"

run_cli() { # <out-file> <cwd> <core-args...>
	local out_file="$1"
	local cwd="$2"
	shift 2
	local rc=0
	(cd "$cwd" && timeout 120 env -i \
		PATH="$SAN_PATH" \
		HOME="$HOME" \
		DOTNET_ROOT="$DOTNET_DIR" \
		DOTNET_CLI_TELEMETRY_OPTOUT=1 \
		DOTNET_NOLOGO=1 \
		DOTNET_GCHeapHardLimit=0x80000000 \
		DOTNET_gcServer=0 \
		KOLT_SEMANTIC_TRIPWIRE="$TRIPWIRE_LOG" \
		"$DOTNET_BIN" "$CORE_DLL" "$@" >"$out_file" 2>&1) || rc=$?
	return "$rc"
}

run_case() { # <name> <core-args...>
	local name="$1"
	shift
	local dir="$WORK/$name"
	mkdir -p "$dir/cwd" "$dir/out"
	local rc=0
	if run_cli "$dir/out.log" "$dir/cwd" "$@"; then
		rc=0
	else
		rc=$?
	fi
	printf '%s\n' "$rc" > "$dir/rc"
	echo "case=$name rc=$rc log=$dir/out.log"
}

FIB="$FIXTURES/positive/fib.kolt"
ADD="$FIXTURES/clr/positive/add.kolt"
SHORT="$FIXTURES/step12/positive/shortcircuit-main.kolt"
NEGATIVE="$FIXTURES/negative/missing-return.kolt"

run_case default-model "$FIB" --compile-refs "$CLR_COMPILE_REFS"
run_case default-bir "$FIB" --compile-refs "$CLR_COMPILE_REFS" --emit-bir "$WORK/default-bir/out/fib.bir.json"
run_case experimental-s2-fib "$FIB" --compile-refs "$CLR_COMPILE_REFS" --experimental-intake
run_case direct-fib "$FIB" --compile-refs "$CLR_COMPILE_REFS" --experimental-direct-pe "$WORK/direct-fib/out/FibProgram.dll"
run_case direct-fib-repeat "$FIB" --compile-refs "$CLR_COMPILE_REFS" --experimental-direct-pe "$WORK/direct-fib-repeat/out/FibProgram.dll"
run_case direct-unsupported-clr "$ADD" --compile-refs "$CLR_COMPILE_REFS" --experimental-direct-pe "$WORK/direct-unsupported-clr/out/Add.dll"
run_case direct-unsupported-multifile "$FIXTURES/step08/app/main.kolt" "$FIXTURES/step08/library/math.kolt" --compile-refs "$CLR_COMPILE_REFS" --experimental-direct-pe "$WORK/direct-unsupported-multifile/out/Multiple.dll"
run_case direct-unsupported-stdlib "$SHORT" --compile-refs "$CLR_COMPILE_REFS" --experimental-direct-pe "$WORK/direct-unsupported-stdlib/out/Main.dll"
run_case direct-incompatible "$FIB" --compile-refs "$CLR_COMPILE_REFS" --experimental-direct-pe "$WORK/direct-incompatible/out/x.dll" --emit-bir "$WORK/direct-incompatible/should-not-exist.bir.json"
run_case direct-incompatible-intake "$FIB" --compile-refs "$CLR_COMPILE_REFS" --experimental-direct-pe "$WORK/direct-incompatible-intake/out/x.dll" --experimental-intake
run_case direct-incomplete "$NEGATIVE" --experimental-direct-pe "$WORK/direct-incomplete/out/Missing.dll"

if [[ -s "$TRIPWIRE_LOG" ]]; then
	echo "run-s3-direct: legacy/foreign tool tripwire was invoked:" >&2
	cat "$TRIPWIRE_LOG" >&2
	exit 1
fi

RUNNER_OUT="$WORK/stage1-runner"
dotnet build "$HERE/stage1-runner/Stage1Runner.csproj" -c Release -o "$RUNNER_OUT" -v q --nologo \
	-p:BaseIntermediateOutputPath="$WORK/stage1-runner-obj/" -p:BaseOutputPath="$WORK/stage1-runner-bin/" > "$WORK/runner-build.log" 2>&1
dotnet "$RUNNER_OUT/Stage1Runner.dll" inspect "$WORK/direct-fib/out/FibProgram.dll" > "$WORK/direct-fib-inspect.log" 2>&1
dotnet "$RUNNER_OUT/Stage1Runner.dll" run "$WORK/direct-fib/out" FibProgram.dll FibKt fib 55 int:10 > "$WORK/direct-fib-run.log" 2>&1

python3 "$HERE/verify_s3_direct.py" "$WORK" "$FIB" "$ADD" "$FIXTURES/positive/sum-squares.kolt" "$SHORT" "$NEGATIVE" "$CLR_WORK/compile-refs.txt"
echo "run-s3-direct: GREEN (default/S2 preserved; direct Fib PE + route/provenance; unsupported/incomplete/incompatible explicit fail; 11 cases)"
