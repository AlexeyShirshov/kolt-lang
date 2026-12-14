#!/usr/bin/env bash
# Step-04 stage-1 gate for issue-61.
#
# Stage 0 (Java/koltc/Gradle/KLIB projection allowed, recorded): build the Kolt-authored
# semantic core + temporary BIR bridge with the inherited toolchain, build the ordinary CLR
# target reference/runtime library, select the target compile-reference set through the
# existing SDK/MSBuild target, and build the test-only stage-1 runner.
# Stage 1 (sanitized, JVM-free): compile real .kolt sources through the compiled semantic
# core -> explicit --emit-bir bridge -> bir2cir -> ilemit, inspect the emitted assembly and
# execute it against the target runtime twin; assert source-located refusal with no BIR or
# assembly output and no legacy-frontend substitution.
set -euo pipefail
SOURCE="${BASH_SOURCE[0]:-$0}"
ROOT="$(cd -- "$(dirname -- "$SOURCE")/../.." && pwd -P)"
source "$ROOT/scripts/lib.sh"

HERE="$ROOT/tests/semantic-core"
FIXTURES="$HERE/fixtures"
OUT_DIR="${KOLT_SEMANTIC_OUT:-$ROOT/build/semantic-core}"
CORE_DLL="$OUT_DIR/Kolt.Semantic.dll"
CLR_WORK="$OUT_DIR/clr-fixture"
BIR2CIR_DLL="$ROOT/build/bir2cir-bin/bir2cir.dll"
ILEMIT_DLL="$ROOT/build/ilemit-bin/ilemit.dll"

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
STAGE1="$WORK/stage1"
mkdir -p "$STAGE1"

# ---- stage 0: build core + bridge, target fixture, compile refs and test runner ----------------
if [[ -n "${JAVA_HOME:-}" && -x "$JAVA_HOME/bin/java" ]]; then
	export PATH="$JAVA_HOME/bin:$PATH"
elif ! command -v java >/dev/null 2>&1; then
	echo "semantic-core-stage1: stage-0 build needs JAVA_HOME or java on PATH" >&2
	exit 1
fi
echo "== semantic-core-stage1: stage-0 build (Java allowed, recorded) =="
echo "cmd: timeout 1200 bash $ROOT/src/compiler/semantic-core/build.sh"
timeout 1200 bash "$ROOT/src/compiler/semantic-core/build.sh"
[[ -s "$CORE_DLL" ]] || die "stage-0 build did not produce $CORE_DLL"
[[ -s "$BIR2CIR_DLL" && -s "$ILEMIT_DLL" ]] || die "pre-built backend tools are missing"
echo "built: $CORE_DLL ($(wc -c < "$CORE_DLL") bytes)"

echo "== semantic-core-stage1: stage-0 target CLR fixture + MSBuild compile references =="
rm -rf "$CLR_WORK"
mkdir -p "$CLR_WORK/ref" "$CLR_WORK/runtime"
dotnet build "$HERE/clr-library/ref/TargetLibrary.Ref.csproj" -c Release -o "$CLR_WORK/ref" -v q --nologo \
	-p:BaseIntermediateOutputPath="$CLR_WORK/obj/ref/" -p:BaseOutputPath="$CLR_WORK/bin/ref/"
dotnet build "$HERE/clr-library/runtime/TargetLibrary.Runtime.csproj" -c Release -o "$CLR_WORK/runtime" -v q --nologo \
	-p:BaseIntermediateOutputPath="$CLR_WORK/obj/runtime/" -p:BaseOutputPath="$CLR_WORK/bin/runtime/"
CLR_REF_DLL="$CLR_WORK/ref/TargetLibrary.dll"
CLR_RUNTIME_DLL="$CLR_WORK/runtime/TargetLibrary.dll"
[[ -s "$CLR_REF_DLL" && -s "$CLR_RUNTIME_DLL" ]] || die "target CLR fixtures were not built"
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
grep -Fqx "$CLR_REF_DLL" "$CLR_WORK/compile-refs.txt" \
	|| die "MSBuild-selected compile references did not include the target reference assembly"
if grep -Fqx "$CLR_RUNTIME_DLL" "$CLR_WORK/compile-refs.txt"; then
	die "MSBuild-selected compile references unexpectedly included the runtime twin"
fi
grep -Fq "/packs/Microsoft.NETCore.App.Ref/" "$CLR_WORK/compile-refs.txt" \
	|| die "MSBuild-selected compile references did not include the SDK targeting pack"
CLR_COMPILE_REFS="$(paste -sd ';' "$CLR_WORK/compile-refs.txt")"
echo "target_compile_refs: count=$(wc -l < "$CLR_WORK/compile-refs.txt") sha256=$(sha256sum "$CLR_WORK/compile-refs.txt" | awk '{print $1}') target_ref=$CLR_REF_DLL runtime_twin=$CLR_RUNTIME_DLL"

RUNNER_OUT="$WORK/stage1-runner"
dotnet build "$HERE/stage1-runner/Stage1Runner.csproj" -c Release -o "$RUNNER_OUT" -v q --nologo \
	-p:BaseIntermediateOutputPath="$WORK/stage1-runner-obj/" -p:BaseOutputPath="$WORK/stage1-runner-bin/"
RUNNER_DLL="$RUNNER_OUT/Stage1Runner.dll"
[[ -s "$RUNNER_DLL" ]] || die "stage-1 runner was not built"

# ---- stage 1: sanitized compiler path with tripwires (no Java/koltc/Gradle/KLIB projection) ----
DOTNET_BIN="$(command -v dotnet)"
DOTNET_DIR="$(dirname "$DOTNET_BIN")"
TRIPWIRE="$WORK/tripwire"
TRIPWIRE_LOG="$WORK/tripwire.log"
: > "$TRIPWIRE_LOG"
mkdir -p "$TRIPWIRE"
for tool in java koltc gradle gradlew dll2klib; do
	cat > "$TRIPWIRE/$tool" <<'EOF'
#!/usr/bin/env bash
echo "$(basename "$0") invoked: $*" >> "$KOLT_SEMANTIC_TRIPWIRE"
exit 127
EOF
	chmod +x "$TRIPWIRE/$tool"
done
SAN_PATH="$TRIPWIRE:$DOTNET_DIR:/usr/bin:/bin"
echo "== semantic-core-stage1: stage-1 controls (JVM-free, no stage-0 toolchain) =="
for tool in java koltc gradle dll2klib; do
	resolved="$(env -i PATH="$SAN_PATH" /bin/bash -c "command -v $tool")"
	[[ "$resolved" == "$TRIPWIRE/$tool" ]] || die "$tool tripwire not first on sanitized PATH (got $resolved)"
done
echo "control: java=$TRIPWIRE/java koltc=$TRIPWIRE/koltc gradle=$TRIPWIRE/gradle dll2klib=$TRIPWIRE/dll2klib JAVA_HOME=<unset in sanitized env>"

STAGE1_MARKER="$WORK/target-code-executed.marker"
rm -f "$STAGE1_MARKER"
run_stage1() { # <output-file> <argv...>
	local output_file="$1"
	shift
	local marker="${STAGE1_MARKER:-$WORK/target-code-executed.marker}"
	local rc=0
	timeout 120 env -i \
		PATH="$SAN_PATH" \
		HOME="$HOME" \
		DOTNET_ROOT="$DOTNET_DIR" \
		DOTNET_CLI_TELEMETRY_OPTOUT=1 \
		DOTNET_NOLOGO=1 \
		DOTNET_GCHeapHardLimit=0x80000000 \
		DOTNET_gcServer=0 \
		KOLT_SEMANTIC_TRIPWIRE="$TRIPWIRE_LOG" \
		KOLT_SEMANTIC_METADATA_MARKER="$marker" \
		"$DOTNET_BIN" "$@" >"$output_file" 2>&1 || rc=$?
	return "$rc"
}

compile_and_emit() { # <case> <source> <assembly-name> <type> <runner-args...>
	local case_name="$1"
	local source="$2"
	local assembly_name="$3"
	local case_dir="$STAGE1/$case_name"
	mkdir -p "$case_dir/cir" "$case_dir/app"
	local bir="$case_dir/$(basename "${source%.kolt}").bir.json"
	local rc=0
	run_stage1 "$case_dir/adapter.log" "$CORE_DLL" "$source" --compile-refs "$CLR_COMPILE_REFS" --emit-bir "$bir" || rc=$?
	echo "case=$case_name stage1-adapter rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$case_dir/adapter.log"; die "$case_name: adapter failed"; }
	[[ -s "$bir" ]] || die "$case_name: adapter did not write BIR"
	python3 "$HERE/verify_stage1.py" bir "$bir" "$case_name"
	rc=0
	run_stage1 "$case_dir/bir2cir.log" "$BIR2CIR_DLL" "$case_dir/cir" --compile-refs "$CLR_COMPILE_REFS" "$bir" || rc=$?
	echo "case=$case_name stage1-bir2cir rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$case_dir/bir2cir.log"; die "$case_name: bir2cir failed"; }
	python3 "$HERE/verify_stage1.py" cir "$case_dir/cir" "$case_name"
	rc=0
	run_stage1 "$case_dir/ilemit.log" "$ILEMIT_DLL" "$case_dir/app" "$assembly_name" \
		--compile-refs "$CLR_COMPILE_REFS" --runtime-refs "$CLR_RUNTIME_DLL" \
		--target-framework-moniker ".NETCoreApp,Version=v10.0" "$case_dir/cir/"*.cir.json || rc=$?
	echo "case=$case_name stage1-ilemit rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$case_dir/ilemit.log"; die "$case_name: ilemit failed"; }
	[[ -s "$case_dir/app/$assembly_name.dll" ]] || die "$case_name: ilemit did not emit $assembly_name.dll"
	cp "$CLR_RUNTIME_DLL" "$case_dir/app/TargetLibrary.dll"
	[[ ! -e "$STAGE1_MARKER" ]] || die "$case_name: target code executed during compilation"
}

echo "== semantic-core-stage1: add.kolt (Int, Int) -> CIL -> execution =="
ADD_SOURCE="$FIXTURES/clr/positive/add.kolt"
compile_and_emit add "$ADD_SOURCE" AddProgram
python3 "$HERE/verify.py" positive-clr "$ADD_SOURCE" "$STAGE1/add/adapter.log" Add "Add(Int, Int): Int" TargetLibrary 1.0.0.0 TargetLib.MathOps "Add(System.Int32, System.Int32): System.Int32" "Add(left, right)" "Int,Int"
python3 "$HERE/verify.py" positive "$ADD_SOURCE" "$STAGE1/add/adapter.log"
rc=0
run_stage1 "$STAGE1/add/inspect.log" "$RUNNER_DLL" inspect "$STAGE1/add/app/AddProgram.dll" || rc=$?
echo "case=add stage1-inspect rc=$rc"
[[ "$rc" -eq 0 ]] || die "add: inspection failed"
sed 's/^/  | /' "$STAGE1/add/inspect.log"
grep -Fq "MEMBERREF parent=TargetLib.MathOps name=Add sig=(System.Int32,System.Int32):System.Int32" "$STAGE1/add/inspect.log" \
	|| die "add: emitted assembly lost exact MemberRef identity"
grep -Fq "target=TargetLib.MathOps.Add sig=(System.Int32,System.Int32):System.Int32" "$STAGE1/add/inspect.log" \
	|| die "add: emitted IL call does not target the exact selected MemberRef"
[[ ! -e "$STAGE1_MARKER" ]] || die "add: inspection unexpectedly executed target code"
rc=0
run_stage1 "$STAGE1/add/run.log" "$RUNNER_DLL" run "$STAGE1/add/app" AddProgram.dll AddKt sum 42 int:20 int:22 || rc=$?
echo "case=add stage1-run rc=$rc"
sed 's/^/  | /' "$STAGE1/add/run.log"
[[ "$rc" -eq 0 ]] || die "add: execution did not produce expected result"
grep -Fq "RESULT=42 EXPECTED=42" "$STAGE1/add/run.log" || die "add: missing expected result line"
[[ -e "$STAGE1_MARKER" ]] || die "add: target runtime assembly did not execute"
grep -Fqx "module-load" "$STAGE1_MARKER" || die "add: target module initializer was not observed"
grep -Fqx "Add" "$STAGE1_MARKER" || die "add: target Add body was not observed"

echo "== semantic-core-stage1: choose-bool.kolt (Boolean) -> CIL -> execution (exact overload) =="
STAGE1_MARKER="$WORK/choose-bool.marker"
rm -f "$STAGE1_MARKER"
CHOOSE_SOURCE="$FIXTURES/clr/positive/choose-bool.kolt"
compile_and_emit choose-bool "$CHOOSE_SOURCE" ChooseBoolProgram
python3 "$HERE/verify.py" positive-clr "$CHOOSE_SOURCE" "$STAGE1/choose-bool/adapter.log" Choose "Choose(Boolean): Int" TargetLibrary 1.0.0.0 TargetLib.MathOps "Choose(System.Boolean): System.Int32" "Choose(flag)" "Boolean"
python3 "$HERE/verify.py" positive "$CHOOSE_SOURCE" "$STAGE1/choose-bool/adapter.log"
rc=0
run_stage1 "$STAGE1/choose-bool/inspect.log" "$RUNNER_DLL" inspect "$STAGE1/choose-bool/app/ChooseBoolProgram.dll" || rc=$?
echo "case=choose-bool stage1-inspect rc=$rc"
[[ "$rc" -eq 0 ]] || die "choose-bool: inspection failed"
grep -Fq "MEMBERREF parent=TargetLib.MathOps name=Choose sig=(System.Boolean):System.Int32" "$STAGE1/choose-bool/inspect.log" \
	|| die "choose-bool: emitted assembly lost exact MemberRef identity"
grep -Fq "target=TargetLib.MathOps.Choose sig=(System.Boolean):System.Int32" "$STAGE1/choose-bool/inspect.log" \
	|| die "choose-bool: emitted IL call does not target the exact selected MemberRef"
[[ ! -e "$STAGE1_MARKER" ]] || die "choose-bool: inspection unexpectedly executed target code"
rc=0
run_stage1 "$STAGE1/choose-bool/run.log" "$RUNNER_DLL" run "$STAGE1/choose-bool/app" ChooseBoolProgram.dll ChooseBoolKt byFlag 20 bool:true || rc=$?
echo "case=choose-bool stage1-run rc=$rc"
sed 's/^/  | /' "$STAGE1/choose-bool/run.log"
[[ "$rc" -eq 0 ]] || die "choose-bool: execution did not produce expected result"
grep -Fq "RESULT=20 EXPECTED=20" "$STAGE1/choose-bool/run.log" || die "choose-bool: missing expected result line"
grep -Fqx "Choose(Boolean)" "$STAGE1_MARKER" || die "choose-bool: exact Boolean overload body was not observed"
if grep -Fqx "Choose(Int)" "$STAGE1_MARKER"; then
	die "choose-bool: wrong Int overload executed"
fi

echo "== semantic-core-stage1: refusal path (binding error -> span diagnostic, no BIR/assembly) =="
REFUSAL_DIR="$STAGE1/refusal"
mkdir -p "$REFUSAL_DIR"
STAGE1_MARKER="$WORK/refusal.marker"
rm -f "$STAGE1_MARKER"
WRONG_SOURCE="$FIXTURES/clr/negative/wrong-arity.kolt"
rc=0
run_stage1 "$REFUSAL_DIR/adapter.log" "$CORE_DLL" "$WRONG_SOURCE" --compile-refs "$CLR_COMPILE_REFS" --emit-bir "$REFUSAL_DIR/refused.bir.json" || rc=$?
echo "case=refusal stage1-adapter rc=$rc"
sed 's/^/  | /' "$REFUSAL_DIR/adapter.log"
[[ "$rc" -eq 1 ]] || die "refusal: expected exit 1, got $rc"
python3 "$HERE/verify.py" negative "$WRONG_SOURCE" "$REFUSAL_DIR/adapter.log" KSE0008 "Add(1)" "no applicable public static CLR member"
[[ ! -e "$REFUSAL_DIR/refused.bir.json" ]] || die "refusal: adapter issued a BIR file on a binding error"
if [[ "$(find "$REFUSAL_DIR" -type f ! -name adapter.log | wc -l)" -ne 0 ]]; then
	die "refusal: unexpected output files were issued on a binding error"
fi
[[ ! -e "$STAGE1_MARKER" ]] || die "refusal: target code executed on a binding error"

if [[ -s "$TRIPWIRE_LOG" ]]; then
	echo "semantic-core-stage1: stage-1 execution invoked a prohibited tool:" >&2
	cat "$TRIPWIRE_LOG" >&2
	exit 1
fi
echo "semantic-core-stage1: GREEN (add + choose-bool stage-1 compile -> CIL -> exact execution; refusal no BIR/assembly; java/koltc/gradle/dll2klib tripwire clean)"
