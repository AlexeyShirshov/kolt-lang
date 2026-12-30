# Ownership and noescape contract — pool control (issue #132, Stage 1)

Normative ownership/noescape contract for the Stage 1 pool control experiment
and for any future compiler/runtime feature that reuses genuine CLR objects.
This is a contract for the experiment; it is **not** production integration.
Compiler/runtime enforcement is NOT claimed: the pool is user-space and relies
on caller discipline; no compiler support exists yet.

## 1. Scope and status

- Applies to: genuine CLR `System.Int32[]` (and, by extension, other
  primitive arrays) pooled by `ExactSizePool`.
- Does **not** cover: dedicated GC segments (Stage 2), deferred reclamation
  (Stage 3), or any production compiler/runtime wiring.
- Safety gate precedes performance claims. Scoped NO-GO of #110 is carried:
  production integration remains NO-GO until dedicated region safety is
  established.
- No new compiler enforcement is claimed by this contract. It is a documented
  caller contract, not a compiler-checked property.

## 2. Object model

- The pool owns the storage. A `Rent(out epoch)` call transfers ownership of
  one array instance to the caller for the duration of a borrow and issues
  the epoch token for that borrow.
- `ReturnLease(arr, epoch)` ends the borrow and returns ownership to the
  pool. It is the **sole admitted return**: `ExactSizePool` exposes no
  tokenless `Return(int[])` method (see §5).
- Reissue happens only after `ReturnLease`: the pool never hands out an
  instance that is still borrowed (outstanding tracking via `_inUse`).
- A1/S1: genuine `int[]`, exact type (`System.Int32[]`) and physical length;
  zeroed on reissue (`ClearOnReturn` default true); `Array.Sort` in place;
  identity preserved on reuse; reissue only after ownership and all borrows
  end; no fabrication of managed references.

## 3. Admission (what the pool accepts)

| Input | Admitted? | Rule |
|---|---|---|
| `Rent(out epoch)` | yes | returns an exact-length `int[]` plus its lease epoch |
| `ReturnLease(arr, epoch)` where `arr` was rented from this pool with that current epoch and not yet returned | yes (sole admitted return) | ends borrow |
| Tokenless `Return(arr)` / `Return(int[])` on `ExactSizePool` | **does not exist** | no such method in the admitted protocol (§5); not an admitted input |
| `arr` of the exact pool length | yes | length checked |
| Single live owner per instance | yes | one owner at a time |

## 4. Rejection (what the pool rejects / forbids)

The following are rejected by contract and (where stated) by the pool:

| Case | Disposition |
|---|---|
| Retain past ownership (keep reference after `ReturnLease`) | forbidden by contract; pool cannot detect |
| Return/store/capture the borrow | forbidden by contract (no storing the rented ref) |
| Untrusted APIs applied to borrowed array | forbidden unless audited for noescape (see §6) |
| Interior references during borrow (`ref` to element, `Span<T>`, segment aliases) | allowed only during borrow; must not survive `ReturnLease`/borrow end; pool cannot detect survival (regulated by §4/§9) |
| Double return | detected by pool via `ReturnLease`, throws `InvalidOperationException` (§5) |
| Use-after-return | undefined behavior (pool cannot detect external retention) |

No compiler enforcement of these is claimed.

## 5. Lease invalid operations

- Tokenless return does not exist in the admitted protocol: `ExactSizePool`
  has no `Return(int[])` method. The sole admitted return is
  `ReturnLease(arr, epoch)` with the epoch obtained from
  `Rent(out epoch)`. There is no tokenless path for callers to use; code
  attempting a tokenless return does not compile against this pool. (The
  comparator `ArrayPool<int>.Return(arr, clearArray)` is a different pool's
  API and is not an `ExactSizePool` return path.)
- Immediate double return: a second `ReturnLease(arr, epoch)` with the same
  (still-current) epoch after a successful return is detected (no longer
  in-use) and throws `InvalidOperationException`.
- Delayed double return (epoch/lease): each `Rent(out epoch)` assigns a new
  per-array epoch. `ReturnLease(arr, epoch)` validates the current epoch and
  in-use state; a stale `ReturnLease` after reissue (epoch mismatch) throws
  `InvalidOperationException`.
- Use after return: undefined behavior.
- Concurrent `Rent`/`ReturnLease` on the same instance by two owners:
  forbidden (single owner).
- Borrow ends only after `ReturnLease` has completed. On exceptions, the
  caller must call `ReturnLease(arr, epoch)` in a `finally` block (see §8).

## 6. External API trust

Admitted form (only): `Array.Sort<int>(int[])` with **no comparer and no
delegate** (i.e. `Array.Sort<T>(T[] array)`). No other overload is admitted;
untrusted/other APIs are not permitted on borrowed arrays.

Trust basis for the admitted form (all three required; none alone suffices):

1. BCL documented in-place contract for `Array.Sort` (sorts the supplied
   array in place; does not replace the array reference).
2. Source inspection of the runtime 10.0.0 implementation (VMR b0f34d5):
   `src/runtime/src/libraries/System.Private.CoreLib/src/System/Array.cs`
   lines 2491-2501 (`public static void Sort<T>(T[] array)`), delegating to
   `ArraySortHelper<T>.Default.Sort(Span<T>, null)` at
   `src/runtime/src/libraries/System.Private.CoreLib/src/System/Collections/Generic/ArraySortHelper.cs`
   lines 15-26, then `IntrospectiveSort`/`IntroSort` operating on a `Span<T>`
   over the array's data. Observed: the array reference is held in a local
   frame; only element slots are written (swaps); no field or static storage
   of the array reference or an alias; no publication/escape of the array or
   a derived span beyond the sort call. (Observation note:
   `rv2/attempts/n2/observation-r2n2.md`.)
2b. Installed-runtime inspection closing the version gap. The runs execute
   on runtime **10.0.12** (workstation GC; SDK 10.0.401), not the 10.0.0
   source tree above. The installed
   `/home/alex/.dotnet/shared/Microsoft.NETCore.App/10.0.12/System.Private.CoreLib.dll`
   was inspected with ilspycmd 9.1.0.7988 (C# decompilation derived from the
   installed IL assembly; `--il` dump aborted, exit 134 — see
   `rv2/attempts/n3/observation-r2n3.md` for commands/exits):
   - `System.Array.Sort<T>(T[] array)` (decompiled lines 2918-2930): null
     check, then `Span<T> keys = new Span<T>(ref MemoryMarshal.GetArrayDataReference(array), array.Length)`
     and `ArraySortHelper<T>.Default.Sort(keys, null)`. The array reference
     is used only to form the span in this frame; nothing is stored to a
     field or static.
   - `ArraySortHelper<T>.CreateArraySortHelper()` (decompiled lines 12-20):
     when `IComparable<T>` is assignable from `T` — true for `int` — it
     selects `GenericArraySortHelper<T>`; otherwise `ArraySortHelper<T>`.
     The sole static, `s_defaultArraySortHelper`, holds that helper
     instance (initialized once), never an array or span.
   - `GenericArraySortHelper<T>.Sort(Span<T>, IComparer<T>)` (decompiled
     lines 9-35): with a null/default comparer and `T=int` (not
     double/float/Half), it calls `IntroSort(keys, depthLimit)` directly —
     no user comparer/delegate is captured. `IntroSort`/`Swap`/
     `SwapIfGreater`/`InsertionSort`/`HeapSort` operate on the `Span<T>`
     passed by value and `ref T` element refs within the call, writing only
     element slots (`keys[i]`, `Swap(ref i, ref j)`). Span slices are
     ref-struct locals; no field/static writes of the array or a derived
     span, and no publication beyond the sort call, were observed in this
     admitted path in the 10.0.12 assembly.
   Runtime scope of the trust claim: basis (2) covers the source-audited
   10.0.0 implementation; basis (2b) covers the same admitted helper
   structure observed in the installed 10.0.12 assembly actually used by
   the runs. For any other runtime version/patch not so inspected, trust
   rests only on basis (1) plus the explicit trusted-input assumption in
   (3), limited to the 10.0.x BCL in-place `Sort` contract; it is not
   extended by these observations to uninspected runtimes. Behavioural
   tests in this experiment do not prove non-retention (see disclaimer
   below).
3. Explicit trusted-input assumption: the caller supplies only the admitted
   form on a genuine `int[]` rented from this pool; the sort does not receive
   user comparers/delegates that could capture or publish. Where basis (2b)
   does not apply (uninspected runtime), this assumption is limited to the
   10.0.x BCL documented in-place contract, and behavioural tests do not
   prove non-retention.

**Non-proof disclaimer:** in-place behavior and identity preservation across
`Array.Sort` are **NOT** evidence of non-retention. They only show the sort
does not replace the array reference; they do not prove the BCL does not
internally retain an alias. Trust rests on the BCL documented in-place
contract plus the source inspection (2) and installed-runtime inspection
(2b) above, within the runtime scope stated there, plus the trusted-input
assumption, not on identity preservation. Empirical identity/type/length
checks remain necessary but are not sufficient, and do not prove
non-retention.

Do not assume arbitrary CLR APIs obey noescape. Any external API used on a
rented array must be audited (source + contract + trusted inputs) for alias
escape before being trusted. APIs that may retain/publish (storage into
fields, closures, tasks, spans escaping) are not permitted on borrowed arrays
unless explicitly cleared.

## 7. Concurrency

- The pool is lock-protected (`_lock`). Concurrent `Rent`/`ReturnLease` are
  serialized. One live owner per instance; transitions serialized.
- Reported per worker count: errors, rents, reuses, outstanding.
- `outstanding = _inUse.Count` counts rentals not yet returned; it does not
  track live borrows; the caller must honor ownership.

## 8. Exceptions

- If an operation on the borrowed array throws, the caller must still call
  `ReturnLease(arr, epoch)` in a `finally` block. The pool does not
  auto-return on exception.
- Finally exactly-once return on exceptions: borrow ends only after
  `ReturnLease` has completed.
- Ownership transfer requires explicit `ReturnLease(arr, epoch)`.

## 9. Aliases

- Only the single reference returned by `Rent(out epoch)` is the primary
  owner handle during the borrow. Additional references may be derived for
  use but must not be retained beyond the borrow.
- Interior references: a `ref` to an `int[]` element **is** a managed
  interior reference (as are `Span<T>` views and segment aliases). Such
  interior references may exist during the borrow and may be used within it;
  they must not survive `ReturnLease`/borrow end. The pool cannot detect their
  survival — this is regulated by contract (§4/§9), not denied or policed.
- Ref-to-element / `Span<T>` / segment aliases surviving the borrow are
  forbidden (undefined behavior if they do).

## 10. Rejection of escape

- The pool cannot detect external retention: if a caller keeps a reference
  after `ReturnLease` and the pool reissues the same storage, the retained
  reference aliases live data — undefined behavior. Pool control assumes the
  caller honors ownership; there is no CLR support to detect escape.
- This is a stated limitation, not a detected failure.
- Ordinary managed escape behavior is preserved: ordinary allocations are
  not pooled and survive GC normally (A6).

## 11. Standard pool semantic mismatch (comparator caveat)

- `ArrayPool<int>.Shared.Rent(n)` may return a buffer whose `Length` is
  greater than `n`. The standard-pool row reports
  `standard rented_length={a.Length} requested={Length}` and sorts only the
  first `Length` elements. It is kept as a comparator with this documented
  caveat; it is not exact-size.
- ArrayPool rents are eligible for exact-size comparison only when
  `rented.Length == requested` (eligible flag).

## 12. GC coverage (measured vs hypotheses)

Measured (this control):
- Forced gen2 GC does not corrupt a rooted rented array.
- Induced gen0 GC (forced `GC.Collect(0)` every 50 ops) correctness.
- Natural GC pressure (allocation churn only, no forced collect) gen0 count
  rose naturally; array readable.
- Long stress (10000 ops, forced GC every 100) correctness.
- Memory retention after drain reported via `GC.GetTotalMemory`.
- Comparative benchmark: cold/warm p50/p99 per op, throughput, alloc bytes,
  pause delta, collections by generation, reuse, retained attributable,
  process memory snapshot.

Hypotheses (not measured here):
- Stage 2 dedicated GC segment reuse.
- Stage 3 deferred reclamation.
- Escape detection by the runtime (not available in stock CLR).

Note: "Measured" items are empirical observations of this control only; they
are not claims about CLR guarantees or production safety.

## 13. Limitations (pool cannot detect external retention)

- Pool control is a user-space mechanism: it owns and reissues storage
  through explicit `Rent(out epoch)`/`ReturnLease` but cannot observe or prevent external
  retention of a rented reference. It is not a safe reclamation mechanism on
  its own.
- Production integration remains NO-GO until dedicated region safety is
  established (Stage 2/3) and the #34/#110 requirements are satisfied:
  bookkeeping fix, stock-owned commit path, broader layout coverage, GCInfo,
  root enumeration.

## 14. Carry-forward of #34/#110 scoped NO-GO

The following #34 requirements remain open and are carried forward:

- Bookkeeping fix (correct outstanding/borrow accounting under all paths).
- Stock-owned commit path (reclamation committed through the collector's own
  path, not user-space return).
- Broader layout coverage (types beyond `int[]` / primitive arrays).
- GCInfo (precise stack/heap reporting for pooled regions).
- Root enumeration (collector-visible roots for in-flight borrows).

Until these are satisfied, this experiment stays an isolated control: no
production compiler/runtime wiring, no release commitment.

## 15. Explicit exclusions

- No `TryStartNoGCRegion` in the hot path.
- No unsafe fabrication of managed references.
- No production integration or release commitment.
- No new compiler enforcement claimed.
