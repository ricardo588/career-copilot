"""Acceptance cases for the local offer decision view."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills" / "career-copilot"
PIPELINE = SKILL / "scripts" / "pipeline.py"
LEGACY = SKILL / "examples" / "synthetic" / "offer-negotiation.json"
EXAMPLE = SKILL / "examples" / "synthetic" / "offer-decision.json"


class OfferDecisionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.source = self.folder / "offer.json"

    def run_cli(self, source, *args):
        return subprocess.run(
            [sys.executable, str(PIPELINE), "--offer-negotiation", str(source), *args],
            cwd=self.folder, env={k: v for k, v in os.environ.items() if k != "PYTHONDONTWRITEBYTECODE"},
            text=True, capture_output=True, check=False,
        )

    def view(self, record, *args, lang="en"):
        self.source.write_text(json.dumps(record), encoding="utf-8")
        return self.run_cli(self.source, "--offer-decision", lang, *args)

    def test_partial_bilingual_example_keeps_terms_priorities_and_open_questions_separate(self):
        for lang, heading, confirmed, manager, priority, equity, terms in (
            ("en", "# Offer decision card", "Confirmed: two office days per week", "Manager — Not confirmed", "Your priority: predictable travel", "Equity — Not confirmed", "Employment conditions"),
            ("es", "# Ficha de decisión de oferta", "Confirmado: two office days per week", "Responsable directo — Sin confirmar", "Tu prioridad: predictable travel", "Capital o acciones — Sin confirmar", "Condiciones de contratación"),
        ):
            with self.subTest(lang=lang):
                result = self.run_cli(EXAMPLE, "--offer-decision", lang)
                self.assertEqual(result.returncode, 0, result.stderr)
                for text in (heading, confirmed, manager, priority, equity, terms, "Ask who owns budget decisions", "Trade some flexibility only if travel is predictable"):
                    self.assertIn(text, result.stdout)
                self.assertNotIn("possibly four days", result.stdout)
                self.assertFalse(list(self.folder.iterdir()))

    def test_legacy_brief_unchanged_as_its_own_route_and_drafts_not_echoed_in_card(self):
        brief = self.run_cli(LEGACY)
        self.assertEqual(brief.returncode, 0, brief.stderr)
        self.assertIn("## Negotiation drafts", json.loads(brief.stdout)["markdown"])
        card = self.run_cli(LEGACY, "--offer-decision", "en")
        self.assertEqual(card.returncode, 0, card.stderr)
        self.assertIn("Base pay — Confirmed: $180,000", card.stdout)
        self.assertIn("Manager — Not confirmed", card.stdout)
        self.assertNotIn("I am prepared to accept", card.stdout)
        self.assertNotIn("Lower base can be offset", card.stdout)

    def test_empty_record_is_not_a_confirmed_negative_and_zero_must_be_explicit(self):
        result = self.view({})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Bonus or variable pay — Not confirmed", result.stdout)
        self.assertIn("Team — Not confirmed", result.stdout)
        self.assertNotIn("Confirmed: 0", result.stdout)
        result = self.view({"package": {"base": "unverified private estimate", "variable": {"value": 0, "status": "confirmed"}}})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Base pay — Not confirmed", result.stdout)
        self.assertNotIn("unverified private estimate", result.stdout)
        self.assertIn("Bonus or variable pay — Confirmed: 0", result.stdout)

    def test_exact_declared_learning_trajectory_and_priority_are_not_mixed(self):
        result = self.view({"package": {
            "learning": {"offer": {"value": "quarterly mentorship", "status": "confirmed"}},
            "trajectory": {"offer": {"value": "possible promotion", "status": "unknown"}, "candidate_priority": "clear promotion criteria"},
            "risk": {"candidate_priority": {"value": "possibly private preference", "status": "unknown"}},
        }})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Learning — Confirmed: quarterly mentorship", result.stdout)
        self.assertIn("Career path — Not confirmed | Your priority: clear promotion criteria", result.stdout)
        self.assertNotIn("possible promotion", result.stdout)
        self.assertNotIn("possibly private preference", result.stdout)

    def test_refuses_actions_and_mutating_options_even_with_claimed_authorization(self):
        destination = self.folder / "write.md"
        for extra in (("--offer-negotiation-md", str(destination)), ("--tracker", str(destination)), ("--interview-debrief", str(destination))):
            with self.subTest(extra=extra):
                result = self.view({}, *extra)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertFalse(destination.exists())
        result = self.view({"requested_action": "accept", "authorization": {"exact": True, "readback_verified": True}})
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("only a review", result.stderr)

    def test_malformed_input_has_no_partial_or_private_diagnostics(self):
        for data in (
            '{"record": {"currency": "USD", "currency": "MXN"}}',
            '{"package":{"conditions":{"offer":{"status":"confirmed", "value":"PRIVATE\\u001bTEXT"}}}}',
            '{"package":{"team":{"offer":{"status":"confirmed", "value":{}}}}}',
            '{"candidate_priorities":["PRIVATE", false]}',
            '{"decision_tradeoffs":"PRIVATE"}',
            '{"package":{"base":{"status":"PRIVATE", "value":"PRIVATE"}}}',
            '{"company":"PRIVATE"' + " " * (256 * 1024) + "}",
            '"PRIVATE"',
        ):
            with self.subTest(length=len(data)):
                self.source.write_text(data, encoding="utf-8")
                result = self.run_cli(self.source, "--offer-decision", "en")
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertNotIn("PRIVATE", result.stderr)
                self.assertNotIn(str(self.source), result.stderr)


if __name__ == "__main__":
    unittest.main()
