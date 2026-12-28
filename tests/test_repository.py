"""The workflows, the branch rules and the test files must agree."""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = {path.name: path.read_text() for path in sorted((ROOT / ".github/workflows").glob("*.yml"))}


def job_names(text):
    return re.findall(r"^    name: (.+)$", text, re.M)


class RepositoryTest(unittest.TestCase):
    def test_actions_are_pinned_by_commit(self):
        for name, text in WORKFLOWS.items():
            for action in re.findall(r"^\s*(?:- )?uses: (.+)$", text, re.M):
                with self.subTest(workflow=name, action=action):
                    if not action.startswith("./"):
                        # ClusterFuzzLite publishes only the tag v1.
                        self.assertRegex(action, r"^[\w./-]+@[0-9a-f]{40} # v\d+(\.\d+\.\d+)?$")

    def test_required_checks_are_the_ci_and_security_jobs(self):
        # A required check that no job reports blocks every pull request, and a
        # job missing from the rules can fail unnoticed.
        rules = json.loads((ROOT / ".github/repository-rules/main.json").read_text())["rules"]
        required = next(rule for rule in rules if rule["type"] == "required_status_checks")
        contexts = [check["context"] for check in required["parameters"]["required_status_checks"]]
        jobs = job_names(WORKFLOWS["ci.yml"]) + job_names(WORKFLOWS["security.yml"])
        # A matrix job reports one check per value: `Name (${{ matrix.x }})`.
        patterns = {job: re.sub(r"\\\$\\\{\\\{.*?\\\}\\\}", ".+", re.escape(job)) for job in jobs}
        for context in contexts:
            with self.subTest(required=context):
                self.assertTrue(any(re.fullmatch(p, context) for p in patterns.values()), "no job has this name")
        for job, pattern in patterns.items():
            with self.subTest(job=job):
                self.assertTrue(any(re.fullmatch(pattern, c) for c in contexts), "not required in main.json")

    def test_ci_runs_every_test_file(self):
        # Match a run command, not a mention in a comment or a step name.
        commands = "\n".join(line for line in WORKFLOWS["ci.yml"].splitlines() if not re.match(r"\s*(#|- name:)", line))
        tests = [*ROOT.glob("tests/test-*.sh"), *ROOT.glob("tests/test_*.py")]
        self.assertTrue(tests)
        for path in tests:
            with self.subTest(test=path.name):
                self.assertRegex(commands, rf"\btests/{re.escape(path.name)}(\s|$)")


if __name__ == "__main__":
    unittest.main()
