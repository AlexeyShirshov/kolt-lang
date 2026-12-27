#!/usr/bin/env python3
"""Read-back completeness check for check-receipt-step13-ready.md.
Read-only: verifies verbatim check.md inclusion, 7 pdca-coder headings,
literal attestation pieces, candidate hash lines, attested status pair,
and that candidate/status hashes are unchanged after packaging.
Exit 0 iff all pass. Writes nothing."""
import hashlib, os, sys
ROOT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV1=os.path.join(ROOT,".pdca/issue-104-105/rv1")
STEP13=os.path.join(RV1,"step13")
RECEIPT=os.path.join(STEP13,"check-receipt-step13-ready.md")
STATUS=os.path.join(ROOT,".pdca/status/issue-104-105.md")
EXTERNAL="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
BASE="/home/alex/.agents/skills/pdca"
PAIR="3b1c00622484e95c26ee35405822aeaa9438a6d6fcebe569e8c6ca609147a486"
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
      "real libuv async error UV_EISDIR delivered via callback after accepted submission in 3 runs" in text
      and "generated coroutine resumed exactly once and handled the error" in text
      and "42/42 checks per series, ASan/UBSan 10/10" in text, "")
    c("attestation_superseding_present", "superseding 0f6781fd" in text, "")
    c("attestation_sizes_cmp_present", "cmp exit 0; sizes 463660/463660" in text, "")
    c("plan_sha_present", "d06d890c334bc93a8c542fdeebb78d4cc0259c180e4e372ffb371cb2ce401648" in text and "104-NATIVE-ASYNC-1..3" in text, "")
    c("candidate_hashes_present",
      "7c0433e1dcea4624db1e98f5c5c6f5cb9b37880a395ac45f2d63cdcc6ee0aab7" in text
      and "4fdb7c94227696871c5bad93f0ab7072c755866cdc145881f1b631aba3e066ba" in text
      and "be914041fb95feada947fccd2e1d18321d6bd9923a3ce5a2ff7ae10bd8231238" in text
      and "c68141f630d6e0a4770db77074e6b852676c13ed58dbc60ceb17d7ef7e2a7700" in text
      and "721c03f1f8f94f1c35273389e2610fa79b269fc9a108079dd538530d6832e71e" in text, "")
    c("evidence_87_42_asan_present", "87/87" in text and "42/42" in text and "probe-asan-step13.log" in text and "FAIL_ASYNC_READ_ERROR_FROM_GENERATED" in text and "UV_EISDIR" in text, "")
    c("status_pair_unchanged_attested", sha(STATUS)==PAIR and sha(EXTERNAL)==PAIR, "")
    c("candidate_unchanged_after_packaging",
      sha(os.path.join(STEP13,"src/host.cpp"))=="7c0433e1dcea4624db1e98f5c5c6f5cb9b37880a395ac45f2d63cdcc6ee0aab7"
      and sha(os.path.join(RV1,"step10/obj/suspend_read_104.o"))=="c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9", "")
    c("end_marker_present", "<!-- end CHECK handoff -->" in text, "")
    passed=sum(1 for _,ok,_ in checks if ok)
    for name,ok,detail in checks:
        print(f"{'PASS' if ok else 'FAIL'} {name} {detail}")
    print(f"readback {passed}/{len(checks)} receipt_sha256={sha(RECEIPT)} receipt={RECEIPT}")
    return 0 if passed==len(checks) else 1
if __name__=="__main__": sys.exit(main())
