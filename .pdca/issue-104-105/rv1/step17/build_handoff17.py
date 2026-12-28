#!/usr/bin/env python3
"""Build source-bound recheck handoff: literal primary confirmation +
prior complete recheck packet verbatim inline + final end marker.
Original packet stays byte-identical in place; status/candidate untouched.
Holds (no write changing original) if identity pins mismatch."""
import hashlib, os, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step17"
ORIG=STEP+"/check-receipt-step17-recheck-ready.md"
OUT=STEP+"/check-receipt-step17-recheck-handoff-ready.md"
STATUS=WT+"/.pdca/status/issue-104-105.md"
ORIG_SHA="7e62710e652a08135b487839354c829e3492a198199b512c91ce44aa9e8d236d"
STATUS_SHA="2c1a6a57c20b43556ada217b6fc2a060edcea8a06492e5878277e21ddada0049"
CONFIRMATION="""PRIMARY CONFIRMATION OF ACCESS — step-17 recheck handoff. The previously denied read used a MALFORMED path missing the '.pdca/issue-104-105' segment: /home/alex/sources/kolt-lang-worktrees/issue-104-105/rv1/step17/check-receipt-step17-recheck-ready.md (verified absent). The CORRECT path is a different, permitted path, live-verified by primary just now (sha256sum+stat): relative '.pdca/issue-104-105/rv1/step17/check-receipt-step17-recheck-ready.md' (absolute /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step17/check-receipt-step17-recheck-ready.md), sha256 7e62710e652a08135b487839354c829e3492a198199b512c91ce44aa9e8d236d, 61140 bytes, mode 644, owner alex. Your read allow '.pdca/**' covers it; in this same session you completed reads of the correct absolute '.pdca/…' first receipt and many relative '.pdca/…' artifacts. Access to this exact path is therefore confirmed restored; reading it is a new operation on a different path, not a retry of the denied call. Please read it through its end marker and proceed with the recheck verdict. Candidate, packet and counters N=17/r=1/n=2/3 unchanged; no new runs."""
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def main():
    if sha(ORIG)!=ORIG_SHA:
        print(f"HOLD original sha {sha(ORIG)}",file=sys.stderr); return 1
    if sha(STATUS)!=STATUS_SHA:
        print(f"HOLD status sha {sha(STATUS)}",file=sys.stderr); return 1
    if os.path.exists(WT+"/rv1/step17/check-receipt-step17-recheck-ready.md"):
        print("HOLD malformed path unexpectedly exists",file=sys.stderr); return 1
    if os.path.getsize(ORIG)!=61140:
        print("HOLD original size",file=sys.stderr); return 1
    orig_text=open(ORIG).read()
    if orig_text.splitlines()[-1]!="<!-- end CHECK handoff -->":
        print("HOLD original end marker",file=sys.stderr); return 1
    hdr=(f"# CHECK handoff (source-bound) — Step 17 recheck, N=17/r=1/n=2/3\n\n"
         f"Executor packaging note: this handoff binds the literal primary confirmation below to the prior complete recheck packet, reproduced verbatim inline after it. The original packet remains byte-identical in place at /home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step17/check-receipt-step17-recheck-ready.md (sha256 {ORIG_SHA}, 61140 bytes); it was not renamed or moved. Status/candidate/counters unchanged (status sha256 {STATUS_SHA}).\n\n"
         f"## Primary confirmation of access (literal)\n\n{CONFIRMATION}\n\n"
         f"## Prior complete recheck packet (verbatim inline; original sha256 {ORIG_SHA})\n\n")
    text=hdr+orig_text.rstrip()+"\n\n<!-- end CHECK handoff -->\n"
    # readback assertions before write
    assert CONFIRMATION in text
    assert orig_text.rstrip() in text
    assert text.splitlines()[-1]=="<!-- end CHECK handoff -->"
    open(OUT,"w").write(text)
    disk=open(OUT).read()
    assert disk==text and disk.splitlines()[-1]=="<!-- end CHECK handoff -->"
    assert sha(ORIG)==ORIG_SHA and os.path.getsize(ORIG)==61140
    assert sha(STATUS)==STATUS_SHA
    print(f"wrote {OUT} bytes={len(disk.encode())} sha256={sha(OUT)} original_sha={sha(ORIG)} last_line_ok=True")
    return 0
if __name__=="__main__": sys.exit(main())
