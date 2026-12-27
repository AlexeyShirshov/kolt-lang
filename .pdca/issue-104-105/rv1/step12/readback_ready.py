#!/usr/bin/env python3
"""Read-back completeness check for check-receipt-step12-ready.md.
Read-only: verifies verbatim check.md inclusion, 7 pdca-coder headings,
literal attestation pieces, candidate hash lines, attested status pair.
Exit 0 iff all pass. Writes nothing."""
import hashlib, os, sys
ROOT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV1=os.path.join(ROOT,".pdca/issue-104-105/rv1")
STEP12=os.path.join(RV1,"step12")
RECEIPT=os.path.join(STEP12,"check-receipt-step12-ready.md")
STATUS=os.path.join(ROOT,".pdca/status/issue-104-105.md")
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
BASE="/home/alex/.agents/skills/pdca"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def main():
    text=open(RECEIPT).read()
    check_md=open(os.path.join(BASE,"references","check.md")).read()
    checks=[]
    def c(name, ok, detail=""): checks.append((name, bool(ok), detail))
    c("receipt_exists", os.path.isfile(RECEIPT), f"bytes={os.path.getsize(RECEIPT)} sha256={sha(RECEIPT)}")
    c("check_md_complete_verbatim_included", check_md.rstrip() in text, f"check_md_bytes={len(check_md.encode())}")
    for h in ["## Existing-test compatibility","### Code evidence requirements","### Semantic probes","### Coverage evidence lifecycle","### Build and test command forms","### Test run safety (every phase","### Security boundaries"]:
        c(f"coder_section_present:{h[:40]}", h in text, "")
    c("attestation_pair_sha_present", "05b6ed49ece468417311ebbd704a7ac19613b3fcf8a8ae4e3992be8d3d978455" in text, "")
    c("attestation_literal_proceed_present", "libuv NOT called in this branch" in text and "injection must not be presented as a libuv error" in text, "")
    c("attestation_superseding_present", "superseding b31a1192" in text, "")
    c("plan_sha_present", "508cf808765dd60edc9110057d0de3c5c9c544466c2db60acc32518bd8c53a3d" in text and "104-NATIVE-REJECT-1..3" in text, "")
    c("candidate_hashes_present",
      "2dd57d25f45949904f69cab59f3c36befa8ce1336f34b676ef50463476da0e0c" in text
      and "45e1b54483d57717336822553cdd622f4f0ad8218b9f916db215effc979e77d9" in text
      and "657ac79eb48e236c03a1fad2fbf09373bb1711a4f582b190c79138f1e6e006c7" in text
      and "09425472176f73bac8e35e1b41b2fc5e69079bdf231a895206bba3ce1271f6f3" in text, "")
    c("evidence_77_asan_present", "77/77" in text and "probe-asan-step12.log" in text and "LIBUV_RC=NOT_CALLED" in text, "")
    c("status_pair_unchanged_attested",
      sha(STATUS)=="05b6ed49ece468417311ebbd704a7ac19613b3fcf8a8ae4e3992be8d3d978455"
      and sha(EXTERNAL)=="05b6ed49ece468417311ebbd704a7ac19613b3fcf8a8ae4e3992be8d3d978455", "")
    c("end_marker_present", "<!-- end CHECK handoff -->" in text, "")
    passed=sum(1 for _,ok,_ in checks if ok)
    for name,ok,detail in checks:
        print(f"{'PASS' if ok else 'FAIL'} {name} {detail}")
    print(f"readback {passed}/{len(checks)} receipt_sha256={sha(RECEIPT)} receipt={RECEIPT}")
    return 0 if passed==len(checks) else 1
if __name__=="__main__": sys.exit(main())
