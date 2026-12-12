#!/usr/bin/env bash
# Positive end-to-end proof for the FIR ownership spike (issue #48): a program that uses the
# kolt.spike marker annotations correctly must pass the ownership checker, compile through the
# full koltc -> bir2cir -> ilemit pipeline, and run with the expected output.
source "$(cd "$(dirname "$0")/../../.." && pwd)/scripts/lib.sh"
HERE="$ROOT/tests/special/fir-ownership-spike"
OUT="$ROOT/build/fir-ownership-spike"
mkdir -p "$OUT/bir" "$OUT/cir" "$OUT/il"
need_kotc
need_tool bir2cir
need_tool ilemit
need_fe_klib
need_stdlib_ref
need_stdlib_rt
need_dotnet_reference_sets
lowering_refs="$(refset_join "$FRAMEWORK_COMPILE_REFS" "$STDLIB_REF_DLL" "$STDLIB_RT_DLL")"
emission_refs="$(refset_join "$FRAMEWORK_COMPILE_REFS" "$STDLIB_RT_DLL")"
"$KOTC" "$HERE/valid.kt" -no-stdlib -classpath "$FE_KLIB" \
    -P "plugin:kolt:bir-format=json" -d "$OUT/bir"
dotnet "$BIR2CIR_DLL" "$OUT/cir" --compile-refs "$lowering_refs" --cir-format=json \
    "$OUT/bir"/*.bir.json
dotnet "$ILEMIT_DLL" "$OUT/il" FirOwnershipSpike --compile-refs "$emission_refs" \
    --runtime-refs "$STDLIB_RT_DLL" --target-framework-moniker "$KOLT_TARGET_FRAMEWORK_MONIKER" \
    "$OUT/cir"/*.cir.json
write_runtimeconfig "$OUT/il" FirOwnershipSpike
cp "$STDLIB_RT_DLL" "$OUT/il/"
actual="$(dotnet "$OUT/il/FirOwnershipSpike.dll")"
expected='ownership-spike total=52 label=res-1'
[[ "$actual" == "$expected" ]] || die "fir-ownership-spike returned '$actual', expected '$expected'"
info 'PASS fir ownership spike (checker accepts valid ownership program; exact stdout verified)'
