# Kolt

**Written by agents. Read by humans. Verified by the compiler.**

Kolt is an experimental, Kotlin-derived programming language for .NET. Its goal is to deliver readable, high-performance code with statically verified memory ownership and resource management, fewer unnecessary allocations, and minimal garbage collection overhead.

Kolt is built on [DotKt](https://github.com/tmyt/dotkt), a Kotlin-to-CIL compiler. It is a new language direction, not merely a Kotlin port or a new name for DotKt.

## Why Kolt?

AI coding agents change the cost of writing and maintaining systems code. A language can ask more of the author while preserving clarity for the human reviewer. The compiler, not the agent, must establish the safety guarantees.

Kolt aims to combine:

- **Human-readable code** — familiar Kotlin-derived syntax, concise intent, and clear ownership boundaries.
- **Static memory and resource safety** — ownership, borrowing, lifetime and resource-obligation checks in the safe subset.
- **Predictable allocation behavior** — eliminate unnecessary allocations and copies, make costly operations visible, and support statically checked allocation constraints.
- **Native-class performance** — target performance comparable to Rust and C++ on equivalent workloads, with reproducible measurements rather than promises.
- **.NET execution** — reuse the Kolt compiler pipeline and the CLR; investigate NativeAOT and carefully controlled .NET interoperability.

Deterministic memory management is a means to these goals, not an end in itself. Reducing managed allocations and GC overhead is valuable even while a CLR process still has a collector. A genuinely GC-free execution profile is a separate long-term research objective.

## Project status

**Pre-implementation / design phase (0.1.0).** This repository currently inherits the DotKt implementation. Kolt-specific ownership, borrow checking, resource verification, allocation contracts and GC-free execution are **not implemented**. No performance parity or memory-safety guarantee beyond the inherited behavior is claimed.

The upstream baseline is [`tmyt/dotkt@8789727b89241c08a08bbf16b073495f686dcb1c`](https://github.com/tmyt/dotkt/commit/8789727b89241c08a08bbf16b073495f686dcb1c).

## Documentation

| Document | Purpose |
|---|---|
| [Vision](docs/kolt/vision.md) | Motivation, goals, non-goals and success criteria |
| [Design principles](docs/kolt/design-principles.md) | Safety, readability, allocation control and compiler responsibilities |
| [Roadmap](docs/kolt/roadmap.md) | Planned milestones and deliverables |
| [Architecture decisions](docs/kolt/adr/README.md) | Accepted decisions, proposals and open questions |
| [Baseline build and CI](docs/kolt/baseline-build.md) | Pinned toolchain, build/test commands, CI lanes and the disabled-release guard |
| [Naming and compatibility](docs/kolt/naming.md) | Kolt public names, the `.kolt` extension, retained upstream names and publication separation |
| [Architecture audit](docs/kolt/architecture-audit.md) | Where ownership/allocation guarantees can live in the inherited pipeline, candidate approaches and proof-of-concept plan |
| [Baseline benchmarks](docs/kolt/benchmarks-baseline.md) | Recorded Kolt/C#/Rust/C++ baseline measurements, environment and limitations |
| [Release process](docs/kolt/release-process.md) | One milestone = one release branch; owner-merged release PR, automated tag, GitHub release and milestone closure |
| [Inherited DotKt README](README.dotkt.md) | Original upstream overview and build instructions |
| [Compiler documentation](docs/README.md) | Existing architecture, semantics and implementation contracts |

Follow development in [GitHub Issues](https://github.com/AlexeyShirshov/kolt-lang/issues) and [Milestones](https://github.com/AlexeyShirshov/kolt-lang/milestones).

## Current toolchain

The inherited compiler lowers Kotlin IR through BIR and CIR to CIL, targeting .NET rather than the JVM. Its compiler frontend may still require a JDK; compiled applications run on .NET.

For the current upstream build and validation commands, see the [inherited DotKt README](README.dotkt.md). The SDK project example uses `Sdk="Kolt.Sdk/0.1.0"` — this repository's own renamed package identity (#1), retained for the existing packaging version check. The packages are not published to any public feed yet: build them from source with `make pack` (local feed in `build/nuget-feed`), and release publishing stays disabled (#3).

## License and attribution

Kolt is a fork of [DotKt](https://github.com/tmyt/dotkt), licensed under [Apache-2.0](LICENSE). Upstream history, copyright and [third-party notices](THIRD-PARTY-NOTICES.md) are preserved.
