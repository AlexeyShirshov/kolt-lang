"""Offline release automation tests. No network or real credentials."""
import base64
from copy import deepcopy
import json
import os
import sys
import unittest
from unittest.mock import patch
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import release_milestone as release

COMMIT = "a" * 40
TAG_OBJECT = "b" * 40
TAG = "v0.1.0"


class FakeApi:
    def __init__(self):
        self.pr = {
            "number": 40,
            "title": "0.1.0 foundation",
            "body": "Foundation release.",
            "merged": True,
            "merge_commit_sha": COMMIT,
            "head": {"ref": "release/0.1.0", "repo": {"full_name": release.REPOSITORY}},
            "base": {"ref": "main", "repo": {"full_name": release.REPOSITORY}},
            "milestone": None,
        }
        self.milestones = [{"title": "0.1.0", "number": 1, "description": "Foundation.", "state": "open"}]
        self.issues = [
            {"number": 3, "title": "Baseline CI", "state": "closed", "state_reason": "completed"},
            {"number": 5, "title": "Benchmarks", "state": "closed", "state_reason": "completed"},
            {"number": 40, "title": "Release PR", "state": "closed", "pull_request": {}},
        ]
        for issue in self.issues:
            issue["milestone"] = {"number": 1, "title": "0.1.0"}
        self.comparison = {"status": "ahead", "merge_base_commit": {"sha": COMMIT}}
        self.files = [{
            "filename": "src/compiler/koltc/Main.kt", "status": "modified",
            "additions": 3, "deletions": 1, "patch": "@@ x @@\n+change",
        }]
        self.commits = [{"sha": COMMIT, "commit": {"message": "Release work"}}]
        self.package_version = "0.1.0"
        self.ref = None
        self.annotation = None
        self.release = None
        self.run_batches = []
        self.writes = []

    def props_payload(self, commit):
        assert commit == COMMIT
        xml = f"<Project><PropertyGroup><KoltVersionPrefix>{self.package_version}</KoltVersionPrefix></PropertyGroup></Project>"
        return {"encoding": "base64", "content": base64.b64encode(xml.encode()).decode()}

    def get(self, path, *, missing_ok=False):
        result = {
            "pulls/40": self.pr,
            f"compare/{COMMIT}...main": self.comparison,
            f"contents/{release.VERSIONS_PROPS}?ref={COMMIT}": self.props_payload(COMMIT),
            "milestones/1": self.milestones[0],
            **{f"issues/{i['number']}": i for i in self.issues},
            f"git/ref/tags/{TAG}": self.ref,
            f"git/tags/{TAG_OBJECT}": self.annotation,
            f"releases/tags/{TAG}": self.release,
        }.get(path, ...)
        if result is ... and path.startswith("actions/runs?"):
            batch = self.run_batches.pop(0) if len(self.run_batches) > 1 else self.run_batches[0]
            return {"workflow_runs": deepcopy(batch)}
        if result is ...:
            raise AssertionError(f"Unexpected GET: {path}")
        if result is None and not missing_ok:
            raise AssertionError(f"Unexpected missing path: {path}")
        return deepcopy(result)

    def pages(self, path):
        return deepcopy({
            "milestones?state=all": self.milestones,
            "issues?state=all&milestone=1": self.issues,
            "pulls/40/files": self.files,
            "pulls/40/commits": self.commits,
        }[path])

    def patch(self, path, body):
        self.writes.append((path, deepcopy(body)))
        if path == "milestones/1":
            self.milestones[0].update(body)
            return deepcopy(self.milestones[0])
        for issue in self.issues:
            if path == f"issues/{issue['number']}":
                issue.update(body)
                return deepcopy(issue)
        raise AssertionError(f"Unexpected patch: {path}")

    def post(self, path, body):
        self.writes.append((path, deepcopy(body)))
        if path == "git/tags":
            self.annotation = {
                "tag": body["tag"], "message": body["message"],
                "object": {"type": body["type"], "sha": body["object"]},
            }
            return {"sha": TAG_OBJECT}
        if path == "git/refs":
            self.ref = {"object": {"type": "tag", "sha": body["sha"]}}
        elif path == "releases":
            self.release = {"tag_name": body["tag_name"], "name": body["name"], "body": body["body"]}
        elif path == "actions/workflows/publish-nuget.yml/dispatches":
            pass
        else:
            raise AssertionError(f"Unexpected write: {path}")
        return {}

    def posts(self, path):
        return [b for p, b in self.writes if p == path]


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.api = FakeApi()

    def test_branch_version(self):
        self.assertEqual(release.branch_version("release/0.2.0"), "0.2.0")
        self.assertEqual(release.branch_version("release/0.1.0-foundation"), "0.1.0")
        for bad in ("main", "release/foo", "release/0.1", "issue/3-x"):
            with self.assertRaises(release.ReleaseError):
                release.branch_version(bad)

    def test_resolve_happy_path(self):
        _, version, tag, commit, milestone = release.resolve_release(self.api, 40)
        self.assertEqual((version, tag, commit, milestone["number"]), ("0.1.0", TAG, COMMIT, 1))

    def test_resolve_rejects_package_version_mismatch(self):
        self.api.package_version = "0.2.0"
        with self.assertRaisesRegex(release.ReleaseError, "declares 0.2.0"):
            release.resolve_release(self.api, 40)

    def test_resolve_rejects_open_milestone_issue(self):
        self.api.issues[0]["state"] = "open"
        self.api.issues[0].pop("state_reason", None)
        with self.assertRaisesRegex(release.ReleaseError, "open issues: \\[3\\]"):
            release.resolve_release(self.api, 40)

    def test_resolve_rejects_unmerged_and_fork(self):
        self.api.pr["merged"] = False
        with self.assertRaises(release.ReleaseError):
            release.resolve_release(self.api, 40)
        self.api.pr["merged"] = True
        self.api.pr["head"]["repo"] = None
        with self.assertRaises(release.ReleaseError):
            release.resolve_release(self.api, 40)

    def test_prepare_creates_tag_once_and_retry_reuses_it(self):
        release.prepare(self.api, 40, COMMIT)
        release.prepare(self.api, 40, COMMIT)
        self.assertEqual(len(self.api.posts("git/tags")), 1)
        self.assertEqual(self.api.annotation["tag"], TAG)
        self.assertIn(release.METADATA_PREFIX, self.api.annotation["message"])

    def test_prepare_rejects_conflicting_tag(self):
        self.api.ref = {"object": {"type": "commit", "sha": "c" * 40}}
        with self.assertRaisesRegex(release.ReleaseError, "different commit"):
            release.prepare(self.api, 40, COMMIT)
        self.api.ref = {"object": {"type": "commit", "sha": COMMIT}}
        with self.assertRaisesRegex(release.ReleaseError, "lightweight"):
            release.prepare(self.api, 40, COMMIT)

    def test_finalize_creates_release_once_without_metadata(self):
        release.prepare(self.api, 40, COMMIT)
        release.finalize(self.api, TAG, COMMIT)
        release.finalize(self.api, TAG, COMMIT)
        self.assertEqual(len(self.api.posts("releases")), 1)
        body = self.api.posts("releases")[0]["body"]
        self.assertNotIn(release.METADATA_PREFIX, body)
        self.assertIn("dotnet add package Kolt.Sdk --version 0.1.0", body)
        self.assertEqual(self.api.posts("releases")[0]["name"], "Kolt 0.1.0")

    def test_close_defers_until_package_pushed(self):
        release.prepare(self.api, 40, COMMIT)
        release.finalize(self.api, TAG, COMMIT)
        release.close_milestone(self.api, TAG, COMMIT)
        self.assertEqual(self.api.milestones[0]["state"], "open")
        self.assertEqual(self.api.posts("milestones/1"), [])

    def test_dispatch_requires_github_release_then_dispatches_tag(self):
        release.prepare(self.api, 40, COMMIT)
        with self.assertRaisesRegex(release.ReleaseError, "before dispatching"):
            release.dispatch(self.api, TAG, COMMIT)
        release.finalize(self.api, TAG, COMMIT)
        release.dispatch(self.api, TAG, COMMIT)
        dispatches = self.api.posts("actions/workflows/publish-nuget.yml/dispatches")
        self.assertEqual(dispatches, [{"ref": TAG}])

    def test_close_closes_milestone_after_release(self):
        release.prepare(self.api, 40, COMMIT)
        release.finalize(self.api, TAG, COMMIT)
        release.close_milestone(self.api, TAG, COMMIT, package_pushed=True)
        self.assertEqual(self.api.milestones[0]["state"], "closed")
        # Idempotent retry.
        release.close_milestone(self.api, TAG, COMMIT, package_pushed=True)
        self.assertEqual(self.api.milestones[0]["state"], "closed")

    def test_close_rejects_membership_change_before_write(self):
        release.prepare(self.api, 40, COMMIT)
        late = {"number": 43, "title": "Layout", "state": "closed", "milestone": {"number": 1}}
        self.api.issues.append(late)
        with self.assertRaisesRegex(release.ReleaseError, "membership changed"):
            release.close_milestone(self.api, TAG, COMMIT, package_pushed=True)
        self.assertEqual(self.api.milestones[0]["state"], "open")
        self.assertEqual(self.api.posts("milestones/1"), [])

    def test_manual_lightweight_tag_is_never_touched(self):
        self.api.ref = {"object": {"type": "commit", "sha": COMMIT}}
        release.finalize(self.api, TAG, COMMIT)
        release.close_milestone(self.api, TAG, COMMIT)
        self.assertEqual(self.api.posts("releases"), [])
        self.assertEqual(self.api.milestones[0]["state"], "open")

    def test_select_verify_run_picks_latest_verify(self):
        runs = [
            {"id": 1, "name": "verify", "created_at": "2026-01-01T00:00:00Z", "status": "completed", "conclusion": "success"},
            {"id": 2, "name": "other", "created_at": "2026-01-02T00:00:00Z", "status": "completed", "conclusion": "success"},
            {"id": 3, "name": "verify", "created_at": "2026-01-03T00:00:00Z", "status": "in_progress", "conclusion": None},
        ]
        self.assertEqual(release.select_verify_run(runs)["id"], 3)
        self.assertIsNone(release.select_verify_run([]))
        self.assertIsNone(release.select_verify_run([runs[1]]))

    def test_wait_verify_polls_until_success(self):
        self.api.run_batches = [
            [],
            [{"id": 9, "name": "verify", "status": "in_progress", "conclusion": None, "created_at": "t"}],
            [{"id": 9, "name": "verify", "status": "completed", "conclusion": "success", "created_at": "t"}],
        ]
        sleeps = []
        run = release.wait_verify(self.api, COMMIT, timeout_seconds=300, interval_seconds=60,
                                   _sleep=sleeps.append)
        self.assertEqual(run["id"], 9)
        self.assertEqual(sleeps, [60, 60])

    def test_wait_verify_rejects_failure_and_timeout(self):
        self.api.run_batches = [
            [{"id": 9, "name": "verify", "status": "completed", "conclusion": "failure", "created_at": "t"}],
        ]
        with self.assertRaisesRegex(release.ReleaseError, "concluded 'failure'"):
            release.wait_verify(self.api, COMMIT, timeout_seconds=300, interval_seconds=60,
                                 _sleep=lambda s: None)
        self.api.run_batches = [[]]
        with self.assertRaisesRegex(release.ReleaseError, "Timed out"):
            release.wait_verify(self.api, COMMIT, timeout_seconds=120, interval_seconds=60,
                                 _sleep=lambda s: None)

    def test_summary_validation(self):
        ok = release.validate_summary(
            '```json\n{"overview": "Adds x.", "breaking_changes": [], "changed": [],'
            ' "fixed": [], "added": ["Added x"]}\n```')
        self.assertEqual(ok["added"], ["Added x"])
        self.assertEqual(ok["overview"], "Adds x.")
        with self.assertRaises(release.NotesValidationError):
            release.validate_summary(
                '{"overview": "Adds x.", "breaking_changes": [], "changed": [],'
                ' "fixed": ["Fixed #99 thing"], "added": []}', issue_numbers=[3])
        for bad in ('{"summary": [], "limitations": []}',
                    '{"overview": "x", "breaking_changes": [], "changed": [], "fixed": [], "added": [], "extra": 1}',
                    '{"overview": "see https://example.com", "breaking_changes": [], "changed": [], "fixed": [], "added": []}',
                    '{"overview": "has [brackets]", "breaking_changes": [], "changed": [], "fixed": [], "added": []}',
                    '{"overview": "mentions commit abc", "breaking_changes": [], "changed": [], "fixed": [], "added": []}',
                    '{"overview": "", "breaking_changes": [], "changed": [], "fixed": [], "added": []}',
                    'not json'):
            with self.assertRaises(release.NotesValidationError):
                release.validate_summary(bad)

    def test_summary_transfer_roundtrip_and_invalid_fallback(self):
        summary = {"overview": "Adds x.", "breaking_changes": [], "changed": [],
                   "fixed": [], "added": ["Added x"]}
        self.assertEqual(release.decode_summary(release.encode_summary(summary)), summary)
        self.assertEqual(release.encode_summary(None), "")
        self.assertIsNone(release.decode_summary("not!base64!"))
        self.assertIsNone(release.decode_summary(base64.b64encode(b'{"summary": []}').decode()))

    def test_generate_uses_model_when_configured(self):
        summary = {"overview": "Adds the release pipeline.", "breaking_changes": [],
                   "changed": [], "fixed": [], "added": ["Added the release pipeline"]}
        with patch.dict(os.environ, {"OPENROUTER_API_KEY": "fake-key"}, clear=True), \
                patch.object(release, "request_summary", return_value=summary) as request:
            notes = release.generate_notes(self.api, 40, COMMIT)
        self.assertEqual(notes, summary)
        request.assert_called_once()
        self.assertEqual(request.call_args.args[0], "OpenRouter")

    def test_generate_skips_existing_tag(self):
        release.prepare(self.api, 40, COMMIT)
        with patch.dict(os.environ, {"OPENROUTER_API_KEY": "fake-key"}, clear=True), \
                patch.object(release, "request_summary") as request:
            self.assertIsNone(release.generate_notes(self.api, 40, COMMIT))
        request.assert_not_called()

    def test_model_unconfigured_and_rejection_fall_back(self):
        pr, _, _, _, milestone = release.resolve_release(self.api, 40)
        issues = [i for i in self.api.issues if "pull_request" not in i]
        with patch.dict(os.environ, {}, clear=True):
            self.assertIsNone(release.model_summary(self.api, pr, milestone, issues))
        with patch.dict(os.environ, {"OPENROUTER_API_KEY": "fake-key"}, clear=True), \
                patch.object(release, "request_summary",
                             side_effect=release.NotesValidationError("rejected")):
            self.assertIsNone(release.model_summary(self.api, pr, milestone, issues))

    def test_summary_in_notes_and_metadata_unchanged(self):
        summary = {"overview": "Adds the release pipeline.", "breaking_changes": [],
                   "changed": [], "fixed": [], "added": ["Added the release pipeline"]}
        release.prepare(self.api, 40, COMMIT, summary)
        message = self.api.annotation["message"]
        self.assertIn("Adds the release pipeline.", message)
        self.assertIn("## New features", message)
        self.assertIn("Added the release pipeline", message)
        metadata, _ = release.decode_metadata(message)
        self.assertEqual(metadata["issues"], [3, 5])

    def test_opencode_free_model_gate_and_output_parsing(self):
        with self.assertRaisesRegex(release.NotesValidationError, "free model"):
            release.request_opencode_summary("key", "opencode/some-paid-model", "prompt", {})
        output = "\n".join([
            json.dumps({"type": "step_start"}),
            json.dumps({"type": "text", "part": {"text": '{"overview": "Added x.", "breaking_changes": [], '}}),
            json.dumps({"type": "text", "part": {"text": '"changed": [], "fixed": [], "added": []}'}}),
        ])
        self.assertEqual(release.parse_opencode_output(output)["overview"], "Added x.")
        with self.assertRaises(release.NotesValidationError):
            release.parse_opencode_output('{"type": "tool_use"}')

    def test_deterministic_summary_classifies_issues(self):
        milestone = {"description": "First sentence here. Second sentence follows."}
        issues = [
            {"number": 1, "title": "Crash on startup", "state": "closed", "labels": []},
            {"number": 2, "title": "New capability", "state": "closed",
             "labels": [{"name": "enhancement"}]},
            {"number": 3, "title": "Rename API", "state": "closed",
             "labels": [{"name": "breaking"}]},
            {"number": 4, "title": "Tidy internals", "state": "closed",
             "labels": [{"name": "bug"}], "state_reason": "not_planned"},
            {"number": 5, "title": "Fix the wrong result", "state": "closed", "labels": []},
        ]
        summary = release.deterministic_summary("0.1.0", milestone, issues)
        self.assertEqual(summary["overview"], "First sentence here.")
        self.assertEqual(summary["fixed"], ["Crash on startup (#1)", "Fix the wrong result (#5)"])
        self.assertEqual(summary["added"], ["New capability (#2)"])
        self.assertEqual(summary["breaking_changes"], ["Rename API (#3)"])
        self.assertEqual(summary["changed"], [])
        fallback = release.deterministic_summary("0.2.0", {}, [])
        self.assertEqual(fallback["overview"], "Kolt 0.2.0.")

    def test_evidence_context_filters_product_files_and_labels(self):
        self.api.files.append({
            "filename": "tests/ir/run.sh", "status": "modified",
            "additions": 1, "deletions": 0, "patch": "@@ x @@\n+test-change",
        })
        issues = [{**self.api.issues[0], "labels": [{"name": "bug"}]}]
        evidence = release.evidence_context(self.api, self.api.pr, self.api.milestones[0], issues)
        self.assertEqual([c["path"] for c in evidence["code_changes"]],
                         ["src/compiler/koltc/Main.kt"])
        self.assertEqual(evidence["issues"][0]["labels"], ["bug"])
        self.assertNotIn("commits", evidence)

    def test_deterministic_notes_without_model_summary(self):
        release.prepare(self.api, 40, COMMIT)
        message = self.api.annotation["message"]
        self.assertIn("## Changes", message)
        self.assertIn("Baseline CI (#3)", message)
        self.assertIn("Foundation.", message)
        self.assertNotIn("AI-generated", message)

    def test_decode_metadata_validation(self):
        data, _ = release.decode_metadata("notes\n" + release.encode_metadata(
            self.api.pr, self.api.milestones[0], self.api.issues[:1]) + "\n")
        self.assertEqual(data["issues"], [3])
        for bad in ('{"schema":2,"pr":40,"milestone":1,"issues":[]}',
                    '{"schema":1,"pr":40,"milestone":1,"issues":[5,5]}',
                    '{"schema":1,"pr":40,"milestone":1}'):
            with self.assertRaises(release.ReleaseError):
                release.decode_metadata("notes\n" + release.METADATA_PREFIX + bad + "\n")
        none_data, text = release.decode_metadata("plain manual tag\n")
        self.assertIsNone(none_data)
        self.assertEqual(text, "plain manual tag\n")


if __name__ == "__main__":
    unittest.main()
