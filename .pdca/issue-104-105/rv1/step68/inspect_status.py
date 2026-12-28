import pathlib, re, sys
root=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105')
status=root/'.pdca/status/issue-104-105.md'
text=status.read_text(encoding='utf-8', errors='replace')
out=root/'.pdca/issue-104-105/rv1/step68/inspect_status.txt'
lines=text.splitlines()
def dump(title, start_pat, max_lines=400):
    for i,l in enumerate(lines):
        if re.search(start_pat,l):
            out_lines.append(f"=== {title} @ line {i+1}: {l} ===")
            for j in range(i, min(len(lines), i+max_lines)):
                out_lines.append(f"{j+1}: {lines[j]}")
            out_lines.append("")
            return i
    out_lines.append(f"=== {title} NOT FOUND ===")
    return -1

out_lines=[]
# campaign state / current step near end? Search Step 68 occurrences last
idx=[i for i,l in enumerate(lines) if '68' in l and ('Step 68' in l or 'шаг 68' in l.lower() or 'Шаг 68' in l or 'N=68' in l)]
out_lines.append(f"Step68 mentions lines: {[i+1 for i in idx][-20:]}")
for i in idx[-5:]:
    out_lines.append(f"--- context line {i+1} ---")
    for j in range(max(0,i-3), min(len(lines), i+30)):
        out_lines.append(f"{j+1}: {lines[j]}")
out_lines.append("")
# Last 600 lines (current state probably at end for campaign? Actually structure unknown)
out_lines.append("=== LAST 800 LINES ===")
for j in range(max(0,len(lines)-800), len(lines)):
    out_lines.append(f"{j+1}: {lines[j]}")
out.write_text("\n".join(out_lines), encoding='utf-8')
print(f"lines={len(lines)} out={out} chars={len(text)}")
print("\n".join(out_lines[-120:]))
