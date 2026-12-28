# DO report — Step 60 (teardown wins under forced GC), n=1 candidate FROZEN pending attestation

One reproducible scenario after confirmed yield: the real CLR
continuation and teardown of one Kolt operation overlap on distinct OS
threads, teardown first closes the resume right (OPEN->TEARDOWN_CLOSED),
a forced managed GC actually completes inside this overlap, and the
callback is then safely rejected before access to the closed state with
no resume, repeated destroy or second terminal outcome.

- unchanged protocol: compiler/compiler/kolt_own_native.py sha256
  7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d and
  bridge/bridge.c sha256
  b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490
  byte-identical to accepted Steps 36/59 (canonical IR identical);
  host/host/Program.cs sha256
  b3d64666569a18d27d992dc4110ea8c10d8c4335b020c746d085875a48884831 adds
  only mode gc-own-teardown (forced-GC block by loop-owner A after the
  teardown close win and before destroys, callback GC-observed delivery
  line, teardown-returned flag in the teardown branch, RESULT gc fields;
  no new .NET APIs, GC calls reused verbatim from accepted Steps 35/59,
  semantics reconfirmed via Context7 before coding, codegraph first for
  production C#).
- credited traces (exit 0, stderr empty): gc-own-teardown seed7 result=
  none_closed (run-gc-own-teardown-seed7.log sha256
  5f5142a7affebec5c4fc0e416fdfba7ef49e3a16e1bc358883d4bfce9760c364) and
  seed0 (791e540fd4cccaba7b48922e03000bc0245de930fb12b85ec5dad122b15ac729):
  HOST_ACK_RETURN acked=1 + 3 Pending loop dispatches; teardown attempt
  entered; same Task completes; actual continuation entered/held before
  trampoline; OWNERSHIP_TEARDOWN_WON seq=1; HOST_GCTEARDOWN snapshots
  (ownershipState=2 continuationEnter=1 continuationAfter=0
  teardownReturned=0 liveRoots=1 claim=0); one forced GC.Collect(2,
  Forced, true, true) gen2 0->1 both seeds; exactly-once destroys/token/
  handle by A; callback released observing gcCompleted=1 then refused
  (stage12, INT_MIN); both attempts ended/joined before exit.
- controls (no gc-teardown-wins credit): own-teardown/own-resume (36),
  gc-own-resume (59), gc (35), late (34), cancel (32), faultreg (31),
  after, race-success/race-cancel (33) exit 0 x2 on same lib;
  fastcompleted claim=0; obtain Task-only. Predicate own_predicate60.py
  sha256 2a256fb9539e14c0b2ea30386248abd1e6209bfd782b86700c3d5d933196d480:
  17 accept / 33 reject (regression-own-summary.log sha256
  5c135ef0cbf2e9426c561924f32e958d79187942f55464a71a51cc58420132df).
  Sensitivity call vs nocall; int slice 19/-7 and 51/11; 10 unsupported
  probes exit 1 no-output.
- preserved pre-freeze iteration: runner first/only pass exit 0
  failures=[] (runner60-stdout.log sha256
  6be10dee9008b38c7c1799e5c5d903bdb785a8b061bcb9be50c006f80bbcd768);
  verifier first pass 351/352, sole failure its own preservation check;
  snapshot logs/first-failed/verify-step60-firstpass.log sha256
  adbfe3b72a397ae1bae1fbaf338c157969f73da8c90842417be32648f2873efd; no
  verifier fixes needed, candidate unchanged; final verify 352/352 PASS
  (verify-step60.log sha256
  1fbe2932ec10b29fe7c37ed5b54de3a37cb23d92f8d82400d7bc422aa5ac4168).
  Compat + task-start-compat PASS backward-compatible confined to .pdca/.
- environment: pinned user-local LLVM 14.0.0 absolute tools with recorded
  LD_LIBRARY_PATH/rpath caveat, dotnet 10.0.401, gcc 11.4.0, target
  x86_64-pc-linux-gnu; no provisioning/downloads/sudo; Steps 24-36/59
  artifacts hash-checked unchanged.
- non-claims: concurrent ABA, general registry thread safety, arbitrary
  GC orderings, simultaneous resume/destroy, GC-before-close placement,
  new migration, GC stress/immediate Task collection, measurements/
  mixed; A-to-B acceptance remains Step 29; #105 whole preserved/open.
  Verdict belongs to CHECK; candidate frozen pending primary attestation
  of the freeze checkpoint pair (no ready receipt before attestation).
