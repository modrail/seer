"""Run the shared author check's own steps against a local fixture repository."""

import os
import re
import subprocess
import sys
import tempfile
import textwrap
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = (ROOT / ".github/workflows/authorship.yaml").read_text(encoding="utf-8")
STEPS = [
    textwrap.dedent(body)
    for body in re.findall(r"run: \|\n((?:(?: {18}.*)?\n)+)", WORKFLOW)
]
OWNER = "Martin Zeman <N4M3Z@users.noreply.github.com>"
MACHINE = "354270077+abominable-intelligence@users.noreply.github.com"
OPUS = f"Claude Opus 5.6 (claude-opus-5-6) <{MACHINE}>"
LOCAL = "Local Bot <bot@example.invalid>"


class AuthorshipWorkflowTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="authorship-workflow-")
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.origin = self.directory / "origin"
        self.checkout = self.directory / "checkout"
        self.trace = self.directory / "trace"
        binaries = self.directory / "bin"
        for folder in (self.origin, binaries):
            folder.mkdir()
        gh = binaries / "gh"
        gh.write_text(
            "#!/bin/bash\n"
            f'echo "$2" >> "{self.trace}"\n'
            "path=${2#repos/modrail/seer/contents/}\n"
            f'exec cat "{ROOT}/${{path%%\\?*}}"\n',
            encoding="utf-8",
        )
        gh.chmod(0o755)
        self.environment = {
            "PATH": str(binaries) + os.pathsep + os.environ["PATH"],
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_COMMITTER_NAME": "Fixture",
            "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
        }
        self.git("init", "--quiet", "--initial-branch=main")

    def git(self, *arguments, where=None):
        return subprocess.run(
            ["git", *arguments],
            cwd=where or self.origin,
            env=self.environment,
            check=True,
            text=True,
            capture_output=True,
        ).stdout.strip()

    def commit(self, author):
        self.git("add", "--all")
        self.git("commit", "--quiet", "--allow-empty", f"--author={author}", "-m", "Fixture")
        return self.git("rev-parse", "HEAD")

    def check(self, author, *, base_policy=None, head_policy=None, revision="f" * 40):
        if base_policy:
            (self.origin / "authors.yaml").write_text(base_policy, encoding="utf-8")
        base = self.commit(OWNER)
        if head_policy:
            (self.origin / "authors.yaml").write_text(head_policy, encoding="utf-8")
        head = self.commit(author)
        self.git("update-ref", "refs/pull/7/head", head)
        self.git("clone", "--quiet", str(self.origin), str(self.checkout))
        self.git("checkout", "--quiet", base, where=self.checkout)
        runner = self.directory / "runner"
        runner.mkdir()
        environment = {
            **self.environment,
            "RUNNER_TEMP": str(runner),
            "WORKFLOW_SHA": revision,
            "BASE_SHA": base,
            "HEAD_SHA": head,
            "PR_NUMBER": "7",
        }
        output = ""
        for step in STEPS:
            result = subprocess.run(
                ["bash", "-c", step],
                cwd=self.checkout,
                env=environment,
                text=True,
                capture_output=True,
                check=False,
            )
            output += result.stdout + result.stderr
            if result.returncode:
                return False, output
        return True, output

    def test_a_new_model_on_the_machine_account_passes(self):
        passed, output = self.check(OPUS)
        self.assertTrue(passed, output)
        self.assertEqual(len(STEPS), 2)
        self.assertIn("authors.yaml?ref=" + "f" * 40, self.trace.read_text())

    def test_the_base_list_adds_an_author(self):
        passed, output = self.check(LOCAL, base_policy=f"authors:\n    - {LOCAL}\n")
        self.assertTrue(passed, output)

    def test_a_trailer_entry_in_the_base_list_does_not_block_a_shared_author(self):
        policy = f"authors:\n    - {LOCAL}\ntrailers:\n    - {OPUS}\n"
        passed, output = self.check(OPUS, base_policy=policy)
        self.assertTrue(passed, output)

    def test_the_head_cannot_add_its_own_author(self):
        passed, output = self.check(LOCAL, head_policy=f"authors:\n    - {LOCAL}\n")
        self.assertFalse(passed, output)
        self.assertIn("Local Bot", output)

    def test_the_workflow_binds_its_inputs_to_trusted_revisions(self):
        # The other tests supply these values, so they cannot see a wrong one.
        # https://docs.github.com/en/actions/reference/security/secure-use
        for line in (
            "ref: ${{ github.event.pull_request.base.sha }}",
            "persist-credentials: false",
            "WORKFLOW_SHA: ${{ job.workflow_sha }}",
            "BASE_SHA: ${{ github.event.pull_request.base.sha }}",
            "HEAD_SHA: ${{ github.event.pull_request.head.sha }}",
            "git -c credential.https://github.com.helper='!gh auth git-credential' \\",
        ):
            with self.subTest(line=line):
                self.assertEqual(WORKFLOW.count(line), 1)

    def test_a_checkout_of_the_head_fails(self):
        steps = [step.replace("git rev-parse HEAD", "echo other") for step in STEPS]
        with unittest.mock.patch.object(sys.modules[__name__], "STEPS", steps):
            passed, output = self.check(OPUS)
        self.assertFalse(passed, output)
        self.assertIn("does not match the pull request base", output)

    def test_an_unresolved_revision_fails(self):
        passed, output = self.check(OPUS, revision="")
        self.assertFalse(passed, output)
        self.assertIn("could not resolve the reusable workflow revision", output)


if __name__ == "__main__":
    unittest.main()
