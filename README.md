# Kolt

**Written by agents. Read by humans. Verified by the compiler.**

Kolt is an experimental, Kotlin-derived programming language for .NET. It aims to make ownership, resource lifetime and allocation costs statically checkable while keeping code readable.

Our goal is performance comparable to Rust and C++, with evidence from equivalent workloads rather than promises. Avoiding unnecessary allocations comes first; deterministic resource management and a possible GC-free execution profile are separate design goals.

## Language specification

[Kolt language extensions](docs/language/index.md) · [Расширения языка Kolt](docs/language/ru/index.md) (working draft)

## Get started

[Install Kolt and run your first program](docs/getting-started/01-installation.md).

The first release, [0.1.0](https://github.com/AlexeyShirshov/kolt-lang/releases/tag/v0.1.0), published the inherited Kotlin-to-.NET compiler and its five NuGet packages. Its build toolchain requires Java and .NET; the compiled application runs on .NET. See [releases](https://github.com/AlexeyShirshov/kolt-lang/releases) for published versions.

## Documentation

- [Getting started](docs/getting-started/01-installation.md) — install and run.
- [Guide](docs/guide/index.md) — start with the [ownership and linear types course](docs/guide/ownership/index.md) ([по-русски](docs/ru/guide/ownership/index.md)).
- [Language and SDK reference](docs/reference/index.md) — supported features, .NET interop and SDK options.
- [Compiler internals](docs/engine/index.md) — architecture, intermediate representations and metadata.
- [Kolt design](docs/specs/language/README.md) — design principles, draft language rules, and decisions.
- [DotKt and Kotlin/CLR documentation](docs/specs/legacy/README.md) — original DotKt docs and references for the inherited compiler.
- [Project and contributing](docs/project/index.md) — goals, roadmap, build and development workflow.

[Documentation home](docs/README.md)

## Project status

The 0.2.0 foundation work focuses on runtime performance and a JVM-independent frontend. The ownership experiments are research, not a production linear-type or memory-safety guarantee. Full ownership, borrowing, resource/effect checks and a GC-free profile are planned work. Follow the [roadmap](docs/kolt/roadmap.md), [issues](https://github.com/AlexeyShirshov/kolt-lang/issues) and [milestones](https://github.com/AlexeyShirshov/kolt-lang/milestones).

## Develop from source

See the [build guide](docs/kolt/baseline-build.md) and [contributor instructions](AGENTS.md). For this checkout, the project SDK example uses `Sdk="Kolt.Sdk/0.2.0"`. Before the corresponding version is published, build matching packages with `make pack` and use the [local-feed SDK guide](docs/user/getting-started.md), not a mixture of released and development artifacts.

## License

Kolt is built on [DotKt](https://github.com/tmyt/dotkt) ([original README](docs/specs/legacy/dotkt-readme.md)), forked from [upstream baseline 8789727](https://github.com/tmyt/dotkt/commit/8789727b89241c08a08bbf16b073495f686dcb1c). [Apache-2.0 license](LICENSE) and [third-party notices](THIRD-PARTY-NOTICES.md).
