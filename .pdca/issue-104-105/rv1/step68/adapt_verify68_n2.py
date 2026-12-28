import pathlib, sys
root=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105')
s68=root/'.pdca/issue-104-105/rv1/step68'
src=(s68/'n1-snapshots/verify68.py').read_text(encoding='utf-8')
# restore-from-snapshot provenance asserted by caller
assert 'verify68 UTC=' in src
def repl(old,new,label):
    global src
    c=src.count(old); print(f"{label}: {c}")
    if c!=1: print("ABORT"); sys.exit(1)
    src=src.replace(old,new,1)
src=src.replace("verify68 UTC=","verify68_n2 UTC=",1)
src=src.replace("argv=python3 .pdca/issue-104-105/rv1/step68/verify68.py","argv=python3 .pdca/issue-104-105/rv1/step68/verify68_n2.py",1)
src=src.replace("(logs/'verify-step68.log')","(logs/'verify-step68-n2.log')",1)
# extra anchors appended before compat section marker
extra = '''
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
'''
marker="# git compat: cumulative a35..HEAD + working tree must be confined to .pdca/"
assert src.count(marker)==1
src=src.replace(marker, extra+"\n"+marker,1)
(s68/'verify68_n2.py').write_text(src,encoding='utf-8')
print("wrote verify68_n2.py")
