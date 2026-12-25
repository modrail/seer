"""Exercise Seer's worktree identity and duplicate attribution checks."""

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "author_identity", ROOT / "scripts" / "author-identity.py"
)
identity = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = identity
SPEC.loader.exec_module(identity)

MODEL = "gpt-6.3-astra"
MACHINE = (
    f"Codex GPT 6.3 Astra ({MODEL}) "
    "<354270077+abominable-intelligence@users.noreply.github.com>"
)
LEGACY = f"Codex ({MODEL}) <{MODEL}@codex.noreply.nexus.local>"


class MachineAttributionTests(unittest.TestCase):
    def setUp(self):
        self.policy = identity.load_policy(ROOT / "authors.yaml")

    def test_worktree_resolves_the_listed_author(self):
        for harness in ("", "codex"):
            for model in (MODEL, MODEL + "[1m]"):
                with self.subTest(harness=harness, model=model):
                    self.assertEqual(
                        identity.resolve_identity(self.policy, model, harness), MACHINE
                    )

    def test_same_model_cannot_repeat_as_a_legacy_trailer(self):
        self.assertEqual(
            identity.identity_key(self.policy, MACHINE),
            identity.identity_key(self.policy, LEGACY),
        )

    def test_only_the_complete_listed_identity_is_authorized(self):
        for author in (
            MACHINE.replace("Astra", "Other"),
            MACHINE.replace(MODEL, "other-model"),
            MACHINE.replace("354270077", "123"),
            MACHINE.replace("Codex", "Claude"),
        ):
            with self.subTest(author=author), self.assertRaises(identity.IdentityError):
                identity.identity_key(self.policy, author)
        unlisted = identity.Policy((LEGACY,), model_domains=self.policy.model_domains)
        with self.assertRaises(identity.IdentityError):
            identity.validate_identity(unlisted, MACHINE)

    def test_machine_entry_does_not_grant_a_domain(self):
        policy = identity.parse_policy(f"authors:\n    - {MACHINE}\n")
        self.assertEqual(policy.model_domains, ())
        self.assertEqual(identity.resolve_identity(policy, MODEL, "codex"), MACHINE)
        with self.assertRaises(identity.IdentityError):
            identity.validate_identity(policy, LEGACY)

    def test_other_harness_requires_an_explicit_choice(self):
        other = LEGACY.replace("codex.", "claude.")
        policy = identity.Policy((MACHINE, other))
        with self.assertRaises(identity.IdentityError):
            identity.resolve_identity(policy, MODEL)
        self.assertEqual(identity.resolve_identity(policy, MODEL, "claude"), other)
        self.assertEqual(identity.resolve_identity(policy, MODEL, "codex"), MACHINE)
        self.assertNotEqual(
            identity.identity_key(policy, MACHINE), identity.identity_key(policy, other)
        )

    def test_humans_and_trailer_only_entries_stay_exact(self):
        human = "Person (work) <123+person@users.noreply.github.com>"
        policy = identity.Policy((human,), (MACHINE,))
        for author in (human, MACHINE):
            self.assertEqual(identity.identity_key(policy, author), ("exact", author))
        with self.assertRaises(identity.IdentityError):
            identity.validate_identity(policy, MACHINE)
        with self.assertRaises(identity.IdentityError):
            identity.resolve_identity(policy, MODEL)
