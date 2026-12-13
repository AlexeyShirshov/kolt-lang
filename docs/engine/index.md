# Compiler engine

Kolt targets .NET. Its inherited compiler translates Kotlin IR to BIR, resolves physical CLR representations in bir2cir, and emits CIL from CIR in ilemit.

```text
Source → Frontend → BIR → bir2cir → CIR → ilemit → .NET assembly
```

The frontend owns language meaning. The backend owns physical representation and lowering. The emitter translates the lowered program into CIL without reinterpreting source semantics.

The next frontend targets the same backend and exact CLR metadata. Its design is recorded in [ADR 0002](https://github.com/AlexeyShirshov/kolt-lang/blob/main/docs/kolt/adr/0002-dotnet-frontend.md); the self-hosting experiment [#65](https://github.com/AlexeyShirshov/kolt-lang/issues/65) evaluates its implementation language.

For contributors: [architecture](https://github.com/AlexeyShirshov/kolt-lang/blob/main/docs/architecture.md), [technical specifications](https://github.com/AlexeyShirshov/kolt-lang/blob/main/docs/specs/README.md), [frontend foundation](https://github.com/AlexeyShirshov/kolt-lang/blob/main/docs/kolt/frontend-foundation.md), [baseline performance](https://github.com/AlexeyShirshov/kolt-lang/blob/main/docs/kolt/benchmarks-baseline.md). Detailed contracts remain outside the public tutorial navigation.
