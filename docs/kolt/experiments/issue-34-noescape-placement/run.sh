#!/bin/bash
set -euo pipefail

experiment=$(realpath "$(dirname "$0")")
source_probe=$(realpath "$experiment/../issue-34-allocation-path")
dotnet_root=$(realpath "$1")
step2_gc=$(realpath "$2")
experimental_gc=$(realpath "$3")
probe=$(realpath "$4")  # Directory containing the accepted Step 3 Probe.dll.
marker_dir=$(realpath "$5")
mkdir -p "$6"
logs=$(realpath "$6")
framework="$dotnet_root/shared/Microsoft.NETCore.App/10.0.0"
test ! -e "$logs/runs.log"
ulimit -c 0

run() {
    local log=$1 rc=0
    shift
    printf '%q ' "$@" >> "$logs/runs.log"
    "$@" > "$logs/$log" 2>&1 || rc=$?
    printf '| exit=%s | %s\n' "$rc" "$log" >> "$logs/runs.log"
    return "$rc"
}

run artifact.sha256 sha256sum \
    "$dotnet_root/dotnet" "$framework/libcoreclr.so" "$framework/libclrjit.so" \
    "$framework/System.Private.CoreLib.dll" "$framework/libclrgc.so" \
    "$step2_gc" "$experimental_gc" "$experimental_gc.dbg" \
    "$probe/Probe.dll" "$marker_dir/liballocation_probe.so" \
    "$source_probe"/{Probe.csproj,Program.cs,marker.c,trace.py} \
    "$experiment"/{run.sh,trace-placement.py,verify.py,collector.patch}
run elf.log readelf -n "$framework/libcoreclr.so" "$framework/libclrgc.so" \
    "$step2_gc" "$experimental_gc" "$experimental_gc.dbg"
find "$framework" -type f -print0 | sort -z | xargs -0 sha256sum > "$logs/framework.before"
for mode in step2 experimental; do
    gc=$step2_gc
    if [[ $mode == experimental ]]; then gc=$experimental_gc; fi
    run "$mode.runtimeconfig.json" jq --arg gc "$gc" \
        '.runtimeOptions.configProperties["System.GC.Path"]=$gc' "$probe/Probe.runtimeconfig.json"
done
run stock.runtimeconfig.json cat "$probe/Probe.runtimeconfig.json"
run configs.sha256 sha256sum "$logs/"*.runtimeconfig.json

observe() {
    local mode=$1 config=$2 selection=$3
    run "$mode.log" env -i PATH=/usr/bin:/bin HOME="$HOME" \
        PLACEMENT_MODE="$selection" STEP3_TRACE="$source_probe/trace.py" \
        timeout 90s gdb -nx -batch -ex "source $experiment/trace-placement.py" \
        --args /usr/bin/env -i PATH=/usr/bin:/bin LD_LIBRARY_PATH="$marker_dir" \
        DOTNET_PerfMapEnabled=3 DOTNET_TieredCompilation=0 \
        "$dotnet_root/dotnet" exec --runtimeconfig "$logs/$config.runtimeconfig.json" \
        "$probe/Probe.dll"
}

observe stock stock control
observe step2 step2 control
observe unarmed experimental control
observe placement experimental armed
run framework-match.log sha256sum -c "$logs/framework.before"
run artifact-match.log sha256sum -c "$logs/artifact.sha256"
run config-match.log sha256sum -c "$logs/configs.sha256"
run verify.log python3 "$experiment/verify.py" "$logs" "$framework" "$step2_gc" "$experimental_gc"
