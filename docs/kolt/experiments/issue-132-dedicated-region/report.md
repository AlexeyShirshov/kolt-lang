# Issue-132 Step 2 — dedicated-region safety decision report

**Decision: NO-GO for live (header-preserving) reuse.** The dedicated
segment behaves as ordinary POH for the root/scan/move invariants
inside the envelope below, but card specificity, bookkeeping-counter
accuracy, and concurrency are unverified, and no asset in scope proves
the alias-freedom that header-preserving reuse requires. Negative and
blocker findings are the credit of this step; no live reuse was
attempted and no performance claim is made.

## Envelope (all classifications are bounded by this)

| Dimension | Value in evidence |
| --- | --- |
| Runtime | `Microsoft.NETCore.App 10.0.0` from `/tmp/opencode/issue132-placement/dotnet`; framework `.version` = VMR `b0f34d51fccc69fd334253924abd8d6853fad7aa`; runtime revision `60629d14…` (see README) |
| Collector | placement `libclrgc.so` sha256 `aea0ff67…`, inode `1676942`, loaded via `System.GC.Path`; standalone **non-regions, single-heap** build (`#if … !defined(USE_REGIONS) && !defined(MULTIPLE_HEAPS) …` patch guard; CMakeLists `clrgc` vs `clrgcexp` regions) |
| Source baseline | clean VMR `gc.cpp` sha256 `4d92ead4…` (54,194 lines); patched `gc.cpp` sha256 `e6e6375c…`; `collector.patch` sha256 `dfe756b3…`. Clean-line citations are to the VMR file; patched-line citations say so. |
| Object / layout | `int[4096]` SZARRAY, Linux x64: header 16 bytes (MethodTable + length + padding), data offset 16, aligned size **16408**, `flags == 0` at alloc. Region segment is a fresh stock POH segment (`get_uoh_segment`) flagged `4096` in addition to stock `heap_segment_flags_poh (512)` (`gcpriv.h:6175`). |
| Generations | `soh_gen0/1/2 = 0/1/2`, `max_generation = 2 (soh_gen2)`, `loh_generation = 3`, `poh_generation = 4` (`gc.h:113-124`, `poh_generation = 4` at `gc.h:119`). POH is condemned/swept only by a Gen2 (max) collection. |
| Directions probed | static → holder/`object[]` → region array; stack strong → region; stack interior (`ref int`) → element 10; promoted Gen2 holder → region (post-promotion edge). Region `int[]` has **no outgoing** GC pointers. |
| Collections | forced `GC.Collect(2, Forced, blocking:true, compacting:true)` (SOH compacting) and one forced Gen0 in variant c. Blocking = foreground/STW for the collection; background GC not exercised. |
| Concurrency | single mutator thread: arm, allocation, and all probes on the main thread. No concurrent arm/alloc/access tested. |
| Probe evidence | 5 variants × 2 fresh processes, all exit 0 in the final probe (`runs.log`/`summary.json`, attempt `n1`). Draft logs preserved separately (see §Probe methodology). |

## Decision table

| Invariant | Classification | Basis in one line |
| --- | --- | --- |
| S2-Routing | **Established** (envelope) | Exact-size/flags thread-local arm diverts only the next matching alloc to a fresh flagged POH segment; ordinary allocators are excluded from it. |
| S2-Roots | **Established** (tested root shapes) | Static→holder and static→`object[]` roots trace and keep the object alive; dropping them makes it collectible; interior ref alone roots it. |
| S2-Scan | **Established** | Patch excludes the segment from ordinary *allocation*, not from *collection*: Gen2 `sweep_uoh_objects(poh_generation)` walks it, and dropped-root probes are collected. |
| S2-Move-Pin (stationarity) | **Established** | POH plugs never relocate; payload address and identity are unchanged across forced compacting Gen2. |
| S2-Bookkeeping | **Unverified** | Stock segment creation accounting is used, but `bookkeeping_sizes` does not exist in this non-regions build, and free-space counter drift for the excluded segment is unmeasured. |
| S2-Cards | **Unverified** | Stock card paths exist and the segment is card-covered at creation (source), but the full-Gen2 probe cannot isolate card marking; ephemeral survival of a POH target is unobservable. |
| S2-Sync | **Unverified** (single-thread blocking envelope established) | Arm state is unsynchronised `thread_local`; allocation is serialised by stock msl/gc_lock and blocking GC is STW, but concurrent/BGC behaviour is untested. |
| Header-preserving reuse | **Blocked → NO-GO** | No runtime alias proof at logical return, no reuse API in the patch, header/syncblock and bookkeeping invariants unaddressed. |
| S3 deferred reclamation | **Unverified** (boundary defined) | Physical recovery is only established at a completed Gen2 sweep after logical return; timing, segment reuse, and counter drift remain unverified. |

## S2-Routing — Established (envelope)

- Intercept is in `GCHeap::Alloc` (patched `gc.cpp:50685-50700`,
  `collector.patch:126-149`): `noescape_probe_armed && size == 16408 &&
  flags == 0` clears the arm and calls
  `hp->allocate_uoh_object(size, flags, poh_generation, …)`. Clean
  `GCHeap::Alloc` is at `gc.cpp:50571`; its stock UOH branch
  (`GC_ALLOC_USER_OLD_HEAP`, `gc.cpp:50596`) is bypassed for the armed
  case. Any allocation of a different size/flags, on a different
  thread, or after the one-shot is consumed takes stock paths.
- `allocate_uoh` intercept (patched `gc.cpp:18960-18986`,
  `collector.patch:91-117`): only when `noescape_probe_active &&
  gen_number == poh_generation`; calls stock
  `get_uoh_segment(gen_number, get_uoh_seg_size(size), …)`
  (clean `gc.cpp:6265`), aborts unless the segment is
  `heap_segment_allocated == heap_segment_mem` (fresh),
  ORs flag `4096` (patched `:18974`), records BGC allocation, then
  stock `a_fit_segment_end_p` at segment start and
  `generation_end_seg_allocated += size` (patched `:18983`).
- Exclusion of ordinary allocation (allocation ≠ collection):
  `a_fit_free_list_uoh_p` (clean `gc.cpp:17814`) gains
  `ordinary_region` (patched `:17897-17903`), so a free-list item
  inside a flagged segment is never fitted for ordinary POH use;
  `uoh_a_fit_segment_end_p` (clean `gc.cpp:18087`) skips flagged
  segments entirely (patched `:18157-18162`).
- Probe evidence: every run prints `PLACEMENT … live_bytes=16408` and
  `TARGET_MATCH phase=1` with `data == object+16` (all 10 final logs).

Limits: this is a diagnostic one-shot route for one exact size on one
thread, not a general allocator. Routing multiple arms/threads would
create multiple segments; that is untested here.

## S2-Roots — Established (tested root shapes)

Root enumeration is segment-blind stock machinery: the mark phase
scans roots and handles (`GCScan::GcScanRoots(GCHeap::Promote, …)` at
clean `gc.cpp:30299`, `GcScanHandles` at `:30322`), marks reachable
objects, and `mark_through_object` (clean `gc.cpp:29264`) propagates
through outgoing pointers with `go_through_object_nostart(method_table(oo), …)`
(clean `gc.cpp:29287`) — i.e. driven by each holder's MethodTable
GCInfo (pointer series for `Holder.Field`, element series for
`object[]`), not by any segment registry. The patch touches no
root/mark code.

Probe evidence (final probe, ×2 each):

- `a-holder`: region array reachable only via `static Holder.Field`
  survives forced Gen2 (`SURVIVED … same_reference=True phase2_id=1
  values_ok=True`) and is collectible after `s_holder = null` + 2×Gen2
  (`weak_alive_after_drop=False`, holder weak also dead).
- `a-array`: same via `static object[2][0]` element.
- `b-interior` / `b2-interior-only`: an interior `ref int` locates the
  object across Gen2; in `b2` the strong array ref is dropped first and
  the object is still alive per `WeakReference` afterwards, with the
  element readable/writable through the ref. This confirms interior
  pointers are roots — and, importantly for §Reuse, that they are
  invisible to any pool-level return path.

Not probed (source-only, same machinery): GCHandle-table roots beyond
the probe's own weak refs, finalizer/dependent-handle roots, other
threads' stacks/registers. Classification is Established only for the
enumerated shapes.

## S2-Scan — Established

The brief's caution is the crux: does the patch exempt the segment
from collection, making "survival" trivial? **No — the exclusions are
in allocation fitting only** (patched `:17897-17903`, `:18157-18162`).
Collection code is unpatched:

- On a Gen2-condemned collection the collector calls
  `sweep_uoh_objects(poh_generation)` (clean `gc.cpp:34276`, inside
  `if (condemned_gen_number == max_generation)` at `:34261`).
- `sweep_uoh_objects` (clean `gc.cpp:47255-47360`) walks **every** POH
  segment with no flag test: it clears the generation allocator and
  free counters (`:47272-47275`), keeps marked plugs in place, and
  frees unmarked spans with `thread_gap` (in-function at `:47334`);
  a wholly empty segment is moved to `freeable_uoh_segment`
  (`:47296-47300`) and later deleted by `rearrange_uoh_segments`
  (clean `gc.cpp:12739-12752`, called on Gen2 at `:34306`).

Direct probe evidence: in `a-holder`, `a-array`, and `c-card` the
array survives *while rooted* and its `WeakReference` clears after
roots are dropped and Gen2 runs again (`weak_alive_after_drop=False`
×2 each). Pin-only/non-collection survival would still be alive at
that point. So within the envelope the segment is traced and swept
exactly like stock POH. Timing limit: Gen0/Gen1 collections do not
condemn POH; only a max-generation (Gen2) collection sweeps it, so
reclamation timing is unbounded between logical drop and the next
Gen2 (see §S3).

## S2-Move-Pin — Established

POH objects are non-moving plugs: sweep keeps marked plugs at their
addresses, and relocation for UOH (`relocate_in_uoh_objects`, clean
`gc.cpp:47363`) only rewrites outgoing pointers inside surviving
objects; for POH it runs under `ALLOW_REFERENCES_IN_POH`
(`gcpriv.h:223`, call at clean `gc.cpp:37469`). No compaction of POH
addresses occurs in either the sweep or the (LOH-only) compaction
path. Probe evidence: payload address identical at phase 1 and phase
2 (`TARGET_MATCH … data=0x…1010` both times) and `ReferenceEquals`
identity holds after `compacting:true` Gen2 in all variants; interior
refs in `b`/`b2` remain valid and observe the same element. This
stationarity is a stock POH-generation property — no pinning handle or
`fixed` was used — and holds for this `int[]` (no outgoing pointers)
at any LOH-compaction setting.

## S2-Bookkeeping — Unverified

What the source establishes:

- Segment creation uses stock bookkeeping growth:
  `get_segment_for_uoh` (clean `gc.cpp:6197`) → `get_segment` →
  `grow_brick_card_tables(start, end, …)` (clean `gc.cpp:6127`),
  which extends the global card/brick/mark coverage and updates
  `g_gc_lowest/highest_address` (clean `gc.cpp:9851-9852` /
  `:9875-9876`). The patched allocation additionally does
  `generation_end_seg_allocated += size` (patched `:18983`) and, via
  stock `a_fit_segment_end_p` (clean `gc.cpp:17926`),
  `dd_new_allocation -= limit` (clean `gc.cpp:18001`) and BGC
  end-of-segment recording.
- Sweep rebuilds POH free accounting wholesale
  (`generation_free_list_space/gen_free_obj_space = 0` at clean
  `gc.cpp:47273-47274`, then `thread_gap` credits freed spans).

What blocks a stronger verdict:

- **`bookkeeping_sizes` does not exist in this build.** It is declared
  only `#ifdef USE_REGIONS` (clean `gc.cpp:2368-2371`) and assigned
  only in `inplace_commit_card_table` (clean `gc.cpp:9486`); the
  regions-enabled target is `clrgcexp` (`CMakeLists.txt:107-112`),
  while the collector in evidence is `clrgc` (standalone segments,
  `CMakeLists.txt:116-120`) built without `USE_REGIONS` — which the
  patch guard itself requires. Any statement about
  `bookkeeping_sizes` updates for *this* collector is therefore
  vacuous; in a regions build it would be a different collector.
- **Free-space counter drift is unmeasured.** After sweep frees the
  region object, `thread_gap` credits its span in
  `generation_free_*_space`, yet the patch forbids ordinary allocation
  from reusing that span (patched `:17897-17903`, `:18157-18162`)
  until the empty segment is trimmed/deleted. The counters thus
  transiently count unusable space; magnitude/duration were not
  measured (no counter probes were run), and no invariant in evidence
  bounds the drift.
- Segment-flag lifetime: `init_heap_segment` resets `seg->flags = 0`
  (clean `gc.cpp:12457`), so flag `4096` does not leak if segment
  memory is ever reinitialised — source-established, not probed.

## S2-Cards — Unverified

Source (stock paths, unpatched):

- Card coverage for a new segment is established at creation by
  `grow_brick_card_tables` (above), extending the global card table
  over the new range.
- In **ephemeral** collections (`!full_p`, clean `gc.cpp:30328`) older
  generations are scanned through cards:
  `mark_through_cards_for_segments` for SOH and
  `mark_through_cards_for_uoh_objects(…, i, FALSE)` for
  `i = uoh_start_generation … total_generation_count-1` — which
  includes POH because `ALLOW_REFERENCES_IN_POH` is defined
  (clean `gc.cpp:30393-30400`). Cross-generation helpers accept a
  child pointer anywhere in `[gc_low, gc_high)`
  (`mark_through_cards_helper`, clean `gc.cpp:42105`), which includes
  POH segment addresses. In **full** Gen2 collections the card scan is
  skipped (`!full_p` guard) because the whole graph is marked from
  roots.

Probe `c-card` (holder promoted by a Gen2, then `holder.Field =
regionArray`, a Gen0 collection, then Gen2) survives and is later
collectible — but this is **inconclusive for cards**: the decisive
Gen2 marks through the object graph regardless of cards, and the
intermediate Gen0 does not condemn POH, so card marking of the POH
target has no observable effect on its survival. Symmetrically a
card failure in ephemeral marking would be masked later by the full
Gen2. The reverse direction (a POH object whose cards must be scanned
to mark young targets) is handled by the same stock function but is
not applicable to `int[]` (no pointers) and was not probed. Hence:
stock card machinery + segment coverage are source-established;
card behaviour *for this segment* is Unverified.

## S2-Sync — Unverified (blocking single-thread envelope established)

- Patch state is plain `thread_local` statics (patched
  `gc.cpp:60-67`) with check-then-set in `KoltNoEscapeArm`
  (`:74-80`): no atomics, no lock, no cross-thread visibility. Arm on
  thread A never routes an allocation on thread B.
- Allocation serialisation is stock: `try_allocate_more_space`
  (clean `gc.cpp:19251`) waits out an in-progress GC
  (`gc_heap::gc_started`, `:19256`) and enters
  `more_space_lock_uoh`; `get_uoh_segment` (clean `gc.cpp:6265`)
  drops/reacquires that lock around `gc_lock` (`:6272-6303`), and the
  patch checks `status == msl_entered` before proceeding
  (patched `:18963-18966`).
- The probes' blocking forced collections are stop-the-world
  foreground collections, and all arm/alloc/access was on one thread;
  within that envelope no race is possible and none was observed.

Unverified: concurrent arming/allocating threads (multiple one-shot
segments, payload/phase state per thread), allocation racing a
background (concurrent) GC marking/sweep of POH, and any use of the
arm from finalizer/async continuations. The patch's BGC hooks
(`bgc_record_uoh_allocation`, patched `:18976-18978`) are stock calls,
but no BGC run is in evidence.

## Header-preserving reuse disposition — Blocked (NO-GO)

Question: can the *same CLR object* (same header: MethodTable, length,
syncblock) start a new logical lifetime without header destruction?
Proof required, none of which the current assets supply:

1. **No surviving alias or pin.** Every strong/interior reference,
   `fixed` pin, `Span`/ref-struct alias, GCHandle (including weak
   handles, whose target identity would silently become the new
   lifetime), dependent handle, finalizer-queue entry, closure/async
   capture, and other-thread stack/register copy must be provably
   gone *at the transition*. Probe `b2` shows an interior ref alone
   roots the object invisibly to a pool; Step 1's ownership contract
   is normative discipline, not runtime proof. In particular, a
   compiler noescape analysis is a **trusted contract about Kolt
   source escapes**, not a runtime proof about CLR aliases created
   through interop, reflection, unsafe code, callbacks, or BCL APIs
   that retain references — the GC neither knows nor checks it.
   Pool-style caller discipline ("returned ⇒ dead") is therefore
   insufficient alone.
2. **A GC-synchronised transition point.** Mutators on other threads
   must not be accessing the object concurrently, and the transition
   must be atomic with respect to GC marking/sweeping. The patch has
   no transition API, no epoch/lease check in the collector, and its
   arm is thread-local; there is no STW reuse hook.
3. **Header-state hygiene.** Preserving the header preserves the
   syncblock word(s): monitor/lock state, GC handle indices, and
   finalization registration made at allocation
   (`CHECK_ALLOC_AND_POSSIBLY_REGISTER_FOR_FINALIZATION`, clean
   `gc.cpp:50652`) would be inherited unless proven inert. No asset
   proves unlocked/unregistered state.
4. **Bookkeeping/card/mark invariants.** Reissue must update
   generation counters exactly once (end-seg allocated, free-list /
   free-obj space, `dd_new_allocation`), clear or create the right
   free-list entry, and leave mark-array bits, brick entries, and
   card bits consistent — stale cards could later scan the new
   object's bytes as old pointers; stale marks could resurrect it.
   Today the patch does the opposite of reuse: it *excludes* the
   segment from ordinary allocation (patched `:17897-17903`,
   `:18157-18162`) and sweep destroys the header as a free object
   (`thread_gap`), so by the time GC has proven unreachability the
   header is already gone.
5. **Generality bounds.** Any proof would at best hold for pointer-free
   exact-length `int[]` in this envelope; typed/generic/header-variant
   reuse multiplies the state that must be preserved. No such bound
   is implemented.

Could unchanged CLR + a standalone-GC patch supply this *in
principle*? A new collector-internal recycle at sweep time (inside
STW, at the moment the object is proven unmarked, with full
bookkeeping/card/mark cleanup) is conceivable for `int[]`-only — but
that is new collector code with its own proof obligations, it
recycles *storage* (header reformatted), and it is not present in
`collector.patch`. As it stands: **Blocked; NO-GO for live reuse**
and for any further region work that depends on it, until a reuse
transition with a runtime alias-freedom proof (not caller discipline,
not compiler trust) exists inside the STW boundary.

## S3 evaluation — deferred reclamation (Unverified)

- **Logical return ≠ physical recovery.** Returning an array to a
  pool (Step-1 `ReturnLease`) changes no GC state. Physical recovery
  of the region segment's bytes occurs only when a collection
  *condemns POH* — i.e. a completed max-generation (Gen2) collection
  whose sweep (`gc.cpp:34276`) processes the segment — at which point
  the unmarked object becomes a free object and the segment is
  trimmed or deleted. That completed sweep is the supported
  GC-safe boundary: before it, unreachability is unproven; at/after
  it, the object is provably unreachable from roots/handles at the
  suspension point. The probes observe exactly this boundary
  (`COLLECTIBLE … weak_alive_after_drop=False` only after dropped-root
  Gen2 collections).
- **Timing remains unverified/unbounded.** Nothing schedules that
  Gen2; Gen0/Gen1 collections never sweep POH, and a background GC's
  UOH sweep likewise only occurs on its own condemnation cycle. No
  latency bound is established or claimed.
- **Segment reuse remains unverified.** Freed space inside a flagged
  segment is excluded from ordinary POH allocation by the patch, so
  recovery is segment-level (trim/delete/recreate, with flags reset
  by `init_heap_segment`, clean `gc.cpp:12457`), not object-level
  reissue. Reuse rates, segment churn, and the free-counter drift
  window (§Bookkeeping) were not measured.
- No implementation is required or proposed here. S3 is a coherent
  *fallback semantics* (logical return now, physical recovery at the
  next Gen2 sweep) but relying on its timing or on prompt segment
  reuse would be Unverified.

## Go / no-go for further region work

**NO-GO** for live header-preserving reuse and for any design that
needs it (including treating pool return or compiler noescape as a
runtime alias proof). The routing/roots/scan/stationarity behaviour
of the flagged segment is established inside the envelope, so
further *classification* research is not contradicted — but clearing
the gate requires, at minimum: a GC-internal reuse transition at a
proven-unreachable boundary, an alias/pin-freedom proof produced by
the collector (not by caller/compiler trust), header/syncblock
hygiene, and bookkeeping/card/mark maintenance, each probed under
concurrency and background-GC envelopes that are currently
Unverified. #110's scoped NO-GO is carried forward unchanged.

## Probe methodology (including draft failures)

Final probe: §README. Two draft defects were found and fixed during
this attempt, preserved as evidence (`draft1/`, `draft2/` in the
attempt dir) rather than hidden:

- Draft 1 kept `TryGetTarget(out var original)` and the holder in the
  caller frame; after dropping the static root the array (and holder)
  still appeared alive — a caller-frame strong local can extend JIT
  root liveness across the dropped-root collections.
- Draft 2 isolated the survival check but still created the holder in
  the caller frame (`s_holder = new Holder()`); holder and array
  remained spuriously alive (`holder_weak_alive_after_drop=True`
  diagnostic), while `a-array` passed — the holder temp was the
  remaining frame root.
- Final probe isolates holder creation, allocation, verification,
  drop, and collectibility checks into separate `NoInlining` frames
  that never hold the strong holder/array in a frame that survives
  into the dropped-root collections. All five variants then pass
  ×2 exit 0. The lesson is recorded as methodology, not as a
  collector finding: collectibility probes must not let the deciding
  frame hold strong temporaries.

## Measured vs hypotheses

Measured (final probe, 10 processes): placement address/phase
protocol; rooted survival + identity + all-element contents for
holder/`object[]`/promoted-holder roots; interior-ref read/write
across Gen2, including interior-only rooting (`b2`); collectibility
after root drop for holder/`object[]`/card variants; Gen0-count rose
in variant c's ephemeral step. Not measured: any timing/throughput/
pause/retention quantity (none is claimed), card-flag effects,
bookkeeping counters, background GC, concurrency, segment reuse.

Hypotheses resolved by source+probe: segment is collection-traced
(not allocation-exempt); POH stationarity holds under compacting
Gen2; interior refs root POH objects. Hypotheses refuted for the
current assets: that logical return/drop alone establishes reuse
safety (only a completed Gen2 sweep does, after header destruction);
that a full-Gen2 card probe can isolate card marking (it cannot);
that `bookkeeping_sizes` is maintained by this collector (the symbol
does not exist in the non-regions build).

## Evidence map

- Probes: `probes/Program.cs` (sha256 `25fcbdad…`), `probes/Probe.csproj`;
  build/run: `README.md`.
- Attempt `n1` (`/.pdca/issue-132/step-2/rv1/attempts/n1/`):
  `run_probes.py`, `env.txt`, `build.log`, `runs.log`, `summary.json`,
  `placement.runtimeconfig.json`, `source-lines.txt` +
  `source_extract.py`, `a-holder-run{1,2}.log`, `a-array-run{1,2}.log`,
  `b-interior-run{1,2}.log`, `b2-interior-only-run{1,2}.log`,
  `c-card-run{1,2}.log`, `draft1/`, `draft2/`.
- Source: clean VMR `gc.cpp`/`gc.h`/`gcpriv.h`/`CMakeLists.txt` under
  `/tmp/opencode/issue132-stage2-vmr/src/runtime/src/coreclr/gc/`
  (read-only); `docs/kolt/experiments/issue-34-noescape-placement-inproc/collector.patch`;
  patched `gc.cpp` in the placement tree (read-only).
