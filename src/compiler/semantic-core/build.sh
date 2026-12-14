#!/usr/bin/env bash
# Stage-0 build of the Kolt-authored semantic core (#61 step 02).
#
# The Kolt core is compiled by the inherited JVM-based stage-0 toolchain (Java is allowed
# here and only here). The resulting Kolt.Semantic.dll references the #59 typed AST library
# Kolt.Frontend.dll through the ordinary CLR reference set and is executed later without Java.
set -euo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "$0")" && pwd -P)"
source "$SCRIPT_DIR/../../../scripts/lib.sh"

OUT_DIR="${KOLT_SEMANTIC_OUT:-$ROOT/build/semantic-core}"
CONFIGURATION="${KOLT_BUILD_CONFIGURATION:-Release}"

# Stage-0 toolchain and the CLR stdlib artifacts (fingerprint-aware, same helpers as other gates).
need_kotc
need_tool ilemit
need_tool bir2cir
need_tool dll2klib
need_fe_klib
need_stdlib_ref
need_stdlib_rt

# Build the #59 frontend library and its CLI project; the CLI output carries the frontend
# runtime dependencies (Roslyn text/diagnostic API and the ANTLR runtime) that the Kolt core
# also references at compile/link time.
dotnet build "$ROOT/src/compiler/frontend" -c "$CONFIGURATION" -v q --nologo
dotnet build "$ROOT/src/compiler/frontend-cli" -c "$CONFIGURATION" -v q --nologo

FRONTEND_DLL="$ROOT/src/compiler/frontend/bin/$CONFIGURATION/net10.0/Kolt.Frontend.dll"
CLI_OUT="$ROOT/src/compiler/frontend-cli/bin/$CONFIGURATION/net10.0"
ROSLYN_DLL="$CLI_OUT/Microsoft.CodeAnalysis.dll"
ANTLR_DLL="$CLI_OUT/Antlr4.Runtime.Standard.dll"

for required in "$FRONTEND_DLL" "$ROSLYN_DLL" "$ANTLR_DLL"; do
	[[ -s "$required" ]] || die "missing semantic-core build input: $required"
done

mkdir -p "$OUT_DIR"
exec bash "$ROOT/scripts/kolt.sh" "$SCRIPT_DIR/src" -o Kolt.Semantic -d "$OUT_DIR" --exe \
	--ref "$FRONTEND_DLL" --ref "$ROSLYN_DLL" --ref "$ANTLR_DLL"
