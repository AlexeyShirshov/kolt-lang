PRIMARY ACTUAL-RUN INDEPENDENCE ATTESTATION — step 25 accepted on recheck (N=25/r=1/n=1/3, incl. evidence round), live host DB re-read this session (`~/.local/share/opencode/opencode.db`, session_message type='assistant', read-only):

- Executor ses_d477e6318ffegcJ4HxBXmAsPqQ ("Compile and run real Kolt source", dir /home/alex/sources/kolt-lang-worktrees/issue-104-105): 76 assistant records, ALL agent=pdca-executor providerID=opencode-go modelID=muse-ember-1.1 variant=max; 0 errors.
- CHECK ses_d477a064dffedrK3qbAR6ODGyK ("Verify source-dependent native execution"): 12 assistant records (initial check + evidence recheck), ALL agent=pdca-check providerID=openai modelID=gpt-6.2-sol variant=high; 0 errors.
- No alternate model/variant or failover records in either session.

Conclusion: DO and CHECK producers for the accepted step-25 candidate (incl. evidence round) used different models on actual runs — independence satisfied on actuals. Scope preserved: accepted = synchronous slice only (real .kolt integer function compiled to LLVM IR and executed natively; same-paths control: body-only edit changed IR and native result 19 → 51 for (7,5); five unsupported constructs rejected with diagnostics, no artifact); Task/await, CLR interop and cross-thread resumption remain open (later steps).
