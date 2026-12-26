import importlib.util
import json
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BOOTSTRAP = ROOT / "skills" / "career-copilot" / "scripts" / "bootstrap_workspace.py"
ONBOARDING = ROOT / "skills" / "career-copilot" / "scripts" / "onboarding.py"
sys.path.insert(0, str(ONBOARDING.parent))
ONBOARDING_SPEC = importlib.util.spec_from_file_location("onboarding_catalog_under_test", ONBOARDING)
assert ONBOARDING_SPEC and ONBOARDING_SPEC.loader
ONBOARDING_MODULE = importlib.util.module_from_spec(ONBOARDING_SPEC)
ONBOARDING_SPEC.loader.exec_module(ONBOARDING_MODULE)


class OnboardingTests(unittest.TestCase):
    def run_command(self, *args: str) -> dict:
        completed = subprocess.run([sys.executable, str(ONBOARDING), *args], check=True, capture_output=True, text=True)
        return json.loads(completed.stdout)

    def test_first_cv_preview_stage_resume_and_exact_confirmation(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp).resolve()
            cv = workspace / "CV de prueba.md"
            source = "# Experiencia\nCoordiné el piloto de 'Luna'.\n"
            cv.write_text(source, encoding="utf-8")
            prefix = ("--workspace", str(workspace))
            checkpoint = workspace / ".career_copilot_onboarding.json"
            preview = self.run_command(*prefix, "cv-first-preview", "--cv", str(cv))
            self.assertFalse(checkpoint.exists())
            self.assertEqual(preview["lines"], [{"line": 2, "section": "Experiencia", "excerpt": "Coordiné el piloto de 'Luna'."}])
            stage = ("cv-first-stage", "--cv", str(cv), "--source-sha256", preview["source_sha256"], "--line", "2")

            def rejected(*args):
                out = subprocess.run([sys.executable, str(ONBOARDING), *prefix, *args], capture_output=True, text=True)
                self.assertEqual(out.returncode, 2, out.stderr)

            rejected(*stage[:-1], "99")
            cv.write_text(source + "edición", encoding="utf-8")
            rejected(*stage)
            self.assertEqual(list(workspace.iterdir()), [cv])
            cv.write_text(source, encoding="utf-8")
            pending = self.run_command(*prefix, *stage)
            self.assertEqual(set(pending), {"cv_import", "next_question", "external_action_policy"})
            self.assertEqual(pending["next_question"]["field"], "documents.cv_confirmation")
            cv_import = pending["cv_import"]
            self.assertEqual(cv_import["status"], "pending_confirmation")
            self.assertEqual(pending["external_action_policy"]["mode"], "draft_only")
            self.assertEqual(stat.S_IMODE(checkpoint.stat().st_mode), 0o600)
            saved = checkpoint.read_bytes()
            self.assertEqual(json.loads(saved)["answers"]["profile"]["verified_evidence"], [])
            cv.unlink()  # Resuming reads the checkpoint, not the source document.
            self.assertEqual(self.run_command(*prefix, "status")["cv_import"], cv_import)
            cv.write_text(source + "edición", encoding="utf-8")
            review_id = cv_import["review_id"]
            rejected(*stage)
            rejected("cv-confirm")
            rejected("cv-confirm", "--expect-review-id", "0" * 64)
            rejected("cv-confirm", "--expect-review-id", review_id)
            self.assertEqual(checkpoint.read_bytes(), saved)
            cv.write_text(source, encoding="utf-8")
            rejected("cv-confirm", "--expect-review-id", review_id, "--reject-fields-json", '["profile.verified_evidence"]')
            self.assertEqual(checkpoint.read_bytes(), saved)
            confirmed = self.run_command(*prefix, "cv-confirm", "--expect-review-id", review_id)
            self.assertEqual(confirmed["cv_import"]["status"], "confirmed")
            self.assertEqual(json.loads(checkpoint.read_bytes())["answers"]["profile"]["verified_evidence"], [preview["lines"][0]["excerpt"]])
            rejected("cv-confirm", "--expect-review-id", review_id)
            self.assertEqual(cv.read_text(encoding="utf-8"), source)

    def test_first_cv_concurrent_staging_never_replaces_a_checkpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp).resolve()
            cv = workspace / "CV.txt"
            cv.write_text("First literal fact.\nSecond literal fact.\n", encoding="utf-8")
            prefix = ("--workspace", str(workspace))
            digest = self.run_command(*prefix, "cv-first-preview", "--cv", str(cv))["source_sha256"]
            argv = [sys.executable, str(ONBOARDING), *prefix, "cv-first-stage", "--cv", str(cv), "--source-sha256", digest, "--line"]
            with subprocess.Popen([*argv, "1"], stdout=subprocess.PIPE, stderr=subprocess.PIPE) as first, \
                 subprocess.Popen([*argv, "2"], stdout=subprocess.PIPE, stderr=subprocess.PIPE) as second:
                results = [(child.communicate(timeout=10)[0], child.returncode) for child in (first, second)]
            self.assertEqual(sorted(code for _, code in results), [0, 2])
            winner = next(json.loads(out)["cv_import"] for out, code in results if code == 0)
            self.assertEqual(self.run_command(*prefix, "status")["cv_import"], winner)
            self.assertEqual(sorted(p.name for p in workspace.iterdir()), [".career_copilot_onboarding.json", "CV.txt"])

    def test_cv_proposal_stdin_is_pending_and_invalid_input_preserves_checkpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            cv = workspace / "CV ficticio.md"
            cv.write_text("# Experiencia\nCoordiné el piloto.\n", encoding="utf-8")
            prefix = ("--workspace", str(workspace))
            self.run_command(*prefix, "start")
            self.run_command(*prefix, "answer", "--field", "documents.has_cv", "--json-value", "true")
            self.run_command(*prefix, "answer", "--field", "documents.primary_cv", "--value", str(cv))
            checkpoint = workspace / ".career_copilot_onboarding.json"
            argv = [sys.executable, str(ONBOARDING), *prefix, "cv-propose", "--json-stdin"]
            initial = checkpoint.read_bytes()
            invalid = subprocess.run(argv, input="{", text=True, capture_output=True)
            self.assertNotEqual(invalid.returncode, 0)
            self.assertEqual(checkpoint.read_bytes(), initial)
            evidence = {"value": ["Coordiné el piloto."], "basis": "direct", "source": "Experiencia"}
            payload = {"source_file": str(cv), "proposals": {"profile.verified_evidence": evidence}}
            staged = subprocess.run(argv, input=json.dumps(payload, ensure_ascii=False), text=True,
                                    capture_output=True, check=True)
            actual = json.loads(staged.stdout)["cv_import"]
            self.assertEqual(actual["status"], "pending_confirmation")
            self.assertEqual(actual["proposals"]["profile.verified_evidence"], evidence)
            saved = checkpoint.read_bytes()
            self.assertEqual(json.loads(saved)["answers"]["profile"]["verified_evidence"], [])
            self.assertEqual(self.run_command(*prefix, "status")["cv_import"], actual)
            self.assertEqual(checkpoint.read_bytes(), saved)

    def test_checkpoint_resume_and_finalize(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "candidate"
            subprocess.run([sys.executable, str(BOOTSTRAP), "--workspace", str(workspace)], check=True, capture_output=True, text=True)
            initial = self.run_command("--workspace", str(workspace), "start")
            self.assertEqual(initial["status"], "in_progress")
            self.assertEqual(initial["completed_required"], 0)
            self.assertEqual(initial["next_question"]["field"], "documents.has_cv")
            self.assertEqual(initial["external_action_policy"]["mode"], "draft_only")
            self.assertFalse(initial["external_action_policy"]["locked"])

            answers = {
                "documents.has_cv": False,
                "profile.target_roles": ["Program Director"],
                "profile.target_seniority": ["Director"],
                "profile.strengths": ["program governance"],
                "profile.verified_evidence": ["Led a verified synthetic program"],
                "constraints.countries": ["Exampleland"],
                "permissions.tracker_updates": "allow",
            }
            for field, value in answers.items():
                self.run_command(
                    "--workspace", str(workspace), "answer", "--field", field,
                    "--json-value", json.dumps(value),
                )

            resumed = self.run_command("--workspace", str(workspace), "start")
            self.assertEqual(resumed["missing"], [])
            final = self.run_command("--workspace", str(workspace), "finalize")
            self.assertEqual(final["status"], "complete")
            profile = json.loads((workspace / "profile.yaml").read_text(encoding="utf-8"))
            self.assertEqual(profile["schema_version"], 5)
            self.assertEqual(profile["profile"]["target_roles"], ["Program Director"])
            self.assertEqual(profile["permissions"]["external_action_mode"], "draft_only")
            self.assertEqual(profile["documents"]["cv_import_status"], "not_applicable")
            self.assertTrue((workspace / "profile.yaml.pre-onboarding.bak").is_file())
            self.assertTrue((workspace / "rules.yaml.pre-onboarding.bak").is_file())
            self.assertEqual(final["story_count"], 1)
            story = json.loads((workspace / "stories.jsonl").read_text(encoding="utf-8").strip())
            self.assertEqual(story["results"]["facts"], ["Led a verified synthetic program"])
            self.assertEqual(profile["profile"]["verified_evidence"], ["Led a verified synthetic program"])

    def test_onboarding_captures_target_companies_and_suggests_portals_from_location_and_roles(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "candidate"
            self.run_command("--workspace", str(workspace), "start")
            catalog = self.run_command("--workspace", str(workspace), "questions")
            fields = {question["field"] for question in catalog}
            self.assertIn("search.target_companies", fields)
            self.assertIn("search.selected_job_portals", fields)

            self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "profile.target_roles", "--json-value", '["Software Engineering Manager"]',
            )
            result = self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "constraints.countries", "--json-value", '["Mexico"]',
            )
            recommendation_ids = [item["id"] for item in result["portal_recommendations"]]
            self.assertEqual(recommendation_ids[:2], ["linkedin", "official_company_sites"])
            self.assertIn("occ_mundial", recommendation_ids)
            self.assertIn("hireline", recommendation_ids)
            self.assertIn("get_on_board", recommendation_ids)
            self.assertNotIn("indeed", recommendation_ids)

            self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "search.target_companies", "--json-value", '["Synthetic Holdings"]',
            )
            stored = self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "search.selected_job_portals", "--json-value", '["linkedin", "occ_mundial"]',
            )
            self.assertEqual(stored["portal_recommendations"][0]["id"], "linkedin")
            state = json.loads((workspace / ".career_copilot_onboarding.json").read_text(encoding="utf-8"))
            self.assertEqual(state["answers"]["search"]["target_companies"], ["Synthetic Holdings"])
            self.assertEqual(state["answers"]["search"]["selected_job_portals"], ["linkedin", "occ_mundial"])

    def test_blank_target_companies_and_portals_are_recorded_as_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "candidate"
            self.run_command("--workspace", str(workspace), "start")
            target_skipped = self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "search.target_companies", "--json-value", "[]",
            )
            self.assertNotIn("search.target_companies", target_skipped["optional_missing"])
            portals_skipped = self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "search.selected_job_portals", "--json-value", "[]",
            )
            self.assertNotIn("search.selected_job_portals", portals_skipped["optional_missing"])

    def test_target_portal_checkpoint_migration_rejects_non_list_values_without_erasing_them(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "candidate"
            self.run_command("--workspace", str(workspace), "start")
            checkpoint = workspace / ".career_copilot_onboarding.json"
            state = json.loads(checkpoint.read_text(encoding="utf-8"))
            state["answers"]["search"]["target_companies"] = "Synthetic Holdings"
            checkpoint.write_text(json.dumps(state), encoding="utf-8")
            completed = subprocess.run(
                [sys.executable, str(ONBOARDING), "--workspace", str(workspace), "status"],
                check=False, capture_output=True, text=True,
            )
            self.assertEqual(completed.returncode, 2)
            self.assertIn("search.target_companies must be a JSON array", completed.stderr)
            unchanged = json.loads(checkpoint.read_text(encoding="utf-8"))
            self.assertEqual(unchanged["answers"]["search"]["target_companies"], "Synthetic Holdings")

    def test_portal_suggestions_use_seniority_industry_employment_type_and_work_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "candidate"
            self.run_command("--workspace", str(workspace), "start")
            answers = {
                "profile.target_roles": ["Creative Director"],
                "profile.target_seniority": ["Director"],
                "profile.target_industries": ["Creative services"],
                "constraints.countries": ["United States"],
                "constraints.work_modes": ["Remote"],
                "constraints.employment_types": ["Contract"],
            }
            result = {}
            for field, value in answers.items():
                result = self.run_command(
                    "--workspace", str(workspace), "answer", "--field", field,
                    "--json-value", json.dumps(value),
                )
            suggestions = {item["id"]: item for item in result["portal_recommendations"]}
            self.assertIn("behance", suggestions)
            self.assertIn("we_work_remotely", suggestions)
            self.assertIn("upwork", suggestions)
            self.assertIn("the_ladders", suggestions)
            self.assertIn("creative", suggestions["behance"]["reason"].casefold())
            self.assertIn("remote", suggestions["we_work_remotely"]["reason"].casefold())
            self.assertIn("contract", suggestions["upwork"]["reason"].casefold())
            self.assertIn("seniority", suggestions["the_ladders"]["reason"].casefold())

    def test_portal_suggestions_include_versioned_catalog_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "candidate"
            self.run_command("--workspace", str(workspace), "start")
            result = self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "constraints.countries", "--json-value", '["Mexico"]',
            )
            suggestions = {item["id"]: item for item in result["portal_recommendations"]}
            for suggestion in suggestions.values():
                self.assertEqual(suggestion["catalog_version"], "2026-09-07")
                self.assertTrue(suggestion["evidence_url"].startswith("https://"))
                self.assertEqual(suggestion["evidence_checked_on"], "2026-09-07")
                self.assertIn("coverage", suggestion["evidence_scope"].casefold())
                self.assertIn("not", suggestion["evidence_scope"].casefold())
                self.assertIn("ranking", suggestion["evidence_scope"].casefold())
            self.assertEqual(
                suggestions["occ_mundial"]["evidence_url"],
                "https://www.occ.com.mx/empleos/en-ciudad-de-mexico/",
            )

    def test_portal_catalog_exposes_checked_on_date_for_local_freshness_audits(self):
        self.assertTrue(ONBOARDING_MODULE.PORTAL_CATALOG)
        for portal_id, entry in ONBOARDING_MODULE.PORTAL_CATALOG.items():
            self.assertEqual(entry["evidence_checked_on"], ONBOARDING_MODULE.PORTAL_CATALOG_VERSION, portal_id)

    def test_catalog_audit_command_is_read_only_and_reports_due_entries(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "candidate"
            completed = subprocess.run([
                sys.executable, str(ONBOARDING), "--workspace", str(workspace), "catalog-audit",
                "--as-of", "2026-10-08", "--max-age-days", "30",
            ], check=True, capture_output=True, text=True)
        audit = json.loads(completed.stdout)
        self.assertEqual(audit["external_actions"], 0)
        self.assertEqual(audit["review_required"], sorted(ONBOARDING_MODULE.PORTAL_CATALOG))

    def test_technology_portals_respect_non_latin_american_non_remote_geography(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "candidate"
            self.run_command("--workspace", str(workspace), "start")
            self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "profile.target_roles", "--json-value", '["Software Engineering Manager"]',
            )
            result = self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "constraints.countries", "--json-value", '["Germany"]',
            )
            self.assertNotIn("get_on_board", [item["id"] for item in result["portal_recommendations"]])

    def test_optional_career_direction_is_resumable_and_preserves_fact_categories(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "candidate"
            self.run_command("--workspace", str(workspace), "start")
            value = {
                "facts": [],
                "interpretations": ["A larger remit may accelerate development"],
                "preferences": ["Visible executive sponsorship"],
            }
            result = self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "profile.career_direction.success_criteria",
                "--json-value", json.dumps(value),
            )
            checkpoint = json.loads((workspace / ".career_copilot_onboarding.json").read_text(encoding="utf-8"))
            self.assertEqual(
                checkpoint["answers"]["profile"]["career_direction"]["success_criteria"],
                value,
            )
            self.assertNotIn("profile.career_direction.success_criteria", result["missing"])

    def test_cv_first_proposes_supported_fields_and_requires_confirmation(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "candidate"
            cv = workspace / "synthetic-cv.txt"
            workspace.mkdir(parents=True)
            cv.write_text("Synthetic Candidate — Program Director", encoding="utf-8")

            initial = self.run_command("--workspace", str(workspace), "start")
            self.assertEqual(initial["next_question"]["field"], "documents.has_cv")
            has_cv = self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "documents.has_cv", "--json-value", "true",
            )
            self.assertEqual(has_cv["next_question"]["field"], "documents.primary_cv")
            self.assertEqual(has_cv["completed_required"], 1)
            cv_path = self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "documents.primary_cv", "--value", str(cv),
            )
            self.assertEqual(cv_path["next_question"]["field"], "documents.cv_import")

            proposal = {
                "source_file": str(cv),
                "proposals": {
                    "profile.display_name": {"value": "Synthetic Candidate", "basis": "direct", "source": "header"},
                    "profile.target_roles": {"value": ["Program Director"], "basis": "inferred", "source": "headline"},
                    "profile.target_seniority": {"value": ["Director"], "basis": "inferred", "source": "headline"},
                    "profile.strengths": {"value": ["program governance"], "basis": "direct", "source": "experience"},
                    "profile.verified_evidence": {"value": ["Led a synthetic transformation"], "basis": "direct", "source": "experience"},
                    "constraints.locations": {"value": ["Example City"], "basis": "inferred", "source": "current location in header"},
                },
            }
            proposed = self.run_command(
                "--workspace", str(workspace), "cv-propose",
                "--json-value", json.dumps(proposal),
            )
            self.assertEqual(proposed["cv_import"]["status"], "pending_confirmation")
            self.assertEqual(proposed["next_question"]["field"], "documents.cv_confirmation")
            self.assertIn("profile.target_roles", proposed["cv_import"]["proposals"])
            staged_state = json.loads((workspace / ".career_copilot_onboarding.json").read_text(encoding="utf-8"))
            self.assertEqual(staged_state["answers"]["profile"]["target_roles"], [])
            self.assertNotIn("profile.target_roles", staged_state["answered_fields"])

            confirmed = self.run_command(
                "--workspace", str(workspace), "cv-confirm",
                "--overrides-json", json.dumps({"profile.target_roles": ["Transformation Director"]}),
            )
            self.assertEqual(confirmed["cv_import"]["status"], "confirmed")
            state = json.loads((workspace / ".career_copilot_onboarding.json").read_text(encoding="utf-8"))
            self.assertEqual(state["answers"]["profile"]["target_roles"], ["Transformation Director"])
            self.assertEqual(state["answers"]["profile"]["display_name"], "Synthetic Candidate")
            self.assertNotIn("documents.cv_confirmation", confirmed["missing"])
            self.assertNotIn("profile.target_roles", confirmed["missing"])

            self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "profile.display_name", "--value", "Manually Confirmed Name",
            )

            replacement_cv = workspace / "replacement-cv.txt"
            replacement_cv.write_text("Replacement CV", encoding="utf-8")
            changed = self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "documents.primary_cv", "--value", str(replacement_cv),
            )
            changed_state = json.loads((workspace / ".career_copilot_onboarding.json").read_text(encoding="utf-8"))
            self.assertEqual(changed["next_question"]["field"], "documents.cv_import")
            self.assertEqual(changed_state["answers"]["profile"]["target_roles"], [])
            self.assertEqual(changed_state["answers"]["profile"]["display_name"], "Manually Confirmed Name")
            self.assertIn("profile.target_roles", changed["missing"])

    def test_cv_proposals_reject_unknown_fields_and_do_not_copy_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace = root / "candidate"
            cv = root / "outside-private-cv.txt"
            cv.write_text("Synthetic", encoding="utf-8")
            self.run_command("--workspace", str(workspace), "start")
            self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "documents.has_cv", "--json-value", "true",
            )
            self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "documents.primary_cv", "--value", str(cv),
            )
            invalid = {
                "source_file": str(cv),
                "proposals": {
                    "permissions.external_action_mode": {
                        "value": "confirm_each_external", "basis": "inferred", "source": "none",
                    }
                },
            }
            completed = subprocess.run(
                [
                    sys.executable, str(ONBOARDING), "--workspace", str(workspace),
                    "cv-propose", "--json-value", json.dumps(invalid),
                ],
                check=False, capture_output=True, text=True,
            )
            self.assertEqual(completed.returncode, 2)
            self.assertIn("cannot be proposed from a CV", completed.stderr)
            self.assertEqual(sorted(path.name for path in workspace.iterdir()), [".career_copilot_onboarding.json"])

            inferred_evidence = {
                "source_file": str(cv),
                "proposals": {
                    "profile.verified_evidence": {
                        "value": ["Unsupported inference"],
                        "basis": "inferred",
                        "source": "Experience",
                    }
                },
            }
            inferred = subprocess.run(
                [
                    sys.executable, str(ONBOARDING), "--workspace", str(workspace), "cv-propose",
                    "--json-value", json.dumps(inferred_evidence),
                ],
                check=False, capture_output=True, text=True,
            )
            self.assertEqual(inferred.returncode, 2)
            self.assertIn("must be direct evidence", inferred.stderr)

    def test_cv_path_inside_distribution_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "candidate"
            self.run_command("--workspace", str(workspace), "start")
            self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "documents.has_cv", "--json-value", "true",
            )
            completed = subprocess.run(
                [
                    sys.executable, str(ONBOARDING), "--workspace", str(workspace),
                    "answer", "--field", "documents.primary_cv", "--value", str(ROOT / "README.md"),
                ],
                check=False, capture_output=True, text=True,
            )
            self.assertEqual(completed.returncode, 2)
            self.assertIn("outside the Career Copilot", completed.stderr)

    def test_cv_change_after_staging_requires_new_proposal(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace = root / "candidate"
            cv = root / "candidate-cv.txt"
            cv.write_text("Original CV", encoding="utf-8")
            self.run_command("--workspace", str(workspace), "start")
            self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "documents.has_cv", "--json-value", "true",
            )
            self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "documents.primary_cv", "--value", str(cv),
            )
            proposal = {
                "source_file": str(cv),
                "proposals": {
                    "profile.target_roles": {
                        "value": ["Program Director"],
                        "basis": "inferred",
                        "source": "Headline",
                    }
                },
            }
            self.run_command(
                "--workspace", str(workspace), "cv-propose",
                "--json-value", json.dumps(proposal),
            )
            cv.write_text("Changed CV", encoding="utf-8")
            completed = subprocess.run(
                [
                    sys.executable, str(ONBOARDING), "--workspace", str(workspace),
                    "cv-confirm",
                ],
                check=False, capture_output=True, text=True,
            )
            self.assertEqual(completed.returncode, 2)
            self.assertIn("changed since proposals were staged", completed.stderr)
            state = json.loads((workspace / ".career_copilot_onboarding.json").read_text(encoding="utf-8"))
            self.assertEqual(state["cv_import"]["status"], "pending_confirmation")
            self.assertEqual(state["answers"]["profile"]["target_roles"], [])

    def test_existing_cv_can_fall_back_to_manual_questions(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "candidate"
            cv = Path(tmp) / "unreadable.pdf"
            cv.write_bytes(b"not a real pdf")
            self.run_command("--workspace", str(workspace), "start")
            self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "documents.has_cv", "--json-value", "true",
            )
            self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "documents.primary_cv", "--value", str(cv),
            )
            skipped = self.run_command(
                "--workspace", str(workspace), "cv-skip",
                "--reason", "local text extraction unavailable",
            )
            self.assertEqual(skipped["cv_import"]["status"], "manual")
            self.assertEqual(skipped["next_question"]["field"], "profile.target_roles")

    def test_schema_two_checkpoint_migrates_to_cv_first_without_losing_policy(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "candidate"
            self.run_command("--workspace", str(workspace), "start", "--lock-draft-only")
            checkpoint = workspace / ".career_copilot_onboarding.json"
            state = json.loads(checkpoint.read_text(encoding="utf-8"))
            state["schema_version"] = 2
            state.pop("cv_import")
            state["answers"]["documents"].pop("has_cv")
            state["answers"]["documents"].pop("cv_import_status")
            state["answers"]["compensation"] = {
                "enabled": True, "currency": "MXN", "target": 150000, "floor": 120000,
            }
            checkpoint.write_text(json.dumps(state), encoding="utf-8")

            migrated = self.run_command("--workspace", str(workspace), "status")
            self.assertEqual(migrated["next_question"]["field"], "documents.has_cv")
            self.assertEqual(migrated["external_action_policy"], {"mode": "draft_only", "locked": True})
            resumed = json.loads(checkpoint.read_text(encoding="utf-8"))
            self.assertEqual(resumed["schema_version"], 5)
            self.assertEqual(resumed["answers"]["compensation"]["policies"], [{
                "employment_type": "unspecified", "currency": "MXN", "periodicity": "unspecified",
                "target_base": 150000, "floor_base": 120000,
            }])

    def test_confirm_each_external_requires_explicit_opt_in(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "candidate"
            self.run_command("--workspace", str(workspace), "start")
            result = self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "permissions.external_action_mode",
                "--value", "confirm_each_external",
            )
            self.assertEqual(result["external_action_policy"]["mode"], "confirm_each_external")

    def test_locked_draft_only_cannot_be_changed_or_reset(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "candidate"
            locked = self.run_command("--workspace", str(workspace), "start", "--lock-draft-only")
            self.assertEqual(locked["external_action_policy"], {"mode": "draft_only", "locked": True})

            change = subprocess.run(
                [
                    sys.executable, str(ONBOARDING), "--workspace", str(workspace),
                    "answer", "--field", "permissions.external_action_mode",
                    "--value", "confirm_each_external",
                ],
                check=False, capture_output=True, text=True,
            )
            self.assertEqual(change.returncode, 2)
            self.assertIn("locked", change.stderr)

            reset = self.run_command("--workspace", str(workspace), "start", "--reset")
            self.assertEqual(reset["external_action_policy"], {"mode": "draft_only", "locked": True})

    def test_finalize_rejects_incomplete_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "candidate"
            self.run_command("--workspace", str(workspace), "start")
            completed = subprocess.run(
                [sys.executable, str(ONBOARDING), "--workspace", str(workspace), "finalize"],
                check=False, capture_output=True, text=True,
            )
            self.assertEqual(completed.returncode, 2)
            self.assertIn("missing", completed.stderr)

    def test_invalid_field_type_and_permission_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "candidate"
            self.run_command("--workspace", str(workspace), "start")
            invalid_commands = [
                ["answer", "--field", "profile.target_roles", "--json-value", '"not-a-list"'],
                ["answer", "--field", "permissions.external_action_mode", "--value", "always_send"],
                ["answer", "--field", "permissions.external_action_mode_locked", "--json-value", "false"],
                ["answer", "--field", "unknown.private_field", "--value", "blocked"],
                ["answer", "--field", "search.freshness_days", "--json-value", "0"],
            ]
            for command in invalid_commands:
                completed = subprocess.run(
                    [sys.executable, str(ONBOARDING), "--workspace", str(workspace), *command],
                    check=False, capture_output=True, text=True,
                )
                self.assertEqual(completed.returncode, 2)
                self.assertIn("ERROR", completed.stderr)

    def test_structured_eligibility_and_accommodations_are_checkpointed(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "candidate"
            self.run_command("--workspace", str(workspace), "start")
            self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "constraints.job_eligibility.work_authorization",
                "--json-value", '["Mexico"]',
            )
            self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "constraints.job_eligibility.travel", "--value", "up to 25 percent",
            )
            self.run_command(
                "--workspace", str(workspace), "answer",
                "--field", "constraints.accommodations", "--json-value", '["step-free interview access"]',
            )

            state = json.loads((workspace / ".career_copilot_onboarding.json").read_text(encoding="utf-8"))
            constraints = state["answers"]["constraints"]
            self.assertEqual(constraints["job_eligibility"]["work_authorization"], ["Mexico"])
            self.assertEqual(constraints["job_eligibility"]["travel"], "up to 25 percent")
            self.assertEqual(constraints["accommodations"], ["step-free interview access"])

    def test_workspace_inside_distribution_is_rejected(self):
        forbidden = ROOT / "private-candidate-test"
        completed = subprocess.run(
            [sys.executable, str(ONBOARDING), "--workspace", str(forbidden), "start"],
            check=False, capture_output=True, text=True,
        )
        self.assertEqual(completed.returncode, 2)
        self.assertIn("outside", completed.stderr)
        self.assertFalse(forbidden.exists())


if __name__ == "__main__":
    unittest.main()
