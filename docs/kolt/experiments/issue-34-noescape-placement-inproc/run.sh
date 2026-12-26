#!/bin/bash
set -euo pipefail

experiment=$(realpath "$(dirname "$0")")
vmr=$(realpath "$1")
archive=$(realpath "$2")
deps=$(realpath "$3")
step2_gc=$(realpath "$4")
mkdir "$5"
work=$(realpath "$5")
logs="$work/logs"
mkdir "$logs" "$work/src" "$work/dotnet"
ulimit -c 0

run() {
    local log=$1 rc=0
    shift
    printf '%q ' "$@" >> "$logs/runs.log"
    "$@" > "$logs/$log" 2>&1 || rc=$?
    printf '| exit=%s | %s\n' "$rc" "$log" >> "$logs/runs.log"
    return "$rc"
}

source_revision=b0f34d51fccc69fd334253924abd8d6853fad7aa
runtime_revision=60629d14374c56f1cb51819049ad1fa529307f8d
gc_tree=54056e339d9698d195dfd030a64bc27bebf02c47
test "$(git -C "$vmr" rev-parse HEAD)" = "$source_revision"
test "$(git -C "$vmr" rev-parse HEAD:src/runtime/src/coreclr/gc)" = "$gc_tree"
git -C "$vmr" show HEAD:src/source-manifest.json > "$logs/source-manifest.json"
run sources.log grep -A2 '"path": "runtime"' "$logs/source-manifest.json"
grep -Fq "$runtime_revision" "$logs/sources.log"
printf 'vmr=%s\nruntime=%s\ngc_tree=%s\n' \
    "$source_revision" "$runtime_revision" "$gc_tree" > "$logs/source-revisions"

archive_hash=0ae89668345e85a3c4977cd72e94480e0558baea494bffeaf698bb5be400b8ca78b6b58f8a1024e7d221cbcdfbe6810372e72edb611cd3c5004c9792ea8940b2
printf '%s  %s\n' "$archive_hash" "$archive" > "$logs/runtime.sha512"
run archive-check.log sha512sum -c "$logs/runtime.sha512"
run extract.log tar -xf "$archive" -C "$work/dotnet"
framework="$work/dotnet/shared/Microsoft.NETCore.App/10.0.0"
test "$(head -1 "$framework/.version")" = "$source_revision"
find "$framework" -type f -print0 | sort -z | xargs -0 sha256sum > "$logs/framework.sha256"

run sdk.log dotnet --version
test "$(cat "$logs/sdk.log")" = 10.0.401
run gcc.log gcc --version
run cmake.log cmake --version
run probe-build.log dotnet build "$experiment/Probe.csproj" -c Release \
    --artifacts-path "$work/probe"
app="$work/probe/bin/Probe/release"
run probe.il.log env DOTNET_ROLL_FORWARD=Major ilspycmd -il -t Program "$app/Probe.dll"

observe() {
    local gc=$1 mode=$2
    run "$mode.runtimeconfig.json" jq --arg gc "$gc" \
        '.runtimeOptions.configProperties["System.GC.Path"] = $gc' "$app/Probe.runtimeconfig.json" || return
    run "$mode-config.sha256" sha256sum "$logs/$mode.runtimeconfig.json" || return
    run "$mode.log" env -i PATH=/usr/bin:/bin timeout 90s "$work/dotnet/dotnet" \
        exec --runtimeconfig "$logs/$mode.runtimeconfig.json" "$app/Probe.dll" "$gc"
}

# Negative control: actual loading is not sufficient to pass.
red=0
observe "$step2_gc" red || red=$?
test "$red" -eq 1
grep -Fxq 'FAIL loaded collector has no NoEscape placement diagnostic' "$logs/red.log"

git -C "$vmr" archive HEAD:src/runtime | tar -x -C "$work/src"
cd "$work/src"
run gc-source-before.sha256 sha256sum src/coreclr/gc/gc.cpp
grep -q '^4d92ead47fc1472ea47f4c2c0b8d9246def3f49ac427f374703d1aadfe74de8c ' \
    "$logs/gc-source-before.sha256"
run patch-check.log git apply --check "$experiment/collector.patch"
run patch.log git apply "$experiment/collector.patch"
run gc-source-after.sha256 sha256sum src/coreclr/gc/gc.cpp

includes="$deps/include:$deps/include/x86_64-linux-gnu:$deps/include/mit-krb5"
run configure.log env CPATH="$includes" CMAKE_INCLUDE_PATH="$deps/include" \
    CMAKE_LIBRARY_PATH="$deps/lib/x86_64-linux-gnu" \
    ./src/coreclr/build-runtime.sh -release -gcc -numproc 2 -configureonly \
    -subdir noescape-inproc -cmakeargs \
    -DLIBGSS=/usr/lib/x86_64-linux-gnu/libgssapi_krb5.so.2
obj=artifacts/obj/coreclr/linux.x64.Release/noescape-inproc
run gc-build.log env CPATH="$includes" cmake --build "$obj" --target clrgc --parallel 2
gc="$PWD/$obj/gc/libclrgc.so"

run artifacts.sha256 sha256sum "$gc" "$step2_gc" "$framework/libclrgc.so" \
    "$work/dotnet/dotnet" "$app/Probe.dll" "$framework/libcoreclr.so" \
    "$framework/libclrjit.so" "$framework/System.Private.CoreLib.dll" \
    "$experiment"/{collector.patch,Probe.csproj,Program.cs,run.sh}
run elf.log readelf -n "$gc" "$step2_gc" "$framework/libclrgc.so"
test "$(cut -d ' ' -f 1 "$logs/artifacts.sha256" | head -3 | sort -u | wc -l)" -eq 3
observe "$gc" placement
run config-check.log sha256sum -c "$logs/placement-config.sha256" "$logs/red-config.sha256"
run framework-check.log sha256sum -c "$logs/framework.sha256"
run artifact-check.log sha256sum -c "$logs/artifacts.sha256"

verify_mapping() {
    local label=$1 file=$2 major minor inode
    read -r major minor inode < <(python3 -c '
import os, sys
st = os.stat(sys.argv[1])
print(os.major(st.st_dev), os.minor(st.st_dev), st.st_ino)
' "$file")
    local address perms offset device mapped_inode mapped_path
    read -r _ address perms offset device mapped_inode mapped_path \
        < <(grep "^$label " "$logs/placement.log")
    test "$device" = "$(printf '%02x:%02x' "$major" "$minor")"
    test "$mapped_inode" = "$inode"
    test "$mapped_path" = "$file"
    printf '%s device=%s inode=%s path=%s\n' "$label" "$device" "$inode" "$file"
}

{
    verify_mapping LOADED "$gc"
    verify_mapping CORECLR "$framework/libcoreclr.so"
    verify_mapping JIT "$framework/libclrjit.so"
    grep -Fx "CORELIB $framework/System.Private.CoreLib.dll" "$logs/placement.log"
} > "$logs/mapping-check.log"
grep -Fx 'PASS placement, live owner collection, and separate external control' "$logs/placement.log"
