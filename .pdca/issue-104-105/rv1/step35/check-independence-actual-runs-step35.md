PRIMARY ACTUAL-RUN INDEPENDENCE ATTESTATION — step 35 accepted (N=35/r=1/n=1/3), live host DB re-read this session (`~/.local/share/opencode/opencode.db`, session_message type='assistant', read-only):

- Executor ses_d46d1682affeptD1X9QSwIEGIr ("Hold pending task through forced GC", dir /home/alex/sources/kolt-lang-worktrees/issue-104-105): 89 assistant records, ALL agent=pdca-executor providerID=opencode-go modelID=muse-ember-1.1 variant=max; 0 errors.
- CHECK ses_d46cbc75dffev5Zser83wc4XPZ ("Verify pending await through GC"): 8 assistant records, ALL agent=pdca-check providerID=openai modelID=gpt-6.2-sol variant=high; 0 errors.
- No alternate model/variant or failover records in either session.

Conclusion: DO and CHECK producers for the accepted step-35 candidate used different models on actual runs — independence satisfied on actuals. Scope preserved: accepted = forced gen2 GC completing INSIDE the suspension interval at the same WaitingForActivation Task, after which the same frame resumed exactly once returning seed + 35, resources released exactly once each before process exit (CHECK's non-blocking note on loop-pass order description recorded); callback/release/destroy overlaps and ABA remain unverified (later steps).
