import pathlib, hashlib, datetime, subprocess, sys, json
root=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105')
rv1=root/'.pdca/issue-104-105/rv1'
step68=rv1/'step68'
logs=step68/'logs'; logs.mkdir(exist_ok=True)
out=[]
def log(s=""):
    out.append(s); print(s)
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def git(*args):
    r=subprocess.run(['git',*args],cwd=root,capture_output=True,text=True)
    return r.returncode, r.stdout.strip(), r.stderr.strip()
now=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
log(f"verify68_n2 UTC={now} argv=python3 .pdca/issue-104-105/rv1/step68/verify68_n2.py (cwd worktree root)")
rc,head,_=git('rev-parse','HEAD'); log(f"HEAD={head} rc={rc}")
rc,branch,_=git('branch','--show-current'); log(f"branch={branch} rc={rc}")
fails=[]
def check(cond,label):
    log(f"{'PASS' if cond else 'FAIL'}: {label}")
    if not cond: fails.append(label)

# pinned full hashes (known from attestation / prior accepted pins)
PINS={
 'plan-step68-boundary.md':'0dbf84a1c91d9ce16a702a10f206520765dbcf66c239c95ae882dcd2346d53e6',
 'step23/final-report-104.md':'d3b0bb45c81aa765dcda3624b4e678dd882d629c9e9872dc152ad7d0272a72a8',
 'step23/check-report-step23-accepted.md':'8e9958e3e4998d45d331697f57437980cfeaae429dda1ad5a6c476909d2727e4',
}
for rel,exp in PINS.items():
    p=rv1/rel
    if not p.exists(): check(False,f"pin exists {rel}"); continue
    h=sha(p); check(h==exp,f"pin sha256 {rel} = {h[:12]}… (expected {exp[:12]}…)")

# existence + hash record for originals and key accepted artifacts
KEYS=['plan-r1.md','scout-issue-104.md','scout-issue-105.md','check-receipt-step1-ready.md','baseline-b1-b4-corrected-n3.md','check-report-step1-accepted.md']
for rel in KEYS:
    p=rv1/rel; check(p.exists() and p.stat().st_size>0, f"exists {rel} size={p.stat().st_size if p.exists() else -1} sha={sha(p)[:12] if p.exists() else '-'}")

# per-step accepted artifacts 2..67
missing=[]
for i in range(2,68):
    d=rv1/f'step{i}'
    # check-report accepted candidates
    cands=[d/f'check-report-step{i}-accepted.md']
    # step28,38,39,40,42,55,58,59 have corrective accepted naming variations; accept any check-report*-accepted*.md
    found=sorted(d.glob('check-report*-accepted*.md')) if d.exists() else []
    if i==23:
        found=[d/'final-report-104.md', d/'check-report-step23-accepted.md']
    obs=sorted(d.glob('observation-step*.md')) if d.exists() else []
    if not found:
        missing.append(f"step{i}: no accepted check")
    if i>=9 and i!=23 and not obs:
        missing.append(f"step{i}: no observation")
    log(f"step{i}: accepted={[p.name for p in found]} obs={[p.name for p in obs][:2]}")
check(not missing, f"per-step accepted+observation present 2..67 missing={missing}")

# anchors in accepted observations (exact substrings copied from those files)
ANCHORS=[
 ('step38/observation-step38.md', '248 байт'),
 ('step38/observation-step38.md', '160 байт'),
 ('step44/observation-step44.md', '+8.181'),
 ('step44/observation-step44.md', 'INCONCLUSIVE'),
 ('step42/observation-step42.md', '27392'),
 ('step42/observation-step42.md', '30208'),
 ('step43/observation-step43.md', '16 847 124'),
 ('step43/observation-step43.md', 'edge-uncertain'),
 ('step45/observation-step45.md', '+6.197'),
 ('step45/observation-step45.md', '+8.010'),
 ('step45/observation-step45.md', 'crossover не установлен'),
 ('step40/observation-step40.md', '6007'),
 ('step29/observation-step29.md', '105-MIGRATION'),
 ('step46/observation-step46.md', '0xDEADBEEF'),
 ('step39/observation-step39.md', 'generation-aware'),
 ('step55/observation-step55.md', 'HOST_RETIRED_PROBE'),
 ('step23/final-report-104.md', 'NO-GO'),
]
for rel,needle in ANCHORS:
    p=rv1/rel
    ok=p.exists() and needle in p.read_text(encoding='utf-8',errors='replace')
    check(ok, f"anchor {rel} contains {needle!r}")

# report anchors + forbidden overclaims
rep_text=(step68/'final-report-105.md').read_text(encoding='utf-8')
for needle in ['105-FINAL-RESULT','+8.181','16 847 124','INCONCLUSIVE' ,'G1','105-M1','105-S2','39–76']:
    # 43 number in report uses narrow spaces; check either
    ok = needle in rep_text or (needle=='16 847 124' and '16 847 124' in rep_text)
    check(ok, f"final-report contains {needle!r}")
for bad in ['общая потокобезопасность доказана','конкурентная ABA-безопасность доказана','production backend готов','production-ready backend утверждён']:
    check(bad not in rep_text, f"final-report absent forbidden claim {bad!r}")


# --- corrective n=2 anchors (defect step68-native-progress-window-classification) ---
for needle in ['425/444 окон со строго засчитанными метками','по всем 444 окнам','по подмножеству из 425 окон со строго засчитанными метками']:
    check(needle in rep_text, f"final-report corrected contains {needle!r}")
for bad in ['**425/444 окон с прогрессом**','по окнам с прогрессом','verify68-summary.log']:
    check(bad not in rep_text, f"final-report corrected absent {bad!r}")
n1rep=step68/'n1-snapshots/final-report-105.md'
check(n1rep.exists() and sha(n1rep)=='a7624e256eb435811e0ab42397ba2c2fb5f44814549e7c33ce9e87ef9e01552f', "n1 snapshot report preserved a7624e25…")
wglog=step68/'logs/wg104-preserved-step68.log'
check(wglog.exists() and 'compared=1001 divergences=0' in wglog.read_text(encoding='utf-8'), "wg104 round1 compared=1001 divergences=0")
chk=step68/'check-report-step68-r1.md'
check(chk.exists() and 'step68-native-progress-window-classification' in chk.read_text(encoding='utf-8'), "CHECK r1 pinned with defect key")

# git compat: cumulative a35..HEAD + working tree must be confined to .pdca/
TASKSTART='a35bd10c25993937e578e981adc92c2c908fc7a4'
for label,args in [('cumulative a35..HEAD',['diff','--name-only',f'{TASKSTART}..HEAD']), ('working vs HEAD',['diff','--name-only','HEAD'])]:
    rc,out_s,err=git(*args)
    paths=[l for l in out_s.splitlines() if l.strip()]
    bad=[p for p in paths if not p.startswith('.pdca/')]
    check(rc==0 and not bad, f"compat {label}: {len(paths)} paths, outside_pdca={bad[:5]} rc={rc}")
rc,out_s,_=git('ls-files','--others','--exclude-standard')
paths=[l for l in out_s.splitlines() if l.strip()]
bad=[p for p in paths if not p.startswith('.pdca/')]
check(not bad, f"compat untracked: {len(paths)} paths, outside_pdca={bad[:5]}")

log(f"RESULT {'PASS' if not fails else 'FAIL'} checks_failed={len(fails)} {fails}")
(logs/'verify-step68-n2.log').write_text("\n".join(out)+"\n",encoding='utf-8')
print(f"exit={0 if not fails else 1}")
sys.exit(0 if not fails else 1)
