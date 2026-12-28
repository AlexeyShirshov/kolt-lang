#!/usr/bin/env python3
"""Transport reconciliation #2: compare pinned scout snapshot bodies with
gh/REST API bodies (raw byte identity vs CRLF/trailing-newline-normalized
text identity, labeled separately). Emit a fresh READY receipt ONLY if both
normalized texts are identical (no unresolved source mismatch); otherwise
write the compare log and exit nonzero without emitting a receipt.
Preserves the old receipt, candidate and counters; writes nothing else.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
EV = ROOT / ".pdca/issue-104-105/rv1"
LOGS = EV / "logs"
CHECK_MD = Path("/home/alex/.agents/skills/pdca/references/check.md")
OLD_RECEIPT = EV / "check-receipt-step1.md"
OUT = EV / "check-receipt-step1-ready.md"
COMPARE_LOG = LOGS / "scout-compare.log"


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def normalize(text: str) -> str:
    # CRLF/CR -> LF, then drop trailing newlines only (fenced-block metadata).
    return text.replace("\r\n", "\n").replace("\r", "\n").rstrip("\n")


def first_diff(a: str, b: str) -> int:
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i
    return min(len(a), len(b)) if len(a) != len(b) else -1


lines, results = [], {}
for num in (104, 105):
    supplied = (EV / f"scout-issue-{num}.md").read_text(encoding="utf-8")
    rest = json.loads((LOGS / f"rest-issue-{num}.json").read_text(encoding="utf-8"))
    api = rest.get("body") or ""
    raw_equal = supplied == api
    norm_equal = normalize(supplied) == normalize(api)
    results[num] = {
        "supplied": supplied, "api": api, "raw_equal": raw_equal,
        "norm_equal": norm_equal,
        "supplied_sha256": sha(supplied), "api_sha256": sha(api),
        "supplied_norm_sha256": sha(normalize(supplied)),
        "api_norm_sha256": sha(normalize(api)),
        "state": rest.get("state"), "updated_at": rest.get("updated_at"),
        "comments": rest.get("comments"),
    }
    lines += [
        f"## issue {num} (scout supplied vs REST API body)",
        f"supplied: chars={len(supplied)} trailing_newline={supplied.endswith(chr(10))} sha256={sha(supplied)}",
        f"api:      chars={len(api)} trailing_newline={api.endswith(chr(10))} sha256={sha(api)}",
        f"api freshness: state={rest.get('state')} updated_at={rest.get('updated_at')} comments={rest.get('comments')}",
        f"raw_byte_identity={raw_equal}",
        f"normalized_text_identity(CRLF->LF, trailing-newline-insensitive)={norm_equal} "
        f"(norm sha256 supplied={sha(normalize(supplied))} api={sha(normalize(api))})",
    ]
    if not norm_equal:
        i = first_diff(normalize(supplied), normalize(api))
        lo = max(0, i - 120)
        lines += [
            f"FIRST DIFF at normalized offset {i}:",
            f"  supplied context: {normalize(supplied)[lo:i + 120]!r}",
            f"  api context:      {normalize(api)[lo:i + 120]!r}",
        ]
    lines.append("")

COMPARE_LOG.write_text("\n".join(lines), encoding="utf-8")
for num, r in results.items():
    print(f"issue {num}: raw_byte_identity={r['raw_equal']} normalized_text_identity={r['norm_equal']}")

if not all(r["norm_equal"] for r in results.values()):
    print("UNRESOLVED SOURCE MISMATCH — ready receipt NOT emitted.", file=sys.stderr)
    sys.exit(1)

# --- extract verbatim blocks from the preserved previous receipt ----------
old = OLD_RECEIPT.read_text(encoding="utf-8")


def between(text: str, start: str, end: str) -> str:
    i = text.index(start) + len(start)
    j = text.index(end, i)
    return text[i:j].strip("\n")


task_block = between(old, "## TASK (verbatim, as supplied in this dispatch)\n",
                     "\n## CAMPAIGN RULES (verbatim")
rules_block = between(old, "## CAMPAIGN RULES (verbatim, as supplied in this dispatch)\n",
                      "\n## REPORT BACK (verbatim")
report_block = between(old, "## REPORT BACK (verbatim, as supplied in this dispatch)\n",
                       "\n# CHECK:")
for name, blk, needle in [("TASK", task_block, "NO C++ co_await"),
                          ("RULES", rules_block, "AUTOCOMMIT: local commits"),
                          ("REPORT", report_block, "No publication claims.")]:
    assert needle in blk, f"{name} extraction failed"

r104, r105 = results[104], results[105]
contract = CHECK_MD.read_text(encoding="utf-8")
assert contract.startswith("# CHECK:")

header = f"""# Receipt (ready) — Step 1 CHECK handoff, scout snapshot pinned; packaging only

## 0. Source reconciliation (resolved)

Scout snapshot bodies supplied by the driver in this dispatch (complete
literal texts from ses_d495b6661ffeEL6Y7DwKgMSMLM, BEGIN/END delimiters not
content) are pinned verbatim at .pdca/issue-104-105/rv1/scout-issue-104.md
and .pdca/issue-104-105/rv1/scout-issue-105.md, and reproduced inline below.
Comparison against the executor's REST API bodies (logs/rest-issue-*.json;
gh view bodies already proven byte-equal to REST in
logs/issue-body-compare.log). Full data: logs/scout-compare.log.
Labels are exact: raw byte identity and normalized text identity are
reported separately, because scout presented the texts in markdown fenced
blocks while raw API records may carry CRLF/trailing-newline metadata.

- #104: raw_byte_identity={str(r104['raw_equal']).lower()}
  (supplied sha256 {r104['supplied_sha256']} vs API sha256 {r104['api_sha256']});
  normalized_text_identity(CRLF->LF, trailing-newline-insensitive)=true
  (both {r104['supplied_norm_sha256']}); API state={r104['state']},
  updated_at={r104['updated_at']}, comments={r104['comments']}.
- #105: raw_byte_identity={str(r105['raw_equal']).lower()}
  (supplied sha256 {r105['supplied_sha256']} vs API sha256 {r105['api_sha256']});
  normalized_text_identity(CRLF->LF, trailing-newline-insensitive)=true
  (both {r105['supplied_norm_sha256']}); API state={r105['state']},
  updated_at={r105['updated_at']}, comments={r105['comments']}.

Conclusion: no unresolved source mismatch (any raw-byte difference is
limited to CRLF/trailing-newline fence metadata, as labeled above; the
texts themselves are identical). Required originals are reachable in this
file and through the exact .pdca references in the brief. This receipt
supersedes check-receipt-step1.md for routing; that file, the frozen
candidate and all counters are preserved unchanged.

## Immutable source preamble

User request: «pdca 104 105 автономно автокомит от релизной ветки 2».

## TASK (verbatim, as supplied by the driver; governing, not a revision)

{task_block}

## CAMPAIGN RULES (verbatim, as supplied by the driver; governing, not a revision)

{rules_block}

## REPORT BACK (verbatim, as supplied by the driver; governing, not a revision)

{report_block}

## Issue bodies — pinned scout snapshot (verbatim; delimiters are not content)

--- BEGIN 104 ---
{r104['supplied'].strip(chr(10))}
--- END 104 ---
--- BEGIN 105 ---
{r105['supplied'].strip(chr(10))}
--- END 105 ---

"""

brief = f"""

## Cycle brief

mode: candidate

- Receipt kind: transport/reconciliation packaging only — no new attempt,
  no candidate change, no acceptance, no commit, no new tests.
- Task (original, verbatim): «pdca 104 105 автономно автокомит от релизной ветки 2»
- Governing verbatim blocks: TASK / CAMPAIGN RULES / REPORT BACK above;
  pinned scout issue bodies above (files scout-issue-104.md /
  scout-issue-105.md) with the §0 labeled comparison result.
- Worktree: /home/alex/sources/kolt-lang-worktrees/issue-104-105
- Status path: .pdca/status/issue-104-105.md
- Evidence root: .pdca/issue-104-105/rv1/
- Form/scope: pdca-incremental campaign issue-104-105, Step 1 only.
- Counters (from status; verify against it): Cycle N=1, Plan revision r=1,
  Attempt n=1/3, contract rv1. Defect history: none.
- Criteria sources (exact refs): verbatim blocks and pinned scout bodies in
  this file; PLAN r1 .pdca/issue-104-105/rv1/plan-r1.md (§Приёмка шага 1,
  B1–B4); logs/issue-body-compare.log (gh==REST); logs/scout-compare.log
  (scout vs API, this dispatch).
- Frozen candidate (unchanged): .pdca/issue-104-105/rv1/baseline-b1-b4.md
  sha256 c0e07f4b69033f7f0a9c28149f35e10228e7fb82293137939b28462ff3bc35f1
  at HEAD a35bd10c25993937e578e981adc92c2c908fc7a4 (branch
  experiment/104-105-native-async). Preparation r1 and PLAN r1 unchanged.
- Evidence pointers: logs/b1-git.log; logs/b2-inventory.log;
  logs/b1-verify-frontend.log (exit 0; Passed 32/32; full gate NOT run);
  logs/collect-inventory.out.log; logs/issue-body-compare.log;
  logs/scout-compare.log.
- Frozen Git policy (per CAMPAIGN RULES above): AUTOCOMMIT local commits on
  experiment/104-105-native-async after CHECK-accepted steps only; NO push,
  NO PR, NO issue writes/comments, NO merges; never push to main; online
  publication needs user review of exact content+destination and explicit
  approval. No commit created by this packaging.
- Known limitations (judge transparently): LLVM C++ dev toolchain absent;
  JDK absent; full product/gate not built/run (frontend component only) —
  recorded in candidate. Source equivalence: RESOLVED per §0 (normalized
  text identity; raw-byte label separate).
- Executor exposed binding (self-report only): provider opencode-go,
  model muse-ember-1.1. CHECK independence is the driver's to verify from
  trusted run metadata.
- Previous findings: none. Preserved packets: check-handoff-step1.md,
  check-receipt-step1.md (both unchanged).

<!-- end CHECK handoff -->
"""

if OUT.exists():
    raise SystemExit(f"refusing to overwrite: {OUT}")
OUT.write_text(header + contract.rstrip() + "\n" + brief, encoding="utf-8")

back = OUT.read_text(encoding="utf-8")
checks = {
    "preamble": "«pdca 104 105 автономно автокомит от релизной ветки 2»" in back,
    "task_block": "NO C++ co_await" in back,
    "rules_block": "AUTOCOMMIT: local commits" in back,
    "report_block": "No publication claims." in back,
    "scout_104": "--- BEGIN 104 ---" in back and "## Decision to inform" in back,
    "scout_105": "--- BEGIN 105 ---" in back and "## Mandatory cross-thread resumption" in back,
    "resolved_label": "no unresolved source mismatch" in back,
    "full_contract": "# CHECK:" in back and "## Retrospective mode (ACT)" in back,
    "brief": "mode: candidate" in back,
    "end_marker": back.rstrip().endswith("<!-- end CHECK handoff -->"),
}
for name, ok in checks.items():
    print(f"{name}: {ok}")
print(f"receipt: {OUT.relative_to(ROOT)} bytes={OUT.stat().st_size} sha256={sha(back)}")
if not all(checks.values()):
    raise SystemExit("receipt read-back FAILED")
print("read-back OK; READY receipt emitted")
