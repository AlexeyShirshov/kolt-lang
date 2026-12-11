#!/usr/bin/env bash
# Baseline benchmark harness (#5). Builds each workload in Kolt (.kolt via scripts/kolt.sh),
# C# (dotnet), Rust (rustc -O) and C++ (g++ -O3) where the toolchain is available, then runs
# each binary once untimed (warmup) plus RUNS timed executions and reports the median elapsed
# time measured inside the program, the checksum (must agree across languages), and managed
# allocation bytes where the runtime reports them (Kolt/C# via GC.GetTotalAllocatedBytes;
# native languages report -1 = not measured). Unsupported languages/toolchains are marked,
# never silently skipped. Does not write outside benchmarks/out/.
set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/benchmarks/out"
RUNS="${BENCH_RUNS:-5}"
mkdir -p "$OUT/tmp"

WORKLOADS=(sieve collections strings alloc-churn file-resource)

echo "=== environment ==="
echo "date: $(date -Iseconds)"
echo "kernel: $(uname -srmo)"
echo "cpu: $(grep -m1 'model name' /proc/cpuinfo 2>/dev/null | cut -d: -f2- | sed 's/^ *//')"
echo "cpus: $(nproc 2>/dev/null)"
echo "memory: $(free -h 2>/dev/null | awk '/^Mem:/{print $2" total"}')"
echo "git_head: $(git -C "$ROOT" rev-parse HEAD 2>/dev/null) ($(git -C "$ROOT" branch --show-current 2>/dev/null))"
echo "dotnet_sdks: $(dotnet --list-sdks 2>/dev/null | tr '\n' ' ')"
echo "rustc: $(rustc --version 2>/dev/null || echo MISSING)"
echo "cargo: $(cargo --version 2>/dev/null || echo MISSING)"
echo "gxx: $(g++ --version 2>/dev/null | head -1 || echo MISSING)"
echo "java: $(java -version 2>&1 | head -1 || echo MISSING)"
echo "runs_per_binary: $RUNS (plus 1 warmup)"
echo

declare -A CHECKSUMS=()
declare -a RESULTS=()

median() {
    local -a vals=()
    mapfile -t vals < <(sort -n)
    local n=${#vals[@]}
    (( n == 0 )) && return 0
    echo "${vals[$(( (n - 1) / 2 ))]}"
}

run_binary() { # <label> <workload> <lang> <command...>
    local label="$1" workload="$2" lang="$3"; shift 3
    local tmpfile="$OUT/tmp/${lang}-${workload}.tmp"
    local -a cmd=("$@")
    if [[ "$workload" == "file-resource" ]]; then cmd+=("$tmpfile"); fi
    # warmup (discarded)
    "${cmd[@]}" >/dev/null 2>&1 || { echo "RESULT workload=$workload lang=$lang status=UNSUPPORTED reason=warmup-failed"; RESULTS+=("$workload $lang UNSUPPORTED warmup-failed"); return; }
    local i out elapsed checksum alloc times=()
    for ((i = 1; i <= RUNS; i++)); do
        out="$("${cmd[@]}" 2>/dev/null)"
        elapsed="$(echo "$out" | grep -o 'elapsed_ms=[0-9-]*' | cut -d= -f2)"
        checksum="$(echo "$out" | grep -o 'checksum=[-0-9]*' | cut -d= -f2)"
        alloc="$(echo "$out" | grep -o 'alloc_bytes=[-0-9]*' | cut -d= -f2)"
        [[ -n "$elapsed" ]] && times+=("$elapsed")
    done
    local med=""
    if (( ${#times[@]} )); then med="$(printf '%s\n' "${times[@]}" | median)"; fi
    local rss="n/a"
    if [[ -x /usr/bin/time ]]; then
        rss="$(/usr/bin/time -v "${cmd[@]}" 2>&1 >/dev/null | awk '/Maximum resident set size/{print $6}')"
        [[ -n "$rss" ]] || rss="n/a"
    fi
    if [[ -n "${CHECKSUMS[$workload]:-}" && "${CHECKSUMS[$workload]}" != "$checksum" ]]; then
        echo "WARNING checksum mismatch for $workload: ${CHECKSUMS[$workload]} vs $lang=$checksum" >&2
    fi
    CHECKSUMS[$workload]="${CHECKSUMS[$workload]:-$checksum}"
    echo "RESULT workload=$workload lang=$lang median_elapsed_ms=${med:-?} alloc_bytes=${alloc:--1} peak_rss_kb=$rss checksum=$checksum"
    RESULTS+=("$workload $lang ${med:-?} ${alloc:--1} $rss $checksum")
}

build_and_run_kolt() {
    local w="$1" dir="$OUT/kolt/$w"
    mkdir -p "$dir"
    if ! bash "$ROOT/scripts/kolt.sh" --exe -o "Bench-$w" -d "$dir" "$ROOT/benchmarks/kolt/$w.kolt" >"$OUT/kolt-$w.build.log" 2>&1; then
        echo "RESULT workload=$w lang=kolt status=UNSUPPORTED reason=build-failed (see benchmarks/out/kolt-$w.build.log)"
        RESULTS+=("$w kolt UNSUPPORTED build-failed"); return
    fi
    run_binary kolt "$w" kolt dotnet "$dir/Bench-$w.dll"
}

build_and_run_csharp() {
    local w="$1"
    if ! dotnet build "$ROOT/benchmarks/csharp/$w" -c Release -v q --nologo >"$OUT/csharp-$w.build.log" 2>&1; then
        echo "RESULT workload=$w lang=csharp status=UNSUPPORTED reason=build-failed (see benchmarks/out/csharp-$w.build.log)"
        RESULTS+=("$w csharp UNSUPPORTED build-failed"); return
    fi
    run_binary csharp "$w" csharp dotnet "$ROOT/benchmarks/csharp/$w/bin/Release/net10.0/bench-$w.dll"
}

build_and_run_rust() {
    local w="$1" bin="$OUT/rust/$w"
    mkdir -p "$OUT/rust"
    if ! rustc -O --edition 2021 -o "$bin" "$ROOT/benchmarks/rust/$w.rs" >"$OUT/rust-$w.build.log" 2>&1; then
        echo "RESULT workload=$w lang=rust status=UNSUPPORTED reason=build-failed (see benchmarks/out/rust-$w.build.log)"
        RESULTS+=("$w rust UNSUPPORTED build-failed"); return
    fi
    run_binary rust "$w" rust "$bin"
}

build_and_run_cpp() {
    local w="$1" bin="$OUT/cpp/$w"
    mkdir -p "$OUT/cpp"
    if ! g++ -O3 -std=c++17 -o "$bin" "$ROOT/benchmarks/cpp/$w.cpp" >"$OUT/cpp-$w.build.log" 2>&1; then
        echo "RESULT workload=$w lang=cpp status=UNSUPPORTED reason=build-failed (see benchmarks/out/cpp-$w.build.log)"
        RESULTS+=("$w cpp UNSUPPORTED build-failed"); return
    fi
    run_binary cpp "$w" cpp "$bin"
}

command -v dotnet >/dev/null && HAVE_DOTNET=1 || HAVE_DOTNET=0
command -v rustc >/dev/null && HAVE_RUST=1 || HAVE_RUST=0
command -v g++ >/dev/null && HAVE_GXX=1 || HAVE_GXX=0
HAVE_KOLT=0
if [[ -x "$ROOT/scripts/kolt.sh" ]]; then
    if [[ -n "${JAVA_HOME:-}" ]] || command -v java >/dev/null 2>&1; then HAVE_KOLT=1; fi
fi

if (( HAVE_KOLT )) && [[ ! -f "$ROOT/build/clr-stdlib/dll/Kolt.Private.Stdlib.dll" ]]; then
    echo "building Kolt toolchain + stdlib (one-time, benchmarks/out/stdlib-build.log)"
    make -C "$ROOT" toolchain stdlib >"$OUT/stdlib-build.log" 2>&1 \
        || echo "WARNING toolchain/stdlib build failed; kolt workloads will be marked unsupported" >&2
fi

for w in "${WORKLOADS[@]}"; do
    if (( HAVE_KOLT )); then build_and_run_kolt "$w"; else echo "RESULT workload=$w lang=kolt status=UNSUPPORTED reason=no-java-or-kolt-script"; RESULTS+=("$w kolt UNSUPPORTED no-java"); fi
    if (( HAVE_DOTNET )); then build_and_run_csharp "$w"; else echo "RESULT workload=$w lang=csharp status=UNSUPPORTED reason=no-dotnet"; RESULTS+=("$w csharp UNSUPPORTED no-dotnet"); fi
    if (( HAVE_RUST )); then build_and_run_rust "$w"; else echo "RESULT workload=$w lang=rust status=UNSUPPORTED reason=no-rustc"; RESULTS+=("$w rust UNSUPPORTED no-rustc"); fi
    if (( HAVE_GXX )); then build_and_run_cpp "$w"; else echo "RESULT workload=$w lang=cpp status=UNSUPPORTED reason=no-gxx"; RESULTS+=("$w cpp UNSUPPORTED no-gxx"); fi
done

echo
echo "=== summary (workload lang median_elapsed_ms alloc_bytes peak_rss_kb checksum) ==="
printf '%s\n' "${RESULTS[@]}"
