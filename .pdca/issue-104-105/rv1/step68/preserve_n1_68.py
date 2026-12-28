import pathlib, hashlib, shutil, datetime
root=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105')
s68=root/'.pdca/issue-104-105/rv1/step68'
snap=s68/'n1-snapshots'; snap.mkdir(exist_ok=True)
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
now=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
files=['final-report-105.md','do-report-step68.md','check-packet-step68-pending-attestation.md','check-receipt-step68-ready.md','verify68.py','build_packet68.py','make_ready68.py','freeze_status68.py','copy_checkpoint_freeze68.py','logs/verify-step68.log','logs/external-checkpoint-copy-freeze-step68.log']
lines=[f"n1-snapshots Step 68 preserved before corrective n=2 edits UTC={now}"]
for rel in files:
    src=s68/rel
    if not src.exists(): lines.append(f"MISSING {rel}"); continue
    dst=snap/rel; dst.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src,dst)
    lines.append(f"{rel} sha256={sha(src)} size={src.stat().st_size} -> n1-snapshots/{rel} sha256={sha(dst)} match={sha(src)==sha(dst)}")
lines.append("defect key step68-native-progress-window-classification first confirmed CHECK n=1/3 (ses_d44c7aed9ffe7kyut357TCOXyT); fixes applied before this snapshot: 0")
(snap/'manifest.log').write_text("\n".join(lines)+"\n",encoding='utf-8')
print("\n".join(lines))
print(f"manifest sha256={sha(snap/'manifest.log')}")
