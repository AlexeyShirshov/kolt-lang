#!/usr/bin/env bash
# Additive selector check for the standalone frontend-parser gate (#59).
#
# The canonical `tests/gate-selection/run.sh` policy self-test keeps its original exact-set
# expectations, so the new component gate proves its own selector wiring here: every frontend
# component path selects exactly the `frontend_parser` suite, and `--release` (which must match
# canonical `make verify`) includes it. Paths are explicit, so this check does not depend on the
# checkout's Git state.
set -euo pipefail

ROOT="$(cd -- "$(dirname -- "$0")/../.." && pwd -P)"
source "$ROOT/scripts/lib.sh"

suite_line() { # [gate.sh arguments...]
	local line
	line="$(bash "$ROOT/scripts/gate.sh" --dry-run "$@" | sed -n 's/^suites to run: //p')"
	[[ -n "$line" ]] || die "could not obtain suite selection for: $*"
	printf '%s\n' "$line"
}

assert_frontend_suite() { # <fixture-name> <path...>
	local name="$1" got
	shift
	got="$(suite_line "$@")"
	[[ "$got" == frontend_parser ]] || die "$name: expected suite 'frontend_parser', got '$got'"
}

assert_frontend_suite frontend-library src/compiler/frontend
assert_frontend_suite frontend-component src/compiler/frontend/Syntax/Ast.cs
assert_frontend_suite frontend-cli src/compiler/frontend-cli/Program.cs
assert_frontend_suite frontend-tests tests/frontend-parser/ParserTests.cs
assert_frontend_suite frontend-mixed src/compiler/frontend/Syntax/Ast.cs tests/frontend-parser/ParserTests.cs

release_suites="$(suite_line --release)"
[[ " $release_suites " == *' frontend_parser '* ]] ||
	die "--release must include the standalone frontend parser gate: got '$release_suites'"
[[ " $release_suites " == *' packagedsdk '* ]] ||
	die "--release must still include verify-packaged-sdk: got '$release_suites'"

echo "frontend-parser gate selection: GREEN"
