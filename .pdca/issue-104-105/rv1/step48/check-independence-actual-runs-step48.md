PRIMARY ACTUAL-RUN INDEPENDENCE ATTESTATION — step 48 accepted (N=48/r=1/n=1/3), live host DB re-read this session (`~/.local/share/opencode/opencode.db`, session_message type='assistant', read-only):

- Executor ses_d45df03d5ffeIlidkuTcKNWwIc ("Apply native eligibility rule", dir /home/alex/sources/kolt-lang-worktrees/issue-104-105): 86 assistant records, ALL agent=pdca-executor providerID=opencode-go modelID=muse-ember-1.1 variant=max; 0 errors.
- CHECK ses_d45d8bf22ffeu77ucwdjaGbCav ("Verify native eligibility rule"): 16 assistant records, ALL agent=pdca-check providerID=openai modelID=gpt-6.2-sol variant=high; 0 errors.
- No alternate model/variant or failover records in either session.

Conclusion: DO and CHECK producers for the accepted step-48 candidate used different models on actual runs — independence satisfied on actuals. Scope preserved: accepted = eligibility rule applied to actual Kolt inputs (original sample + semantic variant; permitted call passes only through the exact adapter; unsupported operation rejected at the eligibility boundary with no native outputs); arbitrary program partitioning, other adapters, remaining failure paths and #105 overall remain open (later steps).
