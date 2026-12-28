import pathlib
p=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/status/issue-104-105.md')
lines=p.read_text(encoding='utf-8').splitlines()
for n in [6,19,20,53,55,56]:
    l=lines[n-1]
    print(f"--- line {n} len={len(l)} ---")
    print("HEAD:", l[:600])
    print("TAIL:", l[-1200:])
    print()
print("total lines", len(lines))
print("last line:", lines[-1][:500])
