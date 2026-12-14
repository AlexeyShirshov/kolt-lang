#!/usr/bin/env bash
# Step-02 semantic-core gate for issue-61.
#
# Stage 0 (Java allowed, recorded): build the #59 frontend and compile the Kolt-authored
# semantic core with scripts/kolt.sh into build/semantic-core/Kolt.Semantic.dll.
# Stage 1 checks (JVM-free): run the compiled core through dotnet under a sanitized
# environment with java/koltc tripwires, assert the bound model (logical signature,
# reference -> exact declaration identity, original source spans) for positive inputs,
# and assert source-located refusal with no bound model for negative/unsupported inputs.
set -euo pipefail
SOURCE="${BASH_SOURCE[0]:-$0}"
ROOT="$(cd -- "$(dirname -- "$SOURCE")/../.." && pwd -P)"
source "$ROOT/scripts/lib.sh"

HERE="$ROOT/tests/semantic-core"
FIXTURES="$HERE/fixtures"
OUT_DIR="${KOLT_SEMANTIC_OUT:-$ROOT/build/semantic-core}"
CORE_DLL="$OUT_DIR/Kolt.Semantic.dll"

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
JAVA_TRIPWIRE_LOG="${KOLT_SEMANTIC_TRIPWIRE:-$WORK/tripwire.log}"
: > "$JAVA_TRIPWIRE_LOG"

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

run_core() { # <output-file> <fixture-absolute-path> -> sets RC
	local output_file="$1"
	local fixture="$2"
	local rc=0
	timeout 120 env -i \
		PATH="$SAN_PATH" \
		HOME="$HOME" \
		DOTNET_ROOT="$DOTNET_DIR" \
		DOTNET_CLI_TELEMETRY_OPTOUT=1 \
		DOTNET_NOLOGO=1 \
		DOTNET_GCHeapHardLimit=0x80000000 \
		DOTNET_gcServer=0 \
		"$DOTNET_BIN" "$CORE_DLL" "$fixture" >"$output_file" 2>&1 || rc=$?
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

echo "== semantic-core: positive binding cases =="
positive_case identity positive/identity.kolt
positive_case two-functions positive/two-functions.kolt
positive_case boolean positive/boolean.kolt
positive_case unit-return positive/unit-return.kolt
positive_case upstream-return-types-positive upstream/function-return-types-positive.kolt

echo "== semantic-core: negative/refusal cases =="
negative_case unresolved-name upstream/unresolved-reference.kolt KSE0001 "missing" "unresolved reference 'missing'"
negative_case return-type-mismatch upstream/function-return-types-mismatch.kolt KSE0003 "value" "return type mismatch: expected Unit but found Int"
negative_case unsupported-binary negative/unsupported-binary-expression.kolt KSE0002 "value + 1" "binary expressions are not supported"
negative_case unsupported-local negative/unsupported-local-declaration.kolt KSE0002 "val copy = value" "local declarations are not supported"
negative_case unsupported-type negative/unsupported-type.kolt KSE0002 "Long" "unsupported parameter type 'Long'"
negative_case missing-return negative/missing-return.kolt KSE0004 "fun empty" "missing return in function 'empty'"

if [[ -s "$KOLT_SEMANTIC_TRIPWIRE" ]]; then
	echo "semantic-core: stage-1 execution invoked java/koltc:" >&2
	cat "$KOLT_SEMANTIC_TRIPWIRE" >&2
	exit 1
fi
echo "semantic-core: GREEN (5 positive + 6 negative cases; java/koltc tripwire clean)"
