#!/usr/bin/env python3
"""Read-back completeness check for retrospective-step14-ready.md.
Read-only: verifies complete act.md Retrospective section verbatim,
end marker as last line, no check.md/overlay contract content,
exact Step 14 scope refs, pinned verdict/independence hashes, and
candidate unchanged. Exit 0 iff all pass. Writes nothing."""
import hashlib, os, sys
ROOT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV1=os.path.join(ROOT,".pdca/issue-104-105/rv1")
STEP14=os.path.join(RV1,"step14")
PACKET=os.path.join(STEP14,"retrospective-step14-ready.md")
ACT_MD="/home/alex/.agents/skills/pdca/references/act.md"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def extract(text):
    lines=text.splitlines(keepends=True)
    start=next(i for i,l in enumerate(lines) if l.startswith("## Retrospective (mandatory, ACT)"))
    end=len(lines)
    for j in range(start+1,len(lines)):
        if lines[j].startswith("## "): end=j; break
    return "".join(lines[start:end]).rstrip()+"\n"
def main():
    text=open(PACKET,encoding="utf-8").read()
    section=extract(open(ACT_MD,encoding="utf-8").read())
    checks=[]
    def c(name, ok, detail=""): checks.append((name, bool(ok), detail))
    c("packet_exists", os.path.isfile(PACKET), f"bytes={os.path.getsize(PACKET)} sha256={sha(PACKET)}")
    c("retrospective_section_complete_verbatim", section.rstrip() in text, f"section_bytes={len(section.encode())}")
    c("end_marker_last_line", text.rstrip("\n").splitlines()[-1] == "<!-- end CHECK handoff -->", "")
    c("no_check_md_contract", "## Contract: pdca/references/check.md" not in text, "")
    c("no_coder_overlay_sections", "## Existing-test compatibility" not in text and "### Code evidence requirements" not in text, "")
    c("scope_inputs_present", "## Scope inputs (exact refs; reports as returned/pinned)" in text and "104-NATIVE-CANCEL-1..3" in text and "N=14" in text, "")
    c("pinned_refs_present",
      sha(os.path.join(STEP14,"check-report-step14-accepted.md")) in text
      and sha(os.path.join(STEP14,"check-independence-actual-runs-step14.md")) in text
      and sha(os.path.join(STEP14,"do-report-step14.md")) in text
      and sha(os.path.join(RV1,"plan-step14-boundary.md")) in text, "")
    c("no_verdict_by_packet", "mode: retrospective" in text and "no verdict, no criteria matrix" in text, "")
    c("candidate_unchanged",
      sha(os.path.join(STEP14,"src/host.cpp"))=="93677b7f3633014040788e9df9e4dce3f09f3a6a80177b817440b63c6b918a6b"
      and sha(os.path.join(RV1,"step10/obj/suspend_read_104.o"))=="c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9", "")
    passed=sum(1 for _,ok,_ in checks if ok)
    for name,ok,detail in checks:
        print(f"{'PASS' if ok else 'FAIL'} {name} {detail}")
    print(f"readback-retro {passed}/{len(checks)} packet_sha256={sha(PACKET)} packet={PACKET}")
    return 0 if passed==len(checks) else 1
if __name__=="__main__":
    sys.exit(main())
