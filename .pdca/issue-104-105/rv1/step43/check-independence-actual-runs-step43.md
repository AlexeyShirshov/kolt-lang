PRIMARY ACTUAL-RUN INDEPENDENCE ATTESTATION — step 43 accepted (N=43/r=1/n=1/3), live host DB re-read this session (`~/.local/share/opencode/opencode.db`, session_message type='assistant', read-only):

- Executor ses_d462f9d77ffeoZ7pZMCW7OhLrW ("Measure callback entry delay", dir /home/alex/sources/kolt-lang-worktrees/issue-104-105): 116 assistant records, ALL agent=pdca-executor providerID=opencode-go modelID=muse-ember-1.1 variant=max; 0 errors.
- CHECK ses_d4626c70bffearEgvi1qs7e2Tp ("Verify callback entry delay"): 12 assistant records, ALL agent=pdca-check providerID=openai modelID=gpt-6.2-sol variant=high; 0 errors.
- No alternate model/variant or failover records in either session.

Conclusion: DO and CHECK producers for the accepted step-43 candidate used different models on actual runs — independence satisfied on actuals. Scope preserved: accepted = reverse-callback entry delay (229 attempts strictly inside guaranteed forced-GC pauses across 153 windows; median callback-entry delay 16,847,124 ns vs control baseline median 128 ns; NO causal GC-effect estimate for an arbitrary call is established); remaining parts of 105-S2 and #105 remain open (later steps).
