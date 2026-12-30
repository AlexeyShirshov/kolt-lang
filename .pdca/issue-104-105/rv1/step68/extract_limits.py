import pathlib, re
root=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1')
out=root/'step68/limits-extract.txt'
lines=[]
for i in range(24,68):
    d=root/f'step{i}'
    p=d/f'observation-step{i}.md'
    if not p.exists():
        p=d/f'observation-step{i}-n2.md'
    if not p.exists():
        lines.append(f"=== step{i} no obs ==="); continue
    t=p.read_text(errors='replace')
    # find last occurrence of limit headings
    # split by headings
    parts=re.split(r'\n(?=#{1,3} )', t)
    picked=[]
    for part in parts:
        h=part.splitlines()[0] if part.splitlines() else ''
        if re.search(r'предел|не заяв|не заявля|границ|оста|limits|вывод|итог|сводн|что не', h, re.I):
            picked.append(part.strip())
    lines.append(f"\n===== STEP {i} {p.name} =====")
    for part in picked[-3:]:
        lines.append(part[:4500])
        lines.append("---")
out.write_text("\n".join(lines),encoding='utf-8')
print(f"wrote lines={len(lines)}")
