#!/usr/bin/env bash
# Step-04/step-05/step-06/step-07/step-08/step-09/step-14 stage-1 gate for issue-61.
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
PRIVATE_STDLIB_REF="$(grep -F '/Kolt.Private.Stdlib.dll' "$CLR_WORK/compile-refs.txt" | head -n1)"
[[ -s "$PRIVATE_STDLIB_REF" ]] || die "MSBuild-selected compile references did not include Kolt.Private.Stdlib.dll"
echo "target_compile_refs: count=$(wc -l < "$CLR_WORK/compile-refs.txt") sha256=$(sha256sum "$CLR_WORK/compile-refs.txt" | awk '{print $1}') target_ref=$CLR_REF_DLL runtime_twin=$CLR_RUNTIME_DLL private_stdlib=$PRIVATE_STDLIB_REF"

# Step 14 (issue-61 A-06): producer-bearing compile-reference sets are obtained ONLY by
# re-running the DumpSemanticCompileRefs target with the producer as an MSBuild
# Reference (SemanticProducerRef/SemanticProducerRef2 in TargetContext.ktproj), so
# RAR selects the whole set. Never append a producer path to $CLR_COMPILE_REFS after
# selection for a credited consumer case; the paste below only serializes the exact
# file MSBuild wrote.
dump_semantic_refs() { # <out-file> <obj-subdir> <producer1> [producer2]
	local out_file="$1" obj_dir="$2" prod1="$3" prod2="${4:-}"
	local -a props=(
		-p:TargetLibraryRef="$CLR_REF_DLL"
		-p:SemanticCompileRefsFile="$out_file"
		-p:IncludeTargetLibrary=true
		-p:SemanticProducerRef="$prod1"
		-p:BaseIntermediateOutputPath="$CLR_WORK/obj/$obj_dir/"
		-p:BaseOutputPath="$CLR_WORK/bin/$obj_dir/"
	)
	if [[ -n "$prod2" ]]; then
		props+=(-p:SemanticProducerRef2="$prod2")
	fi
	dotnet restore "$TARGET_CONTEXT_PROJ" "${props[@]}" -v q --nologo
	dotnet msbuild "$TARGET_CONTEXT_PROJ" -nologo -t:DumpSemanticCompileRefs "${props[@]}"
	grep -Fqx "$prod1" "$out_file" \
		|| die "MSBuild-selected compile references did not include producer $prod1"
	if [[ -n "$prod2" ]]; then
		grep -Fqx "$prod2" "$out_file" \
			|| die "MSBuild-selected compile references did not include producer $prod2"
	fi
	echo "selected_compile_refs(step14): file=$out_file count=$(wc -l < "$out_file") sha256=$(sha256sum "$out_file" | awk '{print $1}')"
}

RUNNER_OUT="$WORK/stage1-runner"
dotnet build "$HERE/stage1-runner/Stage1Runner.csproj" -c Release -o "$RUNNER_OUT" -v q --nologo \
	-p:BaseIntermediateOutputPath="$WORK/stage1-runner-obj/" -p:BaseOutputPath="$WORK/stage1-runner-bin/"
RUNNER_DLL="$RUNNER_OUT/Stage1Runner.dll"
[[ -s "$RUNNER_DLL" ]] || die "stage-1 runner was not built"

echo "== semantic-core-stage1: stage-0 carrierless identity fixture (step 08 refusal control) =="
CARRIERLESS_WORK="$CLR_WORK/carrierless"
dotnet build "$HERE/carrierless-library/CarrierlessMath.csproj" -c Release -o "$CARRIERLESS_WORK" -v q --nologo \
	-p:BaseIntermediateOutputPath="$CLR_WORK/obj/carrierless/" -p:BaseOutputPath="$CLR_WORK/bin/carrierless/"
CARRIERLESS_DLL="$CARRIERLESS_WORK/CarrierlessMath.dll"
[[ -s "$CARRIERLESS_DLL" ]] || die "carrierless fixture was not built"
echo "carrierless: $CARRIERLESS_DLL ($(wc -c < "$CARRIERLESS_DLL") bytes)"

echo "== semantic-core-stage1: stage-0 malformed-carrier identity fixture (step 12 refusal control) =="
MALFORMED_WORK="$CLR_WORK/malformed"
dotnet build "$HERE/malformed-library/MalformedMath.csproj" -c Release -o "$MALFORMED_WORK" -v q --nologo \
	-p:BaseIntermediateOutputPath="$CLR_WORK/obj/malformed/" -p:BaseOutputPath="$CLR_WORK/bin/malformed/"
MALFORMED_DLL="$MALFORMED_WORK/KoltMathMalformed.dll"
[[ -s "$MALFORMED_DLL" ]] || die "malformed-carrier fixture was not built"
echo "malformed-carrier: $MALFORMED_DLL ($(wc -c < "$MALFORMED_DLL") bytes)"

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

compile_recursive_case() { # <case> <source> <assembly-name> <function> <param> <file-class> <expected-if> <expected-calls>
	local case_name="$1"
	local source="$2"
	local assembly_name="$3"
	local function_name="$4"
	local param_name="$5"
	local file_class="$6"
	local expected_if="$7"
	local expected_calls="$8"
	local case_dir="$STAGE1/$case_name"
	mkdir -p "$case_dir/cir" "$case_dir/app"
	local bir="$case_dir/$(basename "${source%.kolt}").bir.json"
	local rc=0
	run_stage1 "$case_dir/adapter.log" "$CORE_DLL" "$source" --compile-refs "$CLR_COMPILE_REFS" --emit-bir "$bir" || rc=$?
	echo "case=$case_name stage1-adapter rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$case_dir/adapter.log"; die "$case_name: adapter failed"; }
	sed 's/^/  | /' "$case_dir/adapter.log"
	python3 "$HERE/verify_step05.py" model "$source" "$case_dir/adapter.log" "$function_name" "$param_name" "$expected_if" "$expected_calls"
	[[ -s "$bir" ]] || die "$case_name: adapter did not write BIR"
	python3 "$HERE/verify_step05.py" bir "$bir" "$function_name" "$file_class" "$param_name" "$expected_calls"
	rc=0
	run_stage1 "$case_dir/bir2cir.log" "$BIR2CIR_DLL" "$case_dir/cir" --compile-refs "$CLR_COMPILE_REFS" "$bir" || rc=$?
	echo "case=$case_name stage1-bir2cir rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$case_dir/bir2cir.log"; die "$case_name: bir2cir failed"; }
	python3 "$HERE/verify_step05.py" cir "$case_dir/cir" "$function_name" "$file_class" "$expected_calls"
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

compile_array_case() { # <case> <source> <assembly-name> <function> <file-class> <array-var> <index-var> <state-var|-> <get-count>
	local case_name="$1"
	local source="$2"
	local assembly_name="$3"
	local function_name="$4"
	local file_class="$5"
	local array_var="$6"
	local index_var="$7"
	local state_var="$8"
	local get_count="$9"
	local case_dir="$STAGE1/$case_name"
	mkdir -p "$case_dir/cir" "$case_dir/app"
	local bir="$case_dir/$(basename "${source%.kolt}").bir.json"
	local rc=0
	run_stage1 "$case_dir/adapter.log" "$CORE_DLL" "$source" --compile-refs "$CLR_COMPILE_REFS" --emit-bir "$bir" || rc=$?
	echo "case=$case_name stage1-adapter rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$case_dir/adapter.log"; die "$case_name: adapter failed"; }
	sed 's/^/  | /' "$case_dir/adapter.log"
	python3 "$HERE/verify_step06.py" model "$source" "$case_dir/adapter.log" "$function_name" "$PRIVATE_STDLIB_REF"
	[[ -s "$bir" ]] || die "$case_name: adapter did not write BIR"
	python3 "$HERE/verify_step06.py" bir "$bir" "$function_name" "$file_class" "$array_var" "$index_var" "$state_var" "$get_count" "kolt-declaration-v1:fdafaacf0927da3e42dbe0466a3a9ce40128ace7cf6f193430b7637be25e0658"
	rc=0
	run_stage1 "$case_dir/bir2cir.log" "$BIR2CIR_DLL" "$case_dir/cir" --compile-refs "$CLR_COMPILE_REFS" "$bir" || rc=$?
	echo "case=$case_name stage1-bir2cir rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$case_dir/bir2cir.log"; die "$case_name: bir2cir failed"; }
	python3 "$HERE/verify_step06.py" cir "$case_dir/cir" "$function_name" "$file_class" "$array_var" "$index_var" "$state_var" "$get_count"
	rc=0
	run_stage1 "$case_dir/ilemit.log" "$ILEMIT_DLL" "$case_dir/app" "$assembly_name" \
		--compile-refs "$CLR_COMPILE_REFS" --runtime-refs "$CLR_RUNTIME_DLL" \
		--target-framework-moniker ".NETCoreApp,Version=v10.0" "$case_dir/cir/"*.cir.json || rc=$?
	echo "case=$case_name stage1-ilemit rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$case_dir/ilemit.log"; die "$case_name: ilemit failed"; }
	[[ -s "$case_dir/app/$assembly_name.dll" ]] || die "$case_name: ilemit did not emit $assembly_name.dll"
	[[ ! -e "$STAGE1_MARKER" ]] || die "$case_name: target code executed during compilation"
}

array_refusal() { # <case> <source> <expected-id> <expected-token> <expected-message> [compile-refs]
	local case_name="$1"
	local source="$2"
	local expected_id="$3"
	local expected_token="$4"
	local expected_message="$5"
	local refs="${6:-$CLR_COMPILE_REFS}"
	local dir="$STAGE1/refusal-$case_name"
	mkdir -p "$dir"
	STAGE1_MARKER="$WORK/refusal-$case_name.marker"
	rm -f "$STAGE1_MARKER"
	local rc=0
	run_stage1 "$dir/adapter.log" "$CORE_DLL" "$source" --compile-refs "$refs" --emit-bir "$dir/refused.bir.json" || rc=$?
	echo "case=refusal-$case_name stage1-adapter rc=$rc"
	sed 's/^/  | /' "$dir/adapter.log"
	[[ "$rc" -eq 1 ]] || die "refusal-$case_name: expected exit 1, got $rc"
	python3 "$HERE/verify.py" negative "$source" "$dir/adapter.log" "$expected_id" "$expected_token" "$expected_message"
	[[ ! -e "$dir/refused.bir.json" ]] || die "refusal-$case_name: adapter issued a BIR file on a semantic error"
	if [[ "$(find "$dir" -type f ! -name adapter.log | wc -l)" -ne 0 ]]; then
		die "refusal-$case_name: unexpected output files were issued on a semantic error"
	fi
	[[ ! -e "$STAGE1_MARKER" ]] || die "refusal-$case_name: target code executed on a semantic error"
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

echo "== semantic-core-stage1: fib.kolt (Int) recursive branching -> CIL -> execution =="
STAGE1_MARKER="$WORK/fib.marker"
rm -f "$STAGE1_MARKER"
FIB_SOURCE="$FIXTURES/positive/fib.kolt"
compile_recursive_case fib "$FIB_SOURCE" FibProgram fib n FibKt 1 2
rc=0
run_stage1 "$STAGE1/fib/inspect.log" "$RUNNER_DLL" inspect "$STAGE1/fib/app/FibProgram.dll" || rc=$?
echo "case=fib stage1-inspect rc=$rc"
[[ "$rc" -eq 0 ]] || die "fib: inspection failed"
sed 's/^/  | /' "$STAGE1/fib/inspect.log"
grep -Fq "METHOD type=FibKt name=fib sig=(System.Int32):System.Int32" "$STAGE1/fib/inspect.log" \
	|| die "fib: missing emitted method"
grep -Fq "CALLTOKEN type=FibKt method=fib" "$STAGE1/fib/inspect.log" \
	|| die "fib: recursive call missing"
[[ "$(grep -F "CALLTOKEN type=FibKt method=fib" "$STAGE1/fib/inspect.log" | grep -Fc "target=fib")" -eq 2 ]] \
	|| die "fib: expected two direct recursive call tokens"
if grep -Fq "MEMBERREF parent=FibKt name=fib" "$STAGE1/fib/inspect.log"; then
	die "fib: recursive call emitted as MemberRef instead of direct MethodDef"
fi
for spec in "0:0" "1:1" "10:55"; do
	arg="${spec%%:*}"
	expected="${spec##*:}"
	rc=0
	run_stage1 "$STAGE1/fib/run-$arg.log" "$RUNNER_DLL" run "$STAGE1/fib/app" FibProgram.dll FibKt fib "$expected" "int:$arg" || rc=$?
	echo "case=fib run($arg) rc=$rc"
	sed 's/^/  | /' "$STAGE1/fib/run-$arg.log"
	[[ "$rc" -eq 0 ]] || die "fib: execution ($arg) did not produce expected result"
	grep -Fq "RESULT=$expected EXPECTED=$expected" "$STAGE1/fib/run-$arg.log" \
		|| die "fib: missing expected result for $arg"
done

echo "== semantic-core-stage1: triangular.kolt (different function name) -> CIL -> execution =="
STAGE1_MARKER="$WORK/triangular.marker"
rm -f "$STAGE1_MARKER"
TRIANGULAR_SOURCE="$FIXTURES/positive/triangular.kolt"
compile_recursive_case triangular "$TRIANGULAR_SOURCE" TriangularProgram triangular n TriangularKt 1 1
rc=0
run_stage1 "$STAGE1/triangular/inspect.log" "$RUNNER_DLL" inspect "$STAGE1/triangular/app/TriangularProgram.dll" || rc=$?
echo "case=triangular stage1-inspect rc=$rc"
[[ "$rc" -eq 0 ]] || die "triangular: inspection failed"
grep -Fq "METHOD type=TriangularKt name=triangular sig=(System.Int32):System.Int32" "$STAGE1/triangular/inspect.log" \
	|| die "triangular: missing emitted method"
grep -Fq "CALLTOKEN type=TriangularKt method=triangular" "$STAGE1/triangular/inspect.log" \
	|| die "triangular: recursive call missing"
if grep -Fq "MEMBERREF parent=TriangularKt name=triangular" "$STAGE1/triangular/inspect.log"; then
	die "triangular: recursive call emitted as MemberRef instead of direct MethodDef"
fi
rc=0
run_stage1 "$STAGE1/triangular/run.log" "$RUNNER_DLL" run "$STAGE1/triangular/app" TriangularProgram.dll TriangularKt triangular 15 int:5 || rc=$?
echo "case=triangular stage1-run rc=$rc"
sed 's/^/  | /' "$STAGE1/triangular/run.log"
[[ "$rc" -eq 0 ]] || die "triangular: execution did not produce expected result"
grep -Fq "RESULT=15 EXPECTED=15" "$STAGE1/triangular/run.log" || die "triangular: missing expected result line"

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

echo "== semantic-core-stage1: incomplete-return refusal (reachable path without return) =="
INCOMPLETE_DIR="$STAGE1/incomplete-return"
mkdir -p "$INCOMPLETE_DIR"
STAGE1_MARKER="$WORK/incomplete-return.marker"
rm -f "$STAGE1_MARKER"
INCOMPLETE_SOURCE="$FIXTURES/negative/incomplete-return.kolt"
rc=0
run_stage1 "$INCOMPLETE_DIR/adapter.log" "$CORE_DLL" "$INCOMPLETE_SOURCE" --compile-refs "$CLR_COMPILE_REFS" --emit-bir "$INCOMPLETE_DIR/refused.bir.json" || rc=$?
echo "case=incomplete-return stage1-adapter rc=$rc"
sed 's/^/  | /' "$INCOMPLETE_DIR/adapter.log"
[[ "$rc" -eq 1 ]] || die "incomplete-return: expected exit 1, got $rc"
python3 "$HERE/verify.py" negative "$INCOMPLETE_SOURCE" "$INCOMPLETE_DIR/adapter.log" KSE0004 "fun incomplete" "missing return in function 'incomplete'"
[[ ! -e "$INCOMPLETE_DIR/refused.bir.json" ]] || die "incomplete-return: adapter issued a BIR file on a semantic error"
if [[ "$(find "$INCOMPLETE_DIR" -type f ! -name adapter.log | wc -l)" -ne 0 ]]; then
	die "incomplete-return: unexpected output files were issued on a semantic error"
fi
[[ ! -e "$STAGE1_MARKER" ]] || die "incomplete-return: target code executed on a semantic error"

echo "== semantic-core-stage1: sum-squares.kolt (while + locals + IntArray) -> CIL -> execution =="
STAGE1_MARKER="$WORK/sum-squares.marker"
rm -f "$STAGE1_MARKER"
SUM_SQUARES_SOURCE="$FIXTURES/positive/sum-squares.kolt"
compile_array_case sum-squares "$SUM_SQUARES_SOURCE" SumSquaresProgram sumSquares SumSquaresKt values i total 1
rc=0
run_stage1 "$STAGE1/sum-squares/inspect.log" "$RUNNER_DLL" inspect "$STAGE1/sum-squares/app/SumSquaresProgram.dll" || rc=$?
echo "case=sum-squares stage1-inspect rc=$rc"
[[ "$rc" -eq 0 ]] || die "sum-squares: inspection failed"
sed 's/^/  | /' "$STAGE1/sum-squares/inspect.log"
grep -Fq "METHOD type=SumSquaresKt name=sumSquares sig=(System.Int32):System.Int32" "$STAGE1/sum-squares/inspect.log" \
	|| die "sum-squares: missing emitted method"
python3 "$HERE/verify_step06.py" il "$STAGE1/sum-squares/inspect.log" SumSquaresKt sumSquares
[[ ! -e "$STAGE1_MARKER" ]] || die "sum-squares: inspection unexpectedly executed target code"
for spec in "0:0" "3:5" "10:285"; do
	arg="${spec%%:*}"
	expected="${spec##*:}"
	rc=0
	run_stage1 "$STAGE1/sum-squares/run-$arg.log" "$RUNNER_DLL" run "$STAGE1/sum-squares/app" SumSquaresProgram.dll SumSquaresKt sumSquares "$expected" "int:$arg" || rc=$?
	echo "case=sum-squares run($arg) rc=$rc"
	sed 's/^/  | /' "$STAGE1/sum-squares/run-$arg.log"
	[[ "$rc" -eq 0 ]] || die "sum-squares: execution ($arg) did not produce expected result"
	grep -Fq "RESULT=$expected EXPECTED=$expected" "$STAGE1/sum-squares/run-$arg.log" \
		|| die "sum-squares: missing expected result for $arg"
done
[[ ! -e "$STAGE1_MARKER" ]] || die "sum-squares: target library code unexpectedly executed"

echo "== semantic-core-stage1: array-loop.kolt (different function name/shape) -> CIL -> execution =="
STAGE1_MARKER="$WORK/array-loop.marker"
rm -f "$STAGE1_MARKER"
ARRAY_LOOP_SOURCE="$FIXTURES/positive/array-loop.kolt"
compile_array_case array-loop "$ARRAY_LOOP_SOURCE" ArrayLoopProgram windowSum ArrayLoopKt buffer k - 2
rc=0
run_stage1 "$STAGE1/array-loop/inspect.log" "$RUNNER_DLL" inspect "$STAGE1/array-loop/app/ArrayLoopProgram.dll" || rc=$?
echo "case=array-loop stage1-inspect rc=$rc"
[[ "$rc" -eq 0 ]] || die "array-loop: inspection failed"
sed 's/^/  | /' "$STAGE1/array-loop/inspect.log"
grep -Fq "METHOD type=ArrayLoopKt name=windowSum sig=(System.Int32):System.Int32" "$STAGE1/array-loop/inspect.log" \
	|| die "array-loop: missing emitted method"
python3 "$HERE/verify_step06.py" il "$STAGE1/array-loop/inspect.log" ArrayLoopKt windowSum
rc=0
run_stage1 "$STAGE1/array-loop/run.log" "$RUNNER_DLL" run "$STAGE1/array-loop/app" ArrayLoopProgram.dll ArrayLoopKt windowSum 19 int:5 || rc=$?
echo "case=array-loop stage1-run rc=$rc"
sed 's/^/  | /' "$STAGE1/array-loop/run.log"
[[ "$rc" -eq 0 ]] || die "array-loop: execution did not produce expected result"
grep -Fq "RESULT=19 EXPECTED=19" "$STAGE1/array-loop/run.log" || die "array-loop: missing expected result line"
[[ ! -e "$STAGE1_MARKER" ]] || die "array-loop: target library code unexpectedly executed"

echo "== semantic-core-stage1: IntArray typed refusals (span diagnostic, no BIR/assembly) =="
array_refusal array-index-type "$FIXTURES/negative/array-index-type.kolt" KSE0014 "true" "array index must be Int"
array_refusal array-value-type "$FIXTURES/negative/array-value-type.kolt" KSE0015 "false" "array element value must be Int"
array_refusal array-read-index-type "$FIXTURES/negative/array-read-index-type.kolt" KSE0014 "false" "array index must be Int"

echo "== semantic-core-stage1: stdlib metadata control (no Kolt.Private.Stdlib -> KSE0019, no guessing) =="
NO_PRIVATE_REFS_FILE="$WORK/compile-refs-no-private-stdlib.txt"
grep -v -F '/Kolt.Private.Stdlib.dll' "$CLR_WORK/compile-refs.txt" > "$NO_PRIVATE_REFS_FILE"
if grep -Fq '/Kolt.Private.Stdlib.dll' "$NO_PRIVATE_REFS_FILE"; then
	die "stdlib control: failed to remove Kolt.Private.Stdlib.dll from compile references"
fi
grep -Fq '/Kolt.Stdlib.dll' "$NO_PRIVATE_REFS_FILE" \
	|| die "stdlib control: runtime Kolt.Stdlib.dll was not in the filtered reference set"
NO_PRIVATE_REFS="$(paste -sd ';' "$NO_PRIVATE_REFS_FILE")"
STAGE1_MARKER="$WORK/refusal-stdlib-absent.marker"
rm -f "$STAGE1_MARKER"
array_refusal stdlib-absent "$SUM_SQUARES_SOURCE" KSE0019 "IntArray(n)" "not found in Kolt.Private.Stdlib within target compile references" "$NO_PRIVATE_REFS"

echo "== semantic-core-stage1: two-file/two-package program with println(Int) (step 07) =="
STEP07_FIXTURES="$FIXTURES/step07"
STEP07_RUNTIME_STDLIB="$ROOT/build/clr-stdlib-rt/dll/Kolt.Stdlib.dll"
[[ -s "$STEP07_RUNTIME_STDLIB" ]] || die "step07: runtime Kolt.Stdlib.dll is missing: $STEP07_RUNTIME_STDLIB"

step07_compile_and_run() { # <case_name> <source...>
	local case_name="$1"
	shift
	local case_dir="$STAGE1/$case_name"
	mkdir -p "$case_dir/bir" "$case_dir/cir" "$case_dir/app"
	local marker="$WORK/$case_name.marker"
	rm -f "$marker"
	STAGE1_MARKER="$marker"
	local rc=0
	run_stage1 "$case_dir/adapter.log" "$CORE_DLL" "$@" --compile-refs "$CLR_COMPILE_REFS" --emit-bir-dir "$case_dir/bir" || rc=$?
	echo "case=$case_name stage1-adapter rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$case_dir/adapter.log"; die "$case_name: adapter failed"; }
	python3 "$HERE/verify_step07.py" model "$STEP07_FIXTURES/main.kolt" "$STEP07_FIXTURES/math.kolt" "$case_dir/adapter.log" "$PRIVATE_STDLIB_REF"
	python3 "$HERE/verify_step07.py" bir "$case_dir/bir" "$STEP07_FIXTURES/main.kolt"
	rc=0
	run_stage1 "$case_dir/bir2cir.log" "$BIR2CIR_DLL" "$case_dir/cir" --compile-refs "$CLR_COMPILE_REFS" "$case_dir/bir/"*.bir.json || rc=$?
	echo "case=$case_name stage1-bir2cir rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$case_dir/bir2cir.log"; die "$case_name: bir2cir failed"; }
	python3 "$HERE/verify_step07.py" cir "$case_dir/cir"
	rc=0
	run_stage1 "$case_dir/ilemit.log" "$ILEMIT_DLL" "$case_dir/app" MultiFileProgram 		--compile-refs "$CLR_COMPILE_REFS" --runtime-refs "$CLR_RUNTIME_DLL;$STEP07_RUNTIME_STDLIB" 		--target-framework-moniker ".NETCoreApp,Version=v10.0" "$case_dir/cir/"*.cir.json || rc=$?
	echo "case=$case_name stage1-ilemit rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$case_dir/ilemit.log"; die "$case_name: ilemit failed"; }
	[[ -s "$case_dir/app/MultiFileProgram.dll" ]] || die "$case_name: ilemit did not emit MultiFileProgram.dll"
	cp "$CLR_RUNTIME_DLL" "$case_dir/app/TargetLibrary.dll"
	cp "$STEP07_RUNTIME_STDLIB" "$case_dir/app/Kolt.Stdlib.dll"
	printf '{"runtimeOptions":{"tfm":"net10.0","framework":{"name":"Microsoft.NETCore.App","version":"10.0.0"}}}\n' \
		> "$case_dir/app/MultiFileProgram.runtimeconfig.json"
	[[ ! -e "$marker" ]] || die "$case_name: target code executed during compilation"
	rc=0
	run_stage1 "$case_dir/inspect.log" "$RUNNER_DLL" inspect "$case_dir/app/MultiFileProgram.dll" || rc=$?
	echo "case=$case_name stage1-inspect rc=$rc"
	[[ "$rc" -eq 0 ]] || die "$case_name: inspection failed"
	sed 's/^/  | /' "$case_dir/inspect.log"
	python3 "$HERE/verify_step07.py" il "$case_dir/inspect.log"
	rc=0
	run_stage1 "$case_dir/run.log" "$case_dir/app/MultiFileProgram.dll" || rc=$?
	echo "case=$case_name stage1-run rc=$rc"
	sed 's/^/  | /' "$case_dir/run.log"
	[[ "$rc" -eq 0 ]] || die "$case_name: execution did not produce observable output"
	[[ "$(cat "$case_dir/run.log")" == "285" ]] || die "$case_name: expected observable stdout line 285"
	[[ ! -e "$marker" ]] || die "$case_name: target library code unexpectedly executed"
}

step07_compile_and_run step07-forward "$STEP07_FIXTURES/main.kolt" "$STEP07_FIXTURES/math.kolt"
step07_compile_and_run step07-reverse "$STEP07_FIXTURES/math.kolt" "$STEP07_FIXTURES/main.kolt"
cmp "$STAGE1/step07-forward/adapter.log" "$STAGE1/step07-reverse/adapter.log" \
	|| die "step07: model output differs by input file order"
for bir_file in main.bir.json math.bir.json; do
	cmp "$STAGE1/step07-forward/bir/$bir_file" "$STAGE1/step07-reverse/bir/$bir_file" \
		|| die "step07: $bir_file differs by input file order"
done
echo "step07: forward/reverse input order identical model+BIR; observable stdout=285"

step07_refusal() { # <case_name> <expected_id> <expected_token> <expected_message> <refs_mode> <source...>
	local case_name="$1"
	local expected_id="$2"
	local expected_token="$3"
	local expected_message="$4"
	local refs_mode="$5"
	shift 5
	local -a sources=("$@")
	local refs="$CLR_COMPILE_REFS"
	if [[ "$refs_mode" == "no-private" ]]; then
		refs="$NO_PRIVATE_REFS"
	fi
	local dir="$STAGE1/step07-refusal-$case_name"
	mkdir -p "$dir/bir"
	local marker="$WORK/step07-refusal-$case_name.marker"
	rm -f "$marker"
	STAGE1_MARKER="$marker"
	local rc=0
	run_stage1 "$dir/adapter.log" "$CORE_DLL" "${sources[@]}" --compile-refs "$refs" --emit-bir-dir "$dir/bir" || rc=$?
	echo "case=step07-refusal-$case_name stage1-adapter rc=$rc"
	sed 's/^/  | /' "$dir/adapter.log"
	[[ "$rc" -eq 1 ]] || die "step07-refusal-$case_name: expected exit 1, got $rc"
	python3 "$HERE/verify_step07.py" negative "$dir/adapter.log" "$expected_id" "$expected_token" "$expected_message" "${sources[@]}"
	if [[ "$(find "$dir" -type f ! -name adapter.log | wc -l)" -ne 0 ]]; then
		die "step07-refusal-$case_name: unexpected output files were issued on a semantic error"
	fi
	[[ ! -e "$marker" ]] || die "step07-refusal-$case_name: target code executed on a semantic error"
}

step07_refusal unresolved-import KSE0020 "math.missing" "unresolved source import" selected \
	"$STEP07_FIXTURES/negative/unresolved-import.kolt" "$STEP07_FIXTURES/math.kolt"
step07_refusal ambiguous-import KSE0020 "dup.twice" "ambiguous source import" selected \
	"$STEP07_FIXTURES/negative/ambiguous-import.kolt" "$STEP07_FIXTURES/negative/dup-a.kolt" "$STEP07_FIXTURES/negative/dup-b.kolt"
python3 "$HERE/verify_step07.py" negative "$STAGE1/step07-refusal-ambiguous-import/adapter.log" \
	KSE0005 "twice" "duplicate function declaration 'dup.twice' across source files" \
	"$STEP07_FIXTURES/negative/ambiguous-import.kolt" "$STEP07_FIXTURES/negative/dup-a.kolt" "$STEP07_FIXTURES/negative/dup-b.kolt"
step07_refusal no-applicable-source KSE0011 "sumSquares(true)" "no applicable Kotlin function declaration" selected \
	"$STEP07_FIXTURES/negative/no-applicable-source.kolt" "$STEP07_FIXTURES/math.kolt"
step07_refusal no-applicable-stdlib KSE0022 "println(sumSquares(10), sumSquares(3))" "no applicable standard-library function declaration" selected \
	"$STEP07_FIXTURES/negative/no-applicable-stdlib.kolt" "$STEP07_FIXTURES/math.kolt"
step07_refusal missing-import-call KSE0008 "sumSquares(10)" "no applicable public static CLR member for call 'sumSquares'" selected \
	"$STEP07_FIXTURES/negative/missing-import-call.kolt" "$STEP07_FIXTURES/math.kolt"
step07_refusal stdlib-missing-binding KSE0021 "kotlin.io.println" "Kolt.Private.Stdlib was not found in target compile references" no-private \
	"$STEP07_FIXTURES/negative/stdlib-import-missing-binding.kolt"

echo "== semantic-core-stage1: separately compiled Kolt library + ordinary CLR call (step 08) =="
STEP08_FIXTURES="$FIXTURES/step08"
STEP08_RUNTIME_STDLIB="$STEP07_RUNTIME_STDLIB"
[[ -s "$STEP08_RUNTIME_STDLIB" ]] || die "step08: runtime Kolt.Stdlib.dll is missing: $STEP08_RUNTIME_STDLIB"
[[ -s "$CARRIERLESS_DLL" ]] || die "step08: carrierless fixture is missing"

step08_build_producer() { # <name> <source> <assembly> <type> <expected> <argspec...>
	local name="$1"
	local source="$2"
	local assembly_name="$3"
	local type_name="$4"
	local expected="$5"
	shift 5
	local dir="$STAGE1/producer-$name"
	mkdir -p "$dir/cir" "$dir/app"
	local marker="$WORK/producer-$name.marker"
	rm -f "$marker"
	STAGE1_MARKER="$marker"
	local rc=0
	run_stage1 "$dir/adapter.log" "$CORE_DLL" "$source" --compile-refs "$CLR_COMPILE_REFS" --emit-bir "$dir/producer.bir.json" || rc=$?
	echo "case=producer-$name stage1-adapter rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$dir/adapter.log"; die "producer-$name: adapter failed"; }
	python3 "$HERE/verify_step08.py" producer-decl "$dir/adapter.log" > "$dir/decl.txt"
	rc=0
	run_stage1 "$dir/bir2cir.log" "$BIR2CIR_DLL" "$dir/cir" --compile-refs "$CLR_COMPILE_REFS" "$dir/producer.bir.json" || rc=$?
	echo "case=producer-$name stage1-bir2cir rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$dir/bir2cir.log"; die "producer-$name: bir2cir failed"; }
	rc=0
	run_stage1 "$dir/ilemit.log" "$ILEMIT_DLL" "$dir/app" "$assembly_name" \
		--compile-refs "$CLR_COMPILE_REFS" --runtime-refs "$CLR_RUNTIME_DLL" \
		--target-framework-moniker ".NETCoreApp,Version=v10.0" "$dir/cir/"*.cir.json || rc=$?
	echo "case=producer-$name stage1-ilemit rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$dir/ilemit.log"; die "producer-$name: ilemit failed"; }
	[[ -s "$dir/app/$assembly_name.dll" ]] || die "producer-$name: ilemit did not emit $assembly_name.dll"
	cp "$STEP08_RUNTIME_STDLIB" "$dir/app/Kolt.Stdlib.dll"
	[[ ! -e "$marker" ]] || die "producer-$name: target code executed during compilation"
	rc=0
	run_stage1 "$dir/run.log" "$RUNNER_DLL" run "$dir/app" "$assembly_name.dll" "$type_name" sumSquares "$expected" "$@" || rc=$?
	echo "case=producer-$name run-direct rc=$rc"
	sed 's/^/  | /' "$dir/run.log"
	[[ "$rc" -eq 0 ]] || die "producer-$name: direct execution did not produce expected result"
	grep -Fq "RESULT=$expected EXPECTED=$expected" "$dir/run.log" || die "producer-$name: missing expected result line"
	echo "producer-$name: assembly=$assembly_name.dll decl=$(cat "$dir/decl.txt")"
}

mkdir -p "$WORK/conflict-src"
cp "$STEP08_FIXTURES/library/math.kolt" "$WORK/conflict-src/math.kolt"
step08_build_producer mathlib "$STEP08_FIXTURES/library/math.kolt" KoltMathLib math.MathKt 285 int:10
step08_build_producer mathbool "$STEP08_FIXTURES/library-bool/mathbool.kolt" KoltMathBoolLib math.MathboolKt 1 bool:true
step08_build_producer conflict "$WORK/conflict-src/math.kolt" KoltMathConflictLib math.MathKt 285 int:10
STEP08_PROD_DLL="$STAGE1/producer-mathlib/app/KoltMathLib.dll"
STEP08_PROD_DECL="$(cat "$STAGE1/producer-mathlib/decl.txt")"
STEP08_BOOL_DLL="$STAGE1/producer-mathbool/app/KoltMathBoolLib.dll"
STEP08_BOOL_DECL="$(cat "$STAGE1/producer-mathbool/decl.txt")"
STEP08_CONFLICT_DLL="$STAGE1/producer-conflict/app/KoltMathConflictLib.dll"
[[ -s "$STEP08_PROD_DLL" && -s "$STEP08_BOOL_DLL" && -s "$STEP08_CONFLICT_DLL" ]] || die "step08: producer assemblies missing"
[[ -n "$STEP08_PROD_DECL" && -n "$STEP08_BOOL_DECL" ]] || die "step08: producer declaration identities missing"
# Step 14: the credited consumer sets come from MSBuild-selected dump files.
dump_semantic_refs "$CLR_WORK/compile-refs-step08.txt" step08ctx "$STEP08_PROD_DLL"
dump_semantic_refs "$CLR_WORK/compile-refs-step08-both.txt" step08bothctx "$STEP08_PROD_DLL" "$STEP08_BOOL_DLL"
STEP08_REFS="$(paste -sd ';' "$CLR_WORK/compile-refs-step08.txt")"
STEP08_BOTH_REFS="$(paste -sd ';' "$CLR_WORK/compile-refs-step08-both.txt")"
STEP08_RUNTIME_REFS="$CLR_RUNTIME_DLL;$STEP08_RUNTIME_STDLIB;$STEP08_PROD_DLL"

echo "== semantic-core-stage1: step08 app without producer source (Kolt metadata + CLR Add) =="
STEP08_MAIN_DIR="$STAGE1/step08-main"
mkdir -p "$STEP08_MAIN_DIR/cir" "$STEP08_MAIN_DIR/app"
STEP08_MAIN_MARKER="$WORK/step08-main.marker"
rm -f "$STEP08_MAIN_MARKER"
STAGE1_MARKER="$STEP08_MAIN_MARKER"
rc=0
run_stage1 "$STEP08_MAIN_DIR/adapter.log" "$CORE_DLL" "$STEP08_FIXTURES/app/main.kolt" \
	--compile-refs "$STEP08_REFS" --emit-bir "$STEP08_MAIN_DIR/main.bir.json" || rc=$?
echo "case=step08-main stage1-adapter rc=$rc"
[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$STEP08_MAIN_DIR/adapter.log"; die "step08-main: adapter failed"; }
sed 's/^/  | /' "$STEP08_MAIN_DIR/adapter.log"
python3 "$HERE/verify_step08.py" app-model "$STEP08_FIXTURES/app/main.kolt" "$STEP08_MAIN_DIR/adapter.log" "$STEP08_PROD_DECL" "$STEP08_PROD_DLL"
# Step 14 (S-14.1): provenance — selected dump contains all three dependency kinds
# exactly once, runtime twin absent, and the bound declaration's metadata source is
# a path inside that MSBuild-selected set.
python3 "$HERE/verify_step14.py" dump "$CLR_WORK/compile-refs-step08.txt" "$STEP08_PROD_DLL" "$CLR_REF_DLL" "$PRIVATE_STDLIB_REF" "$CLR_RUNTIME_DLL"
python3 "$HERE/verify_step14.py" model-source "$STEP08_MAIN_DIR/adapter.log" "$CLR_WORK/compile-refs-step08.txt"
python3 "$HERE/verify_step08.py" bir "$STEP08_MAIN_DIR/main.bir.json" "$STEP08_PROD_DECL"
rc=0
run_stage1 "$STEP08_MAIN_DIR/bir2cir.log" "$BIR2CIR_DLL" "$STEP08_MAIN_DIR/cir" \
	--compile-refs "$STEP08_REFS" "$STEP08_MAIN_DIR/main.bir.json" || rc=$?
echo "case=step08-main stage1-bir2cir rc=$rc"
[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$STEP08_MAIN_DIR/bir2cir.log"; die "step08-main: bir2cir failed"; }
python3 "$HERE/verify_step08.py" cir "$STEP08_MAIN_DIR/cir" KoltMathLib math.MathKt
rc=0
run_stage1 "$STEP08_MAIN_DIR/ilemit.log" "$ILEMIT_DLL" "$STEP08_MAIN_DIR/app" SeparateApp \
	--compile-refs "$STEP08_REFS" --runtime-refs "$STEP08_RUNTIME_REFS" \
	--target-framework-moniker ".NETCoreApp,Version=v10.0" "$STEP08_MAIN_DIR/cir/"*.cir.json || rc=$?
echo "case=step08-main stage1-ilemit rc=$rc"
[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$STEP08_MAIN_DIR/ilemit.log"; die "step08-main: ilemit failed"; }
[[ -s "$STEP08_MAIN_DIR/app/SeparateApp.dll" ]] || die "step08-main: ilemit did not emit SeparateApp.dll"
cp "$STEP08_PROD_DLL" "$STEP08_MAIN_DIR/app/KoltMathLib.dll"
cp "$CLR_RUNTIME_DLL" "$STEP08_MAIN_DIR/app/TargetLibrary.dll"
cp "$STEP08_RUNTIME_STDLIB" "$STEP08_MAIN_DIR/app/Kolt.Stdlib.dll"
printf '{"runtimeOptions":{"tfm":"net10.0","framework":{"name":"Microsoft.NETCore.App","version":"10.0.0"}}}\n' \
	> "$STEP08_MAIN_DIR/app/SeparateApp.runtimeconfig.json"
[[ ! -e "$STEP08_MAIN_MARKER" ]] || die "step08-main: target code executed during compilation"
rc=0
run_stage1 "$STEP08_MAIN_DIR/inspect.log" "$RUNNER_DLL" inspect "$STEP08_MAIN_DIR/app/SeparateApp.dll" || rc=$?
echo "case=step08-main stage1-inspect rc=$rc"
[[ "$rc" -eq 0 ]] || die "step08-main: inspection failed"
python3 "$HERE/verify_step08.py" il "$STEP08_MAIN_DIR/inspect.log" KoltMathLib math.MathKt
[[ ! -e "$STEP08_MAIN_MARKER" ]] || die "step08-main: inspection unexpectedly executed target code"
rc=0
run_stage1 "$STEP08_MAIN_DIR/run-entry.log" "$STEP08_MAIN_DIR/app/SeparateApp.dll" || rc=$?
echo "case=step08-main stage1-run-entrypoint rc=$rc"
sed 's/^/  | /' "$STEP08_MAIN_DIR/run-entry.log"
[[ "$rc" -eq 0 ]] || die "step08-main: entry-point execution did not produce observable output"
[[ "$(cat "$STEP08_MAIN_DIR/run-entry.log")" == "285" ]] || die "step08-main: expected observable stdout line 285"
rc=0
run_stage1 "$STEP08_MAIN_DIR/run-combined.log" "$RUNNER_DLL" run "$STEP08_MAIN_DIR/app" SeparateApp.dll app.MainKt combined 327 int:10 || rc=$?
echo "case=step08-main stage1-run-combined rc=$rc"
sed 's/^/  | /' "$STEP08_MAIN_DIR/run-combined.log"
[[ "$rc" -eq 0 ]] || die "step08-main: combined execution did not produce expected result"
grep -Fq "RESULT=327 EXPECTED=327" "$STEP08_MAIN_DIR/run-combined.log" || die "step08-main: missing combined result line"
grep -Fqx "Add" "$STEP08_MAIN_MARKER" || die "step08-main: ordinary CLR Add body was not observed"

echo "== semantic-core-stage1: step08 same-name signature discrimination (Boolean producer) =="
STEP08_BOOL_DIR="$STAGE1/step08-bool"
mkdir -p "$STEP08_BOOL_DIR/cir" "$STEP08_BOOL_DIR/app"
STEP08_BOOL_MARKER="$WORK/step08-bool.marker"
rm -f "$STEP08_BOOL_MARKER"
STAGE1_MARKER="$STEP08_BOOL_MARKER"
rc=0
run_stage1 "$STEP08_BOOL_DIR/adapter.log" "$CORE_DLL" "$STEP08_FIXTURES/app/bool-caller.kolt" \
	--compile-refs "$STEP08_BOTH_REFS" --emit-bir "$STEP08_BOOL_DIR/bool.bir.json" || rc=$?
echo "case=step08-bool stage1-adapter rc=$rc"
[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$STEP08_BOOL_DIR/adapter.log"; die "step08-bool: adapter failed"; }
python3 "$HERE/verify_step08.py" bool-model "$STEP08_FIXTURES/app/bool-caller.kolt" "$STEP08_BOOL_DIR/adapter.log" "$STEP08_BOOL_DECL"
rc=0
run_stage1 "$STEP08_BOOL_DIR/bir2cir.log" "$BIR2CIR_DLL" "$STEP08_BOOL_DIR/cir" \
	--compile-refs "$STEP08_BOTH_REFS" "$STEP08_BOOL_DIR/bool.bir.json" || rc=$?
echo "case=step08-bool stage1-bir2cir rc=$rc"
[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$STEP08_BOOL_DIR/bir2cir.log"; die "step08-bool: bir2cir failed"; }
python3 "$HERE/verify_step08.py" cir-bool "$STEP08_BOOL_DIR/cir"
rc=0
run_stage1 "$STEP08_BOOL_DIR/ilemit.log" "$ILEMIT_DLL" "$STEP08_BOOL_DIR/app" BoolApp \
	--compile-refs "$STEP08_BOTH_REFS" --runtime-refs "$CLR_RUNTIME_DLL;$STEP08_BOOL_DLL" \
	--target-framework-moniker ".NETCoreApp,Version=v10.0" "$STEP08_BOOL_DIR/cir/"*.cir.json || rc=$?
echo "case=step08-bool stage1-ilemit rc=$rc"
[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$STEP08_BOOL_DIR/ilemit.log"; die "step08-bool: ilemit failed"; }
[[ -s "$STEP08_BOOL_DIR/app/BoolApp.dll" ]] || die "step08-bool: ilemit did not emit BoolApp.dll"
cp "$STEP08_BOOL_DLL" "$STEP08_BOOL_DIR/app/KoltMathBoolLib.dll"
cp "$CLR_RUNTIME_DLL" "$STEP08_BOOL_DIR/app/TargetLibrary.dll"
[[ ! -e "$STEP08_BOOL_MARKER" ]] || die "step08-bool: target code executed during compilation"
rc=0
run_stage1 "$STEP08_BOOL_DIR/inspect.log" "$RUNNER_DLL" inspect "$STEP08_BOOL_DIR/app/BoolApp.dll" || rc=$?
echo "case=step08-bool stage1-inspect rc=$rc"
[[ "$rc" -eq 0 ]] || die "step08-bool: inspection failed"
python3 "$HERE/verify_step08.py" il-bool "$STEP08_BOOL_DIR/inspect.log"
for spec in "true:1" "false:2"; do
	arg="${spec%%:*}"
	expected="${spec##*:}"
	rc=0
	run_stage1 "$STEP08_BOOL_DIR/run-$arg.log" "$RUNNER_DLL" run "$STEP08_BOOL_DIR/app" BoolApp.dll app.BoolCallerKt pickByFlag "$expected" "bool:$arg" || rc=$?
	echo "case=step08-bool run($arg) rc=$rc"
	sed 's/^/  | /' "$STEP08_BOOL_DIR/run-$arg.log"
	[[ "$rc" -eq 0 ]] || die "step08-bool: execution ($arg) did not produce expected result"
	grep -Fq "RESULT=$expected EXPECTED=$expected" "$STEP08_BOOL_DIR/run-$arg.log" \
		|| die "step08-bool: missing expected result for $arg"
done

step08_refusal() { # <case> <expected-id> <token> <message> <refs> <source>
	local case_name="$1"
	local expected_id="$2"
	local expected_token="$3"
	local expected_message="$4"
	local refs="$5"
	local source="$6"
	local dir="$STAGE1/step08-refusal-$case_name"
	mkdir -p "$dir"
	local marker="$WORK/step08-refusal-$case_name.marker"
	rm -f "$marker"
	STAGE1_MARKER="$marker"
	local rc=0
	run_stage1 "$dir/adapter.log" "$CORE_DLL" "$source" --compile-refs "$refs" --emit-bir "$dir/refused.bir.json" || rc=$?
	echo "case=step08-refusal-$case_name stage1-adapter rc=$rc"
	sed 's/^/  | /' "$dir/adapter.log"
	[[ "$rc" -eq 1 ]] || die "step08-refusal-$case_name: expected exit 1, got $rc"
	python3 "$HERE/verify_step08.py" negative "$dir/adapter.log" "$expected_id" "$expected_token" "$expected_message" "$source"
	[[ ! -e "$dir/refused.bir.json" ]] || die "step08-refusal-$case_name: adapter issued a BIR file on a semantic error"
	if [[ "$(find "$dir" -type f ! -name adapter.log | wc -l)" -ne 0 ]]; then
		die "step08-refusal-$case_name: unexpected output files were issued on a semantic error"
	fi
	[[ ! -e "$marker" ]] || die "step08-refusal-$case_name: target code executed on a semantic error"
}

# Runtime-twin control / step-14 S-14.3 refusal: the producer assembly exists on disk
# (the runtime twin) but is absent from the MSBuild-selected compile references; the
# same import/call must refuse with a span diagnostic and no BIR, never bind.
[[ -s "$STEP08_PROD_DLL" ]] || die "step08: producer runtime twin missing for twin-only control"
if printf '%s' "$CLR_COMPILE_REFS" | tr ';' '\n' | grep -Fqx "$STEP08_PROD_DLL"; then
	die "step08: producer assembly unexpectedly present in base compile references"
fi
step08_refusal missing-producer KSE0007 "math.sumSquares" "CLR type 'math' was not found in target compile references" \
	"$CLR_COMPILE_REFS" "$STEP08_FIXTURES/app/main.kolt"
step08_refusal no-applicable-metadata KSE0025 "sumSquares(flag)" "no applicable Kolt library function declaration" \
	"$STEP08_REFS" "$STEP08_FIXTURES/app/bool-caller.kolt"
dump_semantic_refs "$CLR_WORK/compile-refs-carrierless.txt" carrierlessctx "$CARRIERLESS_DLL"
CARRIERLESS_REFS="$(paste -sd ';' "$CLR_WORK/compile-refs-carrierless.txt")"
dump_semantic_refs "$CLR_WORK/compile-refs-conflict.txt" conflictctx "$STEP08_PROD_DLL" "$STEP08_CONFLICT_DLL"
CONFLICT_REFS="$(paste -sd ';' "$CLR_WORK/compile-refs-conflict.txt")"
step08_refusal carrierless-identity KSE0024 "math.sumSquares" "has no KotlinDeclarationIdentity carrier" \
	"$CARRIERLESS_REFS" "$STEP08_FIXTURES/app/main.kolt"
step08_refusal conflicting-producers KSE0024 "math.sumSquares" "conflicting Kolt library function declarations" \
	"$CONFLICT_REFS" "$STEP08_FIXTURES/app/main.kolt"

echo "== semantic-core-stage1: separately compiled recursive Fib library consumed without producer source (step 09) =="
STEP09_FIXTURES="$FIXTURES/step09"
STEP09_RUNTIME_STDLIB="$STEP08_RUNTIME_STDLIB"

step09_build_producer() { # <name> <source> <assembly> <type> <function> <expected> <argspec...>
	local name="$1"
	local source="$2"
	local assembly_name="$3"
	local type_name="$4"
	local function_name="$5"
	local expected="$6"
	shift 6
	local dir="$STAGE1/producer-$name"
	mkdir -p "$dir/cir" "$dir/app"
	local marker="$WORK/producer-$name.marker"
	rm -f "$marker"
	STAGE1_MARKER="$marker"
	local rc=0
	run_stage1 "$dir/adapter.log" "$CORE_DLL" "$source" --compile-refs "$CLR_COMPILE_REFS" --emit-bir "$dir/producer.bir.json" || rc=$?
	echo "case=producer-$name stage1-adapter rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$dir/adapter.log"; die "producer-$name: adapter failed"; }
	python3 "$HERE/verify_step09.py" producer-decl "$dir/adapter.log" > "$dir/decl.txt"
	rc=0
	run_stage1 "$dir/bir2cir.log" "$BIR2CIR_DLL" "$dir/cir" --compile-refs "$CLR_COMPILE_REFS" "$dir/producer.bir.json" || rc=$?
	echo "case=producer-$name stage1-bir2cir rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$dir/bir2cir.log"; die "producer-$name: bir2cir failed"; }
	rc=0
	run_stage1 "$dir/ilemit.log" "$ILEMIT_DLL" "$dir/app" "$assembly_name" \
		--compile-refs "$CLR_COMPILE_REFS" --runtime-refs "$CLR_RUNTIME_DLL" \
		--target-framework-moniker ".NETCoreApp,Version=v10.0" "$dir/cir/"*.cir.json || rc=$?
	echo "case=producer-$name stage1-ilemit rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$dir/ilemit.log"; die "producer-$name: ilemit failed"; }
	[[ -s "$dir/app/$assembly_name.dll" ]] || die "producer-$name: ilemit did not emit $assembly_name.dll"
	cp "$STEP09_RUNTIME_STDLIB" "$dir/app/Kolt.Stdlib.dll"
	[[ ! -e "$marker" ]] || die "producer-$name: target code executed during compilation"
	rc=0
	run_stage1 "$dir/run.log" "$RUNNER_DLL" run "$dir/app" "$assembly_name.dll" "$type_name" "$function_name" "$expected" "$@" || rc=$?
	echo "case=producer-$name run-direct rc=$rc"
	sed 's/^/  | /' "$dir/run.log"
	[[ "$rc" -eq 0 ]] || die "producer-$name: direct execution did not produce expected result"
	grep -Fq "RESULT=$expected EXPECTED=$expected" "$dir/run.log" || die "producer-$name: missing expected result line"
	echo "producer-$name: assembly=$assembly_name.dll decl=$(cat "$dir/decl.txt")"
}

mkdir -p "$WORK/conflict-src09"
cp "$STEP09_FIXTURES/library/fib.kolt" "$WORK/conflict-src09/fib.kolt"
step09_build_producer fiblib "$STEP09_FIXTURES/library/fib.kolt" KoltFibLib fibmath.FibKt fib 55 int:10
step09_build_producer fibconflict "$WORK/conflict-src09/fib.kolt" KoltFibConflictLib fibmath.FibKt fib 55 int:10
STEP09_PROD_DLL="$STAGE1/producer-fiblib/app/KoltFibLib.dll"
STEP09_PROD_DECL="$(cat "$STAGE1/producer-fiblib/decl.txt")"
STEP09_CONFLICT_DLL="$STAGE1/producer-fibconflict/app/KoltFibConflictLib.dll"
[[ -s "$STEP09_PROD_DLL" && -s "$STEP09_CONFLICT_DLL" ]] || die "step09: fib producer assemblies missing"
[[ -n "$STEP09_PROD_DECL" ]] || die "step09: fib producer declaration identity missing"
# Step 14: fib consumer set likewise comes from an MSBuild-selected dump file.
dump_semantic_refs "$CLR_WORK/compile-refs-step09.txt" step09ctx "$STEP09_PROD_DLL"
STEP09_REFS="$(paste -sd ';' "$CLR_WORK/compile-refs-step09.txt")"
STEP09_RUNTIME_REFS="$CLR_RUNTIME_DLL;$STEP09_RUNTIME_STDLIB;$STEP09_PROD_DLL"

step09_compile_app() { # <name> <refs> <bir-out> <log-out>
	local name="$1"
	local refs="$2"
	local bir_out="$3"
	local log_out="$4"
	local rc=0
	run_stage1 "$log_out" "$CORE_DLL" "$STEP09_FIXTURES/app/main.kolt" \
		--compile-refs "$refs" --emit-bir "$bir_out" || rc=$?
	echo "case=$name stage1-adapter rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$log_out"; die "$name: adapter failed"; }
}

echo "== semantic-core-stage1: step09 app without fib producer source (Kolt metadata fib(10)=55) =="
STEP09_MAIN_DIR="$STAGE1/step09-main"
mkdir -p "$STEP09_MAIN_DIR/cir" "$STEP09_MAIN_DIR/app"
STEP09_MAIN_MARKER="$WORK/step09-main.marker"
rm -f "$STEP09_MAIN_MARKER"
STAGE1_MARKER="$STEP09_MAIN_MARKER"
step09_compile_app step09-main "$STEP09_REFS" "$STEP09_MAIN_DIR/main.bir.json" "$STEP09_MAIN_DIR/adapter.log"
sed 's/^/  | /' "$STEP09_MAIN_DIR/adapter.log"
python3 "$HERE/verify_step09.py" app-model "$STEP09_FIXTURES/app/main.kolt" "$STEP09_MAIN_DIR/adapter.log" "$STEP09_PROD_DECL" "$STEP09_PROD_DLL"
python3 "$HERE/verify_step14.py" dump "$CLR_WORK/compile-refs-step09.txt" "$STEP09_PROD_DLL" "$CLR_REF_DLL" "$PRIVATE_STDLIB_REF" "$CLR_RUNTIME_DLL"
python3 "$HERE/verify_step14.py" model-source "$STEP09_MAIN_DIR/adapter.log" "$CLR_WORK/compile-refs-step09.txt"
python3 "$HERE/verify_step09.py" bir "$STEP09_MAIN_DIR/main.bir.json" "$STEP09_PROD_DECL"
rc=0
run_stage1 "$STEP09_MAIN_DIR/bir2cir.log" "$BIR2CIR_DLL" "$STEP09_MAIN_DIR/cir" \
	--compile-refs "$STEP09_REFS" "$STEP09_MAIN_DIR/main.bir.json" || rc=$?
echo "case=step09-main stage1-bir2cir rc=$rc"
[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$STEP09_MAIN_DIR/bir2cir.log"; die "step09-main: bir2cir failed"; }
python3 "$HERE/verify_step09.py" cir "$STEP09_MAIN_DIR/cir"
rc=0
run_stage1 "$STEP09_MAIN_DIR/ilemit.log" "$ILEMIT_DLL" "$STEP09_MAIN_DIR/app" FibSeparateApp \
	--compile-refs "$STEP09_REFS" --runtime-refs "$STEP09_RUNTIME_REFS" \
	--target-framework-moniker ".NETCoreApp,Version=v10.0" "$STEP09_MAIN_DIR/cir/"*.cir.json || rc=$?
echo "case=step09-main stage1-ilemit rc=$rc"
[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$STEP09_MAIN_DIR/ilemit.log"; die "step09-main: ilemit failed"; }
[[ -s "$STEP09_MAIN_DIR/app/FibSeparateApp.dll" ]] || die "step09-main: ilemit did not emit FibSeparateApp.dll"
cp "$STEP09_PROD_DLL" "$STEP09_MAIN_DIR/app/KoltFibLib.dll"
cp "$CLR_RUNTIME_DLL" "$STEP09_MAIN_DIR/app/TargetLibrary.dll"
cp "$STEP09_RUNTIME_STDLIB" "$STEP09_MAIN_DIR/app/Kolt.Stdlib.dll"
printf '{"runtimeOptions":{"tfm":"net10.0","framework":{"name":"Microsoft.NETCore.App","version":"10.0.0"}}}\n' \
	> "$STEP09_MAIN_DIR/app/FibSeparateApp.runtimeconfig.json"
[[ ! -e "$STEP09_MAIN_MARKER" ]] || die "step09-main: target code executed during compilation"
rc=0
run_stage1 "$STEP09_MAIN_DIR/inspect.log" "$RUNNER_DLL" inspect "$STEP09_MAIN_DIR/app/FibSeparateApp.dll" || rc=$?
echo "case=step09-main stage1-inspect rc=$rc"
[[ "$rc" -eq 0 ]] || die "step09-main: inspection failed"
python3 "$HERE/verify_step09.py" il "$STEP09_MAIN_DIR/inspect.log"
[[ ! -e "$STEP09_MAIN_MARKER" ]] || die "step09-main: inspection unexpectedly executed target code"
rc=0
run_stage1 "$STEP09_MAIN_DIR/run-entry.log" "$STEP09_MAIN_DIR/app/FibSeparateApp.dll" || rc=$?
echo "case=step09-main stage1-run-entrypoint rc=$rc"
sed 's/^/  | /' "$STEP09_MAIN_DIR/run-entry.log"
[[ "$rc" -eq 0 ]] || die "step09-main: entry-point execution did not produce observable output"
[[ "$(cat "$STEP09_MAIN_DIR/run-entry.log")" == "55" ]] || die "step09-main: expected observable stdout line 55"

# Reference order never changes selection: producer-first vs producer-last refs
# must yield identical model output and BIR. (Binder order probe only, not
# selection evidence: the credited set above is the MSBuild-selected file.)
step09_compile_app step09-main-order-first "$STEP09_PROD_DLL;$CLR_COMPILE_REFS" \
	"$STEP09_MAIN_DIR/order-first.bir.json" "$STEP09_MAIN_DIR/order-first.log"
cmp "$STEP09_MAIN_DIR/adapter.log" "$STEP09_MAIN_DIR/order-first.log" \
	|| die "step09: model output differs by compile-reference order"
cmp "$STEP09_MAIN_DIR/main.bir.json" "$STEP09_MAIN_DIR/order-first.bir.json" \
	|| die "step09: BIR differs by compile-reference order"
echo "step09: producer-first/producer-last compile refs identical model+BIR; observable stdout=55"

# Runtime-twin control: the fib producer assembly exists on disk (the runtime
# twin) but is deliberately absent from the selected compile references.
if printf '%s' "$CLR_COMPILE_REFS" | tr ';' '\n' | grep -Fqx "$STEP09_PROD_DLL"; then
	die "step09: fib producer assembly unexpectedly present in base compile references"
fi
step08_refusal missing-fib-producer KSE0007 "fibmath.fib" "CLR type 'fibmath' was not found in target compile references" \
	"$CLR_COMPILE_REFS" "$STEP09_FIXTURES/app/main.kolt"
step08_refusal no-applicable-fib-metadata KSE0025 "fib(true)" "no applicable Kolt library function declaration" \
	"$STEP09_REFS" "$STEP09_FIXTURES/negative/no-applicable.kolt"
dump_semantic_refs "$CLR_WORK/compile-refs-fib-conflict.txt" fibconflictctx "$STEP09_PROD_DLL" "$STEP09_CONFLICT_DLL"
FIB_CONFLICT_REFS="$(paste -sd ';' "$CLR_WORK/compile-refs-fib-conflict.txt")"
step08_refusal conflicting-fib-producers KSE0024 "fibmath.fib" "conflicting Kolt library function declarations" \
	"$FIB_CONFLICT_REFS" "$STEP09_FIXTURES/app/main.kolt"
step08_refusal conflicting-fib-producers-reversed KSE0024 "fibmath.fib" "conflicting Kolt library function declarations" \
	"$CLR_COMPILE_REFS;$STEP09_CONFLICT_DLL;$STEP09_PROD_DLL" "$STEP09_FIXTURES/app/main.kolt"

echo "== semantic-core-stage1: step-12 matrix-gap execution cases (definite assignment, shadowing, unary, if-expr, short-circuit) =="
STEP12_FIXTURES="$FIXTURES/step12"

step12_compile_case() { # <case> <fixture-file> <bir-case> <assembly> <file-class>
	local case_name="$1"
	local source="$STEP12_FIXTURES/positive/$2"
	local bir_case="$3"
	local assembly_name="$4"
	local file_class="$5"
	local case_dir="$STAGE1/$case_name"
	mkdir -p "$case_dir/cir" "$case_dir/app"
	local bir="$case_dir/$2.bir.json"
	local marker="$WORK/$case_name.marker"
	rm -f "$marker"
	STAGE1_MARKER="$marker"
	local rc=0
	run_stage1 "$case_dir/adapter.log" "$CORE_DLL" "$source" --compile-refs "$CLR_COMPILE_REFS" --emit-bir "$bir" || rc=$?
	echo "case=$case_name stage1-adapter rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$case_dir/adapter.log"; die "$case_name: adapter failed"; }
	python3 "$HERE/verify_step12.py" positive "$source" "$case_dir/adapter.log"
	python3 "$HERE/verify_step12.py" "$bir_case" "$bir"
	grep -Fq "\"fileClass\":\"$file_class\"" "$bir" || die "$case_name: BIR fileClass mismatch"
	rc=0
	run_stage1 "$case_dir/bir2cir.log" "$BIR2CIR_DLL" "$case_dir/cir" --compile-refs "$CLR_COMPILE_REFS" "$bir" || rc=$?
	echo "case=$case_name stage1-bir2cir rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$case_dir/bir2cir.log"; die "$case_name: bir2cir failed"; }
	rc=0
	run_stage1 "$case_dir/ilemit.log" "$ILEMIT_DLL" "$case_dir/app" "$assembly_name" \
		--compile-refs "$CLR_COMPILE_REFS" --runtime-refs "$CLR_RUNTIME_DLL" \
		--target-framework-moniker ".NETCoreApp,Version=v10.0" "$case_dir/cir/"*.cir.json || rc=$?
	echo "case=$case_name stage1-ilemit rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$case_dir/ilemit.log"; die "$case_name: ilemit failed"; }
	[[ -s "$case_dir/app/$assembly_name.dll" ]] || die "$case_name: ilemit did not emit $assembly_name.dll"
	cp "$CLR_RUNTIME_DLL" "$case_dir/app/TargetLibrary.dll"
	[[ ! -e "$marker" ]] || die "$case_name: target code executed during compilation"
}

step12_run_case() { # <case> <assembly> <type> <function> <expected> [runner-args...]
	local case_name="$1"
	local assembly_name="$2"
	local type_name="$3"
	local function_name="$4"
	local expected="$5"
	shift 5
	local case_dir="$STAGE1/$case_name"
	local rc=0
	run_stage1 "$case_dir/run-$function_name-$expected.log" "$RUNNER_DLL" run "$case_dir/app" "$assembly_name.dll" "$type_name" "$function_name" "$expected" "$@" || rc=$?
	echo "case=$case_name run $function_name($*) rc=$rc expected=$expected"
	sed 's/^/  | /' "$case_dir/run-$function_name-$expected.log"
	[[ "$rc" -eq 0 ]] || die "$case_name: $function_name execution did not produce expected result"
	grep -Fq "RESULT=$expected EXPECTED=$expected" "$case_dir/run-$function_name-$expected.log" \
		|| die "$case_name: missing expected result line for $function_name"
}

step12_compile_case branches branches.kolt bir-branches BranchesProgram BranchesKt
step12_run_case branches BranchesProgram BranchesKt branchValue 10 bool:true
step12_run_case branches BranchesProgram BranchesKt branchValue 32 bool:false
step12_run_case branches BranchesProgram BranchesKt shadowed 6005 int:5
step12_run_case branches BranchesProgram BranchesKt shadowed -3003 int:-3

step12_compile_case definite definite.kolt bir-definite DefiniteProgram DefiniteKt
step12_run_case definite DefiniteProgram DefiniteKt counted 15
step12_run_case definite DefiniteProgram DefiniteKt loopTotal 6

step12_compile_case unary unary.kolt bir-unary UnaryProgram UnaryKt
step12_run_case unary UnaryProgram UnaryKt negate -7 int:7
step12_run_case unary UnaryProgram UnaryKt negate 7 int:-7
step12_run_case unary UnaryProgram UnaryKt invert false bool:true
step12_run_case unary UnaryProgram UnaryKt mixed 0 int:5
step12_run_case unary UnaryProgram UnaryKt mixed 8 int:-3

step12_compile_case ifexpr ifexpr.kolt bir-ifexpr IfexprProgram IfexprKt
step12_run_case ifexpr IfexprProgram IfexprKt pick 10 bool:true
step12_run_case ifexpr IfexprProgram IfexprKt pick 32 bool:false
step12_run_case ifexpr IfexprProgram IfexprKt absolute 9 int:-9

step12_compile_case shortcircuit shortcircuit.kolt bir-shortcircuit ShortcircuitProgram ShortcircuitKt
step12_run_case shortcircuit ShortcircuitProgram ShortcircuitKt safeDivide 2 int:0
step12_run_case shortcircuit ShortcircuitProgram ShortcircuitKt safeDivide 1 int:2
step12_run_case shortcircuit ShortcircuitProgram ShortcircuitKt divideOr 3 int:0
step12_run_case shortcircuit ShortcircuitProgram ShortcircuitKt divideOr 4 int:100

step12_compile_case modulo modulo.kolt bir-modulo ModuloProgram ModuloKt
step12_run_case modulo ModuloProgram ModuloKt remainder 2 int:17 int:5
step12_run_case modulo ModuloProgram ModuloKt remainder -2 int:-17 int:5
step12_run_case modulo ModuloProgram ModuloKt remainderVariant 7 int:20

echo "== semantic-core-stage1: step-12 observable short-circuit (println side effect skipped/produced) =="
STEP12_MAIN_DIR="$STAGE1/step12-shortcircuit-main"
mkdir -p "$STEP12_MAIN_DIR/cir" "$STEP12_MAIN_DIR/app"
STEP12_MAIN_MARKER="$WORK/step12-shortcircuit-main.marker"
rm -f "$STEP12_MAIN_MARKER"
STAGE1_MARKER="$STEP12_MAIN_MARKER"
rc=0
run_stage1 "$STEP12_MAIN_DIR/adapter.log" "$CORE_DLL" "$STEP12_FIXTURES/positive/shortcircuit-main.kolt" \
	--compile-refs "$CLR_COMPILE_REFS" --emit-bir "$STEP12_MAIN_DIR/shortcircuit-main.bir.json" || rc=$?
echo "case=step12-shortcircuit-main stage1-adapter rc=$rc"
[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$STEP12_MAIN_DIR/adapter.log"; die "step12-shortcircuit-main: adapter failed"; }
python3 "$HERE/verify_step12.py" positive "$STEP12_FIXTURES/positive/shortcircuit-main.kolt" "$STEP12_MAIN_DIR/adapter.log"
python3 "$HERE/verify_step12.py" bir-shortcircuit-main "$STEP12_MAIN_DIR/shortcircuit-main.bir.json"
rc=0
run_stage1 "$STEP12_MAIN_DIR/bir2cir.log" "$BIR2CIR_DLL" "$STEP12_MAIN_DIR/cir" \
	--compile-refs "$CLR_COMPILE_REFS" "$STEP12_MAIN_DIR/shortcircuit-main.bir.json" || rc=$?
echo "case=step12-shortcircuit-main stage1-bir2cir rc=$rc"
[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$STEP12_MAIN_DIR/bir2cir.log"; die "step12-shortcircuit-main: bir2cir failed"; }
rc=0
run_stage1 "$STEP12_MAIN_DIR/ilemit.log" "$ILEMIT_DLL" "$STEP12_MAIN_DIR/app" ShortcircuitMainProgram \
	--compile-refs "$CLR_COMPILE_REFS" --runtime-refs "$CLR_RUNTIME_DLL;$STEP07_RUNTIME_STDLIB" \
	--target-framework-moniker ".NETCoreApp,Version=v10.0" "$STEP12_MAIN_DIR/cir/"*.cir.json || rc=$?
echo "case=step12-shortcircuit-main stage1-ilemit rc=$rc"
[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$STEP12_MAIN_DIR/ilemit.log"; die "step12-shortcircuit-main: ilemit failed"; }
[[ -s "$STEP12_MAIN_DIR/app/ShortcircuitMainProgram.dll" ]] || die "step12-shortcircuit-main: ilemit did not emit ShortcircuitMainProgram.dll"
cp "$CLR_RUNTIME_DLL" "$STEP12_MAIN_DIR/app/TargetLibrary.dll"
cp "$STEP07_RUNTIME_STDLIB" "$STEP12_MAIN_DIR/app/Kolt.Stdlib.dll"
printf '{"runtimeOptions":{"tfm":"net10.0","framework":{"name":"Microsoft.NETCore.App","version":"10.0.0"}}}\n' \
	> "$STEP12_MAIN_DIR/app/ShortcircuitMainProgram.runtimeconfig.json"
[[ ! -e "$STEP12_MAIN_MARKER" ]] || die "step12-shortcircuit-main: target code executed during compilation"
rc=0
run_stage1 "$STEP12_MAIN_DIR/run.log" "$STEP12_MAIN_DIR/app/ShortcircuitMainProgram.dll" || rc=$?
echo "case=step12-shortcircuit-main stage1-run rc=$rc"
sed 's/^/  | /' "$STEP12_MAIN_DIR/run.log"
[[ "$rc" -eq 0 ]] || die "step12-shortcircuit-main: execution failed"
[[ "$(cat "$STEP12_MAIN_DIR/run.log")" == $'7\n7\n1011' ]] \
	|| die "step12-shortcircuit-main: expected stdout '7','7','1011' (mark() skipped by false&& and true||, produced by true&& and false||)"

echo "== semantic-core-stage1: step-12 implicit-Unit main (no return-type annotation) =="
STEP12_IU_DIR="$STAGE1/step12-implicit-unit"
mkdir -p "$STEP12_IU_DIR/cir" "$STEP12_IU_DIR/app"
STEP12_IU_MARKER="$WORK/step12-implicit-unit.marker"
rm -f "$STEP12_IU_MARKER"
STAGE1_MARKER="$STEP12_IU_MARKER"
rc=0
run_stage1 "$STEP12_IU_DIR/adapter.log" "$CORE_DLL" "$STEP12_FIXTURES/positive/implicit-unit.kolt" \
	--compile-refs "$CLR_COMPILE_REFS" --emit-bir "$STEP12_IU_DIR/implicit-unit.bir.json" || rc=$?
echo "case=step12-implicit-unit stage1-adapter rc=$rc"
[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$STEP12_IU_DIR/adapter.log"; die "step12-implicit-unit: adapter failed"; }
python3 "$HERE/verify_step12.py" positive "$STEP12_FIXTURES/positive/implicit-unit.kolt" "$STEP12_IU_DIR/adapter.log"
python3 "$HERE/verify_step12.py" bir-implicit-unit "$STEP12_IU_DIR/implicit-unit.bir.json"
rc=0
run_stage1 "$STEP12_IU_DIR/bir2cir.log" "$BIR2CIR_DLL" "$STEP12_IU_DIR/cir" \
	--compile-refs "$CLR_COMPILE_REFS" "$STEP12_IU_DIR/implicit-unit.bir.json" || rc=$?
echo "case=step12-implicit-unit stage1-bir2cir rc=$rc"
[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$STEP12_IU_DIR/bir2cir.log"; die "step12-implicit-unit: bir2cir failed"; }
rc=0
run_stage1 "$STEP12_IU_DIR/ilemit.log" "$ILEMIT_DLL" "$STEP12_IU_DIR/app" ImplicitUnitProgram \
	--compile-refs "$CLR_COMPILE_REFS" --runtime-refs "$CLR_RUNTIME_DLL;$STEP07_RUNTIME_STDLIB" \
	--target-framework-moniker ".NETCoreApp,Version=v10.0" "$STEP12_IU_DIR/cir/"*.cir.json || rc=$?
echo "case=step12-implicit-unit stage1-ilemit rc=$rc"
[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$STEP12_IU_DIR/ilemit.log"; die "step12-implicit-unit: ilemit failed"; }
[[ -s "$STEP12_IU_DIR/app/ImplicitUnitProgram.dll" ]] || die "step12-implicit-unit: ilemit did not emit ImplicitUnitProgram.dll"
cp "$CLR_RUNTIME_DLL" "$STEP12_IU_DIR/app/TargetLibrary.dll"
cp "$STEP07_RUNTIME_STDLIB" "$STEP12_IU_DIR/app/Kolt.Stdlib.dll"
printf '{"runtimeOptions":{"tfm":"net10.0","framework":{"name":"Microsoft.NETCore.App","version":"10.0.0"}}}\n' \
	> "$STEP12_IU_DIR/app/ImplicitUnitProgram.runtimeconfig.json"
[[ ! -e "$STEP12_IU_MARKER" ]] || die "step12-implicit-unit: target code executed during compilation"
rc=0
run_stage1 "$STEP12_IU_DIR/run.log" "$STEP12_IU_DIR/app/ImplicitUnitProgram.dll" || rc=$?
echo "case=step12-implicit-unit stage1-run rc=$rc"
sed 's/^/  | /' "$STEP12_IU_DIR/run.log"
[[ "$rc" -eq 0 ]] || die "step12-implicit-unit: execution failed"
[[ "$(cat "$STEP12_IU_DIR/run.log")" == "42" ]] \
	|| die "step12-implicit-unit: expected observable stdout 42 from implicit-Unit main"

echo "== semantic-core-stage1: step-12 refusal cases issue no BIR (definite assignment / val / operand types) =="
array_refusal step12-def-read "$STEP12_FIXTURES/negative/definite-read.kolt" KSE0027 "value" "used before definite assignment"
array_refusal step12-val-reassign "$STEP12_FIXTURES/negative/val-reassign.kolt" KSE0016 "value" "cannot assign to immutable local 'value'"
array_refusal step12-logical-type "$STEP12_FIXTURES/negative/logical-operand-type.kolt" KSE0002 "flag && 1" "binary expressions are not supported"
array_refusal step12-duplicate "$STEP12_FIXTURES/negative/duplicate-local.kolt" KSE0005 "value" "duplicate local declaration 'value'"
array_refusal step12-cond-if "$STEP12_FIXTURES/negative/cond-if-type.kolt" KSE0012 "value" "if condition must be Boolean but found Int"
array_refusal step12-cond-while "$STEP12_FIXTURES/negative/cond-while-type.kolt" KSE0012 "total" "while condition must be Boolean but found Int"
array_refusal step12-ownership "$STEP12_FIXTURES/negative/ownership.kolt" KFE0003 "move" "ownership modifier 'move' is not supported"
dump_semantic_refs "$CLR_WORK/compile-refs-malformed.txt" malformedctx "$MALFORMED_DLL"
MALFORMED_REFS="$(paste -sd ';' "$CLR_WORK/compile-refs-malformed.txt")"
array_refusal step12-malformed-carrier "$STEP08_FIXTURES/app/main.kolt" KSE0024 "math.sumSquares" "carrier is malformed" "$MALFORMED_REFS"

echo "== semantic-core-stage1: step-15 matrix-gap execution cases (nested definite assignment, while(true) completeness, source overloads) =="
STEP15_FIXTURES="$FIXTURES/step15"

step15_compile_case() { # <case> <fixture-file> <bir-case> <assembly> <file-class>
	local case_name="$1"
	local source="$STEP15_FIXTURES/positive/$2"
	local bir_case="$3"
	local assembly_name="$4"
	local file_class="$5"
	local case_dir="$STAGE1/$case_name"
	mkdir -p "$case_dir/cir" "$case_dir/app"
	local bir="$case_dir/$2.bir.json"
	local marker="$WORK/$case_name.marker"
	rm -f "$marker"
	STAGE1_MARKER="$marker"
	local rc=0
	run_stage1 "$case_dir/adapter.log" "$CORE_DLL" "$source" --compile-refs "$CLR_COMPILE_REFS" --emit-bir "$bir" || rc=$?
	echo "case=$case_name stage1-adapter rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$case_dir/adapter.log"; die "$case_name: adapter failed"; }
	python3 "$HERE/verify_step15.py" positive "$source" "$case_dir/adapter.log"
	python3 "$HERE/verify_step15.py" "$bir_case" "$bir"
	grep -Fq "\"fileClass\":\"$file_class\"" "$bir" || die "$case_name: BIR fileClass mismatch"
	rc=0
	run_stage1 "$case_dir/bir2cir.log" "$BIR2CIR_DLL" "$case_dir/cir" --compile-refs "$CLR_COMPILE_REFS" "$bir" || rc=$?
	echo "case=$case_name stage1-bir2cir rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$case_dir/bir2cir.log"; die "$case_name: bir2cir failed"; }
	rc=0
	run_stage1 "$case_dir/ilemit.log" "$ILEMIT_DLL" "$case_dir/app" "$assembly_name" \
		--compile-refs "$CLR_COMPILE_REFS" --runtime-refs "$CLR_RUNTIME_DLL" \
		--target-framework-moniker ".NETCoreApp,Version=v10.0" "$case_dir/cir/"*.cir.json || rc=$?
	echo "case=$case_name stage1-ilemit rc=$rc"
	[[ "$rc" -eq 0 ]] || { sed 's/^/  | /' "$case_dir/ilemit.log"; die "$case_name: ilemit failed"; }
	[[ -s "$case_dir/app/$assembly_name.dll" ]] || die "$case_name: ilemit did not emit $assembly_name.dll"
	cp "$CLR_RUNTIME_DLL" "$case_dir/app/TargetLibrary.dll"
	[[ ! -e "$marker" ]] || die "$case_name: target code executed during compilation"
}

step15_run_case() { # <case> <assembly> <type> <function> <expected> [runner-args...]
	local case_name="$1"
	local assembly_name="$2"
	local type_name="$3"
	local function_name="$4"
	local expected="$5"
	shift 5
	local case_dir="$STAGE1/$case_name"
	local rc=0
	run_stage1 "$case_dir/run-$function_name-$expected.log" "$RUNNER_DLL" run "$case_dir/app" "$assembly_name.dll" "$type_name" "$function_name" "$expected" "$@" || rc=$?
	echo "case=$case_name run $function_name($*) rc=$rc expected=$expected"
	sed 's/^/  | /' "$case_dir/run-$function_name-$expected.log"
	[[ "$rc" -eq 0 ]] || die "$case_name: $function_name execution did not produce expected result"
	grep -Fq "RESULT=$expected EXPECTED=$expected" "$case_dir/run-$function_name-$expected.log" \
		|| die "$case_name: missing expected result line for $function_name"
}

step15_compile_case nested-branches nested-branches.kolt bir-nested NestedBranchesProgram NestedBranchesKt
step15_run_case nested-branches NestedBranchesProgram NestedBranchesKt nestedValue 10 bool:true bool:true
step15_run_case nested-branches NestedBranchesProgram NestedBranchesKt nestedValue 20 bool:true bool:false
step15_run_case nested-branches NestedBranchesProgram NestedBranchesKt nestedValue 30 bool:false bool:true
step15_run_case nested-branches NestedBranchesProgram NestedBranchesKt nestedValue 40 bool:false bool:false
step15_run_case nested-branches NestedBranchesProgram NestedBranchesKt returningBranch 1 bool:true
step15_run_case nested-branches NestedBranchesProgram NestedBranchesKt returningBranch 9 bool:false

step15_compile_case while-true while-true.kolt bir-while-true WhileTrueProgram WhileTrueKt
step15_run_case while-true WhileTrueProgram WhileTrueKt firstHit 100 int:1
step15_run_case while-true WhileTrueProgram WhileTrueKt firstHit 300 int:3
step15_run_case while-true WhileTrueProgram WhileTrueKt countdownFrom 0 int:4
step15_run_case while-true WhileTrueProgram WhileTrueKt countdownFrom 0 int:0

step15_compile_case overloads overloads.kolt bir-overloads OverloadsProgram OverloadsKt
step15_run_case overloads OverloadsProgram OverloadsKt pick 1005 int:5
step15_run_case overloads OverloadsProgram OverloadsKt pick 2000 bool:true
step15_run_case overloads OverloadsProgram OverloadsKt pick 3000 bool:false
step15_run_case overloads OverloadsProgram OverloadsKt usePick 3005

echo "== semantic-core-stage1: step-15 refusal cases issue no BIR (nested definite assignment / reachable loop exit / no applicable overload) =="
array_refusal step15-nested-missing "$STEP15_FIXTURES/negative/nested-missing.kolt" KSE0027 "value" "used before definite assignment"
array_refusal step15-while-reachable-exit "$STEP15_FIXTURES/negative/while-reachable-exit.kolt" KSE0004 "fun maybeHit" "missing return in function 'maybeHit'"
array_refusal step15-overload-no-applicable "$STEP15_FIXTURES/negative/overload-no-applicable.kolt" KSE0011 "pick(IntArray(3))" "no applicable Kotlin function declaration for call 'pick'"

if [[ -s "$TRIPWIRE_LOG" ]]; then
	echo "semantic-core-stage1: stage-1 execution invoked a prohibited tool:" >&2
	cat "$TRIPWIRE_LOG" >&2
	exit 1
fi
echo "semantic-core-stage1: GREEN (add + choose-bool + fib(10)=55 + triangular(5)=15 + sumSquares(0)=0/(3)=5/(10)=285 + windowSum(5)=19 + two-file/two-package println(Int) 285 stage-1 compile -> CIL -> execution; step08 separate Kolt library (stdout 285, combined=327 with CLR Add) + Boolean signature discrimination; step09 separately compiled recursive fib library consumed without producer source (stdout 55, ref-order identical model+BIR, KSE0007/KSE0025/KSE0024 fib refusals in both ref orders); step12 definite-assignment/shadowing/unary/if-expr/modulo/implicit-Unit execution + observable short-circuit stdout 7,7,1011 + KSE0027/KSE0016/KSE0002/KSE0005/KSE0012/KFE0003 refusals no BIR + malformed-carrier KSE0024 refusal no BIR; wrong-arity + incomplete-return + KSE0014/KSE0015/KSE0019 + step07 KSE0020/KSE0021/KSE0022/KSE0011/KSE0008 + step08 KSE0024/KSE0025 refusals no BIR/assembly; step14 MSBuild-selected provenance (producer+Kolt.Private.Stdlib+CLR ref exactly once in dump, model sourcePath in selected set, refusal on selected set without producer); step15 nested definite assignment (10/20/30/40 + returning branch 1/9), while(true) return completeness (firstHit 100/300, countdownFrom 0) and Kolt-source single-arity overloads (pick Int 1005/Boolean 2000/3000, usePick 3005) execution + KSE0027/KSE0004/KSE0011 refusals no BIR; java/koltc/gradle/dll2klib tripwire clean)"
