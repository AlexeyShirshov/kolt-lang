#!/usr/bin/env bash
# S2 stage-0 build (Java ALLOWED here, recorded in the log): compile the Kolt-authored
# semantic component with the existing toolchain (scripts/kolt.sh: koltc -> bir2cir ->
# ilemit) into S2Semantic.dll, then build the C# host against it. Stage 1
# (run-stage1.sh) only executes the built artifacts JVM-free, never invokes koltc.
# Outputs default to the campaign evidence dir so the experiments/ tree stays
# source-only; override with S2_EVIDENCE_DIR / S2_STAGE0_OUT.
set -u
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
EVIDENCE="${S2_EVIDENCE_DIR:-$ROOT/.pdca/issue-65-frontend-bootstrap/rv1/attempts/s2}"
STAGE0_OUT="${S2_STAGE0_OUT:-$EVIDENCE/stage0-out}"
LOG_STAGE0="$EVIDENCE/logs/01-stage0-compile.log"
LOG_HOSTBUILD="$EVIDENCE/logs/03-host-build.log"
mkdir -p "$EVIDENCE/logs" "$STAGE0_OUT" "$EVIDENCE/scratch/artifacts"

export JAVA_HOME="${JAVA_HOME:-/home/alex/.local/share/jdk-25-dl}"
export PATH="$JAVA_HOME/bin:$PATH"

fail=0
{
  echo "== S2 stage-0 (Java allowed, recorded boundary) =="
  echo "root=$ROOT"
  echo "evidence=$EVIDENCE"
  echo "stage0_out=$STAGE0_OUT"
  echo "cmd: bash scripts/kolt.sh experiments/kolt-frontend-bootstrap/semantic/SemanticComponent.kt -o S2Semantic -d <stage0-out> --exe"
  java -version 2>&1 | head -n 3
  echo "JAVA_HOME=$JAVA_HOME"
} | tee "$LOG_STAGE0"
bash "$ROOT/scripts/kolt.sh" "$SCRIPT_DIR/semantic/SemanticComponent.kt" -o S2Semantic -d "$STAGE0_OUT" --exe 2>&1 | tee -a "$LOG_STAGE0"
rc=${PIPESTATUS[0]}
echo "stage0-compile rc=$rc" | tee -a "$LOG_STAGE0"
[ "$rc" -eq 0 ] || fail=1

if [ "$fail" -eq 0 ]; then
  echo "== S2 host build ==" | tee "$LOG_HOSTBUILD"
  echo "cmd: dotnet build host/Host.csproj -c Release --artifacts-path <evidence>/scratch/artifacts -p:S2SemanticDll=$STAGE0_OUT/S2Semantic.dll" | tee -a "$LOG_HOSTBUILD"
  dotnet build "$SCRIPT_DIR/host/Host.csproj" -c Release --artifacts-path "$EVIDENCE/scratch/artifacts" -p:S2SemanticDll="$STAGE0_OUT/S2Semantic.dll" 2>&1 | tee -a "$LOG_HOSTBUILD"
  rc=${PIPESTATUS[0]}
  echo "host-build rc=$rc" | tee -a "$LOG_HOSTBUILD"
  [ "$rc" -eq 0 ] || fail=1
fi

HOST_DLL="$(find "$EVIDENCE/scratch/artifacts/bin" -name S2Host.dll -print -quit 2>/dev/null)"
echo "host dll: ${HOST_DLL:-NOT FOUND}" | tee -a "$LOG_HOSTBUILD"
[ -n "$HOST_DLL" ] || fail=1
sha256sum "$STAGE0_OUT/S2Semantic.dll" 2>/dev/null | tee -a "$LOG_STAGE0" || true
echo "stage0 overall fail=$fail"
exit $fail
