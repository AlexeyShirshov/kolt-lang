"""Offline release automation tests. No network or real credentials."""
import base64
from copy import deepcopy
import sys
import unittest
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
