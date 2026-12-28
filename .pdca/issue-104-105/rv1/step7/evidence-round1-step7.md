# Evidence round 1 — Step 7 (evidence-only; candidate unchanged)

Action: `step7-ir-sketch-semantic-observation` (CHECK → DO evidence gathering only, round 1, for criteria `104-IR-TEXT-1..3`).
Route source: first CHECK pinned verbatim at `step7/check-report-step7-r1.md` (sha256 40c8b92b16ce540cefdb878bc78790c710c1065f53bc53f4c944c902beb152a6; session ses_d48e2b761ffeuL4fh9sww5Fi03 as supplied by the driver): verdict `not accepted` at N=7/r=1/n=1/3 — `104-IR-TEXT-1` unverified, `104-IR-TEXT-2` unverified, `104-IR-TEXT-3` unverified (substantive semantic observation missing; isolation/compatibility met, Git/checkpoint met; confirmed evidence gap, no sketch defect established); route CHECK → DO evidence-only round 1.

## Independent executor binding (this dispatch)

Executor independently computed, in this dispatch:

- Frozen sketch `.pdca/issue-104-105/rv1/step7/ir-text-sketch-104.md` sha256 `62f3a71cf3ddc21f932263673ddf536786c9e7cff059918f5a2c8815b35a7cd3` — unchanged candidate.
- Exact frozen PLAN `.pdca/issue-104-105/rv1/plan-step7-boundary.md` (parent rv1/, not step7/) sha256 `aaaf9a1ed28c313c91ebb1cd9adac48b1d581e8752c457858b4842922ffb4352`.
- Accepted Step 6 model `.pdca/issue-104-105/rv1/step6/ownership-model-104.md` sha256 `404a55ca9b52658b470975cad643b963ddcd6a0a40e3ce2dc83b2172f32a2499`.

The scout did NOT compute hashes (its §Unconfirmed states this explicitly and is preserved verbatim in the pinned observation). No hash claim is made for the scout; identity binding above is the executor's only, for the judge.

## Scout observation (pinned verbatim)

`step7/step7-ir-sketch-semantic-observation.md` (sha256 8b9114f48edf62e005ee24929dd218db8d3dab462be070392c2c4f1dc7a892fe; session ses_d48e162e5ffeX1K2zkvuxOWC7g as supplied by the driver), bound above to the unchanged sketch by the executor:

- Transition/`%expected`: computed in `entry` before `coro.save`/submit/`coro.suspend` (sketch :112–118); used after resume in `validate.success` via `trunc` compare to the first copied byte (:154–162); `%seed` unused after the computation; frame preservation framed as expected lowering property, not shown spill (:243–251, 308).
- Entry → yield → resume/destroy: `coro.begin` → `coro.save` → submit → `coro.suspend`; default returns handle via `suspend.exit`, case `0` to outcome check, case `1` to `cleanup` (:105–110, 115–120, 137–185); final suspend routes resume-case to trap and destroy-case to cleanup (:164–184); external `coro.resume`/`coro.destroy`/`coro.done` assigned to the adapter, not shown inside the function (:203–212).
- Step 6 model comparison: `coro.free`/`free` release only the frame; request cleanup, result copy, outcome publication and transition right remain adapter duties (:190–201, 274–286); model requires callback → byte copy → cleanup → publication before buffer reuse (model :47–52, 110–121); `rc<0` path cleans up and publishes a separate outcome without callback/resume (sketch :122–128; model :56–68).
- Both orderings and single transition: `coro.save` before submit and pre-suspend ready check (sketch :115–135); after handle return the adapter confirms yield and rechecks the outcome, and resume/destroy requires the single claim (:207–212); model separates outcome before/after confirmation, deferred transition, and the single claim (model :84–104); cancel request/acceptance alone frees nothing, and abandon-destroy is possible only after terminal outcome + claim (model :74–82, 106–108).
- Confirmation boundaries: LLVM claims separated from assumptions A1–A11 and open Q1–Q10; no verifier/lowering/object/native-trace claim (sketch :60–76, 296–330, 357–359); Context7/docs support save/suspend/final/destroy roles and carry the cross-release compatibility warning.
- Contradictions: no substantive mismatch found between Step 6 ownership rules and the sketch duty table; observation boundary noted — the early-outcome path is modelled via `await_outcome`/A6 while the model distinguishes outcome published while the frame still runs from outcome published after `YIELDED` return but before confirmation recording (sketch :130–145; model :92–98), described as a form assumption unconfirmed by lowering/native handoff.

Limits preserved verbatim in the scout original (§Unconfirmed): hashes not checked by scout; no LLVM module/verifier log/post-lowering IR/object/native trace obtained; `%save`-without-suspend (Q2), `coro.end` placement after split (Q3), actual spill/reload (Q5) and both handoff orderings by native run (Q6) unconfirmed; Context7/docs confirm general LLVM properties, not the future implementation's concrete target version (sketch itself notes this, :298, 330).

## Invariants of this round

Candidate sketch, counters N=7/r=1/n=1 and defect history are unchanged; no tests were rerun, no LLVM/verifier/lowering/native run was performed, and no commit was created. Previous evidence (freeze packet, ready receipt, verify/compat logs, freeze checkpoint log) is preserved unchanged. Frozen for recheck pending fresh primary attestation of the new checkpoint pair; no ready recheck receipt is issued before that attestation.
