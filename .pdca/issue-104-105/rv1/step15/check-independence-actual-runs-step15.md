PRIMARY ACTUAL-RUN INDEPENDENCE ATTESTATION — step 15 accepted (N=15/r=1/n=1/3), live host DB re-read this session (`~/.local/share/opencode/opencode.db`, session_message type='assistant', read-only):

- Executor ses_d485fe828ffeRUGDlewkpEtd56 ("Exercise both native handoff orders", dir /home/alex/sources/kolt-lang-worktrees/issue-104-105): 119 assistant records, ALL agent=pdca-executor providerID=opencode-go modelID=muse-ember-1.1 variant=max; 0 errors.
- CHECK ses_d48583935ffeNSzLx3QjZtwMZi ("Verify both native handoff orders"): 7 assistant records, ALL agent=pdca-check providerID=openai modelID=gpt-6.2-sol variant=high; 0 errors.
- No alternate model/variant or failover records in either session.

Conclusion: DO and CHECK producers for the accepted step-15 candidate used different models on actual runs — independence satisfied on actuals. Scope preserved: accepted = both publication orders (before/after yield confirmation) with exactly one resume of the same generated frame, no re-entry, no lost wakeup; early publication verified after coroutine return to host but before yield confirmation; inline completion before return and cross-thread races were NOT verified (15th-step limits). #104 remains open; #105 not started.
