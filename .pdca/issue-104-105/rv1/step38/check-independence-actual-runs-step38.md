PRIMARY ACTUAL-RUN INDEPENDENCE ATTESTATION — step 38 accepted on final recheck (N=38/r=1/n=3/3, incl. both corrective attempts), live host DB re-read this session (`~/.local/share/opencode/opencode.db`, session_message type='assistant', read-only):

- Executor ses_d46a1dfe8ffeYyEiumVDQtxLoW ("Measure await path costs", dir /home/alex/sources/kolt-lang-worktrees/issue-104-105): 183 assistant records, ALL agent=pdca-executor providerID=opencode-go modelID=muse-ember-1.1 variant=max; 0 errors.
- CHECK ses_d4699acb6ffeKV3uBieiqQOv9K ("Verify await cost comparison"): 26 assistant records (initial + 2 corrective rechecks), ALL agent=pdca-check providerID=openai modelID=gpt-6.2-sol variant=high; 0 errors.
- No alternate model/variant or failover records in either session.

Conclusion: DO and CHECK producers for the accepted step-38 candidate (incl. both corrective attempts) used different models on actual runs — independence satisfied on actuals. Scope preserved: accepted = await-cost comparison on accepted completed vs pending paths with corrected attribution (managed-median difference 0 / +248 B, 160 native B per await, one rooted handle at peak 1, ABI entries 4/7 native→managed; corrected report does NOT attribute zero allocations to pending callbacks); ABA and overlap-with-forced-GC remain open (later steps).
