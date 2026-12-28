PRIMARY ACTUAL-RUN INDEPENDENCE ATTESTATION — step 4 accepted (N=4/r=1/n=1/3, incl. recheck), live host DB re-read this session (`~/.local/share/opencode/opencode.db`, session_message type='assistant', read-only):

- Executor ses_d491a214bffe5583CfDNL4dYDF ("Implement real async read error", dir /home/alex/sources/kolt-lang-worktrees/issue-104-105): 137 assistant records, ALL agent=pdca-executor providerID=opencode-go modelID=muse-ember-1.1 variant=max; 0 errors.
- CHECK ses_d4914575dffeGq0qlXS5STCp76 ("Verify real async error path"): 12 assistant records (first check + recheck rounds), ALL agent=pdca-check providerID=openai modelID=gpt-6.2-sol variant=high; 0 errors.
- No alternate model/variant or failover records in either session.

Conclusion: DO and CHECK producers for the accepted step-4 candidate used different models on actual runs — independence satisfied on actuals. Scope preserved: cancellation, races and LLVM lowering NOT checked by this step; #104 remains open.

Proceed: ACT step 4 (retrospective), then local autocommit on experiment/104-105-native-async, then planner boundary decision for step 5. No push/PR/publication.
