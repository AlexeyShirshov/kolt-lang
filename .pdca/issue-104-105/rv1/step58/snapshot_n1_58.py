#!/usr/bin/env python3
"""Step 58 corrective (n=2) preservation: snapshot the frozen n=1
candidate/evidence BEFORE any corrective edit or rerun. Copies key
n=1 artifacts into step58/n1-snapshots/ and writes manifest.log with
sha256 of every snapshot file plus the n=1 candidate binding hashes.
Asserts the known n=1 pins before copying (hold on mismatch)."""
import hashlib, os, shutil
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S58 = WT + "/.pdca/issue-104-105/rv1/step58"
SNAP = S58 + "/n1-snapshots"
os.makedirs(SNAP, exist_ok=True)

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

PINS_N1 = {
    "compiler/kolt_unifiedfault_native.py": "bf76af19a88d9d20e88219395cb29ecde3d57789b3839f373c9008d0b41a458e",
    "build/generated/ManagedCaller.cs": "fa12f0af1bd77f6b4842e4a88bf9f117b26dbdd541a4d4693e9a5bbeff11084e",
    "build/libunifiedfault.so": "499d408d76a8a08c76788d3c0fafdd58ffc0e29ab883e75fc44bd0716009e5c0",
    "build/generated-out/UnifiedFaultGenerated.dll": "19aa7d2bf27f00b6ef1916d2b744ed689bdc83546349c589dd81e25451a8e883",
    "build/unifiedfault.ll": "65cf36689b6c398bc2a1f625d5befcc95133b159bb4d2414c616cf58912bfcb4",
    "do-report-step58.md": "6ffe67eaa77d5878001ed2c48add788d1cfcc25c21a8a42818fd99a8a308cfd9",
    "check-packet-step58-pending-attestation.md": "b24e34d67c9b645c5a935ddb150544ee6f089fe12b1f1f39f3cbc8fab7170523",
    "check-receipt-step58-ready.md": "b38915eb3b07568d10705ab035dc2e4fb68163c7aebed2c9d36ba4cdcf97e169",
    "check-receipt-step58-recheck-ready.md": "7346ebd28de42ae76bafaf252f4895eb3b2d385aa90e3b3104eefe2b679dd8a8",
    "logs/verify-step58.log": "720b87ab602ea6898f0153b42c7496b0876d49f5da0fcda158a2dadb20b13a87",
    "evidence-round1/runs/run-diag-seed41-badmessage.log": "0082adf0a64ed0f17362e4580af146fa0feef1ac79ae1bde64233eaed24b9a96",
    "evidence-round1/evidence-report-step58-round1.md": "2c836e3fdc5168a6353fcc6532f601f41fdcb28dbd9c1586a17670f33026b558",
}
for rel, want in PINS_N1.items():
    got = sha(os.path.join(S58, rel))
    assert got == want, (rel, got, want)

COPIES = [
    ("do-report-step58.md", "do-report-step58-n1.md"),
    ("check-packet-step58-pending-attestation.md", "check-packet-step58-pending-attestation-n1.md"),
    ("check-receipt-step58-ready.md", "check-receipt-step58-ready-n1.md"),
    ("check-receipt-step58-recheck-ready.md", "check-receipt-step58-recheck-ready-n1.md"),
    ("observation-step58.md", "observation-step58-n1.md"),
    ("compiler/kolt_unifiedfault_native.py", "kolt_unifiedfault_native-n1.py"),
    ("build/generated/ManagedCaller.cs", "ManagedCaller-n1.cs"),
    ("logs/verify-step58.log", "verify-step58-n1.log"),
    ("logs/unifiedfault-summary.log", "unifiedfault-summary-n1.log"),
    ("evidence-round1/runs/run-diag-seed41-badmessage.log", "run-diag-seed41-badmessage-negative-n1.log"),
    ("evidence-round1/evidence-report-step58-round1.md", "evidence-report-step58-round1-n1.md"),
    ("evidence-round1/logs/diag-summary.log", "diag-summary-round1-n1.log"),
]
for src_rel, dst_name in COPIES:
    shutil.copyfile(os.path.join(S58, src_rel), os.path.join(SNAP, dst_name))

lines = []
lines.append("# step58 n=1 snapshots manifest (preserved before corrective n=2 edits/reruns)")
lines.append("# snapshot file -> sha256 of snapshot copy (must equal n=1 source pin)")
for _src, dst_name in COPIES:
    p = os.path.join(SNAP, dst_name)
    lines.append(f"{sha(p)}  .pdca/issue-104-105/rv1/step58/n1-snapshots/{dst_name}")
lines.append("# n=1 candidate bindings (live files at snapshot time; corrective rerun may change compiler/generated/capability/dll)")
for rel, want in PINS_N1.items():
    lines.append(f"{want}  .pdca/issue-104-105/rv1/step58/{rel}")
lines.append("# negative diagnostic baseline: evidence-round1/runs/run-diag-seed41-badmessage.log sha256 0082adf0a64ed0f17362e4580af146fa0feef1ac79ae1bde64233eaed24b9a96 (SIGABRT exit=-6, conversion interrupted at Message read) preserved verbatim above and in place")
open(os.path.join(SNAP, "manifest.log"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(f"snapshot_n1 OK files={len(COPIES)} manifest_sha256={sha(os.path.join(SNAP, 'manifest.log'))}")
