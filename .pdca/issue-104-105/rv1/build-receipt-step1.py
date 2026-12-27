#!/usr/bin/env python3
"""Step 1 reconciliation receipt builder (packaging only; no candidate change).

1. Compares executor-fetched `gh issue view` bodies (logs/issue-104.json,
   logs/issue-105.json) against fresh REST records (logs/rest-issue-*.json):
   byte equality, sha256, freshness fields. Writes logs/issue-body-compare.log.
2. Assembles a fresh write-once receipt: equivalence statement + verbatim
   TASK / CAMPAIGN RULES / REPORT BACK blocks (exactly as supplied by the
   driver in this dispatch) + complete check.md + cycle brief.
Equivalence to the scout snapshot is NOT claimed unless proven here; the
receipt states precisely what was and was not proven and requests the
literal snapshot (or its sha256) from the driver.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
EV = ROOT / ".pdca/issue-104-105/rv1"
LOGS = EV / "logs"
CHECK_MD = Path("/home/alex/.agents/skills/pdca/references/check.md")
OUT = EV / "check-receipt-step1.md"
COMPARE_LOG = LOGS / "issue-body-compare.log"

TASK = """Fetch full texts yourself: `gh issue view 104`, `gh issue view 105`.
- #104 (standalone, FIRST): C++20 generator via LLVM C++ API (IRBuilder) emitting a minimal Kolt-suspend-call function directly in LLVM IR — NO C++ co_await, NO Clang-generated coroutine IR as input, NO hand-written state machine, NO Kolt compiler integration, NO normal-build changes. LLVM coroutine intrinsics, verify module, lowering, native object + libuv adapter/host, IR before/after lowering, uv_fs_read with return-to-caller-while-pending, uv_run in host, callback→continuation, pre-suspension local validated after resume. Tracked ownership model (frame/request/buffer owners per step, cancellation lifetime, buffer-reuse point, checker invariants). Acceptance: build/run commands+versions+target+IR snapshots+trace (submit→return→callback→exactly one resume→verified result); immediate-submit failure (no callback), async failure, cancellation, deterministic fault injection, exactly-once cleanup, no late access/double resume, clean loop shutdown; allocations/bytes per read over repeated runs post-warmup separating frame/request/buffer/adapter from libuv internals, gaps stated, compiler/startup excluded; handwritten LOC split IR-gen vs runtime glue; libuv worker-pool caveat; GO/NO-GO recommendation + remaining work/effort. Plus: O0 vs O2 comparison, direct vs runtime-selected function-pointer indirect call (two ABI-compatible targets, different live state; confirm indirect stays indirect in emitted code), IR/machine-code/frame alloc+bytes, spills/inlining/elision, suspend/resume cost isolated from file latency, native stack usage entry/resume/destroy vs frame size/alignment (method stated, static vs observed peaks distinguished, unknown bounds flagged, unknown-target storage sizing explained), calling-convention implications. Plus handoff baseline (§Native handoff baseline: resume/destroy entry points, frame ownership, yield-acknowledgement point, loop-thread ownership; early-completion race test both orderings via native hook, no re-entry/lost wakeup/exactly-one resume; independent of CLR/Kolt) and synchronous baseline (§after #62: synchronous integer kernel via IRBuilder over preallocated unmanaged storage, same workload/checksum as #62 where practical, C ABI P/Invoke entry, transition-free baseline recorded for #105). Related: #85, #92. ADR 0004 + guide async.md + PR #106 are the docs baseline.
- #105 (DEPENDENT, after #104 findings; do not touch #104): native coroutine from ACTUAL Kolt source awaits CLR Task<int> (proposed syntax in issue; C# fixture Reader.ReadAsync with controllable completion; getting task alone must not suspend; pre-await local survives; integer first). Minimum isolated Kolt-source→native path, generated IR evidence; hand-written C++ coroutine or CLR-only method cannot satisfy end-to-end (components only). Managed adapter observes completion: completed→extract directly; pending→register continuation, suspend, return to loop, no sync waits/polling. Opaque rooted handles; cross-thread resumption via existing CLR worker facility; loop-affine libuv ops stay on loop thread; uv_async_send coalescing drained; registration/suspension handshake vs premature/duplicate resume; success/exception/cancellation across ABI; ownership/release points; late callbacks after cancellation/teardown. MANDATORY: pending await forced on thread A, confirmed suspension, resume SAME coroutine on distinct thread B while A alive, assert different OS tids inside coroutine before/after await correlated by coroutine ID (callback-on-B/resume-on-A FAILS); seed 7 + result 35 = 42 check from issue amendment; already-completed fast path separately without forced switch; synchronized frame ownership transfer, no concurrent resume/destroy; thread-affine resources/pointers-to-A-stack excluded/protected; completion/cancellation races across threads. Direct CLR completion via managed Task continuation → native C ABI trampoline + opaque token, no libuv wakeup/dedicated waiting thread/Kolt scheduler; both orderings of outcome-publication vs suspension-ack incl. inline completion during registration; single synchronized claim before resume; no re-entry/no retired-token use. Mixed synchronous follow-up (#34/#62): actual Kolt sample managed→native→managed→native→managed (LLVM sync kernel + reverse P/Invoke, boundary glue generated in prototype, not handwritten C++ replacing kernel), #62 methodology (ordinary P/Invoke no SuppressGCTransition, alloc-free kernels, forced blocking GC, timestamped progress, transition/native-progress/callback-delay/batch-crossover measured separately, inconclusive cases reported), scoped lend/lend-mutable experimental contracts over stable unmanaged buffers (runtime checks vs static guarantees distinguished, opaque rooted handles, pinning, exceptions contained across ABI; #34 GC optional/not assumed safe), minimal eligible-region selection rule + generated IL/LLVM IR/stubs, unsupported ops rejected/routed via adapters. No production scheduler/Task library/production LLVM backend/ownership checker/custom GC in 0.2.0. Preserve all original #105 criteria."""

CAMPAIGN_RULES = """- Follow AGENTS.md (new worktree) + docs/project/internal/agent-workflow.md. PDCA pattern per completed #34 campaign: .pdca/status/issue-104-105.md (tracked), evidence .pdca/issue-104-105/…, preparation first (it decides form/overlay per step — expected incremental, overlays per step PLAN), Step 1 = baseline/preparation + environment inventory + decomposition, then smallest independently CHECK-accepted increments. #104 steps before #105 steps.
- Environment facts (primary-verified at dispatch; executor re-verifies with evidence, do not trust blindly): Ubuntu 22.04 linux-x64, g++/gcc present, /usr/include/uv.h + libuv.so present, .NET SDK 10.0.401; NO clang/clang++/llvm-config in PATH, /usr/lib/llvm-14/lib only (no LLVM dev headers found). If LLVM C++ toolchain genuinely unavailable: record exact evidence (commands searched, paths), complete every feasible step (inventory, decomposition, libuv host skeleton, IR text/analysis, ownership model), stop at the precise blocked step with smallest unblocking action — never fabricate lowering/run results. No sudo assumption; user-local LLVM only if permitted and version-recorded.
- AUTOCOMMIT: local commits on experiment/104-105-native-async after CHECK-accepted steps, #34 style. NO push, NO PR, NO issue writes/comments, NO merges (release or main) — online publication requires user review of exact content+destination and explicit approval (global rule). Never push to main. No production compiler/backend/stdlib changes; #104 forbids Kolt integration/normal-build changes — experiments in isolated paths per plan (experiments/ or evidence) only.
- Reproducible evidence: exact commands, exit codes, versions, logs in evidence root. Distinguish observed lifetime behaviour from static guarantees needing a checker."""

REPORT_BACK = """Compact: status file path, worktree/branch/base/head SHAs, preflight consumed (note any gap you still see), steps accepted/blocked with evidence refs, what was really built/run (commands+exit codes), environment blockers exact, commits created, and the exact next action + what user must approve before any push/PR. No publication claims."""


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def first_diff(a: str, b: str) -> int:
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i
    return min(len(a), len(b)) if len(a) != len(b) else -1


lines = []
results = {}
for num in (104, 105):
    gh = json.loads((LOGS / f"issue-{num}.json").read_text(encoding="utf-8"))
    rest = json.loads((LOGS / f"rest-issue-{num}.json").read_text(encoding="utf-8"))
    gb, rb = gh.get("body") or "", rest.get("body") or ""
    equal = gb == rb
    results[num] = {
        "gh_body_sha256": sha(gb), "rest_body_sha256": sha(rb), "equal": equal,
        "state": rest.get("state"), "updated_at": rest.get("updated_at"),
        "comments": rest.get("comments"), "title": rest.get("title"),
        "gh": {"number": gh.get("number"), "state": gh.get("state"),
               "url": gh.get("url"), "body_chars": len(gb)},
    }
    lines += [
        f"## issue {num}",
        f"gh:   number={gh.get('number')} state={gh.get('state')} body_chars={len(gb)} sha256={sha(gb)}",
        f"rest: number={rest.get('number')} state={rest.get('state')} title={rest.get('title')!r}",
        f"rest: updated_at={rest.get('updated_at')} created_at={rest.get('created_at')} comments={rest.get('comments')}",
        f"rest body_chars={len(rb)} sha256={sha(rb)}",
        f"body_byte_equal={equal} first_diff_offset={first_diff(gb, rb) if not equal else -1}",
        "",
    ]
    print(f"issue {num}: equal={equal} updated_at={rest.get('updated_at')} comments={rest.get('comments')}")

COMPARE_LOG.write_text("\n".join(lines), encoding="utf-8")

contract = CHECK_MD.read_text(encoding="utf-8")
assert contract.startswith("# CHECK:")

r104, r105 = results[104], results[105]
header = f"""# Receipt — Step 1 CHECK handoff (reconciled packaging; no candidate change)

## 0. Issue-body equivalence: what is proven, what is NOT (read first)

The driver supplied this comparison basis: scout full bodies came from REST
for both issues; both OPEN; updated 2026-12-27; zero comments; four HTTP
200; the two body texts sent to PLAN on `Resume PLAN with originals` are
precisely those scout bodies.

Executor comparison (this dispatch, full data in logs/issue-body-compare.log;
gh records in logs/issue-104.json / logs/issue-105.json; REST records in
logs/rest-issue-104.json / logs/rest-issue-105.json):

- #104: gh body == REST body byte-for-byte: {str(r104['equal']).lower()}
  (gh sha256 {r104['gh_body_sha256']}; REST sha256 {r104['rest_body_sha256']});
  REST state={r104['state']}, updated_at={r104['updated_at']}, comments={r104['comments']}.
- #105: gh body == REST body byte-for-byte: {str(r105['equal']).lower()}
  (gh sha256 {r105['gh_body_sha256']}; REST sha256 {r105['rest_body_sha256']});
  REST state={r105['state']}, updated_at={r105['updated_at']}, comments={r105['comments']}.

PROVEN: the executor's gh bodies are byte-identical to the current REST
records, and the REST freshness fields match the driver's description
(dates/counts above). NOT PROVEN — and NOT claimed: that these bodies are
byte-identical to the literal scout snapshot sent to PLAN. The executor has
no literal scout snapshot (or digest) in this session, so equivalence to
that snapshot cannot be shown here; an edit-and-revert between scout fetch
and now, while consistent with the fields above, cannot be excluded from
here. REQUESTED from the driver: the literal scout snapshot bodies for
#104/#105 (or their sha256 digests) to close this point. Until supplied,
CHECK must treat issue bodies as executor-fetched gh/REST-current records
matched to the driver's freshness description — never as proven-identical
to the scout snapshot. This gap is also recorded in the status file.

Manifestation for CHECK readability: everything else pinned below IS
verbatim-readable in this single file (TASK / CAMPAIGN RULES / REPORT BACK
blocks supplied literally by the driver in this dispatch; complete
check.md; cycle brief with exact .pdca references to PLAN r1, preparation
r1, the frozen candidate and all logs). The one unproven point is the
scout-snapshot equivalence above, labeled here rather than hidden.

## Immutable source preamble

User request: «pdca 104 105 автономно автокомит от релизной ветки 2».

## TASK (verbatim, as supplied in this dispatch)

{TASK}

## CAMPAIGN RULES (verbatim, as supplied in this dispatch)

{CAMPAIGN_RULES}

## REPORT BACK (verbatim, as supplied in this dispatch)

{REPORT_BACK}

"""

brief = f"""

## Cycle brief

mode: candidate

- Receipt kind: handoff packaging/reconciliation only — no new attempt, no
  candidate change, no acceptance, no commit (this dispatch).
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: == TASK ==, == CAMPAIGN RULES ==, == REPORT BACK ==
  above in this file (supplied literally by the driver; treated as
  governing, not a revision). Preamble quote pinned in §Immutable source preamble.
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md
- Evidence root: .pdca/issue-104-105/rv1/
- Form/scope: pdca-incremental campaign issue-104-105, Step 1 only.
  Acceptance covers Step 1 (B1–B4) only, not the whole goal.
- Counters (from status; verify against it): Cycle N=1, Plan revision r=1,
  Attempt n=1/3, contract rv1. Defect history: none.
- Criteria sources (exact refs): verbatim blocks above (TASK / CAMPAIGN
  RULES / REPORT BACK); PLAN r1 at .pdca/issue-104-105/rv1/plan-r1.md
  (§Приёмка шага 1, rows B1–B4; 104-*/105-* rows are B3 context only);
  issue bodies logs/issue-104.json + logs/rest-issue-104.json (#104:
  REST state={r104['state']}, updated_at={r104['updated_at']},
  comments={r104['comments']}, body sha256 {r104['rest_body_sha256']}) and
  logs/issue-105.json + logs/rest-issue-105.json (#105: REST state={r105['state']},
  updated_at={r105['updated_at']}, comments={r105['comments']}, body sha256
  {r105['rest_body_sha256']}). Scout-snapshot equivalence: UNPROVEN, see §0;
  literal snapshot/digests requested from driver.
- Frozen candidate (unchanged by this packaging): .pdca/issue-104-105/rv1/baseline-b1-b4.md
  at HEAD a35bd10c25993937e578e981adc92c2c908fc7a4 (branch
  experiment/104-105-native-async); preparation revision r1:
  .pdca/issue-104-105/rv1/preparation-r1.md (reference only).
- Evidence pointers: logs/b1-git.log; logs/b2-inventory.log;
  logs/b1-verify-frontend.log (make verify-frontend exit 0; Passed 32,
  Failed 0, Skipped 0; full gate NOT run); logs/collect-inventory.out.log;
  logs/issue-body-compare.log (this packaging).
- Frozen Git policy (per CAMPAIGN RULES above): AUTOCOMMIT local commits on
  experiment/104-105-native-async after CHECK-accepted steps only; NO push,
  NO PR, NO issue writes/comments, NO merges; never push to main; online
  publication needs user review of exact content+destination and explicit
  approval. Status file currently untracked (trackable); .pdca/ evidence
  gitignored per repo .gitignore. No commit created by this packaging.
- Known limitations (judge transparently; none hidden): (1) scout-snapshot
  equivalence UNPROVEN — see §0, snapshot requested; (2) LLVM C++ dev
  toolchain absent on host; JDK absent; full product/gate not built/run
  (frontend component only) — all recorded in the candidate.
- Executor exposed binding (self-report only): provider opencode-go,
  model muse-ember-1.1. CHECK independence vs DO producer is the driver's
  to verify from trusted run metadata before accepting the verdict.
- Previous findings: none (first CHECK for this step). Supersedes for
  routing: check-handoff-step1.md (earlier packet, preserved unchanged;
  this receipt is the fresh packet).

<!-- end CHECK handoff -->
"""

if OUT.exists():
    raise SystemExit(f"refusing to overwrite: {OUT}")
OUT.write_text(header + contract.rstrip() + "\n" + brief, encoding="utf-8")

back = OUT.read_text(encoding="utf-8")
checks = {
    "preamble_quote": "«pdca 104 105 автономно автокомит от релизной ветки 2»" in back,
    "task_header": "## TASK (verbatim" in back and "Fetch full texts yourself" in back,
    "rules_header": "## CAMPAIGN RULES (verbatim" in back and "AUTOCOMMIT: local commits" in back,
    "report_header": "## REPORT BACK (verbatim" in back and "No publication claims." in back,
    "equivalence_honesty": "NOT PROVEN — and NOT claimed" in back,
    "full_contract": "# CHECK:" in back and "## Retrospective mode (ACT)" in back,
    "brief_mode": "## Cycle brief" in back and "mode: candidate" in back,
    "end_marker": back.rstrip().endswith("<!-- end CHECK handoff -->"),
}
for name, ok in checks.items():
    print(f"{name}: {ok}")
print(f"receipt: {OUT.relative_to(ROOT)} bytes={OUT.stat().st_size} sha256={sha(back)}")
if not all(checks.values()):
    raise SystemExit("receipt read-back FAILED")
print("read-back OK")
