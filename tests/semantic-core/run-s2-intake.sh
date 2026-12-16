#!/usr/bin/env bash
# Focused issue-93 Step S2 gate: explicit in-process #61 bound-model handoff for Fib and
# experimental-route isolation/default preservation.
#
# Requires an already-built stage-0 semantic core (built by build.sh if missing) and the
# MSBuild-selected target compile-reference set (built here if missing). Stage-1 CLI runs
# execute JVM-free under a sanitized environment with tripwires for legacy/foreign tools.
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
	mkdir -p "$dir/cwd"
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
NEGATIVE="$FIXTURES/negative/missing-return.kolt"

run_case default-model "$FIB" --compile-refs "$CLR_COMPILE_REFS"
run_case default-bir "$FIB" --compile-refs "$CLR_COMPILE_REFS" --emit-bir "$WORK/default-bir/fib.bir.json"
run_case experimental-fib "$FIB" --compile-refs "$CLR_COMPILE_REFS" --experimental-intake
run_case experimental-fib-repeat "$FIB" --compile-refs "$CLR_COMPILE_REFS" --experimental-intake
run_case experimental-unsupported "$ADD" --compile-refs "$CLR_COMPILE_REFS" --experimental-intake
run_case experimental-incompatible "$FIB" --compile-refs "$CLR_COMPILE_REFS" --experimental-intake --emit-bir "$WORK/experimental-incompatible/should-not-exist.bir.json"
run_case experimental-incomplete "$NEGATIVE" --experimental-intake

if [[ -s "$TRIPWIRE_LOG" ]]; then
	echo "run-s2-intake: legacy/foreign tool tripwire was invoked:" >&2
	cat "$TRIPWIRE_LOG" >&2
	exit 1
fi

python3 "$HERE/verify_s2_intake.py" "$WORK" "$FIB" "$ADD" "$NEGATIVE" "$CLR_WORK/compile-refs.txt"
echo "run-s2-intake: GREEN (default model/--emit-bir unchanged; explicit experimental Fib handoff S2.1; isolation explicit-fail S2.2; 7 cases)"
