# Compiler build and standard-library artifacts

Current compiler contracts. The legacy frontend and standard-library bootstrap still use Kotlin/JVM; the shared backend and artifact boundaries remain in force.

## Compiler build modes

This document defines the modes that change compiler output. Layer ownership is
defined in [architecture.md](../architecture.md).

### Reference projection

`dll2klib` has one semantic mode: it reads an MSBuild-resolved CLR reference
assembly and emits one metadata-only KLIB. The KLIB contains declarations and
Kotlin-facing metadata, never implementation bodies. Every projected reference
is loaded by `koltc` through the ordinary KLIB classpath.

### Frontend

`koltc` always projects Kotlin semantics to the same BIR vocabulary. It has three
frontend build paths:

| Invocation | Frontend inputs | Output |
| --- | --- | --- |
| application or library | source, stdlib frontend KLIB, reference KLIBs | BIR |
| stdlib implementation | common and CLR stdlib source | BIR |
| `KOLT_BUILD_KLIB=1` | common and CLR stdlib source | stdlib frontend KLIB |

The last path is an artifact-production path, not a CLR representation mode.
`koltc` does not choose CLR owners, member names, call shapes, primitive
representations, or standard-library bindings.

### BIR to CIR

`bir2cir` owns the three physical build modes:

| Property | metadata (`--build-stdlib=metadata`) | runtime (`--build-stdlib=runtime`) | application/library (default) |
| --- | --- | --- | --- |
| Artifact | `Kolt.Private.Stdlib.dll` | `Kolt.Stdlib.dll` | user assembly |
| Bodies | replaced with metadata-only throw stubs | retained | retained |
| Kotlin-to-CLR substitution | disabled for the reference surface | enabled | enabled |
| Round-trip metadata | emitted | stripped | emitted |
| Inline BIR carriers | emitted where required | not required by consumers | emitted where required |
| Alias-only declarations | retained | omitted after substitution | omitted after substitution |

All three modes consume the same BIR shape. Mode-specific physical decisions
are made only in `bir2cir`; `ilemit` receives already-resolved CIR.

#### Binding metadata

`@ClrTypeAlias`, `@ClrIntrinsic`, and related annotations are declaration facts
in the stdlib reference assembly. `bir2cir` consumes them while resolving
Kotlin identities to CLR types and members. They are not runtime dispatch
mechanisms and must not reach `ilemit` as unresolved binding instructions.

##### Development wrapper references

`scripts/kolt.sh --no-stdlib` disables automatic backend stdlib DLL references;
it is a manual-reference mode, not another representation mode or a promise of
dependency-free compilation. The frontend still uses the stdlib frontend KLIB.
Even `fun answer(): Int = 42` needs binding metadata to map `kotlin.Int` to
`System.Int32`; the frontend KLIB alone does not supply that backend mapping.
This compile-time requirement does not imply a runtime stdlib assembly reference
in the resulting primitive-only DLL.

After `make toolchain stdlib`, the same authoritative bindings can be supplied
explicitly from the repository root, using both twins from one coherent build:

```sh
bash scripts/kolt.sh --no-stdlib \
  --ref build/clr-stdlib/dll/Kolt.Private.Stdlib.dll \
  --ref build/clr-stdlib-rt/dll/Kolt.Stdlib.dll \
  -o Bare -d build/bare-example path/to/Bare.kt
```

Use the default automatic references for ordinary programs. Manual references
must provide the binding metadata and implementation declarations the program
needs; the compiler does not invent replacements from Kotlin names. Suspend
lowering requires continuation ABI facts only when it uses them, not merely
because a non-suspending module enters the pipeline.

#### Round-trip metadata

User libraries retain the metadata needed to recover their Kotlin declaration
surface when their CLR reference assembly is projected to a KLIB. This includes
Kotlin function modifiers, file-facade ownership, inline payloads, nullability,
and other declaration facts that cannot be derived from a lowered CLR signature
alone.

Reference assembly body stripping changes statements only. It must preserve
declaration signatures, generic constraints, nullability, and Kotlin metadata.

#### By-reference parameters

Normal CLR `ref`/`out` interop is represented in the reference KLIB as
`ClrRef<T>` and called with `byref(value)`. A parameter's `@ClrRefArgument` is a
separate stdlib-binding escape hatch used when an intrinsic Kotlin signature
cannot expose `ClrRef<T>` directly. `bir2cir` consumes both forms and selects
the CLR managed-pointer representation.

A user-defined non-suspend Kotlin function may likewise declare a `ClrRef<T>`
parameter. koltc carries it as the BIR managed-reference vocabulary and lowers
`.value` to explicit managed-reference load/store nodes; bir2cir resolves the
referent representation, and ilemit emits the resulting `T&` signature and
operations one-to-one. Managed-reference storage and capture remain invalid.

### CIL emission

`ilemit` has no semantic build mode. It emits the CIR it receives one-to-one,
including already-constructed attributes and resolved member references. It
does not redo overload resolution, infer standard-library ABI, or reconstruct
Kotlin semantics.

---

## Compiling the CLR standard library

Status: current maintainer guide. Historical implementation roadmaps for the stdlib are preserved in Git history.

### Artifacts

The same Kotlin sources under `libraries/stdlib/` produce three distinct artifacts:

| Artifact | Command | Purpose |
|---|---|---|
| Frontend KLIB | `./scripts/build-stdlib-klib.sh` | Kotlin declarations and metadata consumed by koltc |
| Reference assembly | `./scripts/build-stdlib-ref.sh --emit` | Pure Kotlin-facing metadata plus `@Clr*` bindings consumed by bir2cir |
| Runtime assembly | `./scripts/build-stdlib-rt.sh --emit` | Shipping CLR implementation |

The artifact split and layer ownership are defined in [architecture.md](../architecture.md).

### Binding model

CLR platform actuals use one of three forms:

1. A direct CLR correspondence uses `@ClrTypeAlias` or `@ClrIntrinsic` metadata.
2. A type with no CLR correspondence has a real Kotlin implementation.
3. A member without a one-to-one CLR operation has a real Kotlin body built from bound primitive members.

bir2cir reads binding metadata from `Kolt.Private.Stdlib.dll` and substitutes the application call or type. koltc does not recognize stdlib symbols, and ilemit does not interpret Kotlin bindings.

For floating-point math, `toRawBits` and `fromBits` bind to CLR bit reinterpretation.
Kotlin code uses those primitives for representable neighbors, ULP spacing and
sign copying at both widths. Functions such as `sin`, `log`, `sqrt` and `hypot`
retain their native numerical implementations; no portable transcendental library is required.

### `TODO()` bodies

A `TODO()` body is not by itself evidence of missing work. An `actual` declaration carrying `@ClrIntrinsic`, or enclosed by a bound type, can retain a throwing Kotlin body as metadata filler because application call sites are substituted before runtime.

Classify a declaration by reading its annotations and enclosing type:

- bound annotation plus filler body: implemented binding;
- real Kotlin body: implemented library code;
- declaration-only interface or abstract member: contract;
- unbound `TODO()` with no covering binding: genuine missing implementation.

Do not use raw `TODO` counts as a progress metric. Track real missing behavior in GitHub Issues and add a focused regression test.

### Cardinal rule

If a stdlib function needs different CLR behavior, fix its stdlib declaration, binding metadata, or real Kotlin body. Do not add symbol-specific recognition to koltc or ilemit.

### Verification

Run the three artifact builds for stdlib changes, then the focused NUnit fixtures and `make verify`. Collection, coroutine, metadata, or generic representation changes should also run their corresponding roundtrip or interop suites.
