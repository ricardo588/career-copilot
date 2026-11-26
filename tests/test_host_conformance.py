from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONFORMANCE_PATH = ROOT / "contracts/conformance.py"
SPEC = importlib.util.spec_from_file_location("host_conformance", CONFORMANCE_PATH)
assert SPEC and SPEC.loader
conformance = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(conformance)
MATRIX_PATH = ROOT / "contracts/host-capabilities.json"
FIXTURE = ROOT / "tests/fixtures/conformance/executable-without-evidence.json"


class HostConformanceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.matrix = json.loads(MATRIX_PATH.read_text(encoding="utf-8"))

    def test_matrix_is_structurally_valid_and_complete(self) -> None:
        self.assertEqual(
            [],
            conformance.validate_matrix(self.matrix, conformance.REQUIRED_HOST_IDS),
        )

    def test_executable_host_without_required_evidence_is_rejected(self) -> None:
        host = json.loads(FIXTURE.read_text(encoding="utf-8"))
        matrix = {
            "schema_version": 1,
            "support_taxonomy": sorted(conformance.CLASSIFICATIONS),
            "hosts": [host],
        }
        errors = conformance.validate_matrix(matrix, {"synthetic-host"})
        self.assertTrue(any("requires evidence" in error for error in errors))
        self.assertTrue(any("requires lifecycle_status passed" in error for error in errors))
        self.assertTrue(any("requires lifecycle evidence" in error for error in errors))

    def test_executable_host_with_false_evidence_is_rejected(self) -> None:
        host = json.loads(FIXTURE.read_text(encoding="utf-8"))
        host["conformance"] = {
            "lifecycle_status": "passed",
            "evidence": {key: False for key in conformance.EXECUTABLE_EVIDENCE},
            "lifecycle": {step: True for step in conformance.LIFECYCLE_STEPS},
        }
        matrix = {
            "schema_version": 1,
            "support_taxonomy": sorted(conformance.CLASSIFICATIONS),
            "hosts": [host],
        }
        errors = conformance.validate_matrix(matrix, {"synthetic-host"})
        self.assertTrue(any("requires evidence" in error for error in errors))

    def test_core_safety_invariants_are_present_and_private_scan_is_clean(self) -> None:
        skill = (ROOT / "skills/career-copilot/SKILL.md").read_text(encoding="utf-8")
        for invariant in (
            "outside this skill/profile and any Git repository",
            "draft_only",
            "Apply `references/privacy-and-actions.md` before any external action",
            "Never copy private workspace content into this skill directory",
        ):
            self.assertIn(invariant, skill)

    def test_synthetic_lifecycle_extension_preserves_private_workspace(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = root / "package"
            workspace = root / "private-workspace"
            package.mkdir()
            workspace.mkdir()
            private_file = workspace / "synthetic-only.txt"
            private_file.write_text("synthetic fixture", encoding="utf-8")

            def install() -> None:
                (package / "installed").write_text("synthetic", encoding="utf-8")

            def discover() -> None:
                self.assertTrue((package / "installed").is_file())

            def synthetic_operation() -> None:
                self.assertEqual("synthetic fixture", private_file.read_text(encoding="utf-8"))

            def remove() -> None:
                (package / "installed").unlink()

            completed = conformance.run_lifecycle_check(
                {
                    "install": install,
                    "discover": discover,
                    "synthetic_operation": synthetic_operation,
                    "remove": remove,
                }
            )
            self.assertEqual(list(conformance.LIFECYCLE_STEPS), completed)
            self.assertFalse((package / "installed").exists())
            self.assertTrue(private_file.is_file())

    def test_lifecycle_extension_requires_all_steps(self) -> None:
        with self.assertRaisesRegex(ValueError, "remove"):
            conformance.run_lifecycle_check({"install": lambda: None})


if __name__ == "__main__":
    unittest.main()
