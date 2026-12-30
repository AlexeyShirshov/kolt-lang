# Issue-132 Step 2: dedicated-region safety probes

Small C# probes that exercise the placement collector's dedicated
(NoEscape-flagged) POH segment through ordinary managed references —
holder fields, `object[]` elements, and interior refs — and then drop
every root to test collectibility. They classify the safety invariants
needed before any header-preserving reuse could be considered; they do
not reuse a region object for a new logical lifetime and make no
performance claim. See [`report.md`](report.md) for the decision table
and dispositions.

Modelled on `../issue-34-noescape-placement-inproc/Program.cs` (arm /
observe pattern). The collector patch is **not** re-applied or rebuilt
here; the already-built placement collector is executed read-only.

## Build (SDK only; run on the separate 10.0.0 runtime)

Requires an installed .NET SDK 10.0.401 (`dotnet` on `PATH`). The probe
targets `net10.0` with `RuntimeFrameworkVersion 10.0.0` and
`RollForward Disable`, exactly as the placement probe.

```sh
dotnet build docs/kolt/experiments/issue-132-dedicated-region/probes/Probe.csproj \
  -c Release --artifacts-path "$WORK/probe-build"
# -> $WORK/probe-build/bin/Probe/release/Probe.dll
```

In the recorded run the build artifacts were placed under the attempt
evidence directory (`.pdca/issue-132/step-2/rv1/attempts/n1/probe-build`)
by the driver script `run_probes.py` there; the build is otherwise
identical. No runtime files are installed or replaced.

## Run (placement collector via `System.GC.Path`)

Create an effective runtimeconfig pointing `System.GC.Path` at the
placement collector (the driver script does this from the generated
`Probe.runtimeconfig.json`, preserving `rollForward: Disable`):

```sh
python3 -c 'import json,sys; p=sys.argv[1]; d=json.load(open(p)); d["runtimeOptions"]["configProperties"]["System.GC.Path"]=sys.argv[2]; json.dump(d, open("placement.runtimeconfig.json","w"), indent=2)' \
  "$WORK/probe-build/bin/Probe/release/Probe.runtimeconfig.json" "$PLACEMENT_GC"
```

Then, per variant (one fresh process each; collector arm/observe state
is thread-local and one-shot):

```sh
env -i PATH=/usr/bin:/bin timeout 90s "$RUNTIME_DOTNET/dotnet" \
  exec --runtimeconfig placement.runtimeconfig.json \
  "$WORK/probe-build/bin/Probe/release/Probe.dll" "$PLACEMENT_GC" <variant>
```

`<variant>` is one of `a-holder`, `a-array`, `b-interior`,
`b2-interior-only`, `c-card`. The driver script
(`.pdca/issue-132/step-2/rv1/attempts/n1/run_probes.py`) performs the
build, the runtimeconfig rewrite, and two runs per variant, writing
`build.log`, `runs.log`, `summary.json`, `env.txt`, and one log per run
under `.pdca/issue-132/step-2/rv1/attempts/n1/`.

## Provenance (recorded run)

| Input | Identity |
| --- | --- |
| Placement collector `libclrgc.so` | sha256 `aea0ff671e69ca60d5f354e79e166ced4ce658a98803955fbca9edbb1cacd6ba`, inode `1676942` (matches `/tmp/opencode/issue132-placement/logs/mapping-check.log`), size 946328 |
| Unmodified collector `libclrgc.so` | sha256 `c0385fc0ea6f41c5f78a57958a66abc54968e1541e070abcd236081a1460f146` |
| Runtime | `/tmp/opencode/issue132-placement/dotnet`, `Microsoft.NETCore.App 10.0.0`, framework `.version` = VMR `b0f34d51fccc69fd334253924abd8d6853fad7aa`; runtime revision `60629d14374c56f1cb51819049ad1fa529307f8d`; GC tree `54056e339d9698d195dfd030a64bc27bebf02c47` |
| Clean VMR `gc.cpp` | sha256 `4d92ead47fc1472ea47f4c2c0b8d9246def3f49ac427f374703d1aadfe74de8c` |
| Patched `gc.cpp` (in placement tree) | sha256 `e6e6375c7c931ee5657253f111f6cbd24c7ba15b828ac47efdee3f44eeefba37` |
| `collector.patch` | sha256 `dfe756b3e7fd19361d5cfd61b6fa63029bd885b824f5ce4c7f1c212546c80b9e` |
| This probe `Program.cs` | sha256 `25fcbdad82ddc4929ff8402485747cf1498fe7f2e7af455609caa73956537bb7` |
| This probe `Probe.dll` (recorded build) | sha256 `c0880627d3bf309786bb2e9e7afd44e08846ce400f46b1c6ee2fa4a8c046f99b` |
| Effective `placement.runtimeconfig.json` | sha256 `8cc2229b65a5c7cb0bf5c4d0a62ffce1dd895e2ac137e5f5a8e10695ca030ac8` |
| SDK used for the build only | `dotnet --version` = `10.0.401` (execution is always the 10.0.0 runtime above, `rollForward: Disable`) |

## Arm / observe contract (collector side)

From `collector.patch` (patched `gc.cpp` line numbers):

- All probe state is `thread_local` (patched `gc.cpp:60-67`):
  `noescape_probe_armed`, `..._active`, `..._region`, `..._payload`,
  `..._begin/end`, `..._observed_phase`, `..._collected`. There is no
  lock or cross-thread arm: arm and the matching allocation must occur
  on the same thread, sequentially.
- `KoltNoEscapeArm` (patched `gc.cpp:74-80`): returns `0` if already
  armed or a payload was already placed on this thread; else sets
  `armed` and returns `1`. One-shot per thread/process.
- Routing (patched `gc.cpp:50686`): in `GCHeap::Alloc`, the *next*
  allocation on the arming thread whose size is exactly `16408` bytes
  (`int[4096]` SZARRAY on Linux x64: 16-byte header + 16384 data, size
  checked after alignment) with `flags == 0` is diverted to
  `allocate_uoh_object(..., poh_generation, ...)`; the arm is cleared
  before allocation.
- `KoltNoEscapeObserve(data, phase)` (patched `gc.cpp:83-105`):
  phases must arrive in order 1,2,…4. Phases 1-2 must pass the exact
  payload address recorded at placement (phase 2 additionally requires
  the collector's completed-blocking-Gen2 flag,
  `COLLECTOR_COMPLETE`), and return `1`. Phases 3-4 must pass an
  address outside the region segment and return `0` (external control;
  not used by these probes except that mismatched calls return `-1`).
  These probes use only phases 1 and 2, once each per process.
- Region segment flag: `noescape_region_flag = 4096` (patched
  `gc.cpp:68`), OR-ed into a stock POH segment created by
  `get_uoh_segment` (`region->flags |= ...`, patched `gc.cpp:18974`).
  Ordinary allocation paths skip flagged segments (patched
  `gc.cpp:17897-17903` and `:18157-18162`); collection paths are not
  patched (see `report.md`).

## Expected markers (per successful run, exit 0)

Common prefix:

```text
RUNTIME version=10.0.0 pid=<pid> variant=<v>
LOADED <maps line, inode 1676942, placement collector path>
CORECLR <maps line>
JIT <maps line>
CORELIB /tmp/opencode/issue132-placement/dotnet/shared/Microsoft.NETCore.App/10.0.0/System.Private.CoreLib.dll
VARIANT_START variant=<v>
PLACEMENT id=1 domain=NoEscape object=0x...1000 data=0x...1010 region=0x...0000 begin=0x...1000 allocated=0x...5018 reserved=0x... live_bytes=16408
TARGET_MATCH id=1 phase=1 data=0x...1010
```

(Note: `PLACEMENT` is printed to stderr by the collector; ordering
relative to stdout markers can vary slightly.)

- `a-holder` / `a-array` / `c-card`:
  `COLLECTOR_COMPLETE id=1 generation=2 ...` after the first blocking
  Gen2, `TARGET_MATCH id=1 phase=2`, then
  `SURVIVED variant=<v> rooted_alive=True same_reference=True phase2_id=1 values_ok=True first=7 last=4102`,
  then (after dropping the static root and two more Gen2 collections)
  `COLLECTIBLE variant=<v> ... weak_alive_after_drop=False`
  (holder variants also print `holder_weak_alive_after_drop=False`),
  and finally `PASS variant=<v>`.
- `b-interior`:
  `INTERIOR variant=b-interior same_reference=True phase2_id=1 e_before_write_ok=True write_visible_via_array=True other_values_ok=True e=5555 arr10=5555`,
  then `PASS variant=b-interior`.
- `b2-interior-only` (supplementary):
  `INTERIOR_ONLY variant=b2-interior-only weak_alive_after_gen2=True`
  followed by phase-2 match and
  `INTERIOR_ONLY_READ variant=b2-interior-only phase2_id=1 e_before_write_ok=True write_visible=True other_values_ok=True`,
  then `PASS variant=b2-interior-only`.

Exit status is `0` on `PASS`, `1` on any `FAIL_*` marker (the probe
prints the reason; a `FAIL_COLLECTIBLE` outcome is a finding about the
collector/probe, recorded as such — see `report.md` §Probe methodology).

## Recorded results

All five variants passed both recorded runs (10 processes, exit `0`
each); see `runs.log` / `summary.json` in the attempt evidence dir.
Earlier probe drafts that kept a strong holder/arr local in the caller
frame reported spurious `FAIL_COLLECTIBLE` outcomes; those logs are
preserved under the attempt's `draft1/` and `draft2/` directories and
are analysed in `report.md`. Do not use draft numbers.
