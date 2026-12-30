# DO report — Step 42 (105-GC-PROGRESS-1..3), candidate FROZEN pending primary attestation + CHECK

Fresh sole writer `ses_d4644cb92ffebeKsKrXOtnm6v2`, `N=42/r=1/n=1/3`, manual, overlay
`pdca-dotnet` (inherits `pdca-coder`). Opened against primary-attested boundary pair
sha256 `bf1c63d58d796f902950cce7dd72739bd6ff478ddd2a12d10e6a1a770f7b4177` (cmp exit 0,
1989480/1989480; mtimes 2026-12-28 03:59:14 +0500 / 03:59:19 +0500; superseding
`63c388fd…` pair). Root `/home/alex/sources/kolt-lang-worktrees/issue-104-105`, branch
`experiment/104-105-native-async`, HEAD `8cc7b6dfe1a1123c13efe2c9a5d2a8970ca766fd` verified
before first write. No commit before acceptance; no push/PR/fetch/provisioning.

## Candidate identity

- `observation-step42.md` (main candidate document) sha256 `34ed7738b087af5310e87a2ad880751189c24bb002d1c867bf79d77e56e4edee`
- `src/kernel.ll` sha256 `a3759598f7343ffd6ff8571ee3a8de896d73cb19114381ad3a134896f72bee4a`
- `src/stamp.c` sha256 `949a56846a6b16a5511749259c47d36d4605372cd12f2156ae3a661ec8e04263`
- `host/Program.cs` sha256 `587539bd521916fbb242981f861aa26d85222e7f5e1772d6b62a1e949ac5492d`
- `host/host.csproj` sha256 `79ec3368cda9ecb347baf22670dd745b16fa940db828ffd8de800bccdfc46eaf`
- `inspector/Program.cs` sha256 `122d8667f3766df075de081e36c17665e786179a71ef73cf3e965168692dfd90`
- `run_step42.py` sha256 `451ca7bc49faf3bb9c2192a6aa6bfd31cf9c5193b593cbb52227651b179539fe`
- `analyze42.py` sha256 `b90449b54e983a8117af39851631544ef08b5dbdd9bbc3f3bf0ec0ce2203111d`
- `verify42.py` sha256 `9f2a0a3ae4b85133a3f0328f2e6edc5d2ba7ff7026bae8572c9aabd14ae0bc06`
- `open_status42.py` (status opening script; hash in freeze log)
- `build/libgcprog.so` sha256 `6e8db4d426109bafbfd0b3783f7d53c5a397545095a0e9daf63958cf78a3fe8c`
- `build/kernel.o` sha256 `ce6644b626eaabf2cf2eda5af179efe664b46c66b40ffacf198448d58040bfab`
- `logs/analysis42.json` sha256 `ad39a6f196085ec565e19ce46d4b10df4e5cc6a74e463c62219b4f7c72dc6652`
- `logs/verify-step42.log` sha256 `286825b012f2b8fdc88ea7dd152d27dc17039e818779dd75ae04221ac7504821`

## Completed actions and evidence

- Context7 consulted before GC/timing APIs (`GC.Collect` forced/blocking/compacting,
  `GC.GetAllocatedBytesForCurrentThread`, `Stopwatch`) — `/dotnet/runtime`; codegraph MCP
  attempted for C# symbols (`.pdca/` not in index, `logs/codegraph-attempt.log`), semantics
  via compiler+inspector+IL dump+execution; pinned LLVM14 absolute paths + recorded
  `LD_LIBRARY_PATH` caveat, dotnet SDK 10.0.401 / runtime 10.0.12, gcc 11.4.0,
  dotnet-trace 10.0.745401.
- Step 42 opened in status (`open_status42.py`; pre-boundary sha `bf1c63d5…`, post-open
  `cafdbf0d…`).
- Driver `run_step42.py` exit 0, `FAILURES: []`: native build (opt -O2 → llc -O2 → kernel.o
  + stamp.o → libgcprog.so), host+inspector Release builds, inspector, ilspycmd IL dump of
  the measured `host.dll`, verify, stampcost×3, 20 traced runs (5 reps × {managed,native}
  × {control,forced}, n=65536, count=2048) each + decode — all exits 0 (argv/env/UTC in
  every log header; per-run `runs/<cell>/run.log`+`decode.log`).
- Inspector (v-стандарт шага 41, `logs/inspector-host.log` sha256 `34344f1e…e9a54`):
  `NativeBatch` PInvokeImpl bit rva=0, no `Suppress*` TypeRef (count 0); `ManagedKernel`
  managed (rva≠0); IL body in `logs/il-inspect.log` sha256 `abd58f3a…cde4d9` shows the
  recurrence + `Stopwatch.GetTimestamp()` marks in the measured DLL.
- Verify: managed ≡ native ≡ native-unstamped ≡ Python model for n=256/4096/65536
  (`logs/host-verify.log` exit 0); all 20 traced runs end with identical
  `x=109658809, buffer=1070394062359582676`; main-thread allocation delta 0 in all runs.
- Paired series results (analysis `logs/analysis42.json` sha256 `ad39a6f1…c6652`, summary
  `logs/analysis42-summary.log` sha256 `bad72c69…28cdd`): anchor mapping width ≤1455 ns
  overall (native-forced ≤1449 ns; corrected at n=2), native-clock calibration width
  ≤40 ns in all runs. Forced: native — 444 confirmed guaranteed-inner windows
  (SuspendEEStop→RestartEEStart mapped to managed timeline, not GC-call elapsed time),
  **425/444 with in-window progress marks**, 51206 marks, inner duration p50 493454 ns,
  iterations-per-pause rigorous lower bound p50 27392 (with-progress p50 30208; n=1
  arithmetic 27393/30209 corrected at n=2 for stamp-gap/final-mark semantics);
  managed forced negative control — 449 windows, 0 marks. Forced blocking
  collections confirmed independently by Gen2 deltas (+87..91 per forced run over the
  measured loop) and forcedCalls counts of the GC thread. Control: 0 confirmed windows,
  Gen0/1/2 deltas 0 over measured loops in all 10 control runs (stated as observed only —
  no-forced-GC is not presented as no-GC); comparable D=493454 ns timeline intervals in
  control contain p50 1458 (native) / 1446 (managed) marks with the same plumbing.
- Instrumentation impact (stampcost, 3 processes × 36 blocks): stamped vs unstamped
  median ns/iter — native 1.369525 vs 1.302907 (+0.066618 ns/iter, ×1.05113 = +17.054 ns
  per 256-iteration mark), managed 1.389882 vs 1.329002 (+0.060880 ns/iter, ×1.045809 =
  +15.585 ns per mark; n=1 "~17 ns per mark" wording corrected at n=2 to per-kernel
  units); unstamped-under-GC progress not measured/claimed.
- Independent verifier `verify42.py` **113/113 PASS** exit 0
  (`logs/verify-step42.log` sha256 `286825b0…4821`): recomputes windows/marks/comparable
  intervals/stampcost from raw `events.csv`/`points.bin`/`anchors.csv`/`clocks.csv`,
  equivalence vs Python model, metadata/IL evidence, driver exit records, compat vs
  task-start `a35bd10c…` (diff confined to `.pdca/`).
- Failed attempts preserved: `logs/first-failed-smoke.log` (missing `EntryPoint="batch"`
  fixed pre-driver; run-without-trace provider check), `logs/first-failed-verify42-v1.log`
  and `…-v2.log` (verifier's own bugs; candidate series untouched).
- Prior artifacts: Step 41 observation hash-checked unchanged
  (`023a8646…c0c7f0b`); PLAN42 hash `928d3f0c…`; immutable originals
  `rv1/check-receipt-step1-ready.md`, `rv1/scout-issue-104.md`, `rv1/scout-issue-105.md`
  and Steps 26–41 preserved; only `.pdca/issue-104-105/rv1/step42/` + status written.

## Blockers / unfinished

None for DO candidate. Verdict belongs to CHECK (not run in this dispatch).
Not claimed: separate transition overhead, callback/re-entry delay, batch crossover,
`lend`/`lend mutable`, failure paths, concurrent teardown safety under GC, ABA.
`105-S2` remains open beyond this paired series; `#105` whole not accepted; campaign not
done. Commit only after independent CHECK acceptance (local, on
`experiment/104-105-native-async`); no push/PR without fresh user show+approve.

## Corrective n=2 (keys `step42-no-mark-classification`, `step42-iteration-bound-endpoints`, `step42-report-numeric-consistency`)

CHECK r1 (`not accepted`, ses_d463e4ee1ffeebyftAf1It4Gxw; pinned
`check-report-step42-r1.md` sha256 `790393b6…0c0f`): 105-GC-PROGRESS-3 unmet.
n=1 snapshots preserved before edits (`n1-snapshots/manifest.log` sha256
`2cdcff86…cc06db`). Corrections are report/analysis-only on preserved traces
(no timing-series rerun, kernels/artifacts/results unchanged):

1. Evidence action `step42-iteration-bound-endpoints` round 1 (`analyze42_n2.py`,
   exit 0, `logs/endpoint-run-n2.log`): every affected native-forced window enumerated
   from `points.bin`/`events.csv`/`anchors.csv`/`clocks.csv` with mark indices
   (batch, k, completed-iteration count incl. final after-loop mark at 65536),
   adjacent marks, boundary-straddling marks (57 windows), batch start/end and
   calibration intervals — `logs/endpoint-proof-step42.csv` (444 rows, sha256
   `7658750e…be48dc17d9`), summary `logs/endpoint-summary-step42.log` (sha256
   `9379f4d5…617b51`), corrected summary `logs/analysis42-corrected-summary.log`
   (sha256 `eec853e8…2d44`, provenance stated; original `analysis42.json` sha256
   `ad39a6f1…` preserved unchanged). Rigorous bound corrected for stamp-gap
   semantics (completed-by-L upper = first later mark count, not count−1):
   summary median iterations-per-pause downgraded/corrected 27393 → **27392**
   (with-progress 30209 → 30208), labelled median of rigorous per-window bounds;
   the single one-mark window (`r2` win25, strict final mark `b597:k256`,
   straddling `b597:k255`) has rigorous LB **0** — counted-mark evidence only,
   iteration count beyond the mark not established.
2. No-mark classification (`step42-no-mark-classification`): all 19 native-forced
   windows without strictly counted marks are enumerated in the CSV; each has
   previous-batch final mark `k256` with calibrated interval before `L`, only that
   completed batch intersecting, and next batch start ≥ `R` — rigorous upper bound
   **0 iterations inside the guaranteed inner window** per window. The n=1 blanket
   "observed absence" wording is withdrawn outside that scoped proof; iterations in
   mapping-width slivers outside the inner window remain not established.
3. Numeric consistency (`step42-report-numeric-consistency`): managed-forced inner
   durations corrected to machine values (min 347032 / p50 472158 / p99 2799119 /
   max 37668839 ns; n=1 table had outer quantiles); clock maxima per cell corrected
   (event: native-forced 1449, managed-forced 1440, native-control 1440,
   managed-control 1455 ns; native-clock ≤40 ns everywhere); stampcost per-mark
   units corrected per kernel (native +17.054 ns/mark, managed +15.585 ns/mark).
   Observation/do-report bodies corrected in place; this section records the keys.
