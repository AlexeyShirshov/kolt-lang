PRIMARY ACTUAL-RUN INDEPENDENCE ATTESTATION — step 34 accepted (N=34/r=1/n=1/3), live host DB re-read this session (`~/.local/share/opencode/opencode.db`, session_message type='assistant', read-only):

- Executor ses_d46dfd095ffe26J4B2Nvd75Jl5 ("Reject late callback after teardown", dir /home/alex/sources/kolt-lang-worktrees/issue-104-105): 86 assistant records, ALL agent=pdca-executor providerID=opencode-go modelID=muse-ember-1.1 variant=max; 0 errors.
- CHECK ses_d46d7ff08ffedqtTIH7Lz7RIDH ("Verify late callback rejection"): 7 assistant records, ALL agent=pdca-check providerID=openai modelID=gpt-6.2-sol variant=high; 0 errors.
- No alternate model/variant or failover records in either session.

Conclusion: DO and CHECK producers for the accepted step-34 candidate used different models on actual runs — independence satisfied on actuals. Scope preserved: accepted = actual late callback after teardown (previously registered continuation invoked after frame destruction was rejected at the retired stage before dereferencing freed state, no resume, no repeated destroy; live control passed directly with result 42); concurrent execution, ABA and forced GC under this race remain unverified (later steps).
