# Step 22 observation — transition-free synchronous native baseline #104

## Binding

- Root: `/home/alex/sources/kolt-lang-worktrees/issue-104-105`; branch `experiment/104-105-native-async`; HEAD `ee8e4481942447b6c81e24b2d42489c70ef87876` (verified before first write; only `.pdca/status/issue-104-105.md` modified-vs-HEAD at compat time).
- Fresh sole writer `ses_d47cd6d4bffeOHvZNz1oTGDRJ9`, `N=22/r=1/n=1/3`, manual; outgoing Step 21 writer `ses_d47dac4a5ffehHM0Rg3BpDJpVd` idle/manual, no live handles.
- Boundary PLAN: `.pdca/issue-104-105/rv1/plan-step22-boundary.md` sha256 `6936d90d30e541f1e7141260e1b0f1f44f1591ad5724f353c54965f027eae7a5`; criteria `104-SYNC-NATIVE-1..3`.
- Primary attestation bound at opening: status/external pair sha256 `1eb220aff3e449b580bcad980da4c3721626400306c8d1ae2f710cabd45fd69e`, cmp exit 0, 836762/836762, log `.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-boundary-step22.log`.
- #62 references (read, never modified): `kernel.c` sha256 `66c775cc5b606c44f7e0f7371b8b213f208e6ae5ff9cdccedafe03607f43e224` (471 B per inventory in step logs), `Program.cs` sha256 `7fa0ae130b63b2c0c618f262202831bdd8a3bbabb51ed57d4d5de954936ece3f`, `report.md` sha256 `175f13a8e728d99536fb2ad2447916a1f857a7a284b430619b95d2f688309767`, plus `run.sh` (native build `gcc -O3 -fPIC -shared`).
- Toolchain: pinned user-local LLVM `1:14.0.0-1ubuntu1.1`; absolute tools `$HOME/.local/llvm-14/usr/lib/llvm-14/bin/{llvm-config,opt,llc,llvm-nm,llvm-objdump,llvm-readobj}`; `llvm-config --version` = `14.0.0` (exit 0, master log). Extracted tools run with `LD_LIBRARY_PATH=$L/lib:$HOME/.local/llvm-14/usr/lib/x86_64-linux-gnu` where `L=$HOME/.local/llvm-14/usr/lib/llvm-14`; generator binary has that pair baked as `-Wl,-rpath` and was run with `LD_LIBRARY_PATH` unset. No system/`PATH` llvm-config, no provisioning/downloads/`sudo` in this step. `g++`/`gcc` = Ubuntu 11.4.0 (versions in master log).
- Context7 consulted before new API use: `/llvm/llvm-project` (version 14), IRBuilder query; code also follows the accepted Step 17 typed-pointer LLVM 14 patterns.
- Master run log: `logs/run-step22.log` sha256 `8f3563123f24657ec9ca6cdfd53391eaedba82885ddff19efc694efd46455fec` — every argv/exit/version/target recorded there; final `RESULT=PASS`, `FAILURES=[]`, runner exit 0.

## 104-SYNC-NATIVE-1 — LLVM-generated kernel, C ABI

Generator `.pdca/issue-104-105/rv1/step22/src/gen22.cpp` sha256 `2c05f3bdfbce2e4f4cb380a08de19c9f00409d640bc06a319937e262c06d06c6` (7040 B) builds the module only through LLVM `IRBuilder` (no C++ coroutine, no Clang IR input, no handwritten kernel body in the generated module), calls `verifyModule`, and prints `ir/sync_kernel.ll` sha256 `552105a9c88af6183a96dbe24fad9fbb5453d2eb69f468d6a3fc271943e5a3b0` (1768 B):

```llvm
declare i64 @stamp()
define i32 @sync_kernel_batch(i32* %a, i32 %x, i32 %n, i64* %p)
```

Target triple `x86_64-pc-linux-gnu`, same data layout string as accepted Steps 9/17. Source-derived loop in IR: `j = i & 4095`; load `a[j]`; `x = (x ^ a[j]) * 1664525 + 1013904223`; store back; conditional progress stamp; final stamp; return `x`. The verifier checks these constants, the `i & 255 == 255` stamp condition, exactly two `stamp` calls in raw/O0/O2 IR, and absence of `llvm.coro` intrinsics.

Exported ABI (ordinary P/Invoke-suitable; no CLR used in this step):

| C parameter | LLVM | Representation | SysV AMD64 integer class |
|---|---|---|---|
| `uint32_t *a` | `i32* %a` | pointer to caller storage | `%rdi` |
| `uint32_t x` (seed/state in) | `i32 %x` | 32-bit unsigned, wraps modulo 2^32 | `%esi` |
| `int32_t n` | `i32 %n` | signed iteration count | `%edx` |
| `int64_t *p` | `i64* %p` | pointer to caller stamp slots | `%rcx` |
| return `uint32_t` | `i32` | new state, carried to next batch by caller | `%eax` |

Evidence: O0 object prologue in master log (`llvm-objdump -d`) moves `%rdi`, `%esi`, `%edx`, `%rcx` exactly as above. This is the same shape as #62 `DllImport` `uint batch(uint* a, uint x, int n, long* p)`; no struct-by-value, float, varargs, callback, `restrict`/`noalias`, or GC handle is involved.

Caller-provided storage contract (written in `gen22.cpp` header):

- `a`: writable `uint32_t` storage; touched indices are `0..min(n,4096)-1` for `n>0` (workload case: full 4096-element buffer; later cycles reuse `0..4095`); never dereferenced for `n<=0`; 4-byte alignment.
- `p`: writable `int64_t` slots, always dereferenced at least once (final stamp) plus one per `i` with `i % 256 == 255`; required slots `1 + #{i in [0,n): i%256==255}` (`n<=0` → 1); must be non-null; 8-byte alignment.
- `a`/`p` must not overlap destructively (workload allocates separately); `x` return value is the next batch's seed.

Generated vs handwritten distinguished by symbols/objects: `sync_kernel_batch` is `T` in both native objects with only `U stamp` undefined (`llvm-nm -S`/`-u`, exits in master log); the handwritten `batch`/`stamp` exist only in the separately `gcc -O2`-compiled `build/kernel_ref.o` sha256 `9d909fdfbcb60e657bf6b0d451af7c697d1329e6fc771e6053b1bdcefae75200` from unmodified `kernel.c`. Native objects: O0 `build/o0.o` sha256 `b1b7defae9af339ac75a188e043a1dcfd70ad310000d9689e16b42dc299de644` (1168 B), O2 `build/o2.o` sha256 `66debef684559f11ad8ad32516543a23d4019b68019debeeaaf00fabef41bfdc` (1072 B), each `elf64-x86-64` (`llvm-readobj --file-headers` exit 0 in master log).

## 104-SYNC-NATIVE-2 — equivalence with #62 (computed, not guessed)

Host `src/host22.cpp` sha256 `2500611c1dbf2a281a7723b46a73fcb6991c0919f61687ab0638726be2ed88ce` (8382 B), `verify` mode, links generated object + `kernel_ref.o` in one native process and calls both kernels on byte-identical separately-reset buffers (`a[j]=j+17`). Whole-buffer checksum is #62 `Program.cs`'s: `hash=0; hash=hash*31+a[j]` over 4096 `uint32_t` (uint64 wrap). `logs/verify-o0.log` and `logs/verify-o2.log` (3679 B each) each contain 16 CASE lines; `verify_step22.py` additionally recomputes every case in pure Python from the `kernel.c`/`Program.cs` recurrence read from source and checks returned state, both hashes, slot counts, sentinel tails and stamp monotonicity — all match (see verifier checks `*_case*_py_sim_eq_ref_gen`). Examples from raw CASE lines: `n=4096, x0=1 → x=315715585, hash=16052861133302284288`; `n=1048576, x0=1 → x=3977328257, hash=11148990220518685760`; chain `256,4096,0,65536,257,4097, x0=1 → x=2287962185, hash=18445376064749041588` with seeds carried between batches exactly as #62 `x=batch(a,x,n,...)`. Cases cover `n=-100,-1,0,1,255,256,257,4095,4096,4097,65536,1048576`, seeds `0,1,5,7,42,999,12345,3735928559,4294967295`, and two carried-state chains, for both O0 and O2.

Progress stamps — stated differences: positions and counts are identical to #62 native `batch` (one stamp stored after iterations `i=255,511,...`, plus one final stamp; e.g. `n=4096 → 17` slots, `n=1048576 → 4097` slots; sentinel-tail and monotonicity checks pass in every case). Stamp *values* are `CLOCK_MONOTONIC` nanoseconds of the current run, so they necessarily differ from any recorded #62 run and are not compared numerically. In the verify binary both kernels call the `stamp()` compiled from `kernel.c` itself; in timing binaries the host provides `stamp()` with a body identical to `kernel.c`. Symbol name differs (`sync_kernel_batch` vs `batch`). Negative `n` (zero iterations, final stamp only, buffer unchanged) matches the C loop semantics and is an extra case beyond #62's sizes. Functional equality here does **not** imply timing equivalence to #62 (see below).

## 104-SYNC-NATIVE-3 — native-only timing, ns per verified completed batch

Timing boundary is only the native call: `t0=stamp(); x=sync_kernel_batch(a,x,n,p); t1=stamp();` in the native `host_timing_*` binaries (link line in master log: `g++ -O2` host + generated object only; no CLR, no `kernel_ref.o`). Compilation, startup, allocation, `j+17` initialisation, warmup, and final hash verification are outside the interval. Per size, warmup batches run first, the buffer is then reset and `x=1` (mirroring #62 `Program.cs`), and measured batches chain state. A batch counts in the denominator only in a chain whose final state/hash matches the independent #62 `refchain` execution (`logs/refchain-n*.log`); all 30 timing invocations confirmed. Internal kernel stamps (every 256 iterations + final) are inside the timed call, as in #62 native `batch`.

Pooled over 3 independent process runs per variant (per-run `STAT` lines and all raw `BATCH` lines in `logs/verify-step22.log` / `logs/timing-*.log`; median/p99 are nearest-rank, sd/variance are sample statistics):

| variant | n | warmup/run | measured/run | pooled confirmed batches | median ns/batch | mean ns | sd ns | p99 ns | min–max ns | median ns/iter |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| O0 | 0 | 1000 | 20000 | 60000 | 54 | 52.113 | 229.745 | 55 | 40–45652 | — (call only) |
| O0 | 256 | 1000 | 10000 | 30000 | 770 | 778.747 | 334.092 | 1053 | 701–28785 | 3.007812 |
| O0 | 4096 | 512 | 2000 | 6000 | 11722 | 11718.716 | 1841.246 | 17562 | 10570–72357 | 2.861816 |
| O0 | 65536 | 100 | 300 | 900 | 184496 | 185134.568 | 12092.217 | 227694 | 167298–289160 | 2.815186 |
| O0 | 1048576 | 20 | 60 | 180 | 3022483 | 3108512.700 | 441492.126 | 4344876 | 2692730–4678843 | 2.882464 |
| O2 | 0 | 1000 | 20000 | 60000 | 50 | 50.955 | 215.256 | 55 | 40–37327 | — (call only) |
| O2 | 256 | 1000 | 10000 | 30000 | 412 | 409.859 | 268.626 | 424 | 370–17822 | 1.609375 |
| O2 | 4096 | 512 | 2000 | 6000 | 5872 | 5902.011 | 1927.249 | 6838 | 5370–100475 | 1.433594 |
| O2 | 65536 | 100 | 300 | 900 | 93127 | 93991.709 | 13133.229 | 129964 | 85422–394629 | 1.421005 |
| O2 | 1048576 | 20 | 60 | 180 | 1484150 | 1465578.217 | 70519.610 | 1650857 | 1357852–1652776 | 1.415396 |

Actual optimisation levels: `opt -passes=default<O0>` + `llc -O0`, and `opt -passes=default<O2>` + `llc -O2`, both `opt -passes=verify` exit 0; host compiled `g++ -O2` identically for both variants (background constant, not the kernel variant). No speedup threshold was set and none is claimed.

Limits/harness influence: `n=0` pooled median is 54 ns (O0) / 50 ns (O2), min 40 ns, p99 55 ns — this interval contains two external `stamp()` calls, the kernel's final internal `stamp()`, call/ret, and loop overhead, and it was **not subtracted** from other sizes. Differences below roughly this ~50 ns per-batch floor are not distinguishable at this boundary; at `n=256` the floor is a visible fraction of the 412–770 ns medians. Rare OS outliers inflate mean/sd/max (e.g. O0 `n=0` max 45652 ns) while medians/p99 stay tight; both are reported, no cherry-picking or rerun-for-prettier-result. These numbers have **no equivalence** to #62 P/Invoke/GC timing: #62 measured managed↔native transitions, progress during GC pauses, and `gcc -O3` shared-library codegen on its host/run; here there is no managed transition, no GC, and the boundary is a plain native C-ABI call. The artefacts are usable as the synchronous baseline for #105 only within these stated conditions.

## Failed runs, compatibility, safety

- First runner attempt (preserved): `logs/run-step22-first-failed.log` sha256 `6c5c22c26a568f06d66ad800ba247db3b06ec741113e36b65b23454d2e67a3c7` — timing-host link exit 1 (`undefined reference to 'batch'`: the shared host TU referenced verify-only code), then the runner died with `FileNotFoundError` (exit 1) at the first timing invocation; no timing data exists from that attempt. Fix (same attempt, candidate not yet frozen): verify/refchain code is preprocessor-guarded out of `STEP22_PROVIDE_STAMP` builds and the runner records missing binaries instead of crashing. Successful rerun is the canonical `logs/run-step22.log` above.
- `collect_compat22.py` first run exited 1 (`NameError: rccc`, script typo) before writing the cumulative log; corrected and rerun exit 0.
- Verifier: `logs/verify-step22.log` sha256 `add22ae0b0b6a504bbd0a4ff45a1ce39879dfb77ad866861f3f1c13001eb2bac`, 202/202 checks PASS, exit 0. Compatibility: `logs/compat-step22.log` (vs HEAD `ee8e44819…`: only status modified) and `logs/task-start-compat-step22.log` (cumulative from `a35bd10c25993937e578e981adc92c2c908fc7a4`: 21 commits, 891 tracked paths, all under `.pdca/`), both PASS exit 0 — backward-compatible, no existing test/production/normal-build change, no JDK/full gate claimed.
- Coverage lifecycle: no coverage gate applies to this isolated native experiment; raw per-batch timing lines for every invocation are preserved and all statistics were recomputed from them by `verify_step22.py` (no targeted probe substituted for the complete run set). Test-run safety: bounded batch counts with runner timeouts recorded per invocation, sequential execution, logs retained on failure. Security boundaries: fixed internal argv only, no external input, no secrets, no network; buffers are fixed-size host allocations with sentinel guard slots in verify mode.

No production code, normal build, baseline test, CLR/Kolt integration, GC benchmark, #105 work, provisioning, commit, push, PR, fetch or publication was performed. Verdict belongs to CHECK.
