PRIMARY ACTUAL-RUN INDEPENDENCE ATTESTATION — step 52 accepted (N=52/r=1/n=1/3), live host DB re-read this session (`~/.local/share/opencode/opencode.db`, session_message type='assistant', read-only):

- Executor ses_d45af9554fferSYfsYNFVkWvcI ("Separate ABI outcome from Int value", dir /home/alex/sources/kolt-lang-worktrees/issue-104-105): 77 assistant records, ALL agent=pdca-executor providerID=opencode-go modelID=muse-ember-1.1 variant=max; 0 errors.
- CHECK ses_d45a9d1ddffeTHcYYY1OaOPQQP ("Verify ABI outcome separation"): 11 assistant records, ALL agent=pdca-check providerID=openai modelID=gpt-6.2-sol variant=high; 0 errors.
- No alternate model/variant or failover records in either session.

Conclusion: DO and CHECK producers for the accepted step-52 candidate used different models on actual runs — independence satisfied on actuals. Scope preserved: accepted = two-channel ABI outcome protocol (success, callback-fault and missing-callback distinguished independently of the Int value; successful -2147483647 and -2147483648 pass as payload on both boundaries); lend/-21 discrimination, other exceptions, async retired-token, ABA, forced GC and #105 overall remain open (later steps).
