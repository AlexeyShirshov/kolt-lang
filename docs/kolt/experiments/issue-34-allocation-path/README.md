# Trace one managed array allocation

Use this experiment to observe whether one identified `int[4096]` allocation
reaches the standalone garbage collector (GC). The probe sorts and checks
the same array, then marks the owner's return. It doesn't use NoEscape or
release storage early.

## Prepare the inputs

Use Ubuntu 22.04 x64 with GDB and hardware execution breakpoints, GCC,
`jq`, the .NET SDK, and ILSpy command-line tools. The reference run used
GDB 12.1, GCC 11.4.0, .NET SDK 10.0.401, and `ilspycmd` 9.1.0.7988.

Reuse the .NET 10.0.0 runtime and `clrgc` build from
[the standalone GC experiment](../issue-34-standalone-gc/README.md).
That recipe pins the runtime archive, source commits, compiler, and native
dependency versions. Keep `libclrgc.so.dbg` beside `libclrgc.so`; the debugger
uses those symbols without modifying the collector. No diagnostic runtime
build is needed.

## Build and trace the probe

1. From this directory, set the paths and build into scratch:

   ```sh
   probe=$PWD
   work=$(mktemp -d)
   runtime=RUNTIME_DIRECTORY
   gc=ABSOLUTE_COLLECTOR_PATH
   framework="$runtime/shared/Microsoft.NETCore.App/10.0.0"
   dotnet build "$probe/Probe.csproj" -c Release --artifacts-path "$work/artifacts"
   gcc -shared -fPIC -g "$probe/marker.c" -o "$work/liballocation_probe.so"
   app="$work/artifacts/bin/Probe/release"
   ```

   Replace `RUNTIME_DIRECTORY` with the absolute directory containing the
   extracted `dotnet` executable, and `ABSOLUTE_COLLECTOR_PATH` with the
   standalone build's absolute `libclrgc.so` path.

2. Record the run inputs and inspect the exact assembly:

   ```sh
   jq --arg gc "$gc" '.runtimeOptions.configProperties["System.GC.Path"]=$gc' \
     "$app/Probe.runtimeconfig.json" > "$work/standalone.runtimeconfig.json"
   sha256sum "$gc" "$gc.dbg" "$app/Probe.dll" "$work/liballocation_probe.so" \
     "$work/standalone.runtimeconfig.json" > "$work/inputs.sha256"
   find "$framework" -type f -print0 | sort -z |
     xargs -0 sha256sum > "$work/framework.sha256"
   readelf -n "$gc" "$gc.dbg" > "$work/collector-build-id.log"
   ilspycmd -il -t Program "$app/Probe.dll" > "$work/probe.il"
   ```

   With `ilspycmd` 9.1 and only a newer runtime available, set
   `DOTNET_ROLL_FORWARD=Major` for the inspection command only.

3. Run the isolated probe and verify its inputs afterward:

   ```sh
   timeout 90s gdb -nx -batch -ex "source $probe/trace.py" --args \
     /usr/bin/env -i PATH=/usr/bin:/bin LD_LIBRARY_PATH="$work" \
     DOTNET_PerfMapEnabled=3 DOTNET_TieredCompilation=0 \
     "$runtime/dotnet" exec --runtimeconfig "$work/standalone.runtimeconfig.json" \
     "$app/Probe.dll" > "$work/trace.log" 2>&1
   sha256sum --check "$work/inputs.sha256"
   sha256sum --check "$work/framework.sha256"
   ```

   Confirm GDB exits with status `0` and the log ends with
   `OBSERVATION_COMPLETE`.

## Read the observation

In the reference run, `System.GC.Path` selected collector SHA-256
`4f1f91c33bfbcc6e228843ed7abdeff039342c5d790c05533640609bae7540ba`
(build ID `545edadb5947bf165f47af8bc6fe8a3eb14e4396`). The collector entry PC
mapped to that file; the debugger checked the device and inode. The executed
`Probe.dll` had SHA-256
`a394784cfd4ead4ca2b901cc0669091e300ef32ac87c049c155360c89a3c3fce`.
Build paths or tool versions can change the digest; always record yours.

1. In the IL, verify that `Program.Target` has one `newarr System.Int32`
   (`IL_000d`) and directly calls `Array.Sort<int>` (`IL_0063`). `Main` has
   a separate `newarr` for the retained control.
2. In the debugger log, use `JIT_MAP` and `TARGET_CALL` to locate the native
   call for the target site (`Target+0xbb`, length `4096` in the reference
   run). `COLLECTOR_ALLOC` reports a live target return address on the same
   thread at `WKS::GCHeap::Alloc`, size `16408`, flags `0`. Compare
   `COLLECTOR_RETURN` with `TARGET_RETURN`: the object address must match.
   This is positive evidence of a call into the collector, not merely
   evidence of entry into the JIT's allocation helper.
3. Compare `TARGET_RETURN`'s element address with markers 2–5. The
   reference run returned object `0x7296f8020b90`; each marker used
   `0x7296f8020ba0`, the first element. The first element was `4095`
   before sort and `0` after. Marker 5 follows the owner's check of all
   4096 elements. Marker 6 represents the owner's return, with no pointer
   or release operation.
4. Check that the retained control uses a distinct address at marker 10.
   At marker 11, the probe confirms reference identity and reads `-123`
   after a blocking gen2 collection (`gen2_delta=1` in the reference run).

The pointer markers pin the target only after allocation; they don't copy or
replace its storage. This trace applies to one allocation under the recorded
debugger and JIT settings. It doesn't measure performance, establish that
other allocations take this path, or prove that no live reference remains at
the end of the owner's scope.
