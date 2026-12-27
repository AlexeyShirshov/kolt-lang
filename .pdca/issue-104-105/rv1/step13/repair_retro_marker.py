#!/usr/bin/env python3
"""Transport repair only (Step 13 retrospective packet): the original
retrospective-step13-ready.md lacks the required final
<!-- end CHECK handoff --> marker (preserved unchanged as history).
Writes a FRESH ready file with byte-identical preceding content plus
the marker as the last line. Verifies verbatim act.md §Retrospective
inclusion, unchanged prefix, absence of check.md/overlay headings,
and that status/candidate hashes are untouched. No status/product
change, no retrospective claim."""
import hashlib, os, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
ROOT=os.path.join(WT,".pdca/issue-104-105/rv1")
STEP13=os.path.join(ROOT,"step13")
SRC=os.path.join(STEP13,"retrospective-step13-ready.md")
OUT=os.path.join(STEP13,"retrospective-step13-ready-v2.md")
STATUS=os.path.join(WT,".pdca/status/issue-104-105.md")
ACT_MD="/home/alex/.agents/skills/pdca/references/act.md"
MARKER="<!-- end CHECK handoff -->"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def main():
    if os.path.exists(OUT):
        print(f"HOLD: fresh target already exists: {OUT}",file=sys.stderr); return 1
    orig=open(SRC,encoding="utf-8").read()
    if MARKER in orig:
        print("HOLD: original already contains marker; unexpected",file=sys.stderr); return 1
    act=open(ACT_MD,encoding="utf-8").read()
    start=act.find("## Retrospective (mandatory, ACT)")
    end=act.find("## Status file", start)
    section=act[start:end].rstrip()
    if start<0 or end<0 or section not in orig:
        print("HOLD: act.md Retrospective section not verbatim in original",file=sys.stderr); return 1
    if "Existing-test compatibility" in orig or "Code evidence requirements" in orig:
        print("HOLD: overlay/check contract content found in original",file=sys.stderr); return 1
    for must in ("mode: retrospective", "## Dispatch", "104-NATIVE-ASYNC-1..3"):
        if must not in orig:
            print(f"HOLD: required scope piece missing: {must}",file=sys.stderr); return 1
    status_before=sha(STATUS)
    host_before=sha(os.path.join(STEP13,"src/host.cpp"))
    prefix=orig if orig.endswith("\n") else orig+"\n"
    new=prefix+"\n"+MARKER+"\n"
    open(OUT,"w",encoding="utf-8").write(new)
    # readback
    text=open(OUT,encoding="utf-8").read()
    checks=[]
    def c(name,ok,detail=""): checks.append((name,bool(ok),detail))
    c("fresh_file_exists", os.path.isfile(OUT), f"bytes={os.path.getsize(OUT)} sha256={sha(OUT)}")
    c("content_prefix_byte_identical_to_original", text.startswith(orig), f"orig_bytes={len(orig.encode())}")
    c("marker_last_line", text.rstrip().endswith(MARKER) and text.rstrip().splitlines()[-1]==MARKER, "")
    c("retrospective_section_verbatim", section in text, f"section_bytes={len(section.encode())}")
    c("mode_retrospective_present", "mode: retrospective" in text, "")
    c("no_overlay_or_check_headings",
      "Existing-test compatibility" not in text and "Code evidence requirements" not in text and "Semantic probes" not in text, "")
    c("original_preserved_unchanged_no_marker", MARKER not in open(SRC,encoding="utf-8").read() and sha(SRC)=="8ac750d591a26710b79f4e68fa8a557ccbded60f59b015706c420697eba9924a", f"src_sha256={sha(SRC)}")
    c("status_unchanged", sha(STATUS)==status_before, f"status_sha256={status_before}")
    c("candidate_host_unchanged", sha(os.path.join(STEP13,"src/host.cpp"))==host_before, host_before)
    passed=sum(1 for _,ok,_ in checks if ok)
    for name,ok,detail in checks:
        print(f"{'PASS' if ok else 'FAIL'} {name} {detail}")
    print(f"repair checks {passed}/{len(checks)} out={OUT} sha256={sha(OUT)}")
    return 0 if passed==len(checks) else 1
if __name__=="__main__":
    sys.exit(main())
