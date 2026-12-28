PRIMARY ACTUAL-RUN INDEPENDENCE ATTESTATION — step 6 accepted (N=6/r=1/n=1/3, incl. recheck), live host DB re-read this session (`~/.local/share/opencode/opencode.db`, session_message type='assistant', read-only):

- Executor ses_d48f82518ffem8jgvzxOTiEjit ("Document coroutine ownership model", dir /home/alex/sources/kolt-lang-worktrees/issue-104-105): 82 assistant records, ALL agent=pdca-executor providerID=opencode-go modelID=muse-ember-1.1 variant=max; 0 errors.
- CHECK ses_d48f42921ffeATbPGJcNr3xB59 ("Verify coroutine ownership model"): 10 assistant records (check + recheck rounds), ALL agent=pdca-check providerID=openai modelID=gpt-6.2-sol variant=high; 0 errors.
- Scout ses_d48f31fdcffeUrGTKJxKjKgh3v ("Observe ownership model semantics"): 7 assistant records, ALL agent=pdca-scout providerID=openai modelID=gpt-6-luna variant=default; 0 errors.
- No alternate model/variant or failover records in any of the three sessions.

Conclusion: DO and CHECK producers for the accepted step-6 candidate used different models on actual runs — independence satisfied on actuals. Scope preserved: LLVM lowering, execution of both handoff orderings and races NOT checked by this step.
