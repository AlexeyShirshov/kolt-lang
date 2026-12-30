import pathlib, re, hashlib, json
root=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1')
out=root/'step68/inventory.txt'
lines=[]
def sha(p):
    try: return hashlib.sha256(p.read_bytes()).hexdigest()
    except Exception as e: return f"?{e}"
# plan files criteria extraction
lines.append("=== PLAN BOUNDARIES ===")
for i in range(1,69):
    p=root/f'plan-step{i}-boundary.md'
    if not p.exists():
        # try step9 clarification etc
        if i==9:
            p=root/'plan-step9-boundary-stop-clarification.md'
        else:
            lines.append(f"step{i}: NO PLAN FILE")
            continue
    t=p.read_text(errors='replace')
    # first heading + criteria ids mentioned
    ids=sorted(set(re.findall(r'\b\d{3}-[A-Z][A-Z0-9-]*\d+\b|\b105-[A-Z0-9-]+\b|\b104-[A-Z0-9-]+\b', t)))
    # headings lines starting #
    heads=[l for l in t.splitlines() if l.startswith('#')]
    lines.append(f"step{i}: {p.name} sha={sha(p)[:12]} heads={heads[:2]} ids={ids[:20]}")
lines.append("")
lines.append("=== STEP DIRS observations/checks ===")
for i in range(1,68):
    d=root/f'step{i}'
    if not d.exists():
        lines.append(f"step{i}: no dir"); continue
    obs=sorted(d.glob('observation*.md'))
    chk=sorted([p for p in d.glob('check-report*.md')])
    retro=sorted(d.glob('retrospective-step*.md'))
    dor=sorted(d.glob('do-report*.md'))
    lines.append(f"step{i}: obs={[p.name for p in obs]} do={[p.name for p in dor]} chk={[p.name for p in chk]} retro={[p.name for p in retro]}")
    for p in obs[:2]:
        t=p.read_text(errors='replace')
        heads=[l for l in t.splitlines() if l.startswith('#')][:6]
        lines.append(f"  {p.name} sha={sha(p)[:12]} size={p.stat().st_size} heads={heads}")
out.write_text("\n".join(lines),encoding='utf-8')
print(out.read_text(encoding='utf-8')[:12000])
