#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export LC_ALL=C LD_LIBRARY_PATH="$PWD/attempts/1/build"
trace="${TRACE:-$HOME/.dotnet/tools/dotnet-trace}"
root="$PWD/attempts/1"
mkdir -p "$root/build"
run() {
    local log=$1 rc=0
    shift
    printf '%q ' "$@" > "$log"
    printf '\n' >> "$log"
    "$@" >> "$log" 2>&1 || rc=$?
    printf '\nexit=%d\n' "$rc" >> "$log"
    return "$rc"
}
run "$root/dotnet.log" dotnet --info
run "$root/gcc.log" gcc --version
run "$root/trace-version.log" "$trace" --version
run "$root/hardware.log" lscpu
run "$root/native-build.log" gcc -O3 -fPIC -shared -Wall -Wextra kernel.c -o "$root/build/libkernel.so"
run "$root/managed-build.log" dotnet build Probe.csproj -c Release --artifacts-path "$root/build"
app="$root/build/bin/Probe/release/Probe.dll"
for rep in 1 2 3; do
    for n in 0 256 4096 65536 1048576; do
        count=$(( 134217728 / (n == 0 ? 1 : n) ))
        if ((count>150000)); then count=150000; fi
        for mode in control forced; do
            for impl in managed native; do
                d="$root/r${rep}-${n}-${mode}-${impl}"
                mkdir -p "$d"
                run "$d/run.log" "$trace" collect --show-child-io --rundown false --providers \
                    Microsoft-Windows-DotNETRuntime:0x1:4,GC-Probe-Clock:0x0:4 \
                    -o "$d/raw.nettrace" -- dotnet "$app" "$impl" "$mode" "$n" "$count" "$d"
                run "$d/decode.log" dotnet "$app" decode "$d/raw.nettrace" "$d/events.csv"
            done
        done
    done
done
