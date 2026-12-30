# CLR representation of values

Current physical representation rules for primitives, strings and function values. These are implementation contracts, not permanent restrictions on Kolt's new type system. Review allocations and boxing against #46.

## Primitive and Number representation on the CLR

Status: current implementation record. Kotlin source types are preserved in frontend metadata;
`bir2cir` selects their CLR storage and operations.

### Primitive storage

The CLR stdlib declarations bind Kotlin primitives to their native CLR types through `@ClrTypeAlias`.
In runtime and application builds, that binding applies to bare values and generic arguments:

| Kotlin position | Physical CLR representation |
|---|---|
| `Int` parameter, result, field, or local | `System.Int32` |
| `Box<Int>` for an ordinary invariant `Box<T>` | `Box<System.Int32>` |
| exact native collection element `Int` | `System.Int32` in the selected CLR generic interface |
| `Int` stored in `Any` or `Number` | native boxed `System.Int32` |
| direct `Int?` value slot | `System.Nullable<System.Int32>` |

Runtime and application builds do not emit wrapper classes such as `kotlin.Int` or `kotlin.Short`.
A generic argument does not by itself introduce a Kotlin wrapper or require boxing; CLR generics can
store native value types directly. Boxing is selected when a value actually crosses an object slot.

Other representation rules still apply around these primitives. Ordinary slots for declaration-variant
collection aliases such as `List<Int>` use `object`, while exact native declaration signatures retain
their CLR interface types. Nullable generic storage is also positional: an open `T?` uses `object`,
and a possibly-value nullable argument such as `Box<Int?>` uses an erased argument with its source
type retained in metadata. These are storage rules owned by `bir2cir`, not Kotlin source-type changes.
See [kotlin-clr-semantics.md](../../legacy/kotlin-clr-semantics.md) §§2, 5c, and 9c-bis.

### Number is a Kotlin classifier over native values

The CLR numeric value types cannot inherit a common Kotlin class. Ordinary `Number` and `Number?`
slots therefore use `System.Object`, including nested generic arguments. Numeric values retain their
native CLR boxes; passing an `Int` through `Number` does not create another wrapper object.

`Number` membership is determined from Kotlin semantics: the six signed numeric primitive types and
authored Number subclasses qualify. Boolean, Char, unsigned values, strings, and arbitrary
`IConvertible` objects do not acquire Number identity. Direct and reified checks use the same rule.

An authored `class N : Number()` has physical base `System.Object`. Compiler-owned nominal conversion
slots preserve its `toByte`/`toShort`/`toInt`/`toLong`/`toFloat`/`toDouble` overrides, including inherited
implementations, generic bounds, and calls across a DLL boundary. Native numeric boxes use their
corresponding conversions. Source-aware lookup preserves Kotlin overload selection before CLR erasure.
The physically impossible Number-class constraint is omitted from CLR generic constraints while the
original Kotlin bound is preserved in metadata. No public runtime `kotlin.Number` class is emitted.

`Number::class` and `T::class` describe physical CLR types; classifier-sensitive `is`/`as` operations
carry separate Kotlin facts. Array storage follows the array representation contract: for example,
`Array<Number>` uses `object[]`, while an `Array<out Number>` view can retain a native numeric array
through `System.Array`. The detailed classifier and array rules are in
[kotlin-clr-semantics.md §5-number](../../legacy/kotlin-clr-semantics.md#5-number-number-values-keep-native-clr-boxing-authored-subclasses-use-nominal-slots).

### Artifact and layer ownership

- `koltc` records Kotlin identities, types, bounds, and operations in BIR. It does not select CLR
  wrappers, boxing, or native collection signatures.
- The metadata stdlib build retains the pure Kotlin declaration surface and its binding annotations.
  Runtime and application builds apply the bindings in `bir2cir`.
- `bir2cir` owns type substitution, object-slot conversions, Number dispatch, classifier witnesses,
  and preservation of the original declaration facts in metadata.
- `ilemit` emits the resolved CIR signatures and conversions one-to-one.
- `dll2klib` restores source types and bounds from trusted metadata when a user library is consumed
  as Kotlin. Reference-body stripping must preserve these facts and the declaration constraints.

### Implementation and coverage

`toolchain/bir2cir/Lowering/Values/BirTypeLowering/BirTypeLowering.cs` applies primitive aliases in both value and generic positions.
Number's trusted stdlib binding and nominal conversion contract are declared in
`libraries/stdlib/clr/builtins/Number.kt`.

Permanent coverage includes `tests/basic/fixtures/NumberTests.kt`,
`tests/interop/consumer/fixtures/NumberNativeTests.kt`, `tests/roundtrip/consumer/NumberTests.kt`,
and `tests/roundtrip/bidirectional/consumer/NumberTests.cs`. These cover Kotlin behavior, exact native
signatures, authored subclasses, and source restoration across separately compiled assemblies.

---

## CharSequence representation on the CLR

Status: current implementation record. The application string representation and the polymorphic
interface representation coexist at explicit boundaries owned by `bir2cir`.

### Application string slots

For application declarations in an emission unit without a user `CharSequence` implementation,
`CharSeqStringLowering` maps eligible CharSequence parameter, return, local, and field slots to
`System.String`. Nullable slots retain null. Member reads use string length, indexed character
access, and substring operations.

A non-string value entering one of these slots is converted through `.toString()`. This gives a
snapshot: later changes to a StringBuilder are not visible through the CharSequence value. A string
passes directly. Kotlin source types remain CharSequence; this is a physical representation choice.

An array slot is not a scalar string slot. Passing or returning an array between slots with
the same physical representation preserves its identity, including for nullable and jagged
arrays. A fresh vector stores its elements using the selected component type; snapshot conversion
applies to a scalar entering string storage, never to the enclosing array. This does not make
a foreign interface array interchangeable with a local `string[]`: neither CLR array can be
retyped as the other while preserving its identity.

The pass handles the local declaration/call boundary. External stdlib extension signatures and
higher-order delegate contracts can still require the synthetic interface, so collapsing every
CharSequence occurrence to string would be incorrect.

For a non-overridable suspend function with a collapsed scalar result, the CLR entry returns
`Task<string>`. A return value saved across a suspending `finally` uses the same string storage.
An overridable `suspend fun read(): CharSequence?` instead retains the interface as the CLR
`Task<T>` argument: a derived implementation in another assembly can return a real sequence,
and CLR tasks are invariant. The erased Kotlin continuation can carry the original string or
sequence. The Task bridge converts a string to the interface view on completion (immediate or
resumed), passes through a real implementation, and preserves null. That conversion does not
change a string returned to a Kotlin caller into a different object merely to satisfy the CLR Task.

### Polymorphic interface slots

A user `class S : CharSequence` implements the synthetic `kolt$CharSequence` interface.
`System.String` is sealed, so that implementation cannot inherit string. If an emission unit declares
such an implementation, its CharSequence declarations remain polymorphic throughout the unit;
`CharSeqStringLowering` is skipped. Reading length or characters therefore dispatches to the user's
implementation rather than to a snapshot of its default `toString()`.

The stdlib's CharSequence extension signatures also retain the synthetic interface. The
`StringCharSequenceBridge` pass adapts String/StringBuilder values at these interface boundaries.
StringBuilder inputs are snapshotted, preserving the same immutable-snapshot rule as string slots.
Lambda targets whose CharSequence parameters are fixed by a higher-order delegate contract retain
that contract; their parameters cannot be changed independently of the caller.

The synthetic `kolt$StringCharSequence` adapter and shared synthetic interface declarations remain
necessary for these paths. The presence of an adapter does not imply a live StringBuilder view.

### Layer ownership

A Kotlin `T : CharSequence` upper bound is retained for Kotlin consumers in
metadata. It is not a CLR interface constraint on the executable generic
declaration: native strings do not implement that interface. A C# caller thus
sees a weaker constraint. A value transported as `T` keeps its identity; a
scalar interface slot obtains a view only when the value is used there.
Other CLR constraints on the same type parameter are retained.

`koltc` projects Kotlin CharSequence identities and operations into BIR. In `bir2cir`,
`TypedCharSequenceIdentity` establishes the synthetic identity before
`TypedModuleInventory` detects user implementers. `CharSeqStringLowering` selects eligible string slots, and
`StringCharSequenceBridge` closes the interface boundaries. `ilemit` emits the resulting CIR.

The driver coordinates the passes in `toolchain/bir2cir/Program.cs`. A stdlib signature change would
need corresponding cross-assembly call coercions; the current ABI must not be described as if all
stdlib CharSequence extensions already accepted string directly.

### Coverage and related contracts

`tests/basic/fixtures/StringsTests.kt` covers string operations and user CharSequence behavior.
`tests/roundtrip/producer/CharSequenceSupertypes.kt`,
`tests/roundtrip/consumer/fixtures/CharSequenceSupertypeTests.kt`, and the corresponding metadata
inspector cover restoration of source supertypes through a separately compiled assembly.

See [kotlin-clr-semantics.md §5b](../../legacy/kotlin-clr-semantics.md#5b-charsequence-is-string-on-the-clr--an-immutable-snapshot-not-a-live-view)
for the user-visible deviation and [architecture.md](../architecture.md) for layer ownership.

---

## Function-value representation

Status: current implementation record. Ordinary Kotlin function values use identity-preserving
carriers; native CLR delegates are projected as nominal SAM types.

### Ordinary Kotlin function values

A non-suspend function value uses one delegate carrier per arity. Boxable parameter and result slots
use `object`, including a Unit result, whose value is the Kotlin Unit singleton. Conversion happens
at invocation and typed consumption. Assignments, parameter/result variance, nullable storage,
generic containers, and `Any` views retain the same function object.

For example, these functions return the original object without allocating a new delegate:

```kotlin
fun <T> narrow(f: (Any?) -> Any?): (T) -> Any? = f
fun <T, R> widen(f: (T) -> R): (T) -> Any? = f
```

The common carrier avoids relying on CLR delegate variance between value-type instantiations.
Kotlin function identity, equality, and hash behavior remain consistent across ordinary value flow
and DLL boundaries. Nullable functions preserve null. Byref-like callback slots that cannot be boxed
retain their exact physical types.

Arities 0–16 use BCL `Func` carriers. Arities 17–22 use the stdlib's canonical `KFunc` family;
its accompanying `KAction` definitions remain part of the compiler-owned wide-delegate surface.
An extension or context receiver counts toward the arity. Non-suspend arities above 22 are currently
refused by `bir2cir`; suspend function values use object state-machine carriers and have no delegate
arity limit. See [kotlin-clr-semantics.md §8e-bis](../../legacy/kotlin-clr-semantics.md#8e-bis-ordinary-kotlin-function-values-use-identity-preserving-delegate-carriers).

### Native CLR delegate boundary

Every imported CLR delegate, including `System.Func` and `System.Action`, is a nominal Kotlin
callable SAM type. Imported declarations and overrides keep that exact identity. For example,
a native `Func<int,int>` parameter is projected as `System.Func2<Int, Int>`, and a Kotlin override
names that nominal type. Distinct delegate types remain distinct overload parameter types even
when their `Invoke` signatures match.

Lambda literals and stored Kotlin function values can cross this boundary through SAM conversion.
The native delegate uses its declared parameter and result types; a native conversion does not make
it the same source type as an ordinary Kotlin function value. When nominal overloads are ambiguous,
an explicit SAM constructor selects the delegate type.

A literal bound directly to a native callback keeps its exact signature, including Span parameters
and byref-like results. Stored ordinary function operands enter their carrier representation before
SAM adaptation. Erasing native Span slots to `object` would require illegal boxing and is not valid.
See [kotlin-clr-semantics.md §8e](../../legacy/kotlin-clr-semantics.md#8e-a-net-delegate-is-a-nominal-kotlin-fun-interface).

### Metadata and layer ownership

`koltc` preserves source function types. `bir2cir` selects carriers and adapters and records the original
function-containing declaration slots in `KotlinSlotMetadata` before changing their representation.
`ilemit` emits concrete CIR only. `dll2klib` restores the source signatures from the metadata, including
nested/nullable functions, receiver/context functions, and generic containers. Inline and default
payloads retain the same source facts.

Common library sources require no special cases for individual functions or libraries.
`FunctionValueRepresentation` and `BirTypeLowering` own ordinary storage; native delegate projection
and resolution preserve the exact CLR declaration separately.

### Verification coverage

- `tests/basic/fixtures/FunctionVarianceTests.kt` covers ordinary value flow, invocation, identity,
  equality, and hash behavior.
- `tests/roundtrip/producer/FunctionVariance.kt` and `tests/roundtrip/consumer/FunctionVarianceTests.kt`
  cover source signatures, identity, and inline/default behavior across a DLL boundary.
- `tests/interop/consumer/fixtures/NominalFunctionDelegateTests.kt` and
  `tests/interop/consumer/fixtures/StoredDelegateConversionTests.kt` cover native SAMs and conversions.
- `tests/interop/consumer/fixtures/UnitDelegateAdapterTests.kt` covers exact callback signatures,
  generic frames, captured functions, and Span callbacks.

The ILVerify harness classifies the specific Span-return `ReturnPtrToStack` findings reproduced by
C# controls as `SPAN-VERIFIER-LIMIT`, and retains their runtime tests. Other diagnostics and incomplete
verifier runs still fail. Current validation outcomes belong to gate output and CI; this design record
does not preserve point-in-time review results or an implementation checklist.
