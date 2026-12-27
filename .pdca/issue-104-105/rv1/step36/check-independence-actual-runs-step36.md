PRIMARY ACTUAL-RUN INDEPENDENCE ATTESTATION — step 36 accepted on recheck (N=36/r=1/n=1/3, incl. evidence round), live host DB re-read this session (`~/.local/share/opencode/opencode.db`, session_message type='assistant', read-only):

- Executor ses_d46c42e5affeWyKXm1lz4mKQpO ("Race callback against teardown", dir /home/alex/sources/kolt-lang-worktrees/issue-104-105): 137 assistant records, ALL agent=pdca-executor providerID=opencode-go modelID=muse-ember-1.1 variant=max; 0 errors.
- CHECK ses_d46bb17eeffekpW2znXS7KP72q ("Verify callback teardown ownership race"): 12 assistant records (initial + evidence recheck), ALL agent=pdca-check providerID=openai modelID=gpt-6.2-sol variant=high; 0 errors.
- Scout ses_d46b995daffenkZlvZM2BKJN1e ("Observe ownership record lifetime"): 7 assistant records, ALL agent=pdca-scout providerID=openai modelID=gpt-6-luna variant=default; 0 errors.
- No alternate model/variant or failover records in any session.

Conclusion: DO and CHECK producers for the accepted step-36 candidate (incl. evidence round) used different models on actual runs — independence satisfied on actuals. Scope preserved: accepted = concurrent callback-vs-teardown ownership race resolved safely in BOTH orders (callback-win resumes once; teardown-win rejects before closed state; static ownership record is scalar accounting holding no operation resource; separately acquired GCHandle/token/frames released exactly once in both modes); ABA and overlap under GC remain unverified (later steps).
