# Project and contributing

[Documentation home](../README.md)

## Direction

[Vision](../kolt/vision.md) explains why Kolt exists. [Design principles](../kolt/design-principles.md) explain the proposed guarantees. [Roadmap](../kolt/roadmap.md) and [GitHub milestones](https://github.com/AlexeyShirshov/kolt-lang/milestones) show the planned work. [Architecture decisions](../kolt/adr/README.md) distinguish accepted choices from open questions.

## Work on the repository

- [Build and CI](../kolt/baseline-build.md) — toolchain prerequisites, commands and test lanes.
- [Source layout](../kolt/project-layout.md) — location of compiler and library sources.
- [Repository instructions](../../AGENTS.md) and [contributor workflow](../agent-workflow.md) — task branches, tests and reviews.
- [Release process](../kolt/release-process.md) — milestone releases and owner approval.
- [Compiler internals](../internals/README.md) — implementation contracts and detailed technical references.
- [Issues](https://github.com/AlexeyShirshov/kolt-lang/issues) — source of truth for remaining work.

## Documentation conventions

Start from the reader's task. Keep one authoritative explanation per topic, link rather than repeat long specifications, and include small realistic examples. A tutorial should say what the reader will understand, use familiar language, then introduce the formal term. Distinguish supported features, design decisions and experiments. Keep English and Russian course lessons aligned. Use [release notes](https://github.com/AlexeyShirshov/kolt-lang/releases) for published status; do not infer it from a version bump.

Preserve load-bearing schema/specification paths until a checked migration updates every consumer. Do not create an uncurated archive or duplicate obsolete design documents; Git retains their history.

Kolt builds on DotKt. See the [original upstream README](../../README.dotkt.md) for provenance and historical context.
