# DO report — Step 6 (candidate freeze, pending attestation)

Executor: pdca-executor (fresh sole writer ses_d48f82518ffem8jgvzxOTiEjit), provider opencode-go, model muse-ember-1.1 (self-report).
Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105 (confirmed via `git rev-parse --show-toplevel` before any write).
HEAD at opening: b856e31105eb7d0534d9c5784fbd6e87968d1a75 (accepted Step 5, ACT closed). Branch: experiment/104-105-native-async.
Status: .pdca/status/issue-104-105.md. Evidence root: .pdca/issue-104-105/rv1/step6/.
Counters opened: N=6 / r=1 / n=1/3 (ACT-boundary advance N=5→N=6 recorded by outgoing Step 5 writer before opening; Step 5 closed N=5/r=1/n=1/3 preserved). Form: pdca-incremental. Overlay: none (Step 6, documentary).
Boundary plan: .pdca/issue-104-105/rv1/plan-step6-boundary.md sha256 389c4350562d406f1dd8f4a006559b5853ecac13c6cb5eff816de7f6e7df928a.
Boundary checkpoint attested by primary: both copies sha256 b599e293895b498bb1cc1b0a617ae51934b883bb212af7dbf28c02f0ec7d0b4b, cmp exit 0, sizes 146973/146973 (log: ../logs/external-checkpoint-copy-boundary-step6.log); supersedes Step 5 freeze pair c4d21ca9…51a45b.
Outgoing writer ses_d49081426ffeOluOIJOJEYE5sc idle/manual, no live jobs (per opening dispatch attestation).

## Delivered candidate (single documentary deliverable; no product code)

- `ownership-model-104.md` (sha256 404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499) — the only deliverable: ownership model for frame/request/buffer of the future generated #104 coroutine. It defines owners and allowed accesses at submission, waiting, completion and release; distinguishes immediate rejection without callback from an accepted operation and cancel request / cancel acceptance / actual completion; fixes the confirmed-yield boundary, resume/destroy rights and loop-affine operations for #104; defines both outcome orderings (before and after yield confirmation) with the outcome custodian (operation record) and the single-transition claimant; and states the safe buffer-reuse point for accepted, rejected and cancelled paths. Host observations are bound to accepted Steps 2–5 with explicit limits; runtime obligations (OWN-R1..10), future-checker invariants (OWN-I1..10) and untested execution claims (OWN-U1..6) are kept separate. Technical-documentation skill applied: audience/scope/non-scope up front, key answer first, sentence-case concept headings, every factual claim bound to an accepted source.
- `verify_model.py` (sha256 de9b878788344acd887a04431f6d9c4759df4dbe1d075ac59cab664dfa855bba) — DO-only structural/citation check: root/HEAD/branch, boundary PLAN sha256, required 104-OWN/OWN-R/OWN-I/OWN-U content, and hash equality for all 12 cited accepted sources. Not a checker, not independent verification.
- `collect_compat.py` (sha256 8bf20fbd02ac1f97b4baf023dbbc261673b7c3265e91feb506fdd065810b270f) — in-place git compatibility comparisons (vs accepted Step 5 HEAD and cumulatively vs task-start); no copies, no reruns of builds/tests.
- `copy_checkpoint.py` (sha256 c83eb080e907c75cc9fb19733690115aa91a6b62a7fe824cf44d4ee755a4d465) — freeze checkpoint refresh to the designated external path only; runs after the final status write.
- `build_packet.py` (sha256 974181e440e7d41c8672370debad19d95c535c74b5b7cf108185328078d906c0) — assembles the pending-attestation CHECK packet (complete check.md verbatim, no overlay sections).

No product code, IR text/analysis, tests or build files were created or changed. No LLVM was used or provisioned. Step 2–5 artifacts are untouched (compat logs).

## Runs (DO evidence only; verdict belongs to CHECK)

| Run ID | Command | Exit | Key numbers | Log |
|---|---|---|---|---|
| verify-model-step6 | `python3 verify_model.py` | 0 | required strings all present (missing=[]); 12/12 cited sources hash-match and are cited in the model appendix; model sha256 404a55ca…a2499 | logs/verify-model-step6.log (sha256 b313676e585f045214d56d7fad2253749f65524e2d2c6e6a789492f706bfa0f9) |
| compat-step6 | `python3 collect_compat.py` (leaf part) | 0 | COMPAT_RESULT=PASS vs HEAD b856e311…; tracked touches = status only; git diffs over step2/, step3/, step4/, step5/ empty; violations=[] | logs/compat-step6.log (sha256 3968957bb3e48576921eb347d1f07f2c15a9e665df84f8728462038f7c59aacd) |
| task-start-compat-step6 | `python3 collect_compat.py` (cumulative part) | 0 | COMPAT_RESULT=PASS; 5 cumulative commits (Steps 1–5); 180 committed/worktree tracked paths confined to .pdca/; uncommitted tracked = status only; untracked non-ignored 0 | logs/task-start-compat-step6.log (sha256 8f1296f9c263a456c210514c71fa419e025fae289a11cb51cbb3dceb29368214) |

Selection: verify/compat each examined the full cited set (12 sources; all tracked paths in both comparisons); no zero-selection run is used. No build or product test was run because the candidate is documentary and no existing test/product/build file changed; JDK/full gate not claimed.

Criteria mapping (DO evidence only; verdict belongs to CHECK):

- 104-OWN-1: model phase table assigns frame/request/buffer owners and allowed accesses at submission, waiting, completion and release; `submit_rejected` path (no callback, cleanup once, then reuse) is separated from accepted operations; cancel requested / accepted / finished are separated with the accepted-step-5 order cancel_returned < callback < cleanup < buffer reuse as the bound host observation; the formal reuse point requires terminal callback, byte copy, exactly-once cleanup and outcome publication for accepted paths.
- 104-OWN-2: confirmed-yield boundary is defined (frame stopped, locals saved in frame, adapter records `yield_confirmed` and rechecks outcome in the same serialisation point); resume/destroy are forbidden in running/yield_pending/resuming and require the single `transition_claim` after confirmation; loop-affine operations for #104 are listed. Outcome-before-confirmation is preserved in the operation record and claimed by the confirming adapter without entering a still-running frame; outcome-after-confirmation is claimed by its publisher. This is a model definition, not a native-handoff run.
- 104-OWN-3: OWN-R (runtime obligations), OWN-I (future checker invariants) and OWN-U (claims needing execution) are separate sections; the host-observation table binds success (Step 2), injected reject (Step 3), async error (Step 4) and queued cancellation (Step 5) to their accepted reports/host hashes and states that none of them covers races or a generated frame.

Compatibility (PLAN backward-compatible): baseline = accepted Step 5 tree (HEAD b856e311…), cumulatively task-start a35bd10c…. No existing test, accepted Step 2–5 artifact, production compiler/backend/stdlib, normal-build file or public contract changed (both compat logs PASS; tracked delta confined to .pdca/). Existing tests were not run because none changed; this is recorded in the logs, not hidden.

Not delivered / remainder (preserved, not claimed): executable #104 lowering and generated-coroutine execution, native handoff in both orderings as a run, cancel-vs-completion race, already-executing/refused cancellation, real immediate uv_fs_read rejection, static ownership guarantees, measurements and synchronous baseline #62 — all still require a usable versioned LLVM C++ dev kit path or explicit permission for a concrete local provisioning route (no sudo assumed). All of #105 remains unopened until #104 completes.

Git: no commit created (commit only after independent CHECK acceptance); no push/PR/publication. Final status is written before the freeze checkpoint refresh; status is unchanged after the copy pending fresh primary attestation. The CHECK packet (`check-packet-step6-pending-attestation.md`) is pending attestation and is not a ready receipt.
