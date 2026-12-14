# Kolt roadmap

Status: preliminary planning. The issue tracker is the source of truth for current tasks and progress. These milestones are planned architectural checkpoints, not release promises or guaranteed dates. Revisit scope and dependencies after the architecture audit; split large milestones into smaller testable increments as needed.

| Milestone | Direction | Issues | Intended outcome |
|---|---|---|---|
| [0.1.0](https://github.com/AlexeyShirshov/kolt-lang/milestone/1) | Project Foundation (released) | #1–#5, #38, #43 | Project identity, documented goals, reproducible baseline build/CI, audit, benchmarks and repository layout |
| [0.2.0](https://github.com/AlexeyShirshov/kolt-lang/milestone/2) | Performance & .NET Compiler Foundation | #46, #48, #49, #51, #58–#62, #65 | Bounded JVM-free consumer compilation; Kolt-authored K2/FIR semantic core; existing performance gate |
| [0.3.0](https://github.com/AlexeyShirshov/kolt-lang/milestone/3) | JVM-free Self-Hosting | #80–#90 | Repeated self-compilation of real compiler and required stdlib on .NET; only required language features; Roslyn compiler benchmarks |
| [0.3.1](https://github.com/AlexeyShirshov/kolt-lang/milestone/13) | Runtime Performance Parity with C# | #91 | All five original workloads independently meet C# elapsed and allocation gates using self-hosted compiler |
| [0.4.0](https://github.com/AlexeyShirshov/kolt-lang/milestone/4) | Type System, Ownership & Borrow Checking | #6–#14 | Value/reference and linear/affine types, ownership, moves, checked aliasing, lifetime and escape contracts |
| [0.5.0](https://github.com/AlexeyShirshov/kolt-lang/milestone/5) | Static Resource Verification | #15–#17 | Resource obligations, error-path verification and representative adapters |
| [0.6.0](https://github.com/AlexeyShirshov/kolt-lang/milestone/6) | Allocation Control and Effect System | #18–#20 | Precise allocation contracts, transitive checks and agent diagnostics |
| [0.7.0](https://github.com/AlexeyShirshov/kolt-lang/milestone/7) | Deterministic Memory Management | #21–#23 | Checked native allocation/reclamation, cleanup lowering and allocator evaluation |
| [0.8.0](https://github.com/AlexeyShirshov/kolt-lang/milestone/8) | Ownership-aware Standard Library | #24–#26 | Strings/slices, buffers, vectors and maps with lifetime contracts |
| 0.8.1 (planned) | Full Kotlin Source Compatibility | #92 | Complete pinned K2 source/semantic and portable stdlib parity; unchanged .kt sources and upstream conformance tests; preserve additive Kolt extensions |
| [0.9.0](https://github.com/AlexeyShirshov/kolt-lang/milestone/9) | Safe .NET Interoperability | #27–#29 | Defined managed boundaries, checked metadata and integration tests |
| [0.10.0](https://github.com/AlexeyShirshov/kolt-lang/milestone/10) | NativeAOT and Performance Optimization | #30–#32 | Validated AOT feasibility, measured optimizations and controlled comparisons |
| [0.11.0](https://github.com/AlexeyShirshov/kolt-lang/milestone/11) | GC-free Runtime Research | #33–#35 | Runtime dependency audit and feasibility assessment or constrained GC-free prototype |

## Development order

[ADR 0002](adr/0002-dotnet-frontend.md) records the dated decisions: a Kolt-authored K2/FIR semantic core, direct CLR metadata, staged self-hosting, and Roslyn as compiler performance baseline. #61/#62 deliver a bounded JVM-free consumer path; #80–#90 establish repeated self-hosting using actual compiler/stdlib requirements, without requiring full Kotlin parity. #91 is the independent C# runtime parity checkpoint before #6–#14. Complete Kotlin source compatibility after 0.8.0 in #92, planned for 0.8.1. See the [frontend foundation contract](frontend-foundation.md) for the first executable subset; later dated ADR decisions supersede its historical architecture assumptions.

#46 remains a hard 0.2.0 release blocker: every original workload must independently meet C# median elapsed-time and managed-allocation parity (ratios no greater than 1.00), with equivalent outputs and controlled measurements. The frontend transition cannot relax this gate. Preserve the optimized backend and demonstrate no avoidable regression on the new shared subset.

Begin by documenting decisions, reproducing the DotKt baseline, and auditing the existing compiler and runtime assumptions. The architecture audit precedes the ownership design. Specify the relevant type and lifetime semantics before implementing verification or lowering. Prototypes may be required earlier to validate feasibility; they must not be mistaken for complete language support.

For example, a small native-allocation feasibility experiment can inform the memory model even though deterministic reclamation is a later milestone. Likewise, early interoperability constraints and NativeAOT feasibility checks can prevent incompatible ABI choices. The later milestones represent complete deliverables for those areas, not a prohibition on research needed earlier.

## Completion criteria

Each milestone should have a bounded outcome, documented decisions and acceptance criteria, relevant positive and negative tests, and a reproducible successful build/CI appropriate to its changes. Performance milestones must have measured comparisons and explicit limitations. Research milestones may conclude that an approach is infeasible and document why; they do not guarantee that a full GC-free CLR can be delivered.

Do not begin implementation or release work solely because it appears here. Follow explicit project authorization and issue scope. No Kolt implementation or package release is implied by this roadmap.

See [all issues](https://github.com/AlexeyShirshov/kolt-lang/issues) and [milestones](https://github.com/AlexeyShirshov/kolt-lang/milestones).
