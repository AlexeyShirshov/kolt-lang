import pathlib
root=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1')
out=root/'step68/conclusions-extract.txt'
targets=[23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60,61,62,63,64,65,66,67,20,21,22,18]
lines=[]
for i in targets:
    d=root/f'step{i}'
    # choose observation-step{i}.md if exists else do-report
    cands=[d/f'observation-step{i}.md', d/f'do-report-step{i}.md']
    p=next((c for c in cands if c.exists()), None)
    if p is None:
        lines.append(f"=== step{i} NO OBS/DO ==="); continue
    t=p.read_text(errors='replace').splitlines()
    lines.append(f"\n===== STEP {i} {p.name} total_lines={len(t)} =====")
    # last 90 lines
    for ln in t[-110:]:
        lines.append(ln)
out.write_text("\n".join(lines),encoding='utf-8')
print(f"wrote {out} lines={len(lines)}")
