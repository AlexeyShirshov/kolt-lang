# Step 1 baseline — B1–B4 (candidate for independent CHECK)

Worktree (confirmed before any write): `/home/alex/sources/kolt-lang-worktrees/issue-104-105`
Evidence root: `.pdca/issue-104-105/rv1/` · Counters: cycle N=1, plan revision r=1, attempt n=1/3, contract rv1
Executor self-reported exposed binding: provider `opencode-go`, model `muse-ember-1.1` ("Muse Ember 1.1"). No other binding evidence was exposed to this role in-session; CHECK independence is for the driver to verify from trusted run metadata.

Product-build honesty (B4): in this step only the .NET frontend component
(library + CLI + its tests) was built and executed. The full product —
`koltc` (Gradle), `bir2cir`/`ilemit`/`dll2klib`, stdlib klib/ref/rt, NuGet
pack, and the full `make verify` gate — was **not** built or run. No native
probe was compiled; no LLVM/libuv code was executed. No code probe beyond
baseline scope was run (a libuv host skeleton compile/useful probe would
require a new step decision and is only proposed below).

## B1 — worktree, branch, base/head, new-base delta, starting test baseline

Facts (log: `logs/b1-git.log`, collector `collect-inventory.py` exit 0):

- `git rev-parse --show-toplevel` → `/home/alex/sources/kolt-lang-worktrees/issue-104-105` (exact match, confirmed before any write).
- Branch: `experiment/104-105-native-async`; `HEAD = a35bd10c25993937e578e981adc92c2c908fc7a4`
  ("Merge pull request #112 from AlexeyShirshov/issue/62-gc-artifacts");
  upstream `origin/release/0.2.0` at the same SHA. Tree was clean at start.
- New-base delta `fee47e6fc..a35bd10c` (what actually changed in the advanced
  base): exactly PR #112 — 11 added files, all under
  `.pdca/issue-62/rv1/gc/` (CoreCLR GC experiment artifacts: probe, kernel,
  metrics, traces). **No compiler code, build or test changes.** The old
  diagnosis therefore still describes the code; only evidence artifacts were
  added. No previous PASS is transferred to this head.
- Starting test baseline actually executed: `make verify-frontend` →
  **exit 0**, `Passed: 32, Failed: 0, Skipped: 0` (Kolt.Frontend.Tests,
  net10.0), final line "verify-frontend: OK — frontend build, tests and CLI
  checks passed with no Java invocation" (log:
  `logs/b1-verify-frontend.log`). This lane is Java-free by design (Java
  tripwire). Not run: NUnit corpus, schema/sanity, lowering, integration,
  packaged-sdk, full `make verify` — explicitly not claimed.

## B2 — host inventory (LLVM C++ toolchain / libuv / .NET / Java)

Facts (log: `logs/b2-inventory.log`; absence in PATH was cross-checked
against filesystem/dpkg, per B2's own warning):

- OS: Ubuntu 22.04.5 LTS, linux-x64 (WSL2 kernel 6.18.58.1).
- C++: `g++`/`gcc` 11.4.0 at `/usr/bin/{g++,gcc}`; `cc`/`c++` present;
  `cmake` 4.4.4 user-local (`/home/alex/.local/bin/cmake`); `ninja` MISSING;
  `make` present; `python3` 3.10.12.
- **LLVM C++ dev toolchain: ABSENT (the concrete missing component).**
  `/usr/lib/llvm-14` exists but contains only
  `lib/{libc++.so.1, libc++abi.so.1, libunwind.so.1}` — no `include/`
  (`llvm/IR/IRBuilder.h` test exit=1), no `libLLVM` (test exit=1), and no
  `llvm-config` (any version), `clang`, `clang++`, `opt`, `llc`, `lli` in
  PATH. dpkg shows only runtime packages (`libc++1-14`, `libc++abi1-14`,
  `libllvm11`, `libllvm15` shared libs) — no LLVM `-dev` package. So an
  IRBuilder-based C++20 generator cannot be built/linked on this host
  as-is. Not verified (assumption, not fact): whether a usable LLVM exists
  somewhere nonstandard — the checked standard locations above say no;
  provisioning a user-local LLVM was **not** attempted (no `sudo`
  assumption; needs an explicit decision, recorded as the blocking resource
  for the #104 implementation step, not for Step 1 acceptance).
- libuv: **present**, version 1.43.0 (`libuv1` + `libuv1-dev`):
  `/usr/include/uv.h`, `/usr/lib/x86_64-linux-gnu/libuv.so`, `libuv_a.a`,
  pkg-config files.
- .NET: SDK **10.0.401** installed (also 11.0.100), runtime 10.0.12;
  repo `global.json` requires 10.0.100 with `rollForward: latestFeature` —
  satisfied.
- Java: **MISSING** (`java` not in PATH, `/usr/lib/jvm` absent, `JAVA_HOME`
  empty) → the Gradle `koltc` build (and therefore toolchain/stdlib/pack
  and the full gate) is not runnable as-is. This is precisely why the
  executed baseline lane is the Java-free frontend gate.

## B3 — decomposition against current implementation and environment

Supported today (managed CIL path only; source facts, not runs):

- Kotlin `suspend` compiles to CLR state machines: `bir2cir` suspend-cold
  lowering (`src/compiler/bir2cir/Lowering/Coroutines/...`) + CLR stdlib
  continuation runtime (`src/stdlib/clr/kotlin/coroutines/...`,
  `ContinuationImpl`, `SafeContinuationClr` with cross-thread resume claim).
- Building/consuming CLR `Task<T>` from Kolt exists as interop surface:
  `tests/interop/consumer/fixtures/TaskInteropTests.kt`
  (`Task.FromResult`, `WhenAny`, `WhenAll`) — construction, not awaiting.
- Kolt `DllImport` → CIR `MethodImport` P/Invoke exists as a tested lane in
  the repo (`tests/special/pinvoke/`, `verify-pinvoke` make target) — not
  executed in this step.

Missing for the #105 goal (the gaps #104/#105 must close):

1. No `Task.await()` adapter in the CLR stdlib (`src/stdlib/clr` grep for
   `.await()` → no matches); the #105 sample `task.await()` does not exist.
2. No native suspension path at all: no LLVM backend in `src/compiler`
   (grep `llvm|IRBuilder` → only Kotlin coroutine-intrinsic names);
   `bir2cir`/`ilemit` emit CIL one-to-one. ADR 0004 is *Proposed* and
   `docs/guide/async.md` states the examples describe experiments, not
   released behavior (both files byte-unchanged between pinned
   `59b86dbd…` and HEAD `a35bd10c…`, log `logs/b2-adr-pinned-diff.log`).
3. No native frame/resume/destroy ABI, no libuv host, no cross-thread
   native resume mechanism, no suspension-effect inference to a native
   target.

Dependency shape (PLAN order, confirmed against live issue bodies
`logs/issue-104.json` / `logs/issue-105.json`, both OPEN):

- **#104 first**: standalone IRBuilder generator + LLVM coroutine lowering
  + libuv `uv_fs_read` host + resume/destroy entry points + yield
  acknowledgement/handshake + ownership model + synchronous integer-kernel
  baseline. This is the sole foundation #105 may reuse (104-H2: "which
  parts can be reused by #105").
- **#105 second, only on accepted #104**: actual Kolt source → native code,
  CLR Task await without blocking the loop, direct continuation→native
  trampoline resume, mandatory same-coroutine A→B thread migration
  (TIDs before/after await, `7 + 35 = 42`), then mixed synchronous
  managed→native→managed execution. #105 changes no #104 artifact.
- Next independently achievable result: provisioning decisions aside, the
  libuv/g++ host skeleton and ownership model can be prepared without LLVM;
  the IRBuilder generator, verification, lowering and any native run cannot.
  (Proposed next-step probe, **not run** in Step 1: compile a minimal libuv
  host skeleton with g++ 11.4 + libuv 1.43 to prove the host half; it would
  need its own step/overlay decision.)
- Blocking resource (exact): an LLVM C++ development toolchain (headers,
  `libLLVM`, `llvm-config`, and `opt`/`llc` or clang) — currently absent;
  plus, for any full-gate baseline, a JDK. Minimal unblocking input:
  authorization/decision to provision a user-local LLVM of a recorded
  version (or a pointer to an existing install). Step 1 acceptance does
  not depend on it (PLAN: honest inventory is the increment).

#62 comparative source (read from artifacts, values not guessed):
`.pdca/issue-62/rv1/gc/` — `kernel.c` (u32 recurrence
`x=(x^a[j])*1664525u+1013904223u` over a 4096-entry buffer, progress stamp
every 256 iterations), `Program.cs` (managed twin + ordinary `DllImport`
batch, no `SuppressGCTransition`), `report.md` (method: batch sizes
0/256/4096/65536/1048576, 3 repetitions, 60 runs, 512-iteration warm-up,
checksum equality across implementations and modes), `run.sh`,
`attempts/1/metrics.json`, `reproduction.sha256`. This is the source to
reuse for 104-N1 ("same workload and checksum as #62 where practical") and
the 105-S2 methodology; it is not needed merely to choose the form.

## B4 — preflight vs executed checks, blockers, next action

Preflight inputs (not executed checks): PLAN r1 text; scout-fact inputs
carried in PLAN (Ubuntu/g++/libuv/SDK present, clang absent — each
re-verified by executor probes above); live `gh issue view 104/105`
executor-fetched during DO (exit 0, bodies preserved in `logs/`).

Executed in this step (all under `logs/`):

| Command | Exit | Key numbers |
|---|---|---|
| `git rev-parse --show-toplevel` (+ status/log/diff queries via `collect-inventory.py` exit 0) | 0 | root exact; HEAD `a35bd10c…`; delta = 11 files under `.pdca/issue-62/` |
| host probes (`which`/versions/`dpkg`/`ls`/`test`, inside `collect-inventory.py`) | 0 (absence probes exit 1/2 as recorded) | g++ 11.4.0; LLVM dev absent; libuv 1.43.0 dev present; SDK 10.0.401; Java absent |
| `gh issue view 104/105 --json …` | 0 | both OPEN; bodies 5515 / 6981 chars preserved |
| `make verify-frontend` | **0** | Passed 32, Failed 0, Skipped 0; "verify-frontend: OK" |
| `git diff --stat 59b86dbd…..a35bd10c…` (ADR 0004 + guide) | 0 | empty — files unchanged since pin |

Explicitly NOT done: full `make verify`; koltc/toolchain/stdlib/pack
build; any native compile/run; any probe requiring a new overlay; any
commit; any push/PR/issue write.

Open blockers / gaps (exact):

1. **Missing literals**: TASK / CAMPAIGN RULES / REPORT BACK blocks and the
   `ses_d495b6661ffeEL6Y7DwKgMSMLM` snapshot were not readable in this
   executor session (no session-read host tool exposed to this role). They
   are requested from the driver verbatim; nothing here reconstructs them.
   Live `gh` issue bodies were fetched instead and section-matched to PLAN.
2. **LLVM C++ dev toolchain absent** — blocks the #104 implementation step
   (generator build/link, verify, lowering, native run), not Step 1.
3. **JDK absent** — blocks Gradle `koltc` toolchain builds and full-gate
   baselines; the Java-free frontend lane is the current runnable baseline.

Next action (exact): independent CHECK of this Step 1 candidate (B1–B4)
against PLAN r1; on acceptance, planner step-boundary decision chooses the
next step — the LLVM provisioning decision (user-local install, version
recorded) gates the #104 standalone step; #105 opens only after #104.
