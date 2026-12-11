"""Verify that every project listed in portfolio.json is published as promised.

For each repository it checks, through the GitHub REST API, that the repository:

* exists and is public,
* is not archived,
* has the expected license,
* has a README,
* and that the latest completed workflow run on its default branch succeeded.

It also checks that every index document links every project, so the documents
cannot drift from the manifest.

Only the standard library is used. A token is optional: set GITHUB_TOKEN to raise
the API rate limit (the script never prints it).

Usage:
    python scripts/verify_portfolio.py            # documents + GitHub checks
    python scripts/verify_portfolio.py --offline  # documents only
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

API_ROOT = "https://api.github.com"
ROOT = Path(__file__).resolve().parent.parent


class NotFoundError(Exception):
    """The requested GitHub resource does not exist (HTTP 404)."""


class ApiError(Exception):
    """GitHub refused or failed a request for a reason other than 404."""


class Client(Protocol):
    def get(self, path: str) -> Any: ...


class GitHubClient:
    """Minimal read-only GitHub REST client."""

    def __init__(self, token: str | None = None, timeout: float = 20.0) -> None:
        self._token = token
        self._timeout = timeout

    def get(self, path: str) -> Any:
        request = urllib.request.Request(f"{API_ROOT}{path}")
        request.add_header("Accept", "application/vnd.github+json")
        request.add_header("X-GitHub-Api-Version", "2022-11-28")
        request.add_header("User-Agent", "portfolio-verifier")
        if self._token:
            request.add_header("Authorization", f"Bearer {self._token}")
        try:
            with urllib.request.urlopen(request, timeout=self._timeout) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code == 404:
                raise NotFoundError(path) from error
            hint = " (rate limit: set GITHUB_TOKEN)" if error.code in (403, 429) else ""
            raise ApiError(f"GET {path} failed: HTTP {error.code} {error.reason}{hint}") from error
        except urllib.error.URLError as error:
            raise ApiError(f"GET {path} failed: {error.reason}") from error


@dataclass(frozen=True)
class Check:
    name: str
    ok: bool
    detail: str


@dataclass
class RepoReport:
    repo: str
    checks: list[Check] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return all(check.ok for check in self.checks)

    def add(self, name: str, ok: bool, detail: str) -> None:
        self.checks.append(Check(name, ok, detail))


def load_manifest(path: Path) -> dict[str, Any]:
    manifest = json.loads(path.read_text(encoding="utf-8"))
    repos = [project["repo"] for project in manifest["projects"]]
    if len(repos) != len(set(repos)):
        raise ValueError("portfolio.json lists a repository more than once")
    return manifest


def check_documents(root: Path, manifest: dict[str, Any]) -> list[str]:
    """Return one problem per document that is missing or misses a project link."""
    owner = manifest["owner"]
    problems: list[str] = []
    for name in manifest["documents"]:
        document = root / name
        if not document.is_file():
            problems.append(f"{name}: file is missing")
            continue
        text = document.read_text(encoding="utf-8")
        for project in manifest["projects"]:
            # The lookahead stops "devflow" from being satisfied by a link to "devflow-x".
            link = re.escape(f"github.com/{owner}/{project['repo']}") + r"(?![\w-])"
            if not re.search(link, text, flags=re.IGNORECASE):
                problems.append(f"{name}: no link to {owner}/{project['repo']}")
    return problems


def check_repo(client: Client, owner: str, repo: str, license_key: str) -> RepoReport:
    report = RepoReport(repo)
    try:
        data = client.get(f"/repos/{owner}/{repo}")
    except NotFoundError:
        report.add("exists", False, "repository not found")
        return report
    report.add("exists", True, data.get("html_url", ""))

    visibility = data.get("visibility", "private" if data.get("private") else "public")
    report.add("public", visibility == "public", visibility)
    report.add(
        "active",
        not data.get("archived", False),
        "archived" if data.get("archived") else "not archived",
    )

    found_license = (data.get("license") or {}).get("key") or "none"
    report.add("license", found_license == license_key, found_license)

    try:
        client.get(f"/repos/{owner}/{repo}/readme")
        report.add("readme", True, "present")
    except NotFoundError:
        report.add("readme", False, "missing")

    branch = data.get("default_branch", "main")
    query = urllib.parse.urlencode({"branch": branch, "status": "completed", "per_page": 1})
    runs = client.get(f"/repos/{owner}/{repo}/actions/runs?{query}").get("workflow_runs", [])
    if not runs:
        report.add("ci", False, f"no completed run on {branch}")
    else:
        run = runs[0]
        conclusion = run.get("conclusion") or "unknown"
        detail = f"{run.get('name', 'workflow')} on {branch}: {conclusion}"
        report.add("ci", conclusion == "success", detail)
    return report


def render_markdown(reports: list[RepoReport], document_problems: list[str]) -> str:
    lines = ["# Portfolio verification", ""]
    if reports:
        columns = ["exists", "public", "active", "license", "readme", "ci"]
        lines.append("| Repository | " + " | ".join(columns) + " |")
        lines.append("|---" * (len(columns) + 1) + "|")
        for report in reports:
            by_name = {check.name: check for check in report.checks}
            cells = []
            for column in columns:
                check = by_name.get(column)
                cells.append("—" if check is None else ("✅" if check.ok else f"❌ {check.detail}"))
            lines.append(f"| {report.repo} | " + " | ".join(cells) + " |")
        lines.append("")
    if document_problems:
        lines.append("## Document problems")
        lines.extend(f"- {problem}" for problem in document_problems)
    else:
        lines.append("Every index document links every project.")
    passed = sum(report.ok for report in reports)
    lines += [
        "",
        f"**Repositories passing: {passed}/{len(reports)}**"
        if reports
        else "**Repository checks skipped (offline).**",
    ]
    return "\n".join(lines) + "\n"


def run(argv: list[str] | None = None, client: Client | None = None, root: Path = ROOT) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--offline", action="store_true", help="check documents only")
    parser.add_argument("--manifest", type=Path, default=root / "portfolio.json")
    args = parser.parse_args(argv)

    manifest = load_manifest(args.manifest)
    document_problems = check_documents(root, manifest)

    reports: list[RepoReport] = []
    if not args.offline:
        client = client or GitHubClient(os.environ.get("GITHUB_TOKEN"))
        try:
            reports = [
                check_repo(client, manifest["owner"], project["repo"], manifest["license"])
                for project in manifest["projects"]
            ]
        except ApiError as error:
            sys.stderr.write(f"error: {error}\n")
            return 2

    markdown = render_markdown(reports, document_problems)
    sys.stdout.write(markdown)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as handle:
            handle.write(markdown)

    return 0 if not document_problems and all(report.ok for report in reports) else 1


if __name__ == "__main__":
    # Windows consoles default to a legacy code page that cannot print the status marks.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(run())
