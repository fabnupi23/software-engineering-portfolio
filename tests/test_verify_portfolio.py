"""Unit tests for scripts/verify_portfolio.py. The GitHub API is replaced by a fake."""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from typing import Any
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import verify_portfolio as vp  # noqa: E402

OWNER = "octo"


def healthy_repo(repo: str) -> dict[str, Any]:
    return {
        f"/repos/{OWNER}/{repo}": {
            "html_url": f"https://github.com/{OWNER}/{repo}",
            "visibility": "public",
            "archived": False,
            "license": {"key": "mit"},
            "default_branch": "main",
        },
        f"/repos/{OWNER}/{repo}/readme": {"name": "README.md"},
        f"/repos/{OWNER}/{repo}/actions/runs?branch=main&status=completed&per_page=1": {
            "workflow_runs": [{"name": "CI", "conclusion": "success"}]
        },
    }


class FakeClient:
    def __init__(self, responses: dict[str, Any]) -> None:
        self.responses = responses
        self.paths: list[str] = []

    def get(self, path: str) -> Any:
        self.paths.append(path)
        if path not in self.responses:
            raise vp.NotFoundError(path)
        return self.responses[path]


def checks(report: vp.RepoReport) -> dict[str, bool]:
    return {check.name: check.ok for check in report.checks}


class CheckRepoTests(unittest.TestCase):
    def test_healthy_repository_passes_every_check(self) -> None:
        report = vp.check_repo(FakeClient(healthy_repo("alpha")), OWNER, "alpha", "mit")
        self.assertTrue(report.ok)
        self.assertEqual(
            list(checks(report)), ["exists", "public", "active", "license", "readme", "ci"]
        )

    def test_missing_repository_stops_after_exists(self) -> None:
        report = vp.check_repo(FakeClient({}), OWNER, "ghost", "mit")
        self.assertFalse(report.ok)
        self.assertEqual(checks(report), {"exists": False})

    def test_private_archived_unlicensed_repository_fails_each_check(self) -> None:
        responses = healthy_repo("alpha")
        responses[f"/repos/{OWNER}/alpha"].update(visibility="private", archived=True, license=None)
        result = checks(vp.check_repo(FakeClient(responses), OWNER, "alpha", "mit"))
        self.assertFalse(result["public"])
        self.assertFalse(result["active"])
        self.assertFalse(result["license"])
        self.assertTrue(result["readme"])

    def test_visibility_falls_back_to_private_flag(self) -> None:
        responses = healthy_repo("alpha")
        repo = responses[f"/repos/{OWNER}/alpha"]
        del repo["visibility"]
        repo["private"] = True
        report = vp.check_repo(FakeClient(responses), OWNER, "alpha", "mit")
        self.assertFalse(checks(report)["public"])

    def test_missing_readme_fails(self) -> None:
        responses = healthy_repo("alpha")
        del responses[f"/repos/{OWNER}/alpha/readme"]
        report = vp.check_repo(FakeClient(responses), OWNER, "alpha", "mit")
        self.assertFalse(checks(report)["readme"])

    def test_failed_or_absent_ci_run_fails(self) -> None:
        runs_path = f"/repos/{OWNER}/alpha/actions/runs?branch=main&status=completed&per_page=1"
        for runs in ([{"name": "CI", "conclusion": "failure"}], []):
            responses = healthy_repo("alpha")
            responses[runs_path] = {"workflow_runs": runs}
            report = vp.check_repo(FakeClient(responses), OWNER, "alpha", "mit")
            self.assertFalse(checks(report)["ci"], runs)

    def test_ci_uses_the_default_branch(self) -> None:
        responses = healthy_repo("alpha")
        responses[f"/repos/{OWNER}/alpha"]["default_branch"] = "trunk"
        responses[f"/repos/{OWNER}/alpha/actions/runs?branch=trunk&status=completed&per_page=1"] = {
            "workflow_runs": [{"name": "CI", "conclusion": "success"}]
        }
        report = vp.check_repo(FakeClient(responses), OWNER, "alpha", "mit")
        self.assertTrue(report.ok)


class DocumentTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.manifest = {
            "owner": OWNER,
            "license": "mit",
            "documents": ["README.md"],
            "projects": [{"repo": "devflow"}, {"repo": "edu-track"}],
        }

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def write(self, text: str) -> None:
        (self.root / "README.md").write_text(text, encoding="utf-8")

    def test_document_linking_every_project_passes(self) -> None:
        self.write(
            f"[a](https://github.com/{OWNER}/devflow) and "
            f"https://github.com/{OWNER}/edu-track/blob/main/README.md."
        )
        self.assertEqual(vp.check_documents(self.root, self.manifest), [])

    def test_longer_slug_does_not_count_as_a_link(self) -> None:
        self.write(
            f"[a](https://github.com/{OWNER}/devflow-x) [b](https://github.com/{OWNER}/edu-track)"
        )
        self.assertEqual(
            vp.check_documents(self.root, self.manifest), [f"README.md: no link to {OWNER}/devflow"]
        )

    def test_missing_document_is_reported(self) -> None:
        problems = vp.check_documents(self.root, self.manifest)
        self.assertEqual(problems, ["README.md: file is missing"])

    def test_duplicate_manifest_entries_are_rejected(self) -> None:
        path = self.root / "portfolio.json"
        self.manifest["projects"].append({"repo": "devflow"})
        path.write_text(json.dumps(self.manifest), encoding="utf-8")
        with self.assertRaises(ValueError):
            vp.load_manifest(path)


class RunTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        manifest = {
            "owner": OWNER,
            "license": "mit",
            "documents": ["README.md"],
            "projects": [{"repo": "alpha"}, {"repo": "beta"}],
        }
        (self.root / "portfolio.json").write_text(json.dumps(manifest), encoding="utf-8")
        (self.root / "README.md").write_text(
            f"https://github.com/{OWNER}/alpha https://github.com/{OWNER}/beta", encoding="utf-8"
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def invoke(self, argv: list[str], client: FakeClient | None) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output), mock.patch.dict("os.environ", {}, clear=True):
            code = vp.run(argv, client=client, root=self.root)
        return code, output.getvalue()

    def test_all_healthy_exits_zero(self) -> None:
        client = FakeClient({**healthy_repo("alpha"), **healthy_repo("beta")})
        code, output = self.invoke([], client)
        self.assertEqual(code, 0)
        self.assertIn("Repositories passing: 2/2", output)

    def test_one_failing_repository_exits_one_and_names_the_problem(self) -> None:
        responses = {**healthy_repo("alpha"), **healthy_repo("beta")}
        responses[f"/repos/{OWNER}/beta"]["license"] = {"key": "apache-2.0"}
        code, output = self.invoke([], FakeClient(responses))
        self.assertEqual(code, 1)
        self.assertIn("❌ apache-2.0", output)
        self.assertIn("Repositories passing: 1/2", output)

    def test_offline_mode_makes_no_api_calls(self) -> None:
        client = FakeClient({})
        code, output = self.invoke(["--offline"], client)
        self.assertEqual(code, 0)
        self.assertEqual(client.paths, [])
        self.assertIn("skipped (offline)", output)

    def test_api_error_exits_two_with_a_message(self) -> None:
        class FailingClient(FakeClient):
            def get(self, path: str) -> Any:
                raise vp.ApiError(f"GET {path} failed: HTTP 403 (rate limit: set GITHUB_TOKEN)")

        errors = io.StringIO()
        with mock.patch("sys.stderr", errors):
            code, _ = self.invoke([], FailingClient({}))
        self.assertEqual(code, 2)
        self.assertIn("set GITHUB_TOKEN", errors.getvalue())

    def test_report_is_appended_to_the_step_summary(self) -> None:
        summary = self.root / "summary.md"
        client = FakeClient({**healthy_repo("alpha"), **healthy_repo("beta")})
        with (
            redirect_stdout(io.StringIO()),
            mock.patch.dict("os.environ", {"GITHUB_STEP_SUMMARY": str(summary)}, clear=True),
        ):
            vp.run([], client=client, root=self.root)
        self.assertIn("# Portfolio verification", summary.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
