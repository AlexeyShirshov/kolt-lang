#!/usr/bin/env bash
# .NET-only gate for the promoted frontend parser/AST/diagnostics component (#59).
#
# Proves the ordinary build and test path needs no Java: a `java` tripwire is placed first
# on PATH and JAVA_HOME is cleared; any Java invocation leaves a marker and fails this gate.
# Parser regeneration is a separate explicit maintainer command (scripts/regenerate-parser.sh).
set -euo pipefail

ROOT="$(cd -- "$(dirname -- "$0")/../.." && pwd -P)"
DOTNET="${DOTNET:-$(command -v dotnet)}"
[[ -n "$DOTNET" ]] || { echo "verify-frontend: dotnet not found" >&2; exit 1; }

COMPONENT="$ROOT/src/compiler/frontend"
CLI_PROJECT="$ROOT/src/compiler/frontend-cli"
TESTS="$ROOT/tests/frontend-parser"
CONFIGURATION=Release

for generated in KotlinLexer.cs KotlinParser.cs KotlinParserBaseVisitor.cs KotlinParserVisitor.cs; do
	[[ -s "$COMPONENT/Generated/$generated" ]] || {
		echo "verify-frontend: missing committed generated input: $COMPONENT/Generated/$generated" >&2
		exit 1
	}
done

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

JAVA_TRIPWIRE="$WORK/java"
cat >"$JAVA_TRIPWIRE" <<'EOF'
#!/usr/bin/env bash
echo "java invoked: $*" >> "$KOLT_JAVA_TRIPWIRE"
exit 127
EOF
chmod +x "$JAVA_TRIPWIRE"
export KOLT_JAVA_TRIPWIRE="$WORK/java-invoked.txt"
export JAVA_HOME=
export DOTNET_GCHeapHardLimit=0x80000000
export DOTNET_gcServer=0
export PATH="$WORK:$PATH"

resolved_java="$(command -v java || true)"
[[ "$resolved_java" == "$JAVA_TRIPWIRE" ]] || {
	echo "verify-frontend: could not install the Java tripwire (java resolves to '$resolved_java')" >&2
	exit 1
}

echo "== verify-frontend: gate selector wiring =="
bash "$TESTS/gate-selection.sh"

echo "== verify-frontend: build the frontend library, CLI adapter and tests (no Java) =="
"$DOTNET" build "$COMPONENT" -c "$CONFIGURATION" -v minimal --nologo
"$DOTNET" build "$CLI_PROJECT" -c "$CONFIGURATION" -v minimal --nologo

echo "== verify-frontend: frontend tests =="
timeout 600 "$DOTNET" test "$TESTS" -c "$CONFIGURATION" -v minimal --nologo

CLI_DLL="$CLI_PROJECT/bin/$CONFIGURATION/net10.0/kolt-frontend.dll"
[[ -s "$CLI_DLL" ]] || { echo "verify-frontend: CLI assembly not found: $CLI_DLL" >&2; exit 1; }

run_cli() { # <expected rc> <label> <args...>
	local expected="$1" label="$2"
	shift 2
	local rc=0
	"$DOTNET" "$CLI_DLL" "$@" >"$WORK/$label.out" 2>"$WORK/$label.err" || rc=$?
	cat "$WORK/$label.out" "$WORK/$label.err"
	[[ "$rc" -eq "$expected" ]] || {
		echo "verify-frontend: $label: expected exit $expected, got $rc" >&2
		exit 1
	}
}

echo "== verify-frontend: CLI executable-path admission =="
run_cli 0 kernel-parse parse "$TESTS/fixtures/positive/kernel.kolt"
run_cli 0 fib-check check "$TESTS/fixtures/positive/fib.kolt"
run_cli 0 ast-dump parse --dump-ast "$TESTS/fixtures/positive/fib.kolt"
grep -q '"kind": "function"' "$WORK/ast-dump.out" || {
	echo "verify-frontend: AST dump has no function node" >&2
	exit 1
}
grep -q '"name": "fib"' "$WORK/ast-dump.out" || {
	echo "verify-frontend: AST dump has no fib declaration" >&2
	exit 1
}

run_cli 1 ownership-check check "$TESTS/fixtures/ownership/executable-rejected.kolt"
grep -q 'KFE0003' "$WORK/ownership-check.err" || {
	echo "verify-frontend: ownership rejection did not report KFE0003" >&2
	exit 1
}
grep -qi 'ownership' "$WORK/ownership-check.err" || {
	echo "verify-frontend: ownership rejection message is not explicit" >&2
	exit 1
}

run_cli 1 malformed-parse parse "$TESTS/fixtures/negative/malformed.kolt"
grep -q 'KFE0001' "$WORK/malformed-parse.err" || {
	echo "verify-frontend: malformed input did not report KFE0001" >&2
	exit 1
}

run_cli 1 class-remainder-check check "$TESTS/fixtures/negative/prefix-remainder.kolt"
grep -q 'KFE0002' "$WORK/class-remainder-check.err" || {
	echo "verify-frontend: unsupported remainder did not report KFE0002" >&2
	exit 1
}

if [[ -s "$KOLT_JAVA_TRIPWIRE" ]]; then
	echo "verify-frontend: ordinary build/test invoked Java:" >&2
	cat "$KOLT_JAVA_TRIPWIRE" >&2
	exit 1
fi

echo "verify-frontend: OK — frontend build, tests and CLI checks passed with no Java invocation"
