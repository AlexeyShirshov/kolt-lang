PRIMARY ACTUAL-RUN INDEPENDENCE ATTESTATION — step 45 accepted (N=45/r=1/n=1/3), live host DB re-read this session (`~/.local/share/opencode/opencode.db`, session_message type='assistant', read-only):

- Executor ses_d460e5d8cffelGdlR1wV4Tp6fq ("Measure batch crossover GC modes", dir /home/alex/sources/kolt-lang-worktrees/issue-104-105): 83 assistant records, ALL agent=pdca-executor providerID=opencode-go modelID=muse-ember-1.1 variant=max; 0 errors.
- CHECK ses_d46034f82ffe83QMOURp78lfFm ("Verify batch crossover modes"): 14 assistant records, ALL agent=pdca-check providerID=openai modelID=gpt-6.2-sol variant=high; 0 errors.
- No alternate model/variant or failover records in either session.

Conclusion: DO and CHECK producers for the accepted step-45 candidate used different models on actual runs — independence satisfied on actuals. Scope preserved: accepted = batch-crossover measurement with negative result preserved (distinguishable positive Δ only at control batch0 in both modes — +6.197 ns/batch without forced GC, +8.010 with forced GC; all non-zero batch sizes inconclusive; crossover NOT established in either mode and NOT interpolated); full 105-S2 and #105 remain open (later steps).
