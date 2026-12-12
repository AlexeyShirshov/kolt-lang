"""Resolve, tag and complete a verified milestone release.

Pattern adapted from AlexeyShirshov/pginline (scripts/release_milestone.py),
simplified for Kolt: deterministic release notes (no model providers);
NuGet publishing is the separate trusted-publishing workflow dispatched
from here (see docs/kolt/release-process.md).

Flow: a merged ``release/<version>`` pull request into ``main`` triggers
``resolve`` (exact PR, merge commit, milestone, package version in
``packaging/Kolt.Versions.props``, all milestone issues closed), then the
workflow waits for the ``verify`` run of that exact merge commit, and only
then ``prepare`` (annotated tag) and ``finalize`` (GitHub release) run, and
``dispatch`` starts the independent NuGet publishing workflow on the exact
tag. The milestone is closed by ``close --package-pushed`` only after that
publishing workflow confirms a successful push. Every step is idempotent
so a workflow_dispatch backfill with the PR number can safely retry.
"""
import argparse
import base64
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

REPOSITORY = "AlexeyShirshov/kolt-lang"
VERSION = r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"
RELEASE_BRANCH = re.compile(r"release/(?P<version>" + VERSION + r")(?:-[a-z][a-z0-9-]*)?")
TAG = re.compile(r"v" + VERSION + r"(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?")
SHA = re.compile(r"[0-9a-f]{40}")
METADATA_PREFIX = "Kolt-Release-Metadata: "
VERSIONS_PROPS = "packaging/Kolt.Versions.props"
VERSION_PREFIX = re.compile(r"<KoltVersionPrefix>([^<]+)</KoltVersionPrefix>")


class ReleaseError(RuntimeError):
    pass


class Api:
    def __init__(self, token):
        self.base = f"https://api.github.com/repos/{REPOSITORY}/"
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "kolt-milestone-release",
        }

    def request(self, method, path, body=None, *, missing_ok=False):
        req = urllib.request.Request(
            self.base + path, method=method, headers=self.headers,
            data=None if body is None else json.dumps(body).encode("utf-8"),
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as response:
                raw = response.read()
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as error:
            if error.code == 404 and missing_ok:
                return None
            raise ReleaseError(
                f"GitHub API {method} {path}: HTTP {error.code}: "
                + error.read().decode("utf-8", errors="replace")
            ) from error

    def get(self, path, *, missing_ok=False):
        return self.request("GET", path, missing_ok=missing_ok)

    def post(self, path, body):
        return self.request("POST", path, body)

    def patch(self, path, body):
        return self.request("PATCH", path, body)

    def pages(self, path):
        items = []
        separator = "&" if "?" in path else "?"
        for page in range(1, 101):
            batch = self.get(f"{path}{separator}per_page=100&page={page}")
            items.extend(batch)
            if len(batch) < 100:
                return items
        raise ReleaseError("Pagination limit exceeded")


def require(condition, message):
    if not condition:
        raise ReleaseError(message)


def branch_version(branch):
    match = RELEASE_BRANCH.fullmatch(branch)
    require(match is not None, "Use release/<milestone>, e.g. release/0.2.0")
    return match.group("version")


def tag_ref(tag):
    return "git/ref/tags/" + urllib.parse.quote(tag, safe="")


def read_tag(api, tag, commit, *, missing_ok=False):
    ref = api.get(tag_ref(tag), missing_ok=missing_ok)
    if ref is None:
        return None
    obj = ref["object"]
    if obj["type"] == "commit":
        require(obj["sha"] == commit, f"Tag {tag} points to a different commit")
        return {"annotated": False, "message": None}
    require(obj["type"] == "tag", f"Unsupported tag object for {tag}")
    annotation = api.get(f"git/tags/{obj['sha']}")
    target = annotation["object"]
    require(
        annotation["tag"] == tag and target["type"] == "commit" and target["sha"] == commit,
        f"Tag {tag} points to a different object or commit",
    )
    return {"annotated": True, "message": annotation["message"]}


def issue_line(issue):
    number = issue["number"]
    title = " ".join(issue["title"].split())
    title = title.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]")
    state = issue["state"]
    reason = issue.get("state_reason")
    status = state + (f": {reason}" if state == "closed" and reason else "")
    return f"- #{number} — {title} ({status})"


def make_notes(version, pr, milestone, issues):
    description = (milestone.get("description") or "").strip()
    url = f"https://github.com/{REPOSITORY}"
    lines = [
        f"Kolt {version}", "",
        f"Milestone: [{version}]({url}/milestone/{milestone['number']})",
        f"Merged pull request: #{pr['number']} — {' '.join(pr['title'].split())}",
    ]
    if description:
        lines.extend(["", description])
    body = (pr.get("body") or "").strip()
    if body:
        lines.extend(["", "## Pull request description", "", body[:12000]])
    lines.extend(["", "## Milestone issues (status at tag creation)", ""])
    lines.extend(issue_line(issue) for issue in sorted(issues, key=lambda x: x["number"]))
    if not issues:
        lines.append("No issues assigned to the milestone.")
    lines.extend(["", f"Commit: {pr['merge_commit_sha']}", ""])
    return "\n".join(lines)


def packaging_version(api, commit):
    payload = api.get(f"contents/{VERSIONS_PROPS}?ref={commit}")
    require(payload.get("encoding") == "base64", f"Cannot read {VERSIONS_PROPS} at {commit}")
    text = base64.b64decode(payload["content"]).decode("utf-8")
    match = VERSION_PREFIX.search(text)
    require(match is not None, f"No KoltVersionPrefix in {VERSIONS_PROPS} at {commit}")
    return match.group(1).strip()


def milestone_members(api, milestone):
    return api.pages(f"issues?state=all&milestone={milestone['number']}")


def require_milestone_complete(api, milestone):
    """Refuse to release (or close) while milestone work is still open.

    Unlike pginline, Kolt automation never closes milestone issues itself:
    finishing or moving an issue is a human decision made before the
    release PR is merged.
    """
    items = milestone_members(api, milestone)
    open_issues = sorted(
        i["number"] for i in items if "pull_request" not in i and i["state"] != "closed"
    )
    require(not open_issues, f"Milestone {milestone['title']} still has open issues: {open_issues}")
    open_prs = sorted(
        i["number"] for i in items if "pull_request" in i and i["state"] == "open"
    )
    require(not open_prs, f"Milestone {milestone['title']} still has open pull requests: {open_prs}")
    return [i for i in items if "pull_request" not in i]


def resolve_release(api, pr_number):
    pr = api.get(f"pulls/{pr_number}")
    require(pr.get("merged") is True, "The pull request is not merged")
    require(pr["base"]["ref"] == "main", "The pull request must target main")
    require(
        pr["head"].get("repo") is not None
        and pr["head"]["repo"]["full_name"] == REPOSITORY
        and pr["base"]["repo"]["full_name"] == REPOSITORY,
        "Release branches must originate in the Kolt repository",
    )
    version = branch_version(pr["head"]["ref"])
    tag = f"v{version}"
    commit = pr.get("merge_commit_sha") or ""
    require(SHA.fullmatch(commit) is not None, "Missing merge commit SHA")
    comparison = api.get(f"compare/{commit}...main")
    require(
        comparison["status"] in ("ahead", "identical")
        and comparison["merge_base_commit"]["sha"] == commit,
        "The merge commit is not reachable from main",
    )
    declared = packaging_version(api, commit)
    require(
        declared == version,
        f"{VERSIONS_PROPS} declares {declared} but the release branch is release/{version}; "
        "bump KoltVersionPrefix on the release branch before merging",
    )
    milestones = [m for m in api.pages("milestones?state=all") if m["title"] == version]
    require(len(milestones) == 1, f"Expected exactly one milestone named {version}")
    milestone = milestones[0]
    if pr.get("milestone"):
        require(pr["milestone"]["number"] == milestone["number"], "PR milestone mismatch")
    require_milestone_complete(api, milestone)
    return pr, version, tag, commit, milestone


def encode_metadata(pr, milestone, issues):
    data = {
        "schema": 1,
        "pr": pr["number"],
        "milestone": milestone["number"],
        "issues": sorted(i["number"] for i in issues),
    }
    return METADATA_PREFIX + json.dumps(data, sort_keys=True, separators=(",", ":"))


def decode_metadata(message):
    # The trailer is appended by code, after all release-note text.
    # Older/manual annotations deliberately do not authorize automatic closure.
    lines = message.rstrip("\n").split("\n")
    if not lines or not lines[-1].startswith(METADATA_PREFIX):
        return None, message
    try:
        data = json.loads(lines[-1][len(METADATA_PREFIX):])
    except (ValueError, TypeError) as error:
        raise ReleaseError("Invalid automated release metadata") from error
    require(isinstance(data, dict) and set(data) == {"schema", "pr", "milestone", "issues"},
            "Invalid automated release metadata")
    require(type(data["schema"]) is int and data["schema"] == 1,
            "Unsupported release metadata schema")
    require(all(type(data[key]) is int and data[key] > 0 for key in ("pr", "milestone")),
            "Invalid release PR or milestone number")
    numbers = data["issues"]
    require(isinstance(numbers, list) and all(type(n) is int and n > 0 for n in numbers)
            and numbers == sorted(set(numbers)), "Invalid release issue snapshot")
    return data, "\n".join(lines[:-1]).rstrip() + "\n"


def prepare(api, pr_number, expected_commit=None):
    pr, version, tag, commit, milestone = resolve_release(api, pr_number)
    if expected_commit is not None:
        require(commit == expected_commit, "Release merge commit changed after verification")
    current = read_tag(api, tag, commit, missing_ok=True)
    if current is None:
        issues = require_milestone_complete(api, milestone)
        notes = make_notes(version, pr, milestone, issues)
        notes += "\n" + encode_metadata(pr, milestone, issues) + "\n"
        annotation = api.post("git/tags", {
            "tag": tag, "message": notes, "object": commit, "type": "commit",
            "tagger": {
                "name": "github-actions[bot]",
                "email": "41898282+github-actions[bot]@users.noreply.github.com",
            },
        })
        api.post("git/refs", {"ref": f"refs/tags/{tag}", "sha": annotation["sha"]})
        print(f"Created annotated tag {tag} at {commit}")
    else:
        require(current["annotated"], f"Existing {tag} is lightweight; refusing to replace it")
        print(f"Reusing existing annotated tag {tag} at {commit}")
    return tag, commit


def installation_notes(tag):
    """Deterministic NuGet instructions for the exact release version."""
    require(TAG.fullmatch(tag) is not None, "Invalid release tag")
    version = tag[1:]
    return (
        "\n## Installation and upgrade\n\n"
        f"NuGet: [Kolt.Sdk {version}](https://www.nuget.org/packages/Kolt.Sdk/{version}).\n\n"
        "NuGet publishing runs independently after this GitHub release is "
        "created. This release does not by itself certify NuGet package "
        "availability; use the commands below once this exact version is "
        "published to NuGet.\n\n"
        "### .NET CLI\n\n"
        "Run from the target project directory to install the Kolt.Sdk "
        "MSBuild SDK or update an existing reference (the SDK pulls in "
        "Kolt.Toolchain and Kolt.Stdlib implicitly):\n\n"
        f"```bash\ndotnet add package Kolt.Sdk --version {version}\n```\n\n"
        "Project templates are a separate package:\n\n"
        f"```bash\ndotnet new install Kolt.Templates --version {version}\n```\n"
    )


def finalize(api, tag, commit):
    require(TAG.fullmatch(tag) is not None, "Invalid release tag")
    require(SHA.fullmatch(commit) is not None, "Invalid release commit")
    annotation = read_tag(api, tag, commit)
    if not annotation["annotated"]:
        print(f"{tag} is a manual lightweight tag; no automatic GitHub release")
        return
    existing = api.get("releases/tags/" + urllib.parse.quote(tag, safe=""), missing_ok=True)
    if existing is not None:
        require(existing["tag_name"] == tag, "Existing release tag mismatch")
        print(f"GitHub release {tag} already exists; preserving it")
        return
    _, notes = decode_metadata(annotation["message"])
    notes += installation_notes(tag)
    api.post("releases", {
        "tag_name": tag,
        "target_commitish": commit,
        "name": f"Kolt {tag[1:]}",
        "body": notes,
        "draft": False,
        "prerelease": "-" in tag,
    })
    print(f"Created GitHub release {tag} after successful build and tests")


def dispatch(api, tag, commit):
    require(TAG.fullmatch(tag) is not None, "Invalid release tag")
    require(SHA.fullmatch(commit) is not None, "Invalid release commit")
    annotation = read_tag(api, tag, commit)
    require(annotation["annotated"], "Automatic publishing requires an annotated release tag")
    existing = api.get("releases/tags/" + urllib.parse.quote(tag, safe=""), missing_ok=True)
    require(existing is not None and existing["tag_name"] == tag
            and not existing.get("draft", False),
            "Create the GitHub release before dispatching NuGet publishing")
    # The GITHUB_TOKEN tag write does not fire a push workflow. Explicitly
    # dispatch the trusted publishing workflow on the exact tag,
    # independently of GitHub release creation and milestone closure.
    api.post("actions/workflows/publish-nuget.yml/dispatches", {"ref": tag})
    print(f"Dispatched publish-nuget.yml for {tag}; publication is not yet confirmed")


def close_milestone(api, tag, commit, *, package_pushed=False):
    require(TAG.fullmatch(tag) is not None, "Invalid release tag")
    require(SHA.fullmatch(commit) is not None, "Invalid release commit")
    annotation = read_tag(api, tag, commit)
    if not annotation["annotated"]:
        print(f"{tag} is a manual lightweight tag; no automatic milestone closure")
        return
    metadata, _ = decode_metadata(annotation["message"])
    if metadata is None:
        print(f"{tag} has no automatic milestone metadata; no milestone will be closed")
        return
    _, _, expected_tag, expected_commit, milestone = resolve_release(api, metadata["pr"])
    require(expected_tag == tag and expected_commit == commit,
            "Release PR does not match the tagged commit and version")
    require(milestone["number"] == metadata["milestone"], "Release milestone mismatch")
    if not package_pushed:
        print(f"Deferring milestone {tag[1:]} closure until successful NuGet push")
        return
    expected = set(metadata["issues"])
    items = milestone_members(api, milestone)
    actual = {i["number"] for i in items if "pull_request" not in i}
    require(actual == expected,
            f"Milestone membership changed since tagging: added {sorted(actual - expected)}, "
            f"removed {sorted(expected - actual)}. Review release scope before retrying.")
    require_milestone_complete(api, milestone)
    current = api.get(f"milestones/{milestone['number']}")
    require(current["title"] == tag[1:], "Milestone title changed during completion")
    if current["state"] == "open":
        saved = api.patch(f"milestones/{milestone['number']}", {"state": "closed"})
        require(saved["state"] == "closed", "Could not verify milestone closure")
        print(f"Closed milestone {current['title']} after successful build and tests")
    else:
        print(f"Milestone {current['title']} already closed")


def select_verify_run(runs):
    """Latest ``verify`` workflow run from a workflow-runs listing, or None."""
    candidates = [r for r in runs if r.get("name") == "verify"]
    if not candidates:
        return None
    return max(candidates, key=lambda r: (r.get("created_at") or "", r.get("id") or 0))


def wait_verify(api, commit, *, timeout_seconds=150 * 60, interval_seconds=60, _sleep=time.sleep):
    require(SHA.fullmatch(commit) is not None, "Invalid release commit")
    path = f"actions/runs?head_sha={commit}&event=push&per_page=100"
    elapsed = 0
    while True:
        listing = api.get(path)
        run = select_verify_run(listing.get("workflow_runs", []))
        if run is not None and run.get("status") == "completed":
            conclusion = run.get("conclusion")
            require(conclusion == "success",
                    f"verify run {run.get('id')} for {commit} concluded {conclusion!r}, not success")
            print(f"verify run {run.get('id')} for {commit} succeeded")
            return run
        if elapsed >= timeout_seconds:
            state = "not found" if run is None else f"status={run.get('status')}"
            raise ReleaseError(
                f"Timed out after {timeout_seconds}s waiting for the verify run of {commit} ({state})"
            )
        _sleep(interval_seconds)
        elapsed += interval_seconds


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    resolve_parser = sub.add_parser("resolve")
    resolve_parser.add_argument("--pr", type=int, required=True)
    wait_parser = sub.add_parser("wait-verify")
    wait_parser.add_argument("--commit", required=True)
    wait_parser.add_argument("--timeout-minutes", type=int, default=150)
    wait_parser.add_argument("--interval-seconds", type=int, default=60)
    for command in ("prepare",):
        release_parser = sub.add_parser(command)
        release_parser.add_argument("--pr", type=int, required=True)
        release_parser.add_argument("--commit", required=True)
    for command in ("finalize", "close", "dispatch"):
        tag_parser = sub.add_parser(command)
        tag_parser.add_argument("--tag", required=True)
        tag_parser.add_argument("--commit", required=True)
        if command == "close":
            tag_parser.add_argument("--package-pushed", action="store_true")
    args = parser.parse_args()
    require(os.environ.get("GITHUB_REPOSITORY") == REPOSITORY, "Unexpected repository")
    api = Api(os.environ["GH_TOKEN"])
    try:
        if args.command == "resolve":
            require(args.pr > 0, "Invalid pull request number")
            _, version, tag, commit, _ = resolve_release(api, args.pr)
            output = f"version={version}\ntag={tag}\ncommit={commit}\n"
            if os.environ.get("GITHUB_OUTPUT"):
                with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as file:
                    file.write(output)
            print(output, end="")
        elif args.command == "wait-verify":
            require(args.timeout_minutes > 0 and args.interval_seconds > 0,
                    "Timeout and interval must be positive")
            wait_verify(api, args.commit,
                        timeout_seconds=args.timeout_minutes * 60,
                        interval_seconds=args.interval_seconds)
        elif args.command == "prepare":
            require(args.pr > 0, "Invalid pull request number")
            require(SHA.fullmatch(args.commit) is not None, "Invalid verified merge commit")
            prepare(api, args.pr, args.commit)
        elif args.command == "finalize":
            finalize(api, args.tag, args.commit)
        elif args.command == "dispatch":
            dispatch(api, args.tag, args.commit)
        else:
            close_milestone(api, args.tag, args.commit, package_pushed=args.package_pushed)
    except ReleaseError as error:
        raise SystemExit(str(error)) from error


if __name__ == "__main__":
    main()
