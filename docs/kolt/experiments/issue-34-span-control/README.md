# Native Span sort control for #34

Use this standalone Linux control to compare two ways to sort native memory
with `MemoryExtensions.Sort<int>` on the stock .NET runtime. This is not a
test of CLR array reclamation. It does not run or modify the #62 native loop.

## Run the control

From the repository root, use the .NET 10 SDK and a C11 compiler (`cc`). Supply
a fresh absolute work directory for build outputs:

```sh
bash docs/kolt/experiments/issue-34-span-control/check.sh /tmp/kolt-span-control
```

Confirm that both `case` rows report `verified=4096 released=yes` and that
the runner prints nine transition samples and nine sort samples.

## What the checks cover

Both modes fill one native allocation with the same deterministic sequence.
Multiplication by 73 permutes all 128 residues modulo 128, so the 4,096 slots
hold 32 copies of each distinct signed value, including `int.MinValue` and
`int.MaxValue`. The runner checks every input slot against that sequence and
every output slot against its exact expected sorted value. It does not
copy the buffer or construct a managed array of its elements.

In direct mode, managed code passes the borrowed pointer and count to `Sort`.
In callback mode, a synchronous C call passes the same pointer and count to
managed code, which calls the same `Sort` method. The method records the span's
actual start and length. The runner compares them to the original bounds,
checks guard words at both ends, and releases the allocation in `finally`.
Each `case` row shows the bounds, the span address and length, and that release
returned. The addresses need to match within each case, not between modes.

## Read the measurements

The transition benchmark warms each lane with three batches of 100,000
operations, then rotates lane order for nine batches of one million
operations each. The clock brackets the loop or the entire native batch
call; allocation, initialization, validation, and release are outside the
interval. The native batch counts each callback after it returns. A sum
check confirms the expected work completed in all three lanes.

- **Direct:** managed loop calls a managed method that constructs a span and
  returns its length plus the low bit of its first element.
- **Callback:** managed code calls one native batch, which repeatedly invokes
  a managed callback that does the same span work.
- **Native baseline:** the same native batch calls a C function that performs
  equivalent scalar work on the pointer and count, without a span.

The paired callback-minus-native difference estimates the incremental cost
of the managed round trip. This subtraction controls for the native loop and
one outer managed-to-native call per batch. It does not isolate the transition
stub from differences between the C body and the managed body, which may
include span construction, bounds checks, and the extra managed call.

The sort benchmark performs one checked case and 32 additional warmup sorts
per lane before sampling. It reports nine batches of 128 sorts per lane,
alternating which lane goes first. Each interval includes the sort and its
access path, including the outer native call in callback mode. It excludes
memory allocation, input filling, verification, and release. Both modes
refill before every sort.

### Example run

Ubuntu 22.04.5 x64, Ryzen 7 5800HS, .NET 10.0.12 (SDK 10.0.401), GCC 11.4,
Release build, tiered compilation disabled. The table gives the median and
observed min–max across nine samples, in nanoseconds per completed operation.

| Measurement | Median (ns) | Min–max (ns) |
| --- | ---: | ---: |
| Direct managed probe | 2.130 | 2.104–2.274 |
| Native-to-managed callback round trip, gross | 7.838 | 7.803–8.062 |
| Native-only baseline | 1.345 | 1.335–1.458 |
| Paired incremental estimate | 6.492 | 6.345–6.727 |
| Direct sort | 30,644.33 | 30,488.71–35,139.67 |
| Callback sort | 30,656.79 | 30,412.47–30,824.30 |

The clock reports one nanosecond per tick; this is its nominal tick period,
not a guarantee of timing accuracy. Batching makes the callback intervals
measurable; sample spread includes host scheduling and other noise. These
measurements describe one run, not a throughput guarantee or a comparison of
collector behavior.
