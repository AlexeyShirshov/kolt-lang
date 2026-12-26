# Check a live NoEscape array across a collection

Use this Linux x64 workstation GC probe to follow one managed `int[4096]`
from placement in a dedicated NoEscape segment through an in-place sort and
a blocking gen2 collection. The owner then checks all 4,096 values. A second
collection tests a separate ordinary array held in a static field. The probe
does not test reclamation after ownership ends.

## Build and run the probe

Use the inputs and toolchain from the [standalone GC experiment](../issue-34-standalone-gc/README.md):
the Linux x64 .NET 10.0.0 archive, the pinned `dotnet/dotnet` checkout at
`b0f34d51fccc69fd334253924abd8d6853fad7aa` (whose runtime manifest names
`60629d14374c56f1cb51819049ad1fa529307f8d`), extracted native build
dependencies, the unpatched standalone GC from Step 2, and SDK `10.0.401`.
Also put Python 3 and `ilspycmd` (9.1.0.7988 in the reference environment)
on `PATH`. Only the IL inspection tool uses major-version roll-forward.

From the Kolt worktree, run:

```sh
bash docs/kolt/experiments/issue-34-noescape-placement-inproc/run.sh \
  "$VMR" "$RUNTIME_ARCHIVE" "$DEPS" "$STEP2_GC" "$WORK"
```

Set `VMR` to the pinned checkout, `RUNTIME_ARCHIVE` to the runtime `.tar.gz`,
`DEPS` to the dependency directory ending in `root/usr`, `STEP2_GC` to the
unpatched `libclrgc.so`, and `WORK` to a directory that does not exist yet.
The script extracts a fresh runtime and source tree under `WORK`, applies
`collector.patch` to the scratch GC source, and builds only `clrgc`. It builds
the managed probe separately. It does not install or replace runtime files.

Check `WORK/logs/runs.log` for the build and execution commands and their exit
codes. The probe must reject the unpatched Step 2 collector (`red.log`, exit
`1`) and pass with the experimental collector (`placement.log`, exit `0`).
The script records hashes and ELF build IDs for the collectors and checks
all extracted framework file hashes after the run. It records the effective
`System.GC.Path` in `placement.runtimeconfig.json` and compares the device and
inode in the pre-probe executable mapping to the built library in
`mapping-check.log`. The probe checks the mapping before resolving any
diagnostic export.

## Read the same-object evidence

1. **Placement and identity.** The probe arms a one-shot, thread-local
   selector immediately before `new int[4096]`. The collector routes one
   matching request (16,408 bytes, zero flags) past ordinary free lists and
   existing segments. It attaches a fresh segment to the pinned object heap
   (POH). Ordinary POH allocation skips the dedicated segment.
   `PLACEMENT id=1` follows the collector's check that its returned object
   starts in that segment, in its allocated range. The event records the
   segment bounds and 16,408 live allocation bytes.
2. **Direct sort.** A short `fixed` scope supplies the address of the actual
   array's first element for `TARGET_MATCH id=1 phase=1`. The collector
   compares it with the payload address from `PLACEMENT` using the Linux
   x64 SZARRAY layout at the pinned runtime revision
   (`ArrayBase::GetDataPtrOffset`, `ARRAYBASE_SIZE`). This check neither
   reads nor writes the array from native code. A missed allocation or
   a different same-size allocation fails the match. The owner creates
   a weak reference for the identity check, fills the array in descending
   order, and calls `Array.Sort<int>` directly. In `probe.il.log`, check
   the `newarr` and the call to `System.Array::Sort<int32>` in `RunOwner`.
3. **Completed collection.** `GC_BEGIN target id=1` comes after
   `TARGET_SORT_RETURN`. The collector emits `COLLECTOR_COMPLETE id=1` from
   the normal blocking gen2 path after its completion and count checks.
   The call returns to the still-active owner, which checks the gen2 count
   increase before emitting `GC_COMPLETE target id=1`. No `fixed` scope
   or pinning handle crosses that call; the POH allocation is non-moving.
4. **Owner read.** The owner compares its managed reference to the original
   weak reference's target with `ReferenceEquals`. `TARGET_MATCH id=1 phase=2`
   confirms that the reference still matches the placement. The owner verifies
   every sorted element through that same reference and emits
   `TARGET_OWNER_READ id=1`. `GC.KeepAlive` follows the read.
5. **External control.** The selector stays disarmed. A separate
   `new int[4096]` is held by a static field after its allocating method
   returns. `EXTERNAL_OUTSIDE` checks its element address before and after
   another forced gen2 collection. The control checks managed identity
   separately and verifies every element through the reference from the field.

The experiment checks a single live, non-moving POH array in the dedicated
segment. It does not establish general NoEscape classification, exclude other
ordinary GC roots, or establish that releasing or reusing storage after
ownership ends would be safe.

## Recorded run

On .NET 10.0.0, `System.GC.Path` selected the experimental `libclrgc.so`
with ELF build ID `16288ef7bf6e1966d51333c3f4dd3191984691ce`. The executable
mapping in process `1074307` matched the build output at device `08:20`,
inode `2358441`. All 189 framework hashes matched after the run.
`RunOwner` in the executed DLL allocated the array at `IL_0019`, called
`Array.Sort<int>` at `IL_0084`, and called `Collect` at `IL_00d8`.

These SHA-256 digests identify the observed inputs and log:

| File | SHA-256 |
| --- | --- |
| `collector.patch` | `dfe756b3e7fd19361d5cfd61b6fa63029bd885b824f5ce4c7f1c212546c80b9e` |
| Patched `gc.cpp` | `e6e6375c7c931ee5657253f111f6cbd24c7ba15b828ac47efdee3f44eeefba37` |
| Experimental `libclrgc.so` | `dedf8843d63b7583d9f9ea5fa8b1b62167c03e8f4a36dc0f005d70e1e37cc039` |
| `Probe.dll` | `fcdacf94840ed0bd6490719bae5b1926a33cb5353cca57951e5c8cafea4cb741` |
| `placement.runtimeconfig.json` | `d8846cda89bf76207b29621d5411566381fb83b86f9dcb88f52cc08ab02967d7` |
| Full `placement.log` | `310462c998c5b46fc44145fd0eefe92f47094b4210f017259aa96072f9df4d2d` |

The following consecutive events come from that one process (exit `0`).
Addresses, file identities, and build paths vary between runs:

```text
PLACEMENT id=1 domain=NoEscape object=0x747990001000 data=0x747990001010 region=0x747990000000 begin=0x747990001000 allocated=0x747990005018 reserved=0x747998000000 live_bytes=16408
TARGET_MATCH id=1 phase=1 data=0x747990001010
TARGET_SORT_BEGIN id=1
TARGET_SORT_RETURN id=1
GC_BEGIN target id=1 gen2_count=0
COLLECTOR_COMPLETE id=1 generation=2 count_before=0 count_after=1
GC_COMPLETE target id=1 gen2_count=1
TARGET_MATCH id=1 phase=2 data=0x747990001010
TARGET_OWNER_READ id=1 same_reference=true values=4096 first=1 last=4096
EXTERNAL_OUTSIDE phase=3 data=0x7479a4012648
GC_BEGIN external gen2_count=1
GC_COMPLETE external gen2_count=2
EXTERNAL_OUTSIDE phase=4 data=0x7479a400e608
EXTERNAL_READ same_reference=true values=4096 first=31 last=4126
PASS placement, live owner collection, and separate external control
```
