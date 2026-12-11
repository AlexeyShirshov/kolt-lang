# Kolt roadmap

Status: preliminary planning. The issue tracker is the source of truth for current tasks and progress. These milestones are planned architectural checkpoints, not release promises or guaranteed dates. Revisit scope and dependencies after the architecture audit; split large milestones into smaller testable increments as needed.

| Milestone | Direction | Issues | Intended outcome |
|---|---|---|---|
| [0.1.0](https://github.com/AlexeyShirshov/kolt-lang/milestone/1) | Project Foundation | #1–#5 | Project identity, documented goals, reproducible baseline build/CI, audit, benchmark methodology and baseline |
| [0.2.0](https://github.com/AlexeyShirshov/kolt-lang/milestone/2) | Type System and Memory Model | #6–#8 | Defined value/reference semantics, candidate CLR layout and minimal lowering prototype |
| [0.3.0](https://github.com/AlexeyShirshov/kolt-lang/milestone/3) | Ownership and Move Semantics | #9–#11 | Ownership contracts, transfer checks and separate compilation |
| [0.4.0](https://github.com/AlexeyShirshov/kolt-lang/milestone/4) | Borrow Checker and Lifetime Analysis | #12–#14 | Checked aliasing, lifetime and escape contracts, including external call boundaries |
| [0.5.0](https://github.com/AlexeyShirshov/kolt-lang/milestone/5) | Static Resource Verification | #15–#17 | Resource obligations, error-path verification and representative adapters |
| [0.6.0](https://github.com/AlexeyShirshov/kolt-lang/milestone/6) | Allocation Control and Effect System | #18–#20 | Precise allocation contracts, transitive checks and agent diagnostics |
| [0.7.0](https://github.com/AlexeyShirshov/kolt-lang/milestone/7) | Deterministic Memory Management | #21–#23 | Checked native allocation/reclamation, cleanup lowering and allocator evaluation |
| [0.8.0](https://github.com/AlexeyShirshov/kolt-lang/milestone/8) | Ownership-aware Standard Library | #24–#26 | Strings/slices, buffers, vectors and maps with lifetime contracts |
| [0.9.0](https://github.com/AlexeyShirshov/kolt-lang/milestone/9) | Safe .NET Interoperability | #27–#29 | Defined managed boundaries, checked metadata and integration tests |
| [0.10.0](https://github.com/AlexeyShirshov/kolt-lang/milestone/10) | NativeAOT and Performance Optimization | #30–#32 | Validated AOT feasibility, measured optimizations and controlled comparisons |
| [0.11.0](https://github.com/AlexeyShirshov/kolt-lang/milestone/11) | GC-free Runtime Research | #33–#35 | Runtime dependency audit and feasibility assessment or constrained GC-free prototype |

## Development order

Begin by documenting decisions, reproducing the DotKt baseline, and auditing the existing compiler and runtime assumptions. The architecture audit precedes the ownership design. Specify the relevant type and lifetime semantics before implementing verification or lowering. Prototypes may be required earlier to validate feasibility; they must not be mistaken for complete language support.

For example, a small native-allocation feasibility experiment can inform the memory model even though deterministic reclamation is a later milestone. Likewise, early interoperability constraints and NativeAOT feasibility checks can prevent incompatible ABI choices. The later milestones represent complete deliverables for those areas, not a prohibition on research needed earlier.

## Completion criteria

Each milestone should have a bounded outcome, documented decisions and acceptance criteria, relevant positive and negative tests, and a reproducible successful build/CI appropriate to its changes. Performance milestones must have measured comparisons and explicit limitations. Research milestones may conclude that an approach is infeasible and document why; they do not guarantee that a full GC-free CLR can be delivered.

Do not begin implementation or release work solely because it appears here. Follow explicit project authorization and issue scope. No Kolt implementation or package release is implied by this roadmap.

See [all issues](https://github.com/AlexeyShirshov/kolt-lang/issues) and [milestones](https://github.com/AlexeyShirshov/kolt-lang/milestones).
