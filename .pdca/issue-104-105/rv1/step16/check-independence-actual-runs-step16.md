PRIMARY ACTUAL-RUN INDEPENDENCE ATTESTATION — step 16 accepted on recheck (N=16/r=1/n=2/3, incl. corrective attempt), live host DB re-read this session (`~/.local/share/opencode/opencode.db`, session_message type='assistant', read-only):

- Executor ses_d484ed11affeCbGBy5MbeHk0pF ("Measure direct coroutine O0 and O2", dir /home/alex/sources/kolt-lang-worktrees/issue-104-105): 136 assistant records (initial attempt + corrective report attempt), ALL agent=pdca-executor providerID=opencode-go modelID=muse-ember-1.1 variant=max; 0 errors.
- CHECK ses_d48479016ffendUnZECTlefGF6 ("Verify direct optimization comparison"): 18 assistant records (initial check + routing clarification + recheck), ALL agent=pdca-check providerID=openai modelID=gpt-6.2-sol variant=high; 0 errors.
- No alternate model/variant or failover records in either session.

Conclusion: DO and CHECK producers for the accepted step-16 candidate (incl. corrective attempt) used different models on actual runs — independence satisfied on actuals. Scope preserved: accepted = O0 vs O2 direct-call comparison (identical real read, machine code 935→236 bytes at O2, 1 frame allocation / 40 requested bytes per read in both variants, frame released at .destroy not .resume per saved traces+disassembly; no new runs in corrective attempt); indirect call and stack measurement remain open (later steps); #105 not started.
