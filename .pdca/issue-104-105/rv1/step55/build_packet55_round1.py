#!/usr/bin/env python3
"""Assemble Step 55 evidence-round1 RECHECK packet (PENDING attestation):
original candidate pins + round-1 harness/evidence pins, evidence index,
full check.md + coder/dotnet overlays + frozen PLAN verbatim. Reuses the
frozen pending packet pins by parsing them (must all match live files).
Candidate unchanged. End marker last line. Read-back verified."""
import hashlib, os, re
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S55 = WT + "/.pdca/issue-104-105/rv1/step55"
EV = S55 + "/evidence-round1"
OUT = S55 + "/check-packet-step55-recheck-pending-attestation.md"
ORIG_PACKET = S55 + "/check-packet-step55-pending-attestation.md"
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
def rd(p):
    return open(p, encoding="utf-8").read()
PLAN = WT + "/.pdca/issue-104-105/rv1/plan-step55-boundary.md"
assert sha(PLAN) == "d164d8653ee2c43406e62939fd6f2d85abeddf745230c46e1f469e79e20f0a90"
assert sha(ORIG_PACKET) == "1319d694d6f3b1d61968e0a94d8d236caa106f02bf54f75249ae3b2c04490ea6"
SES = os.environ.get("OPENCODE_SESSION_ID", "")

orig_text = open(ORIG_PACKET, encoding="utf-8").read()
orig_pins = re.findall(r"^- (\S+) ([0-9a-f]{64})(?=\s|$)", orig_text, re.M)
assert len(orig_pins) >= 40, len(orig_pins)
SUPERSEDED = {"do-report-step55.md": "5253bd648680862e4ee1e012620d46e8170424fa1b581e18c9831eb352efad6e"}
for rel, expected in orig_pins:
    p = S55 + "/" + rel
    want = SUPERSEDED.get(rel, expected)
    assert os.path.isfile(p) and sha(p) == want, (rel, sha(p) if os.path.isfile(p) else "MISSING", want)
print(f"original packet pins re-verified live: {len(orig_pins)}")

def J(*parts):
    p = S55 + "/" + "/".join(parts)
    assert os.path.isfile(p), p
    return sha(p)

extra_pins = [
    ("check-report-step55-r1.md", J("check-report-step55-r1.md")),
    ("do-report-step55.md", J("do-report-step55.md")),
    ("evidence-round1-step55.md", J("evidence-round1-step55.md")),
    ("n1-snapshots/manifest.log", J("n1-snapshots", "manifest.log")),
    ("n1-snapshots/status-n1-frozen.md", J("n1-snapshots", "status-n1-frozen.md")),
    ("n1-snapshots/do-report-step55-n1.md", J("n1-snapshots", "do-report-step55-n1.md")),
    ("evidence-round1/host-handoff/Program.cs", J("evidence-round1", "host-handoff", "Program.cs")),
    ("evidence-round1/transform_round1_55.py", J("evidence-round1", "transform_round1_55.py")),
    ("evidence-round1/fix_round1_first_attempt.py", J("evidence-round1", "fix_round1_first_attempt.py")),
    ("evidence-round1/fix_round1_first_attempt2.py", J("evidence-round1", "fix_round1_first_attempt2.py")),
    ("evidence-round1/run_round1_55.py", J("evidence-round1", "run_round1_55.py")),
    ("evidence-round1/verify_round1_55.py", J("evidence-round1", "verify_round1_55.py")),
    ("evidence-round1/fixture-pending/Reader.cs", J("evidence-round1", "fixture-pending", "Reader.cs")),
    ("evidence-round1/fixture-inline/Reader.cs", J("evidence-round1", "fixture-inline", "Reader.cs")),
    ("evidence-round1/host-before/HandoffBeforeHost.csproj", J("evidence-round1", "host-before", "HandoffBeforeHost.csproj")),
    ("evidence-round1/host-inline/HandoffInlineHost.csproj", J("evidence-round1", "host-inline", "HandoffInlineHost.csproj")),
    ("evidence-round1/logs/run-step55-handoff-before-preservation.log", J("evidence-round1", "logs", "run-step55-handoff-before-preservation.log")),
    ("evidence-round1/logs/run-step55-handoff-inline-preservation.log", J("evidence-round1", "logs", "run-step55-handoff-inline-preservation.log")),
    ("evidence-round1/logs/verify-round1-step55.log", J("evidence-round1", "logs", "verify-round1-step55.log")),
    ("evidence-round1/logs/summary.log", J("evidence-round1", "logs", "summary.log")),
    ("evidence-round1/logs/candidate-binding.log", J("evidence-round1", "logs", "candidate-binding.log")),
    ("evidence-round1/logs/candidate-binding-after.log", J("evidence-round1", "logs", "candidate-binding-after.log")),
    ("evidence-round1/logs/first-failed/build-host-before.log", J("evidence-round1", "logs", "first-failed", "build-host-before.log")),
    ("evidence-round1/logs/first-failed2/build-host-before.log", J("evidence-round1", "logs", "first-failed2", "build-host-before.log")),
    ("build_packet55_round1.py", J("build_packet55_round1.py")),
    ("freeze_round1_status55.py", J("freeze_round1_status55.py")),
    ("evidence-round1/copy_checkpoint_round1_55.py", J("evidence-round1", "copy_checkpoint_round1_55.py")),
]

header = f"""# CHECK packet — Step 55 evidence round 1 (PENDING recheck attestation; NOT a ready receipt)

Status: PENDING attestation of the round-1 freeze checkpoint pair by primary.
Ready recheck receipt is issued only after that attestation; do not run recheck CHECK from
this pending packet. Sole writer Step 55: {SES},
N=55/r=1/n=1/3, manual, overlay pdca-dotnet (inherits pdca-coder).
Frozen PLAN: .pdca/issue-104-105/rv1/plan-step55-boundary.md sha256 {sha(PLAN)}.
Round-1 basis: check-report-step55-r1.md sha256 {sha(S55 + '/check-report-step55-r1.md')}
(CHECK `not accepted` at n=1/3, evidence-only route `CHECK → DO` round 1:
105-ASYNC-OUTCOME-1..3 met; PLAN preservation of accepted `before`/`inline`
handoff variants unverified; candidate/library/counters unchanged by this round).
Original freeze pair opened against: 87b9dc9d277ea3e8511bfdaa67a1e068be399adc56234286eafc6ffda57d502e.
Original pending packet pins were re-verified live by this builder ({len(orig_pins)} pins).

## Candidate + round-1 identity (exact files CHECK must judge)

"""
pin_lines = [f"- {rel} {SUPERSEDED.get(rel, exp)}" for rel, exp in orig_pins]
pin_lines += [f"- {rel} {exp}" for rel, exp in extra_pins]
header += "\n".join(pin_lines) + f"""

## Evidence index (round 1 additions; original evidence unchanged)

- check-report-step55-r1.md (literal CHECK: 105-ASYNC-OUTCOME-1..3 met; PLAN:17 preservation unverified for before/inline; nonblocking DO claim-order wording note)
- evidence-round1-step55.md (round-1 evidence report: harness binding, both preservation traces, claim-order correction, snapshots)
- evidence-round1/logs/run-step55-handoff-before-preservation.log (exit 0: yield Pending -> gate before ack -> stage=4 deferred trampoline_outcome=1 dummy0 on pool thread, no resume/extract before ack -> ack on A origin=2 ack_payload=42 outcome=0, stage=2 result=42, probe_after=A, cleanup once, retired outcome=2)
- evidence-round1/logs/run-step55-handoff-inline-preservation.log (exit 0: REGISTER_INLINE_GATE inside registration on A -> inline continuation stage=4 deferred before suspend -> HOST_YIELD_OBSERVED Completed/outcome=1/acked=0 -> ack origin=2 payload=42 outcome=0 stage=2 result=42, cleanup once, retired outcome=2)
- evidence-round1/host-handoff/Program.cs + transform_round1_55.py (Step 30 host adapted only to two-channel ABI + 9 callbacks; ordering logic unchanged) + fixture-inline (Step 30) / fixture-pending (byte-identical to candidate fixture)
- evidence-round1/logs/candidate-binding.log + candidate-binding-after.log (lib c424b4a9… and compiler 4ba95a38… match before and after runs; candidate not rebuilt)
- evidence-round1/logs/first-failed/ + first-failed2/ (harness build CS0103 logs; host-log-only fixes, candidate untouched)
- evidence-round1/logs/verify-round1-step55.log (54/54 PASS: pins, ordering gate<ack / gate-inside-registration<continuation<registered, stage=4 no-resume, stage=6<extract<stage=2=42, exactly-once cleanup/retired)
- n1-snapshots/manifest.log (pre-round snapshots: status 87b9dc9d…, do-report b4ce1fd3…, packet 1319d694…, receipt 78f4ada6…; do-report claim-order sentence corrected in place, original preserved there)
- Original evidence index of the frozen packet (logs/run-outcome-*.log etc.) is carried by the re-verified original pins above; target extreme runs were NOT rerun in this round.

## Proving routes suggested for recheck CHECK (CHECK owns the verdict)

- Preservation (PLAN:17, the round-1 gap): `before` — publication before ack defers without resume (stage=4 claim=0/resume_count=0, trampoline_outcome=1 dummy payload, HOST_DEFERRED_OBSERVED acked=0), then ack claims exactly once (origin=2, ack_outcome=0 ack_payload=42, stage=2 result=42, probe_after on A = ack-path resume of the same frame); `inline` — gate inside the still-unreturned registration callback on A (REGISTER_INLINE_GATE_BEFORE/DONE, continuation entered inline before CONTINUATION_REGISTERED completes), defers before coro.suspend (stage=4 on A), yield observed Completed/outcome=1/acked=0, ack claims once origin=2 payload 42. Both: exactly one continuation enter, one extract (35), claim=1/resume_count=1, destroys=2 tokenRelease=1/0, retired probes outcome=2 after closure. Successful 42 through the new ABI in both orderings; classification by outcome channel only.
- Candidate binding: verify_round1_55.py pins candidate lib/compiler/host/observation unchanged and harness sources; candidate-binding logs show lib hash identical before/after; n1 snapshots pin the pre-round status/do-report/packet/receipt bytes.
- Original criteria 105-ASYNC-OUTCOME-1..3 remain as judged in check-report-step55-r1.md (met) on the unchanged round-0 evidence; this round adds only preservation evidence and the do-report claim-order wording correction. Compatibility: original compat logs unchanged (pins above); no tracked change outside .pdca/.

## Full texts below (base check.md, pdca-coder, pdca-dotnet, frozen PLAN)

"""
parts = [header,
         "===== pdca references/check.md =====\n" + rd("/home/alex/.agents/skills/pdca/references/check.md"),
         "===== pdca-coder SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-coder/SKILL.md"),
         "===== pdca-dotnet SKILL.md =====\n" + rd("/home/alex/.agents/skills/pdca-dotnet/SKILL.md"),
         "===== frozen PLAN step55 boundary (verbatim) =====\n" + rd(PLAN),
         "<!-- end CHECK handoff -->"]
text = "".join(p if p.endswith("\n") else p + "\n" for p in parts)
open(OUT, "w", encoding="utf-8").write(text)
disk = open(OUT, encoding="utf-8").read()
assert disk == text and disk.splitlines()[-1] == "<!-- end CHECK handoff -->"
print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} orig_pins={len(orig_pins)} extra_pins={len(extra_pins)} last_line_ok=True")
