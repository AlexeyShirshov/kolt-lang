PRIMARY ACTUAL-RUN INDEPENDENCE ATTESTATION — step 47 accepted (N=47/r=1/n=1/3), live host DB re-read this session (`~/.local/share/opencode/opencode.db`, session_message type='assistant', read-only):

- Executor ses_d45ee0a58ffeRttJZlVzrjVa5U ("Contain callback exception at ABI", dir /home/alex/sources/kolt-lang-worktrees/issue-104-105): 123 assistant records, ALL agent=pdca-executor providerID=opencode-go modelID=muse-ember-1.1 variant=max; 0 errors.
- CHECK ses_d45e69971fferHHDEk5f3zH9vk ("Verify callback exception containment"): 12 assistant records, ALL agent=pdca-check providerID=openai modelID=gpt-6.2-sol variant=high; 0 errors.
- No alternate model/variant or failover records in either session.

Conclusion: DO and CHECK producers for the accepted step-47 candidate used different models on actual runs — independence satisfied on actuals. Scope preserved: accepted for ONE controlled failure scenario only (exception really thrown in the callback; native received an explicit ABI outcome with no success branch and no unwinding through the C ABI; handle released exactly once); containment of other exceptions, full eligibility and #105 overall remain open (later steps).
