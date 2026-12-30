#!/usr/bin/env python3
"""One-off adaptation of copied Step 5 auxiliary scripts to Step 8.
Each replacement is asserted to occur exactly once (or the stated count);
the script exits nonzero without writing partial results on mismatch.
It rewrites collect_compat.py, collect_task_start_compat.py and
probe_asan.py in place.
"""
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))

HEAD7 = "a00a39152ec8acb780f174b810626bc964515fc7"
HEAD4 = "97d8bbfc6600cf5a7680fa0e2b5dfe0d4125f73f"


def patch(path, pairs):
    path = os.path.join(BASE, path)
    txt = open(path).read()
    for old, new, cnt in pairs:
        found = txt.count(old)
        if found != cnt:
            print(f"MISMATCH {path}: {old[:80]!r} found={found} expected={cnt}")
            sys.exit(1)
        txt = txt.replace(old, new)
    open(path, "w").write(txt)
    print(f"patched {path}: {len(pairs)} replacements")


patch("collect_compat.py", [
    ('"""Existing-test compatibility comparison for Step 5 (backward-compatible).',
     '"""Existing-test compatibility comparison for Step 8 (backward-compatible).', 1),
    (f'Baseline = tree at accepted Step 4 (HEAD {HEAD4}).',
     f'Baseline = tree at accepted Step 7 (HEAD {HEAD7}).', 1),
    ("This step adds isolated files under step5/ and edits only the status file;",
     "This step adds isolated files under step8/ and edits only the status file;", 1),
    ("not alter the accepted Step 2, Step 3 or Step 4 artifacts.",
     "not alter the accepted Step 2, Step 3, Step 4, Step 5, Step 6 or Step 7 artifacts.", 1),
    ("Writes logs/compat-step5.log and exits 0 iff the touched set is confined\nto the allowed surface (.pdca/status/issue-104-105.md, step5/**) and the\ngit diffs over step2/, step3/ and step4/ are empty.",
     "Writes logs/compat-step8.log and exits 0 iff the touched set is confined\nto the allowed surface (.pdca/status/issue-104-105.md, step8/**) and the\ngit diffs over step2/, step3/, step4/ and step5/ are empty "
     "(step6/step7 artifacts are tracked/committed at HEAD and covered by\nthe task-start cumulative comparison).", 1),
    ('ALLOWED_PREFIXES = (".pdca/status/issue-104-105.md", ".pdca/issue-104-105/rv1/step5/")',
     'ALLOWED_PREFIXES = (".pdca/status/issue-104-105.md", ".pdca/issue-104-105/rv1/step8/")', 1),
    ('''    rc_step4, step4_diff, _ = git(["diff", "--name-only", "HEAD", "--",
                                   ".pdca/issue-104-105/rv1/step4/"])''',
     '''    rc_step4, step4_diff, _ = git(["diff", "--name-only", "HEAD", "--",
                                   ".pdca/issue-104-105/rv1/step4/"])
    rc_step5, step5_diff, _ = git(["diff", "--name-only", "HEAD", "--",
                                   ".pdca/issue-104-105/rv1/step5/"])''', 1),
    ('log_path = ".pdca/issue-104-105/rv1/step5/logs/compat-step5.log"',
     'log_path = ".pdca/issue-104-105/rv1/step8/logs/compat-step8.log"', 1),
    ('''          and rc_step4 == 0 and step4_diff.strip() == "")''',
     '''          and rc_step4 == 0 and step4_diff.strip() == ""
          and rc_step5 == 0 and step5_diff.strip() == "")''', 1),
    ('fh.write("# Step 5 existing-test compatibility comparison (backward-compatible)\\n")',
     'fh.write("# Step 8 existing-test compatibility comparison (backward-compatible)\\n")', 1),
    (f'fh.write("baseline=tree at HEAD {HEAD4} "',
     f'fh.write("baseline=tree at HEAD {HEAD7} "', 1),
    ('"(accepted Step 4); no existing test edited/deleted/skipped/weakened; "\n                 "accepted Step 2, Step 3 and Step 4 artifacts unaltered\\n")',
     '"(accepted Step 7); no existing test edited/deleted/skipped/weakened; "\n                 "accepted Step 2-7 artifacts unaltered\\n")', 1),
    ('''        fh.write(f"git_diff_step4_exit={rc_step4} git_diff_step4_names={step4_diff!r}\\n")''',
     '''        fh.write(f"git_diff_step4_exit={rc_step4} git_diff_step4_names={step4_diff!r}\\n")
        fh.write(f"git_diff_step5_exit={rc_step5} git_diff_step5_names={step5_diff!r}\\n")''', 1),
    ('"isolated successor host exercised by step5 runner only (no JDK/full gate claimed)\\n")',
     '"isolated successor host exercised by step8 runner only (no JDK/full gate claimed)\\n")', 1),
])

patch("collect_task_start_compat.py", [
    ('"""Step 5 task-start compatibility comparison (in the first Step 5 packet,',
     '"""Step 8 task-start compatibility comparison (in the first Step 8 packet,', 1),
    ("not evidence-only-after-CHECK). Compares IN PLACE the full task-start\nbaseline SHA a35bd10c... to the frozen Step 5 candidate, covering:\n  - cumulative tracked commits a35bd..HEAD (accepted Steps 1-4),\n  - tracked worktree delta vs task-start and vs HEAD (uncommitted),\n  - non-ignored untracked paths anywhere,\n  - ignored candidate inputs under step5/ (isolated experiment surface).",
     "not evidence-only-after-CHECK). Compares IN PLACE the full task-start\nbaseline SHA a35bd10c... to the frozen Step 8 candidate, covering:\n  - cumulative tracked commits a35bd..HEAD (accepted Steps 1-7),\n  - tracked worktree delta vs task-start and vs HEAD (uncommitted),\n  - non-ignored untracked paths anywhere,\n  - ignored candidate inputs under step8/ (isolated experiment surface).", 1),
    ("Writes step5/logs/task-start-compat-step5.log;",
     "Writes step8/logs/task-start-compat-step8.log;", 1),
    (f'EXPECTED_HEAD = "{HEAD4}"', f'EXPECTED_HEAD = "{HEAD7}"', 1),
    ('STEP5 = WT + "/.pdca/issue-104-105/rv1/step5"\nHOST = STEP5 + "/src/host.cpp"\nLOG = STEP5 + "/logs/task-start-compat-step5.log"',
     'STEP8 = WT + "/.pdca/issue-104-105/rv1/step8"\nHOST = STEP8 + "/src/host.cpp"\nLOG = STEP8 + "/logs/task-start-compat-step8.log"', 1),
    ('["ls-files", "--others", "--ignored", "--exclude-standard", "--", ".pdca/issue-104-105/rv1/step5/"]',
     '["ls-files", "--others", "--ignored", "--exclude-standard", "--", ".pdca/issue-104-105/rv1/step8/"]', 1),
    ('["check-ignore", "-v", "--", ".pdca/issue-104-105/rv1/step5/src/host.cpp"]',
     '["check-ignore", "-v", "--", ".pdca/issue-104-105/rv1/step8/src/host.cpp"]', 1),
    ('# git check-ignore: exit 0 = ignored (expected for step5 host), 1 = not ignored.',
     '# git check-ignore: exit 0 = ignored (expected for step8 host), 1 = not ignored.', 1),
    ('fh.write("# Step 5 task-start compatibility comparison (cumulative from task-start, in first packet)\\n")',
     'fh.write("# Step 8 task-start compatibility comparison (cumulative from task-start, in first packet)\\n")', 1),
    ('"  non-ignored untracked enumeration, ignored step5 candidate inputs enumeration.\\n")',
     '"  non-ignored untracked enumeration, ignored step8 candidate inputs enumeration.\\n")', 1),
    ('fh.write(f"  ignored_step5_candidate_inputs:',
     'fh.write(f"  ignored_step8_candidate_inputs:', 1),
    ('"interpretation: existing tests/fixtures/shared helpers/configuration/normal-build/public-contract inputs are the tracked tree outside .pdca/; every tracked delta list above (committed cumulative through accepted Step 4 HEAD 97d8bbfc… plus uncommitted Step 5 status) is confined to .pdca/status + .pdca/issue-104-105/, and Step 5 product inputs are ignored files under step5/ only.\\n")',
     f'"interpretation: existing tests/fixtures/shared helpers/configuration/normal-build/public-contract inputs are the tracked tree outside .pdca/; every tracked delta list above (committed cumulative through accepted Step 7 HEAD {HEAD7[:8]}… plus uncommitted Step 8 status) is confined to .pdca/status + .pdca/issue-104-105/, and Step 8 product inputs are ignored files under step8/ only.\\n")', 1),
    ('f"uncommitted={uncommitted!r} ignored_step5={len(ignored)} host_sha256={host_sha} log={LOG}")',
     'f"uncommitted={uncommitted!r} ignored_step8={len(ignored)} host_sha256={host_sha} log={LOG}")', 1),
])

patch("probe_asan.py", [
    ('"""ASan/UBSan semantic probe for Step 5 (auxiliary; deliverable binary is the\nrunner\'s -O2 build). Builds the SAME source with sanitizers, runs success,\nreject, async-error, cancel, and three argv-boundary cases, writes\nlogs/probe-asan-step5.log.',
     '"""ASan/UBSan semantic probe for Step 8 (auxiliary; deliverable binary is the\nrunner\'s -O2 build). Builds the SAME source with sanitizers, runs success,\nreject, async-error, cancel, late-cancel, and three argv-boundary cases, writes\nlogs/probe-asan-step8.log.', 1),
    ("async callback error, which cleans up after the callback), the cancel path\n(blocker-occupied single-thread pool, accepted uv_cancel, terminal\nUV_ECANCELED callback, buffer reuse only after completion+cleanup) and the\nargv bounds behave without sanitizer findings.",
     "async callback error, which cleans up after the callback), the cancel path\n(blocker-occupied single-thread pool, accepted uv_cancel, terminal\nUV_ECANCELED callback, buffer reuse only after completion+cleanup), the\nlate-cancel path (managed delay, refused uv_cancel UV_EBUSY before the\ncallback, single original-read success callback, buffer reuse only after\ncompletion+cleanup) and the argv bounds behave without sanitizer findings.", 1),
    ('env_note = "ASAN_OPTIONS/UBSAN_OPTIONS default (host defaults); cancel case UV_THREADPOOL_SIZE=1"',
     'env_note = "ASAN_OPTIONS/UBSAN_OPTIONS default (host defaults); cancel case UV_THREADPOOL_SIZE=1; late case no env"', 1),
    ('''            ("cancel", [binary, fixture, "--cancel-accepted-read"], 1,
             "RESULT=FAIL_READ_CANCELLED", pool1),''',
     '''            ("cancel", [binary, fixture, "--cancel-accepted-read"], 1,
             "RESULT=FAIL_READ_CANCELLED", pool1),
            ("late", [binary, fixture, "--late-cancel-read"], 0,
             "RESULT=OK", None),''', 1),
    ('''        check("cancel_env_pool1_recorded",''',
     '''        lat = results.get("late", {}).get("stdout", "")
        expected_ebusy = -errno_mod.EBUSY
        check("late_callback_count_1", "READ_CALLBACK_COUNT=1" in lat)
        check("late_cleanup_count_1", "READ_CLEANUP_COUNT=1" in lat and
              lat.count("name=read_cleanup tid=") == 1)
        check("late_refused_ebusy_then_original_success",
              f"CANCEL_RC={expected_ebusy}" in lat and "CANCEL_ACCEPTED=0" in lat and
              "READ_CALLBACK_ERROR=0" in lat and "READ_LEN=20" in lat and
              "LATE_CANCEL_READ_SUBMIT" in lat and "FAULT_INJECTION" not in lat and
              "RESULT=FAIL" not in lat and "LATE_CANCEL_DELAY_US=100000" in lat)
        check("late_refusal_before_callback_reuse_after_cleanup",
              "BUFFER_REUSABLE_AFTER_COMPLETION=1" in lat and
              lat.find("name=cancel_returned") >= 0 and
              lat.find("name=cancel_returned") < lat.find("name=read_callback") and
              lat.find("name=read_callback") < lat.find("name=read_cleanup") and
              lat.find("name=read_cleanup") < lat.find("name=buffer_reusable_after_completion"))
        check("cancel_env_pool1_recorded",''', 1),
    ('log_path = os.path.join(step4, "logs", "probe-asan-step5.log")',
     'log_path = os.path.join(step4, "logs", "probe-asan-step8.log")', 1),
    ('fh.write("# Step 5 ASan/UBSan probe record (auxiliary probe, not the deliverable build)\\n")',
     'fh.write("# Step 8 ASan/UBSan probe record (auxiliary probe, not the deliverable build)\\n")', 1),
])
print("adapt done")
