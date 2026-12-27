PRIMARY ACTUAL-RUN INDEPENDENCE ATTESTATION — step 20 accepted (N=20/r=1/n=1/3), live host DB re-read this session (`~/.local/share/opencode/opencode.db`, session_message type='assistant', read-only):

- Executor ses_d47ebe0bdffe3nyH6tkkxyjWyr ("Measure allocations on real reads", dir /home/alex/sources/kolt-lang-worktrees/issue-104-105): 85 assistant records, ALL agent=pdca-executor providerID=opencode-go modelID=muse-ember-1.1 variant=max; 0 errors.
- CHECK ses_d47e38777ffeGEqidf5dXwKeoX ("Verify real read allocation accounting"): 8 assistant records, ALL agent=pdca-check providerID=openai modelID=gpt-6.2-sol variant=high; 0 errors.
- No alternate model/variant or failover records in either session.

Conclusion: DO and CHECK producers for the accepted step-20 candidate used different models on actual runs — independence satisfied on actuals. Scope preserved: accepted = separate allocation accounting on real reads (O0/direct/small, 3×100 reads after warmup): exactly 1 frame allocation / 40 requested bytes per successful read; zero for request/buffer/adapter/libuv confirmed only within the interception window; no double-counting of the total; #104 remains open; #105 not started.
