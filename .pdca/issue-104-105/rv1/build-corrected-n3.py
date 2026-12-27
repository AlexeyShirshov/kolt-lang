#!/usr/bin/env python3
"""Build the distinct n=3 corrected candidate from the frozen n=2 file.

Patches only: title/intro chain, the LLVM-free achievable-scope paragraph
(key B3-llvm-free-scope), the B4 freeze paragraph, and the fix-record table
(two new keys). Asserts every replacement hits exactly once. Reads the n=2
candidate; never writes it. Output: baseline-b1-b4-corrected-n3.md.
"""
import hashlib
import sys
from pathlib import Path

ROOT = Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105")
EV = ROOT / ".pdca/issue-104-105/rv1"
SRC = EV / "baseline-b1-b4-corrected.md"
OUT = EV / "baseline-b1-b4-corrected-n3.md"

text = SRC.read_text(encoding="utf-8")

# --- 1. title + intro (slice up to ## B1) ------------------------------------
i = text.index("## B1")
new_intro = """# Step 1 baseline — B1–B4, CORRECTED candidate (attempt n=3; B3 scope + B4 checkpoint)

Chain of frozen candidates (each preserved unchanged): original
`baseline-b1-b4.md` (sha256 `c0e07f4b69033f7f0a9c28149f35e10228e7fb82293137939b28462ff3bc35f1`)
→ corrected n=2 `baseline-b1-b4-corrected.md`
(sha256 `0e621cff38dd6917f84e4348032f0090ca71ce8b20f940dcc893cef7df10532d`;
its two B3 fixes confirmed at recheck, no recurrence) → this distinct n=3
file. This correction fixes only the two new confirmed keys of
`check-report-step1-recheck-n2.md`: `B3-llvm-free-scope` (candidate text
below) and `B4-checkpoint-current-attempt` (fixed in the status record
itself; see §B4). B1, B2 and the previously confirmed B3 substance are
carried by exact reference without rerun. Counters: N=1, r=1, n=3/3, rv1.
HEAD `a35bd10c25993937e578e981adc92c2c908fc7a4`.

"""
text = new_intro + text[i:]

# --- 2. LLVM-free achievable scope (key B3-llvm-free-scope) ------------------
old_scope = """- Next independently achievable result: LLVM provisioning decision +
  standalone #104 skeleton. Without LLVM, only inventory/decomposition and
  a libuv host skeleton are preparable (proposed probe, not run here)."""
new_scope = """- Next independently achievable results: the LLVM provisioning decision
  and the standalone #104 skeleton. Per PLAN r1 (§Ограничения:
  «Если LLVM недоступен»), the LLVM-free achievable parts of #104 are:
  inventory, decomposition, libuv host skeleton, IR-text/analysis, and the
  ownership model. None of these is excluded; none is required to be
  executed within Step 1 (this step is preparation/baseline only). What
  remains blocked without an LLVM C++ toolchain is the IRBuilder generator
  build/link, module verification, coroutine lowering, native object
  emission/link, and any native run."""
assert text.count(old_scope) == 1, "scope paragraph not found exactly once"
text = text.replace(old_scope, new_scope)

# --- 3. B4 freeze paragraph ---------------------------------------------------
old_b4 = """libuv
host skeleton are preparable (proposed probe, not run here)."""
# (already replaced above; B4 paragraph below is separate)
old_freeze = """the .NET frontend component was built/tested). At this n=2 freeze the
updated status is copied (not moved) to the same primary-authorized
external checkpoint path; the copy is recorded separately in
`logs/external-checkpoint-copy-n2.log` (source/destination, command+exit,
both SHA-256, UTC). The prior B4 attestation binds only to the previous
status SHA and is NOT assumed to apply; fresh primary attestation of the
new pair is required before recheck relies on B4. No ready recheck packet
is emitted by this correction itself."""
new_freeze = """the .NET frontend component was built/tested). At this n=3 freeze the
updated status — whose §Checkpoint current-attempt contradiction is fixed
in this same correction — is copied (not moved) to the same
primary-authorized external checkpoint path; the copy is recorded
separately in `logs/external-checkpoint-copy-n3.log`
(source/destination, command+exit, both SHA-256, UTC). The prior B4
re-attestation binds only to status sha256
`f4d376f383c174d744e99560ccb7cb3e13b20666ebde0c5561f933143d5d1730` (n=2 pair)
and is NOT assumed to apply; fresh primary attestation of the new pair is
required before recheck relies on B4. No ready recheck packet is emitted
by this correction itself."""
assert text.count(old_freeze) == 1, "B4 freeze paragraph not found exactly once"
text = text.replace(old_freeze, new_freeze)

# --- 4. fix record: mark prior confirmed + append two new keys ---------------
old_row1 = "| `B3-managed-await-boundary` | N=1/r=1/n=1, confirmed, 0 prior fixes | B3 rewritten: managed await correctly attributed to `dll2klib`-synthesized `await` bridge + general awaitable pattern + existing awaitable tests; explicit non-proof of the #105 native end-to-end sample |"
new_row1 = "| `B3-managed-await-boundary` | N=1/r=1/n=1, confirmed, 0 prior fixes | B3 rewritten: managed await correctly attributed to `dll2klib`-synthesized `await` bridge + general awaitable pattern + existing awaitable tests; explicit non-proof of the #105 native end-to-end sample. Confirmed at recheck n=2; no recurrence |"
assert text.count(old_row1) == 1
text = text.replace(old_row1, new_row1)
old_row2 = "| `B3-native-gap-evidence` | N=1/r=1/n=1, confirmed, 0 prior fixes | B3 rewritten: the two `src/compiler` hits correctly identified as `PsiRawFirBuilder`; native-backend absence scoped to searched area only, no global claim |"
new_row2 = old_row2[:-1] + ". Confirmed at recheck n=2; no recurrence |"
assert text.count(old_row2) == 1
text = text.replace(old_row2, new_row2)
text = text.rstrip("\n") + "\n" + \
    "| `B3-llvm-free-scope` | N=1/r=1/n=2, confirmed, 0 prior fixes | B3 rewritten: LLVM-free achievable parts aligned to PLAN r1 (inventory, decomposition, libuv host skeleton, IR-text/analysis, ownership model); none excluded, none required within Step 1 |\n" + \
    "| `B4-checkpoint-current-attempt` | N=1/r=1/n=2, confirmed, 0 prior fixes | Status §Checkpoint reconciled to live coordinates (current attempt, completed CHECKs named, resume = fresh attestation → recheck packet); candidate §B4 updated to the n=3 freeze copy |\n"

if OUT.exists():
    raise SystemExit(f"refusing to overwrite: {OUT}")
OUT.write_text(text, encoding="utf-8")
digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
print(f"wrote {OUT.relative_to(ROOT)} bytes={OUT.stat().st_size} sha256={digest}")
for needle in ["IR-text/analysis", "B3-llvm-free-scope", "B4-checkpoint-current-attempt",
               "no recurrence", "external-checkpoint-copy-n3.log"]:
    print(f"{needle}: {needle in text}")
