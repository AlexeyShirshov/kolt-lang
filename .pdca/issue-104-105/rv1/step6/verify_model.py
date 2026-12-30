#!/usr/bin/env python3
"""Step 6 documentary-model verification (DO evidence only, not CHECK).

Checks in place: worktree root/HEAD, frozen boundary PLAN sha256, presence of
104-OWN-1..3 and OWN-R/I/U items and lifecycle sections in the model, and that
every accepted source cited in the model appendix still hashes to the cited
value. Writes logs/verify-model-step6.log; exit 0 iff all checks pass.
No product files are changed and no claim about execution is made.
"""
import datetime
import hashlib
import os
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP6 = WT + "/.pdca/issue-104-105/rv1/step6"
MODEL = STEP6 + "/ownership-model-104.md"
LOG = STEP6 + "/logs/verify-model-step6.log"
EXPECTED_HEAD = "b856e31105eb7d0534d9c5784fbd6e87968d1a75"
EXPECTED_ROOT = WT

CITED = {
    ".pdca/issue-104-105/rv1/plan-step6-boundary.md":
        "389c4350562d406f1dd8f4a006559b5853ecac13c6cb5eff816de7f6e7df928a",
    ".pdca/issue-104-105/rv1/check-receipt-step1-ready.md":
        "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
    ".pdca/issue-104-105/rv1/scout-issue-104.md":
        "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
    ".pdca/issue-104-105/rv1/scout-issue-105.md":
        "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
    ".pdca/issue-104-105/rv1/step2/src/host.cpp":
        "7dfd5f29e3d05969305494de0452846ad125a93f60e5d5b24ed30203e64785db",
    ".pdca/issue-104-105/rv1/step2/check-report-step2-accepted.md":
        "a74971db6708d213d35b4f9fc59f72aa2bee61753d7d0600ee74fe05d37e6f9b",
    ".pdca/issue-104-105/rv1/step3/src/host.cpp":
        "dbb8b3d97c3f0a32d3e8ac0413585440005e9e81fdfe842b59b3f4819e73baac",
    ".pdca/issue-104-105/rv1/step3/check-report-step3-accepted.md":
        "34076502f236739ad9ff688d2181d4596392f3b57be4c4e76cc49d71bc7567dd",
    ".pdca/issue-104-105/rv1/step4/src/host.cpp":
        "3ee8f820ee303e6bac01426a66cc769b6ec3338b83fcb82ce6c86fe31a6a75d8",
    ".pdca/issue-104-105/rv1/step4/check-report-step4-accepted.md":
        "bc7c0931cf15a465eda69b70f073cb8397e4b992b8b2f426848e0a6e28452b27",
    ".pdca/issue-104-105/rv1/step5/src/host.cpp":
        "d354f915a0082ad2bbdd7eca887f8db9e3adf6d9577f6acc6528433adcbb3169",
    ".pdca/issue-104-105/rv1/step5/check-report-step5-accepted.md":
        "a27393a975bdfd926349fb8524466b550fc87ea60b5aa17be9151c3981d155ce",
}

REQUIRED = [
    "104-OWN-1", "104-OWN-2", "104-OWN-3",
    "## Владение по фазам операции",
    "## Граница подтверждённого yield",
    "## Оба порядка исхода и подтверждения yield",
    "## Точка безопасного переиспользования буфера",
    "## Обязательства runtime",
    "## Инварианты будущего checker",
    "## Утверждения, требующие проверки исполнением",
    "submit_rejected", "UV_ECANCELED", "yield_confirmed",
    "transition_claim",
] + [f"OWN-R{i}" for i in range(1, 11)] \
  + [f"OWN-I{i}" for i in range(1, 11)] \
  + [f"OWN-U{i}" for i in range(1, 7)]


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def git(args):
    p = subprocess.run(["git"] + args, cwd=WT, capture_output=True, text=True)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def main():
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rc_root, root, _ = git(["rev-parse", "--show-toplevel"])
    rc_head, head, _ = git(["rev-parse", "HEAD"])
    rc_branch, branch, _ = git(["branch", "--show-current"])
    text = open(MODEL, encoding="utf-8").read()
    missing = [s for s in REQUIRED if s not in text]
    cited_rows = []
    cited_ok = True
    for rel, expected in CITED.items():
        actual = sha(os.path.join(WT, rel))
        ok = actual == expected
        cited_ok = cited_ok and ok
        in_model = expected in text
        cited_rows.append((rel, expected, actual, ok, in_model))
        cited_ok = cited_ok and in_model
    ok = (rc_root == 0 and root == EXPECTED_ROOT and rc_head == 0
          and head == EXPECTED_HEAD and branch == "experiment/104-105-native-async"
          and not missing and cited_ok)
    with open(LOG, "w", encoding="utf-8") as fh:
        fh.write("# Step 6 model verification (DO evidence only; verdict belongs to CHECK)\n")
        fh.write(f"recorded_utc={now}\n")
        fh.write(f"root={root} (exit {rc_root}) expected={EXPECTED_ROOT}\n")
        fh.write(f"head={head} (exit {rc_head}) expected={EXPECTED_HEAD}\n")
        fh.write(f"branch={branch} (exit {rc_branch})\n")
        fh.write(f"model={MODEL} sha256={sha(MODEL)} bytes={os.path.getsize(MODEL)}\n")
        fh.write(f"required_strings={len(REQUIRED)} missing={missing!r}\n")
        fh.write("cited_sources:\n")
        for rel, expected, actual, hok, in_model in cited_rows:
            fh.write(f"  {rel} cited={expected} actual={actual} hash_ok={hok} cited_in_model={in_model}\n")
        fh.write(f"VERIFY_RESULT={'PASS' if ok else 'FAIL'}\n")
        fh.write("note: structural/citation check only; no execution, lowering, race or checker claim\n")
    print(f"verify_exit={0 if ok else 1} missing={missing!r} cited={len(cited_rows)} "
          f"cited_ok={cited_ok} model_sha256={sha(MODEL)} log={LOG}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
