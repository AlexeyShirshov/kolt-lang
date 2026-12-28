PRIMARY ACTUAL-RUN INDEPENDENCE ATTESTATION — step 8 accepted (N=8/r=1/n=1/3), live host DB re-read this session (`~/.local/share/opencode/opencode.db`, session_message type='assistant', read-only):

- Executor ses_d48d1eebfffeMMTKOprwFCc9qr ("Implement late read cancellation", dir /home/alex/sources/kolt-lang-worktrees/issue-104-105): 95 assistant records, ALL agent=pdca-executor providerID=opencode-go modelID=muse-ember-1.1 variant=max; 0 errors.
- CHECK ses_d48cc37c6ffeBtQLkf7RaO7wAs ("Verify late cancellation scenario"): 7 assistant records, ALL agent=pdca-check providerID=openai modelID=gpt-6.2-sol variant=high; 0 errors.
- No alternate model/variant or failover records in either session.

Conclusion: DO and CHECK producers for the accepted step-8 candidate used different models on actual runs — independence satisfied on actuals. Scope preserved: #104 remains open (LLVM-dependent remainder unverified); #105 not started. CHECK's accounting note (align the phase field when recording ACT) is for the executor's ACT write, not a candidate defect.
