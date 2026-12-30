#!/usr/bin/env bash
# S2 stage-1 JVM-free end-to-end run. Every execution below runs in a sanitized
# environment (env -i, controlled PATH, JAVA_HOME unset, GC caps set INSIDE the
# sanitized env) wrapped in external `timeout 600`, output streamed via tee with
# rc=${PIPESTATUS[0]}. No Java and no koltc invocation anywhere in stage 1:
#   host (parse via #49 + Kolt semantic component -> BIR)
#   -> unchanged bir2cir -> unchanged ilemit -> produced .NET executable (expects 42)
#   -> negative inputs on the same host path (diagnostic, no BIR file written).
# Stage-0 artifacts (S2Semantic.dll, host binary, backend tools, stdlib refs) are
# inputs built by stage0-build.sh / make toolchain stdlib; their hashes are pinned
# by the evidence manifest. Logs default to the campaign evidence dir.
set -u
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
EVIDENCE="${S2_EVIDENCE_DIR:-$ROOT/.pdca/issue-65-frontend-bootstrap/rv1/attempts/s2}"
BACKEND="${S2_BACKEND_DIR:-$ROOT/build}"
STAGE0_OUT="${S2_STAGE0_OUT:-$EVIDENCE/stage0-out}"
LOG="$EVIDENCE/logs/04-stage1-e2e.log"
LOG_NEG="$EVIDENCE/logs/05-stage1-negative.log"
mkdir -p "$EVIDENCE/logs" "$EVIDENCE/bir" "$EVIDENCE/cir" "$EVIDENCE/out" "$EVIDENCE/bir-negative" "$EVIDENCE/bir-negative2"

BIR2CIR_DLL="$BACKEND/bir2cir-bin/bir2cir.dll"
ILEMIT_DLL="$BACKEND/ilemit-bin/ilemit.dll"
STDLIB_REF="$BACKEND/clr-stdlib/dll/Kolt.Private.Stdlib.dll"
STDLIB_RT="$BACKEND/clr-stdlib-rt/dll/Kolt.Stdlib.dll"
HOST_DLL="$(find "$EVIDENCE/scratch/artifacts/bin" -name S2Host.dll -print -quit 2>/dev/null)"
REFPACK="$(ls -d "$HOME"/.dotnet/packs/Microsoft.NETCore.App.Ref/10.*/ref/net10.0 2>/dev/null | sort -V | tail -n 1)"
[ -n "$REFPACK" ] || { echo "ref pack not found under ~/.dotnet/packs/Microsoft.NETCore.App.Ref/10.*/ref/net10.0" | tee "$LOG"; exit 9; }
FRAMEWORK_REFS="$(ls "$REFPACK"/*.dll | LC_ALL=C sort | paste -sd ';' -)"

SAN_ENV=(env -i
  PATH=/home/alex/.dotnet:/usr/bin:/bin
  HOME=/home/alex
  DOTNET_ROOT=/home/alex/.dotnet
  DOTNET_CLI_TELEMETRY_OPTOUT=1
  DOTNET_GCHeapHardLimit=0x80000000
  DOTNET_gcServer=0)

echo "== S2 stage-1 controls ==" | tee "$LOG"
{
  echo "root=$ROOT evidence=$EVIDENCE backend=$BACKEND"
  echo "host dll: ${HOST_DLL:-NOT FOUND}"
  echo "bir2cir: $BIR2CIR_DLL"
  echo "ilemit: $ILEMIT_DLL"
  echo "stdlib ref: $STDLIB_REF"
  echo "stdlib rt: $STDLIB_RT"
  echo "refpack: $REFPACK"
  echo "outer timeout: $(command -v timeout) ($(timeout --version | head -n 1))"
} | tee -a "$LOG"
for f in "$BIR2CIR_DLL" "$ILEMIT_DLL" "$STDLIB_REF" "$STDLIB_RT" "$HOST_DLL"; do
  [ -f "$f" ] || { echo "MISSING INPUT: $f" | tee -a "$LOG"; exit 9; }
done

"${SAN_ENV[@]}" bash -c '
  echo "effective-inside-sanitized: DOTNET_GCHeapHardLimit=${DOTNET_GCHeapHardLimit:-UNSET} DOTNET_gcServer=${DOTNET_gcServer:-UNSET}"
  if command -v java >/dev/null 2>&1; then echo "JAVA_PRESENT: $(command -v java)"; exit 9; else echo "JAVA_ABSENT_OK"; fi
  if [ -n "${JAVA_HOME:-}" ]; then echo "JAVA_HOME_SET=${JAVA_HOME}"; exit 9; else echo "JAVA_HOME_UNSET_OK"; fi
  if command -v koltc >/dev/null 2>&1; then echo "KOLTC_PRESENT_ON_PATH: $(command -v koltc)"; exit 9; else echo "KOLTC_ABSENT_FROM_SANITIZED_PATH_OK"; fi
  echo "sanitized PATH=$PATH"
' 2>&1 | tee -a "$LOG"
rc=${PIPESTATUS[0]}; echo "control-check rc=$rc" | tee -a "$LOG"; [ "$rc" -eq 0 ] || exit "$rc"

fail=0
run_case() { # <label> <logfile> <cmd...>
  local label="$1"; local logfile="$2"; shift 2
  echo "== $label ==" | tee -a "$logfile"
  echo "cmd: timeout 600 env -i <sanitized> $*" | tee -a "$logfile"
  timeout 600 "${SAN_ENV[@]}" "$@" 2>&1 | tee -a "$logfile"
  local rc=${PIPESTATUS[0]}
  echo "case=$label rc=$rc" | tee -a "$logfile"
  return $rc
}

DOTNET=/home/alex/.dotnet/dotnet
BIR_PATH="$EVIDENCE/bir/Sample.bir.json"

run_case "stage1 host: Sample.kt -> BIR" "$LOG" \
  "$DOTNET" "$HOST_DLL" "$SCRIPT_DIR/sample/Sample.kt" "$BIR_PATH" "$STDLIB_REF" || fail=1
if [ -s "$BIR_PATH" ]; then echo "bir written: $BIR_PATH ($(wc -c < "$BIR_PATH") bytes)" | tee -a "$LOG"; else echo "BIR MISSING: $BIR_PATH" | tee -a "$LOG"; fail=1; fi

run_case "stage1 backend: bir2cir (unchanged)" "$LOG" \
  "$DOTNET" "$BIR2CIR_DLL" "$EVIDENCE/cir" --compile-refs "$FRAMEWORK_REFS;$STDLIB_REF;$STDLIB_RT" "$BIR_PATH" || fail=1
CIR_FILES="$(find "$EVIDENCE/cir" -name '*.cir.json' | LC_ALL=C sort)"
if [ -n "$CIR_FILES" ]; then echo "cir files:" | tee -a "$LOG"; echo "$CIR_FILES" | tee -a "$LOG"; else echo "NO CIR FILES" | tee -a "$LOG"; fail=1; fi

# shellcheck disable=SC2086
run_case "stage1 backend: ilemit (unchanged)" "$LOG" \
  "$DOTNET" "$ILEMIT_DLL" "$EVIDENCE/out" S2Sample \
    --compile-refs "$FRAMEWORK_REFS;$STDLIB_RT" \
    --runtime-refs "$STDLIB_RT" \
    --target-framework-moniker ".NETCoreApp,Version=v10.0" $CIR_FILES || fail=1
cp "$STDLIB_RT" "$EVIDENCE/out/Kolt.Stdlib.dll"
printf '%s' '{"runtimeOptions":{"tfm":"net10.0","framework":{"name":"Microsoft.NETCore.App","version":"10.0.0"}}}' > "$EVIDENCE/out/S2Sample.runtimeconfig.json"

if [ -f "$EVIDENCE/out/S2Sample.dll" ]; then
  timeout 600 "${SAN_ENV[@]}" "$DOTNET" "$EVIDENCE/out/S2Sample.dll" > "$EVIDENCE/logs/06-run-stdout.txt" 2> "$EVIDENCE/logs/06-run-stderr.txt"
  rc=$?
  echo "case=stage1 produced-exe rc=$rc stdout=[$(cat "$EVIDENCE/logs/06-run-stdout.txt")] stderr=[$(cat "$EVIDENCE/logs/06-run-stderr.txt")]" | tee -a "$LOG"
  [ "$rc" -eq 0 ] || fail=1
  if grep -qx '42' "$EVIDENCE/logs/06-run-stdout.txt"; then echo "S2_E2E_OK expected=42 observed=42" | tee -a "$LOG"; else echo "S2_E2E_MISMATCH expected 42" | tee -a "$LOG"; fail=1; fi
else
  echo "PRODUCED EXE MISSING: $EVIDENCE/out/S2Sample.dll" | tee -a "$LOG"; fail=1
fi

echo "== stage1 negative cases (same host path; diagnostic + no BIR output) ==" | tee "$LOG_NEG"
check_negative() { # <label> <sample> <bir-out> <expected-diagnostic-substring>
  local label="$1" sample="$2" birout="$3" needle="$4"
  rm -f "$birout"
  run_case "$label" "$LOG_NEG" "$DOTNET" "$HOST_DLL" "$sample" "$birout" "$STDLIB_REF"
  local rc=$?
  if [ "$rc" -eq 0 ]; then echo "case=$label UNEXPECTED SUCCESS rc=0" | tee -a "$LOG_NEG"; return 1; fi
  if [ -e "$birout" ]; then echo "case=$label BIR FILE WRITTEN DESPITE REJECTION: $birout" | tee -a "$LOG_NEG"; return 1; fi
  if grep -q "$needle" "$LOG_NEG"; then echo "case=$label S2_NEGATIVE_OK diagnostic contains [$needle], no BIR output" | tee -a "$LOG_NEG"; return 0; fi
  echo "case=$label diagnostic needle [$needle] NOT FOUND in log" | tee -a "$LOG_NEG"; return 1
}
check_negative "negative type-mismatch add(x,true)" \
  "$SCRIPT_DIR/sample-negative/SampleNegative.kt" "$EVIDENCE/bir-negative/SampleNegative.bir.json" \
  "type mismatch: argument 2 of 'add' expects kotlin.Int but got kotlin.Boolean" || fail=1
check_negative "negative unresolved name add(x,w)" \
  "$SCRIPT_DIR/sample-negative2/SampleNegative2.kt" "$EVIDENCE/bir-negative2/SampleNegative2.bir.json" \
  "unresolved name 'w'" || fail=1

echo "stage1 overall fail=$fail" | tee -a "$LOG"
echo "stage1 overall fail=$fail" | tee -a "$LOG_NEG"
exit $fail
