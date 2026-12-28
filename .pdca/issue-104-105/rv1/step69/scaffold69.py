#!/usr/bin/env python3
"""Step 69 scaffold: copy the accepted step-39 fix-2 generation-aware
prototype line (compiler, bridge, sample, fixture-cancel, inspector)
byte-identical into step69/proto/, and the step-39 probe host into
proto/host69/ (modified afterwards by patch_host69.py for mode
g1reuse). Source step-39 artifacts are never modified. Records a
sha256 identity log under logs/."""
import datetime, hashlib, os, shutil, sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S39 = WT + "/.pdca/issue-104-105/rv1/step39"
S69 = WT + "/.pdca/issue-104-105/rv1/step69"
PROTO = S69 + "/proto"
LOGS = S69 + "/logs"

COPIES = [
    ("compiler/kolt_repeat_native.py", "proto/compiler/kolt_repeat_native.py"),
    ("bridge/bridge.c", "proto/bridge/bridge.c"),
    ("samples/migrationawait.kolt", "proto/samples/migrationawait.kolt"),
    ("fixture-cancel/Reader.cs", "proto/fixture-cancel/Reader.cs"),
    ("fixture-cancel/InteropProbe.csproj", "proto/fixture-cancel/InteropProbe.csproj"),
    ("inspector/Program.cs", "proto/inspector/Program.cs"),
    ("inspector/Step39Inspector.csproj", "proto/inspector/Step39Inspector.csproj"),
    ("round1-probehost/Program.cs", "proto/host69/Program.cs"),
    ("round1-probehost/ProbeHost.csproj", "proto/host69/ProbeHost.csproj"),
]

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

os.makedirs(LOGS, exist_ok=True)
failures = []
lines = [f"# step69 scaffold identity recorded_utc={now()}"]
for src_rel, dst_rel in COPIES:
    src = os.path.join(S39, src_rel)
    dst = os.path.join(S69, dst_rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    ss, ds = sha(src), sha(dst)
    ok = ss == ds
    lines.append(f"{src_rel} -> {dst_rel} src_sha256={ss} dst_sha256={ds} identical={ok} size={os.path.getsize(dst)}")
    if not ok:
        failures.append(dst_rel)
with open(os.path.join(LOGS, "scaffold69-identity.log"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines) + "\n")
    fh.write(f"failures={failures}\n")
print("\n".join(lines))
print(f"failures={failures}")
sys.exit(1 if failures else 0)
