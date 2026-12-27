PRIMARY ACTUAL-RUN INDEPENDENCE ATTESTATION — Step 1 accepted candidate N=1/r=1/n=3/3 (CHECK accepted B1–B4). Live host records read by primary this session (no probe tasks):

Source: local OpenCode state DB `~/.local/share/opencode/opencode.db` (read-only), V2 tables `session_v2` + `session_message` (type='assistant'), parsed per-record model/agent/error fields. (Live API export endpoint returned 401 without server credentials, so DB run metadata — same host store — was used; directory/title rows match the dispatched sessions.)

- Executor ses_d4952b3deffeOpuo1Ki657O3id ("Prepare campaign and record baseline", directory /home/alex/sources/kolt-lang-worktrees/issue-104-105): 128 assistant records, ALL agent=pdca-executor providerID=opencode-go modelID=muse-ember-1.1 variant=max; 0 error records; finishes tool-calls×118/stop×10. No alternate model/variant, no retry/failover records.
- CHECK ses_d494d072fffenxBSS4sZ6MAzNd ("Verify frozen baseline candidate", same directory): 16 assistant records, ALL agent=pdca-check providerID=openai modelID=gpt-6.2-sol variant=high; 0 error records; finishes tool-calls×12/stop×4. No alternate model/variant, no failover records.

Conclusion: on the ACTUAL runs for the accepted candidate, DO and CHECK producers used different models (opencode-go/muse-ember-1.1#max vs openai/gpt-6.2-sol#high) with no substitution/failover — CHECK independence satisfied on actuals, not just preflight settings. No claims beyond host telemetry.

Proceed: ACT for step 1 (retrospective per contract), then local autocommit of the accepted step-1 product/status on experiment/104-105-native-async, then route the planner's step-boundary decision for step 2. Still NO push/PR/publication — any online step needs user approval of exact content+destination after I show it.
