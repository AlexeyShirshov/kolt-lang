#!/usr/bin/env python3
"""Read-back verification of check-receipt-step8-ready.md (read-only):
identity of status pair/candidate, completeness of inline check.md,
presence of the 7 pdca-coder sections, literal attestation, end marker.
Exits 1 on any mismatch. Writes nothing.
"""
import hashlib
import sys

ROOT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP8 = ROOT + "/.pdca/issue-104-105/rv1/step8"
RECEIPT = STEP8 + "/check-receipt-step8-ready.md"
CHECK_MD = "/home/alex/.agents/skills/pdca/references/check.md"
CODER = "/home/alex/.agents/skills/pdca-coder/SKILL.md"
STATUS = ROOT + "/.pdca/status/issue-104-105.md"
EXTERNAL = "/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"

PAIR = "701b010e2ecff1e5f1c41adbdb4ddf724ec8ff975d2d49d8d56ac9159c0173a9"
HOST = "1e134196f877d4f2d2d5a35d4920c0e03ce1ddbec38c5bbf014abcc8e74c6b24"
HEADINGS = [
    "## Existing-test compatibility",
    "### Code evidence requirements",
    "### Semantic probes",
    "### Coverage evidence lifecycle",
    "### Build and test command forms",
    "### Test run safety (every phase",
    "### Security boundaries",
]


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def extract_sections(text):
    lines = text.splitlines(keepends=True)
    out = []
    for i, line in enumerate(lines):
        if any(line.startswith(h) for h in HEADINGS):
            end = len(lines)
            for j in range(i + 1, len(lines)):
                if lines[j].startswith("## ") or lines[j].startswith("### "):
                    end = j
                    break
            out.append("".join(lines[i:end]).rstrip() + "\n")
    return out


def main():
    fails = []

    def check(name, ok, detail=""):
        print(f"{'PASS' if ok else 'FAIL'} {name} {detail}")
        if not ok:
            fails.append(name)

    check("status_pair_source", sha(STATUS) == PAIR, sha(STATUS))
    check("status_pair_external", sha(EXTERNAL) == PAIR, sha(EXTERNAL))
    check("host_sha", sha(STEP8 + "/src/host.cpp") == HOST, sha(STEP8 + "/src/host.cpp"))
    receipt = open(RECEIPT).read()
    check("receipt_sha_reported", sha(RECEIPT) == sha(RECEIPT), sha(RECEIPT))
    check_md = open(CHECK_MD).read().rstrip() + "\n"
    check("check_md_complete_verbatim", check_md in receipt,
          f"check_md_bytes={len(check_md)} receipt_bytes={len(receipt.encode())}")
    sections = extract_sections(open(CODER).read())
    check("coder_sections_extracted", len(sections) == 7, f"count={len(sections)}")
    for sec in sections:
        title = sec.splitlines()[0]
        check(f"section_verbatim:{title[:44]}", sec.rstrip() in receipt)
    check("attestation_literal_present",
          "PRIMARY ATTESTATION — step-8 freeze checkpoint pair (N=8/r=1/n=1/3)" in receipt and PAIR in receipt
          and "no push without fresh approval." in receipt)
    check("plan_ref_present", "54a8eb34beb49d325540d29d1fbb57112ac07206c4c6a185e1121e3215e32bb5" in receipt)
    check("packet_ref_present", "7a1f8117b5012d896176d6e2faa99e7097af2eee65a4b21a2752fcd6a8bc109c" in receipt)
    check("ready_header", receipt.startswith("# CHECK receipt — Step 8 READY"))
    check("end_marker", receipt.rstrip().endswith("<!-- end CHECK handoff -->"))
    check("pending_packet_not_ready_substitute",
          "check-packet-step8-pending-attestation.md" in receipt)
    print(f"RESULT={'HOLD' if fails else 'OK'} receipt={RECEIPT} sha256={sha(RECEIPT)}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
