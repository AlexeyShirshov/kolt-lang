#!/usr/bin/env bash
# Step-02/step-03 semantic-core gate for issue-61.
#
# Stage 0 (Java allowed, recorded): build the #59 frontend and compile the Kolt-authored
# semantic core with scripts/kolt.sh into build/semantic-core/Kolt.Semantic.dll.
# Step-03 fixture setup: build one ordinary CLR reference library with a runtime twin and let
# MSBuild select the target compile-reference set via the existing KoltResolveReferenceSets target.
# Stage 1 checks (JVM-free): run the compiled core through dotnet under a sanitized
# environment with java/koltc tripwires and a target-code execution marker, assert the bound
# model (logical signature, reference -> exact declaration identity, original source spans,
# selected target CLR member identity and call span) for positive inputs, and assert
# source-located refusal with no bound model for negative/unsupported inputs.
set -euo pipefail
SOURCE="${BASH_SOURCE[0]:-$0}"
ROOT="$(cd -- "$(dirname -- "$SOURCE")/../.." && pwd -P)"
source "$ROOT/scripts/lib.sh"

HERE="$ROOT/tests/semantic-core"
FIXTURES="$HERE/fixtures"
OUT_DIR="${KOLT_SEMANTIC_OUT:-$ROOT/build/semantic-core}"
CORE_DLL="$OUT_DIR/Kolt.Semantic.dll"
CLR_WORK="$OUT_DIR/clr-fixture"

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
JAVA_TRIPWIRE_LOG="${KOLT_SEMANTIC_TRIPWIRE:-$WORK/tripwire.log}"
: > "$JAVA_TRIPWIRE_LOG"
TARGET_MARKER="$WORK/target-code-executed.marker"
rm -f "$TARGET_MARKER"

# ---- stage 0: build the Kolt-authored core (Java permitted here only) -----------------------------
if [[ -n "${JAVA_HOME:-}" && -x "$JAVA_HOME/bin/java" ]]; then
	export PATH="$JAVA_HOME/bin:$PATH"
elif ! command -v java >/dev/null 2>&1; then
	echo "semantic-core: stage-0 build needs JAVA_HOME or java on PATH" >&2
	exit 1
fi

echo "== semantic-core: stage-0 build (Java allowed, recorded) =="
echo "cmd: timeout 1200 bash $ROOT/src/compiler/semantic-core/build.sh"
timeout 1200 bash "$ROOT/src/compiler/semantic-core/build.sh"
[[ -s "$CORE_DLL" ]] || die "stage-0 build did not produce $CORE_DLL"
echo "built: $CORE_DLL ($(wc -c < "$CORE_DLL") bytes)"

# ---- step-03 target context: ordinary CLR library + MSBuild-selected compile references -------------
echo "== semantic-core: step-03 target CLR fixture library and MSBuild compile references =="
rm -rf "$CLR_WORK"
mkdir -p "$CLR_WORK/ref" "$CLR_WORK/runtime"
dotnet build "$HERE/clr-library/ref/TargetLibrary.Ref.csproj" -c Release -o "$CLR_WORK/ref" -v q --nologo \
    -p:BaseIntermediateOutputPath="$CLR_WORK/obj/ref/" -p:BaseOutputPath="$CLR_WORK/bin/ref/"
dotnet build "$HERE/clr-library/runtime/TargetLibrary.Runtime.csproj" -c Release -o "$CLR_WORK/runtime" -v q --nologo \
    -p:BaseIntermediateOutputPath="$CLR_WORK/obj/runtime/" -p:BaseOutputPath="$CLR_WORK/bin/runtime/"
CLR_REF_DLL="$CLR_WORK/ref/TargetLibrary.dll"
CLR_RUNTIME_DLL="$CLR_WORK/runtime/TargetLibrary.dll"
[[ -s "$CLR_REF_DLL" && -s "$CLR_RUNTIME_DLL" ]] || die "step-03 target CLR fixtures were not built"
[[ "$(sha256sum "$CLR_REF_DLL" | awk '{print $1}')" != "$(sha256sum "$CLR_RUNTIME_DLL" | awk '{print $1}')" ]] \
    || die "reference and runtime target twins unexpectedly have identical bytes"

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
dotnet msbuild "$TARGET_CONTEXT_PROJ" -nologo -t:DumpSemanticCompileRefs \
    -p:SemanticCompileRefsFile="$CLR_WORK/compile-refs-framework-only.txt" \
    -p:IncludeTargetLibrary=false "${TARGET_CONTEXT_PROPS[@]}"
grep -Fqx "$CLR_REF_DLL" "$CLR_WORK/compile-refs.txt" \
    || die "MSBuild-selected compile references did not include the target reference assembly"
if grep -Fqx "$CLR_RUNTIME_DLL" "$CLR_WORK/compile-refs.txt"; then
    die "MSBuild-selected compile references unexpectedly included the runtime twin"
fi
grep -Fq "/packs/Microsoft.NETCore.App.Ref/" "$CLR_WORK/compile-refs.txt" \
    || die "MSBuild-selected compile references did not include the SDK targeting pack"
if grep -Fq "TargetLibrary" "$CLR_WORK/compile-refs-framework-only.txt"; then
    die "framework-only compile reference set unexpectedly included TargetLibrary"
fi
CLR_COMPILE_REFS="$(paste -sd ';' "$CLR_WORK/compile-refs.txt")"
CLR_FRAMEWORK_REFS="$(paste -sd ';' "$CLR_WORK/compile-refs-framework-only.txt")"
echo "target_compile_refs: count=$(wc -l < "$CLR_WORK/compile-refs.txt") sha256=$(sha256sum "$CLR_WORK/compile-refs.txt" | awk '{print $1}') target_ref=$CLR_REF_DLL runtime_twin=$CLR_RUNTIME_DLL"

# ---- stage 1: JVM-free execution controls ----------------------------------------------------------
DOTNET_BIN="$(command -v dotnet)"
DOTNET_DIR="$(dirname "$DOTNET_BIN")"
TRIPWIRE="$WORK/tripwire"
mkdir -p "$TRIPWIRE"
cat > "$TRIPWIRE/java" <<'EOF'
#!/usr/bin/env bash
echo "java invoked: $*" >> "$KOLT_SEMANTIC_TRIPWIRE"
exit 127
EOF
cat > "$TRIPWIRE/koltc" <<'EOF'
#!/usr/bin/env bash
echo "koltc invoked: $*" >> "$KOLT_SEMANTIC_TRIPWIRE"
exit 127
EOF
chmod +x "$TRIPWIRE/java" "$TRIPWIRE/koltc"
export KOLT_SEMANTIC_TRIPWIRE="$JAVA_TRIPWIRE_LOG"

SAN_PATH="$TRIPWIRE:$DOTNET_DIR:/usr/bin:/bin"
echo "== semantic-core: stage-1 controls (JVM-free execution) =="
resolved_java="$(env -i PATH="$SAN_PATH" /bin/bash -c 'command -v java')"
resolved_koltc="$(env -i PATH="$SAN_PATH" /bin/bash -c 'command -v koltc')"
[[ "$resolved_java" == "$TRIPWIRE/java" ]] || die "java tripwire not first on sanitized PATH (got $resolved_java)"
[[ "$resolved_koltc" == "$TRIPWIRE/koltc" ]] || die "koltc tripwire not first on sanitized PATH (got $resolved_koltc)"
echo "control: java=$resolved_java koltc=$resolved_koltc JAVA_HOME=<unset in sanitized env>"

run_core() { # <output-file> <core-args...> -> sets RC; optional RUN_CWD changes working directory
	local output_file="$1"
	shift
	local rc=0
	if [[ -n "${RUN_CWD:-}" ]]; then
		(cd "$RUN_CWD" && timeout 120 env -i \
			PATH="$SAN_PATH" \
			HOME="$HOME" \
			DOTNET_ROOT="$DOTNET_DIR" \
			DOTNET_CLI_TELEMETRY_OPTOUT=1 \
			DOTNET_NOLOGO=1 \
			DOTNET_GCHeapHardLimit=0x80000000 \
			DOTNET_gcServer=0 \
			KOLT_SEMANTIC_TRIPWIRE="$JAVA_TRIPWIRE_LOG" \
			KOLT_SEMANTIC_METADATA_MARKER="$TARGET_MARKER" \
			"$DOTNET_BIN" "$CORE_DLL" "$@" >"$output_file" 2>&1) || rc=$?
	else
		timeout 120 env -i \
			PATH="$SAN_PATH" \
			HOME="$HOME" \
			DOTNET_ROOT="$DOTNET_DIR" \
			DOTNET_CLI_TELEMETRY_OPTOUT=1 \
			DOTNET_NOLOGO=1 \
			DOTNET_GCHeapHardLimit=0x80000000 \
			DOTNET_gcServer=0 \
			KOLT_SEMANTIC_TRIPWIRE="$JAVA_TRIPWIRE_LOG" \
			KOLT_SEMANTIC_METADATA_MARKER="$TARGET_MARKER" \
			"$DOTNET_BIN" "$CORE_DLL" "$@" >"$output_file" 2>&1 || rc=$?
	fi
	return "$rc"
}

positive_case() { # <name> <fixture-relative>
	local name="$1"
	local fixture="$FIXTURES/$2"
	local output="$WORK/$name.out"
	local rc=0
	run_core "$output" "$fixture" || rc=$?
	echo "case=$name kind=positive fixture=$2 rc=$rc"
	sed 's/^/  | /' "$output"
	[[ "$rc" -eq 0 ]] || die "$name: expected exit 0, got $rc"
	python3 "$HERE/verify.py" positive "$fixture" "$output"
}

negative_case() { # <name> <fixture-relative> <expected-id> <expected-token> <expected-message-substring>
	local name="$1"
	local fixture="$FIXTURES/$2"
	local expected_id="$3"
	local expected_token="$4"
	local expected_message="$5"
	local output="$WORK/$name.out"
	local rc=0
	run_core "$output" "$fixture" || rc=$?
	echo "case=$name kind=negative fixture=$2 rc=$rc"
	sed 's/^/  | /' "$output"
	[[ "$rc" -eq 1 ]] || die "$name: expected exit 1, got $rc"
	python3 "$HERE/verify.py" negative "$fixture" "$output" "$expected_id" "$expected_token" "$expected_message"
}

positive_clr_case() { # <name> <fixture-rel> <callee> <logical-sig> <assembly> <version> <owner> <clr-sig> <call-text> <arg-types>
	local name="$1"
	local fixture="$FIXTURES/$2"
	local output="$WORK/$name.out"
	local rc=0
	run_core "$output" "$fixture" --compile-refs "$CLR_COMPILE_REFS" || rc=$?
	echo "case=$name kind=positive-clr fixture=$2 rc=$rc"
	sed 's/^/  | /' "$output"
	[[ "$rc" -eq 0 ]] || die "$name: expected exit 0, got $rc"
	python3 "$HERE/verify.py" positive-clr "$fixture" "$output" "$3" "$4" "$5" "$6" "$7" "$8" "$9" "${10}"
}

negative_clr_case() { # <name> <fixture-relative-or-absolute> <id> <token> <message> [selected|framework|none] [cwd]
	local name="$1"
	local fixture="$2"
	[[ "$fixture" == /* ]] || fixture="$FIXTURES/$fixture"
	local expected_id="$3"
	local expected_token="$4"
	local expected_message="$5"
	local refs_mode="${6:-selected}"
	local cwd="${7:-}"
	local output="$WORK/$name.out"
	local rc=0
	local -a core_args=("$fixture")
	case "$refs_mode" in
		selected) core_args+=(--compile-refs "$CLR_COMPILE_REFS") ;;
		framework) core_args+=(--compile-refs "$CLR_FRAMEWORK_REFS") ;;
		none) ;;
		*) die "$name: unknown refs mode $refs_mode" ;;
	esac
	RUN_CWD="$cwd"
	run_core "$output" "${core_args[@]}" || rc=$?
	RUN_CWD=""
	echo "case=$name kind=negative-clr fixture=$2 refs=$refs_mode rc=$rc"
	sed 's/^/  | /' "$output"
	[[ "$rc" -eq 1 ]] || die "$name: expected exit 1, got $rc"
	python3 "$HERE/verify.py" negative "$fixture" "$output" "$expected_id" "$expected_token" "$expected_message"
}

echo "== semantic-core: positive binding cases =="
positive_case identity positive/identity.kolt
positive_case two-functions positive/two-functions.kolt
positive_case boolean positive/boolean.kolt
positive_case unit-return positive/unit-return.kolt
positive_case upstream-return-types-positive upstream/function-return-types-positive.kolt

echo "== semantic-core: negative/refusal cases =="
negative_case unresolved-name upstream/unresolved-reference.kolt KSE0001 "missing" "unresolved reference 'missing'"
negative_case return-type-mismatch upstream/function-return-types-mismatch.kolt KSE0003 "value" "return type mismatch: expected Unit but found Int"
negative_case unsupported-binary negative/unsupported-binary-expression.kolt KSE0002 "value && value" "binary expressions are not supported"
negative_case unsupported-local negative/unsupported-local-declaration.kolt KSE0002 "val copy" "local declarations without an initializer are not supported"
negative_case unsupported-type negative/unsupported-type.kolt KSE0002 "Long" "unsupported parameter type 'Long'"
negative_case missing-return negative/missing-return.kolt KSE0004 "fun empty" "missing return in function 'empty'"

echo "== semantic-core: step-03 target CLR call binding cases =="
positive_clr_case clr-add clr/positive/add.kolt Add "Add(Int, Int): Int" TargetLibrary 1.0.0.0 TargetLib.MathOps "Add(System.Int32, System.Int32): System.Int32" "Add(left, right)" "Int,Int"
positive_clr_case clr-choose-int clr/positive/choose-int.kolt Choose "Choose(Int): Int" TargetLibrary 1.0.0.0 TargetLib.MathOps "Choose(System.Int32): System.Int32" "Choose(7)" "Int"
positive_clr_case clr-choose-bool clr/positive/choose-bool.kolt Choose "Choose(Boolean): Int" TargetLibrary 1.0.0.0 TargetLib.MathOps "Choose(System.Boolean): System.Int32" "Choose(flag)" "Boolean"
positive_clr_case clr-noop clr/positive/noop.kolt Noop "Noop(Int): Unit" TargetLibrary 1.0.0.0 TargetLib.MathOps "Noop(System.Int32): System.Void" "Noop(value)" "Int"

negative_clr_case clr-incompatible-signature clr/negative/incompatible-signature.kolt KSE0008 "Pick(1)" "no applicable public static CLR member for call 'Pick'"
negative_clr_case clr-wrong-arity clr/negative/wrong-arity.kolt KSE0008 "Add(1)" "no applicable public static CLR member for call 'Add'"
negative_clr_case clr-unresolved-callee clr/negative/unresolved-callee.kolt KSE0008 "Missing(1)" "no applicable public static CLR member for call 'Missing'"
negative_clr_case clr-unresolved-import clr/negative/unresolved-import.kolt KSE0007 "TargetLib.MathOps.Missing" "public static CLR member 'Missing' was not found"
negative_clr_case clr-ambiguous-member clr/negative/ambiguous-member.kolt KSE0009 "Choose(1)" "ambiguous public static CLR member for call 'Choose'"

ADJ="$WORK/runtime-adjacent"
mkdir -p "$ADJ"
cp "$CLR_RUNTIME_DLL" "$ADJ/TargetLibrary.dll"
cp "$FIXTURES/clr/negative/runtime-only-overload.kolt" "$ADJ/runtime-only-overload.kolt"
cp "$FIXTURES/clr/negative/runtime-only-import.kolt" "$ADJ/runtime-only-import.kolt"
cp "$FIXTURES/clr/negative/no-compile-refs.kolt" "$ADJ/no-compile-refs.kolt"
negative_clr_case clr-runtime-only-overload "$ADJ/runtime-only-overload.kolt" KSE0008 "Overload(true)" "no applicable public static CLR member for call 'Overload'" selected "$ADJ"
negative_clr_case clr-runtime-only-import "$ADJ/runtime-only-import.kolt" KSE0007 "RuntimeOnly" "public static CLR member 'RuntimeOnly' was not found" selected "$ADJ"
negative_clr_case clr-framework-only-import "$ADJ/runtime-only-import.kolt" KSE0007 "TargetLib.MathOps.RuntimeOnly" "CLR type 'TargetLib.MathOps' was not found" framework "$ADJ"
negative_clr_case clr-no-compile-refs "$ADJ/no-compile-refs.kolt" KSE0007 "TargetLib.MathOps.Add" "was not found in target compile references" none "$ADJ"

step12_positive_case() { # <name> <fixture-relative> [refs]
	local name="$1"
	local fixture="$FIXTURES/$2"
	local output="$WORK/$name.out"
	local rc=0
	if [[ "${3:-}" == "refs" ]]; then
		run_core "$output" "$fixture" --compile-refs "$CLR_COMPILE_REFS" || rc=$?
	else
		run_core "$output" "$fixture" || rc=$?
	fi
	echo "case=$name kind=step12-positive fixture=$2 rc=$rc"
	sed 's/^/  | /' "$output"
	[[ "$rc" -eq 0 ]] || die "$name: expected exit 0, got $rc"
	python3 "$HERE/verify_step12.py" positive "$fixture" "$output"
}

echo "== semantic-core: step-12 matrix-gap cases (val/var, definite assignment, shadowing, unary, if-expr, &&/||) =="
step12_positive_case step12-branches step12/positive/branches.kolt
step12_positive_case step12-definite step12/positive/definite.kolt
step12_positive_case step12-ifexpr step12/positive/ifexpr.kolt
step12_positive_case step12-unary step12/positive/unary.kolt
step12_positive_case step12-shortcircuit step12/positive/shortcircuit.kolt
step12_positive_case step12-shortcircuit-main step12/positive/shortcircuit-main.kolt refs
step12_positive_case step12-modulo step12/positive/modulo.kolt
step12_positive_case step12-implicit-unit step12/positive/implicit-unit.kolt refs
negative_case step12-definite-read step12/negative/definite-read.kolt KSE0027 "value" "used before definite assignment"
negative_case step12-definite-loop-read step12/negative/definite-loop-read.kolt KSE0027 "total" "used before definite assignment"
negative_case step12-val-reassign step12/negative/val-reassign.kolt KSE0016 "value" "cannot assign to immutable local 'value'"
negative_case step12-val-second-assign step12/negative/val-second-assign.kolt KSE0016 "value" "cannot assign to immutable local 'value'"
negative_case step12-val-branch-reassign step12/negative/val-branch-reassign.kolt KSE0016 "value" "cannot assign to immutable local 'value': it may already have been assigned"
negative_case step12-duplicate-local step12/negative/duplicate-local.kolt KSE0005 "value" "duplicate local declaration 'value'"
negative_case step12-out-of-scope step12/negative/out-of-scope.kolt KSE0001 "inner" "unresolved reference 'inner'"
negative_case step12-use-before-decl step12/negative/use-before-decl.kolt KSE0001 "second" "unresolved reference 'second'"
negative_case step12-incompatible-initializer step12/negative/incompatible-initializer.kolt KSE0013 "1" "local initializer type mismatch"
negative_case step12-incompatible-assign step12/negative/incompatible-assign.kolt KSE0013 "true" "assignment type mismatch"
negative_case step12-logical-operand-type step12/negative/logical-operand-type.kolt KSE0002 "flag && 1" "binary expressions are not supported"
negative_case step12-unary-operand-type step12/negative/unary-operand-type.kolt KSE0002 "!value" "unary expression '!' is not supported"
negative_case step12-ifexpr-branch-mismatch step12/negative/ifexpr-branch-mismatch.kolt KSE0028 "10 else true" "if expression branches have incompatible types"
negative_case step12-cond-if-type step12/negative/cond-if-type.kolt KSE0012 "value" "if condition must be Boolean but found Int"
negative_case step12-cond-while-type step12/negative/cond-while-type.kolt KSE0012 "total" "while condition must be Boolean but found Int"
negative_case step12-ownership step12/negative/ownership.kolt KFE0003 "move" "ownership modifier 'move' is not supported"

step15_positive_case() { # <name> <fixture-relative> [refs]
	local name="$1"
	local fixture="$FIXTURES/$2"
	local output="$WORK/$name.out"
	local rc=0
	if [[ "${3:-}" == "refs" ]]; then
		run_core "$output" "$fixture" --compile-refs "$CLR_COMPILE_REFS" || rc=$?
	else
		run_core "$output" "$fixture" || rc=$?
	fi
	echo "case=$name kind=step15-positive fixture=$2 rc=$rc"
	sed 's/^/  | /' "$output"
	[[ "$rc" -eq 0 ]] || die "$name: expected exit 0, got $rc"
	python3 "$HERE/verify_step15.py" positive "$fixture" "$output"
}

echo "== semantic-core: step-15 matrix-gap cases (nested definite assignment, while(true) completeness, source overloads) =="
step15_positive_case step15-nested-branches step15/positive/nested-branches.kolt
step15_positive_case step15-while-true step15/positive/while-true.kolt
step15_positive_case step15-overloads step15/positive/overloads.kolt
negative_case step15-nested-missing step15/negative/nested-missing.kolt KSE0027 "value" "used before definite assignment"
negative_case step15-while-reachable-exit step15/negative/while-reachable-exit.kolt KSE0004 "fun maybeHit" "missing return in function 'maybeHit'"
negative_clr_case step15-overload-no-applicable step15/negative/overload-no-applicable.kolt KSE0011 "pick(IntArray(3))" "no applicable Kotlin function declaration for call 'pick'" selected

if [[ -s "$KOLT_SEMANTIC_TRIPWIRE" ]]; then
	echo "semantic-core: stage-1 execution invoked java/koltc:" >&2
	cat "$KOLT_SEMANTIC_TRIPWIRE" >&2
	exit 1
fi
if [[ -e "$TARGET_MARKER" ]]; then
	echo "semantic-core: imported target assembly code was executed:" >&2
	cat "$TARGET_MARKER" >&2
	exit 1
fi
echo "semantic-core: GREEN (5 positive + 6 negative + 4 positive-clr + 9 negative-clr + 8 step12-positive + 16 step12-negative + 3 step15-positive + 3 step15-negative cases; java/koltc tripwire clean; imported target code unexecuted)"
