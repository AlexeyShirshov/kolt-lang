# Observe placement in a dedicated GC region

This Linux x64 workstation GC experiment asks whether a single `new int[4096]`
can enter a region set aside for the Managed NoEscape candidate and still
behave like an ordinary managed array. It uses the
[unchanged allocation-path probe](../issue-34-allocation-path/README.md).
It does not identify no-escape arrays in arbitrary programs or implement
owner-driven reclamation. Do not use this collector outside the probe.

## Prepare the pinned inputs

1. Obtain the [.NET 10.0.0 runtime and exact sources](../issue-34-standalone-gc/README.md).
   Check the release archive digest, the virtual monorepo (VMR) revision
   `b0f34d51fccc69fd334253924abd8d6853fad7aa`, and the manifest entry for
   `dotnet/runtime@60629d14374c56f1cb51819049ad1fa529307f8d`. The upstream GC
   tree is `54056e339d9698d195dfd030a64bc27bebf02c47`.
2. Reuse the unpatched standalone collector from that procedure as the
   second control. Obtain the Step 3 `Probe.dll`, its runtime configuration
   and `liballocation_probe.so` using the
   [allocation-path build instructions](../issue-34-allocation-path/README.md).
   Keep the SDK version fixed (`10.0.401` in the recorded run).
3. Extract the exact native build packages listed in the standalone GC
   procedure before configuring the experimental build. The build uses
   Ubuntu 22.04.5 LTS, GCC 11.4.0, CMake 4.4.4 and the host GSSAPI library.
   Record tool versions and package hashes alongside the build log.

## Build only the experimental GC

From this worktree, set `EXPERIMENT` to the absolute path of this directory,
`VMR` to the pinned source checkout, `WORK` to a new scratch directory,
and `DEPS` to the extracted dependency root ending in `root/usr`:

```sh
mkdir "$WORK"
git -C "$VMR" archive HEAD:src/runtime | tar -x -C "$WORK"
cd "$WORK"
sha256sum src/coreclr/gc/gc.cpp
git apply --check "$EXPERIMENT/collector.patch"
git apply "$EXPERIMENT/collector.patch"
sha256sum src/coreclr/gc/gc.cpp

includes="$DEPS/include:$DEPS/include/x86_64-linux-gnu:$DEPS/include/mit-krb5"
env CPATH="$includes" CMAKE_INCLUDE_PATH="$DEPS/include" \
  CMAKE_LIBRARY_PATH="$DEPS/lib/x86_64-linux-gnu" \
  ./src/coreclr/build-runtime.sh -release -gcc -numproc 1 -configureonly \
  -subdir noescape -cmakeargs \
  -DLIBGSS=/usr/lib/x86_64-linux-gnu/libgssapi_krb5.so.2
obj=artifacts/obj/coreclr/linux.x64.Release/noescape
env CPATH="$includes" cmake --build "$obj" --target clrgc --parallel 1
gc="$PWD/$obj/gc/libclrgc.so"
sha256sum "$gc" "$gc.dbg"
readelf -n "$gc" "$gc.dbg"
```

The original `gc.cpp` SHA-256 is
`4d92ead47fc1472ea47f4c2c0b8d9246def3f49ac427f374703d1aadfe74de8c`.
Keep the resulting `.dbg` file next to the collector. The collector's
hash and ELF build ID must distinguish it from both the unpatched local
collector and the shipped standalone library. Do not copy either experimental
file into the runtime installation.

## Run the controls and the placement probe

Run the four modes with one `Probe.dll`:

```sh
bash "$EXPERIMENT/run.sh" "$RUNTIME" "$STEP2_GC" "$gc" \
  "$PROBE_BIN" "$MARKER_DIR" "$LOG_DIR"
```

Set `RUNTIME` to the unpacked .NET 10.0.0 runtime, `STEP2_GC` to the absolute
path of the unpatched local collector, `PROBE_BIN` to the directory that
contains `Probe.dll`, `MARKER_DIR` to the directory that contains the native
marker, and `LOG_DIR` to a new log directory. The script needs GDB with
Python and permission to debug its child, `jq`, `readelf` and Python 3.10 or
later.

The run script records the effective configuration, exact commands and exit
statuses, input hashes, executable mappings, and every run log. It checks
all runtime framework files for changes. The stock run uses the built-in
collector; the Step 2 and experimental runs use `System.GC.Path`.

## Interpret the results

The debugger verifies the target `newarr` site in the executed DLL using the
Step 3 JIT map and stack checks. It sets a one-shot selector for that GC
allocation context, but does not modify allocator results or object memory.
The collector matches the context, 16,408-byte request, and zero flags.
Regular allocations, including the externally retained array, do not arm
the selector. The unarmed experimental run verifies that size alone does
not select the special route.

The special route bypasses ordinary free lists and existing allocation
segments. It attaches a separate segment to the pinned object heap (POH)
and allocates at its start. The standalone GC uses segments rather than
CoreCLR's integrated `USE_REGIONS` allocator. Here, *region* means the
storage reserved in that separate GC segment. The segment-end allocator
handles accounting, zeroing and GC synchronization. Ordinary pinned
allocation skips the segment while it carries the experiment flag. The
segment participates in ordinary GC tracing and sweeping; there is no
end-of-ownership callback or alternative reclamation path.

At allocation return, `PLACEMENT` reports allocation ID `1`, domain,
object address, region identity, region bounds, and the live array allocation
size. The region limit is reserved capacity, not live object bytes. The
event requires the collector's address lookup to resolve the returned
object to that fresh region; on placement failure the process aborts
instead of falling back. The debugger also checks that the same object
returns from the helper and reaches the owner before and after the direct
`Array.Sort<int>` call. The other array is read after a confirmed forced
generation 2 collection; its observed addresses are outside the dedicated
region. `verify.log` summarizes one target and one retained control per mode.

### Recorded run

The `System.GC.Path` configuration loaded the experimental `libclrgc.so`
with ELF build ID `053422229ef83522f3b5362b9aae75ccd0ba93a5`. The executable
mapping matched the device and inode of the built file. These are the file
digests for the recorded collector and probe:

| Artifact | SHA-256 |
| --- | --- |
| Experimental `libclrgc.so` | `b61683bc58214c87d93a24156e231796f3d8908ef3bb484e386d6b3790e037cd` |
| Step 3 `Probe.dll` | `a394784cfd4ead4ca2b901cc0669091e300ef32ac87c049c155360c89a3c3fce` |

`Program.Target` at `IL_000d` (native call offset `+0xbb`) returned object
`0x727ce8001000`. The collector reported allocation ID `1`, segment
`0x727ce8000000`, and 16,408 live bytes. The owner read the same array
after sorting. All four modes observed a generation 2 collection count
increase of one before reading their separately retained array. Only the
armed run emitted `PLACEMENT`. Addresses are specific to the recorded
process.

### Limits

These observations concern one allocation and one control in an instrumented
process. They do not measure throughput, rule out other GC roots, establish
general no-escape classification, or show that releasing an array at the
end of ownership would be safe.
