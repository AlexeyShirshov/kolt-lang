#!/usr/bin/env python3
"""Read-back completeness check for check-receipt-step14-ready.md.
Read-only: verifies verbatim check.md inclusion, 7 pdca-coder headings,
literal attestation pieces, candidate hash lines, attested status pair,
and that candidate/status hashes are unchanged after packaging.
Exit 0 iff all pass. Writes nothing."""
import hashlib, os, sys
ROOT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV1=os.path.join(ROOT,".pdca/issue-104-105/rv1")
STEP14=os.path.join(RV1,"step14")
RECEIPT=os.path.join(STEP14,"check-receipt-step14-ready.md")
STATUS=os.path.join(ROOT,".pdca/status/issue-104-105.md")
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
BASE="/home/alex/.agents/skills/pdca"
PAIR="a700e5c41e9b86e0f66e52b7f22cf0413e40be8bfeae008de09740bdd0a6d5f4"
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
    c("attestation_pair_sha_present", PAIR in text, "")
    c("attestation_literal_proceed_present",
      "real cancellation of an accepted, not-yet-started read through the generated coroutine in 3 runs" in text
      and "UV_ECANCELED delivered, same coroutine resumed exactly once" in text
      and "buffer reused only after callback + request cleanup + resume" in text
      and "54/54 per series, ASan/UBSan 13/13 as reported" in text, "")
    c("attestation_superseding_present", "superseding 71c1b906" in text, "")
    c("attestation_sizes_cmp_present", "cmp exit 0; sizes 508291/508291" in text, "")
    c("plan_sha_present", "10c4dd5c1ba7a7ecea0bb704139625493e45c6b6139f721714b6adb787afc506" in text and "104-NATIVE-CANCEL-1..3" in text, "")
    c("candidate_hashes_present",
      "93677b7f3633014040788e9df9e4dce3f09f3a6a80177b817440b63c6b918a6b" in text
      and "b81d273be814bb38ba24cf363f49f22432b7ea98726333b58f7157adcc6dfda8" in text
      and "0eb12211ea55de2ccb9274a866fc5036fea28d4ebaf5c8a29fa105a6b13b2c64" in text
      and "83165f68ba1c87a9cd8b89a95b1e65909287e462a2e38c6c07127062925a2cd2" in text
      and "0a7f0161603b2dc4147825ac7bf7967eb35f4099b91bffdfdeb1c33005b4a093" in text, "")
    c("evidence_103_54_asan_present", "103/103" in text and "54/54" in text and "probe-asan-step14.log" in text and "FAIL_READ_CANCELLED_FROM_GENERATED" in text and "UV_ECANCELED" in text, "")
    c("status_pair_unchanged_attested", sha(STATUS)==PAIR and sha(EXTERNAL)==PAIR, "")
    c("candidate_unchanged_after_packaging",
      sha(os.path.join(STEP14,"src/host.cpp"))=="93677b7f3633014040788e9df9e4dce3f09f3a6a80177b817440b63c6b918a6b"
      and sha(os.path.join(RV1,"step10/obj/suspend_read_104.o"))=="c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9", "")
    c("end_marker_present", "<!-- end CHECK handoff -->" in text, "")
    passed=sum(1 for _,ok,_ in checks if ok)
    for name,ok,detail in checks:
        print(f"{'PASS' if ok else 'FAIL'} {name} {detail}")
    print(f"readback {passed}/{len(checks)} receipt_sha256={sha(RECEIPT)} receipt={RECEIPT}")
    return 0 if passed==len(checks) else 1
if __name__=="__main__":
    sys.exit(main())
