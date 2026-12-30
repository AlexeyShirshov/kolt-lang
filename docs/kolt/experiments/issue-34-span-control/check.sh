#!/usr/bin/env bash
set -euo pipefail

if [[ $# != 1 || $1 != /* ]]; then
    printf 'Usage: bash check.sh ABSOLUTE_WORK_DIRECTORY\n' >&2
    exit 2
fi

dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
build=$1
mkdir -p -- "$build"
cc -std=c11 -O2 -Wall -Wextra -Werror -shared -fPIC \
    "$dir/buffer.c" -o "$build/libspancontrol.so"
dotnet build "$dir/Control.csproj" -c Release --artifacts-path "$build/artifacts" \
    --disable-build-servers
export LD_LIBRARY_PATH="$build"
export DOTNET_TieredCompilation=0
output=$(dotnet "$build/artifacts/bin/Control/release/Control.dll") || {
    status=$?
    printf '%s\n' "$output"
    exit "$status"
}
printf '%s\n' "$output"
printf '%s\n' "$output" | awk '
    /^case mode=(direct|callback) / && /n=4096 .*verified=4096 released=yes$/ { cases[$2]++ }
    /^sample / && /ops=1000000 / { samples++ }
    /^sort sample=/ && /ops_per_mode=128 / { sort_samples++ }
    END {
        if (cases["mode=direct"] != 1 || cases["mode=callback"] != 1 || samples != 9 || sort_samples != 9) {
            print "Missing S1 evidence: expected one verified case per mode and nine samples per measurement."
            exit 1
        }
    }
'
