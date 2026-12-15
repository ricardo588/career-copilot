from __future__ import annotations

import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILDER_PATH = ROOT / "scripts" / "build_codex_marketplace.py"
SPEC = importlib.util.spec_from_file_location("codex_marketplace_builder", BUILDER_PATH)
assert SPEC and SPEC.loader
builder = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(builder)
CORE = ROOT / "skills" / "career-copilot"


def tree_hashes(root: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for path in builder.source_files(root):
        result[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


class CodexMarketplaceBuilderTests(unittest.TestCase):
    def test_builds_a_skill_only_marketplace_equal_to_the_canonical_core(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "marketplace"
            builder.build(output)
            marketplace = json.loads((output / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
            manifest = json.loads((output / "plugins/career-copilot/plugin.json").read_text(encoding="utf-8"))
            provenance = json.loads((output / "SOURCE.json").read_text(encoding="utf-8"))
            self.assertEqual("career-copilot-local", marketplace["name"])
            self.assertEqual("Career Copilot Local", marketplace["interface"]["displayName"])
            self.assertEqual("career-copilot", marketplace["plugins"][0]["name"])
            self.assertEqual("local", marketplace["plugins"][0]["source"]["source"])
            self.assertEqual("./plugins/career-copilot", marketplace["plugins"][0]["source"]["path"])
            self.assertNotIn("..", Path(marketplace["plugins"][0]["source"]["path"]).parts)
            self.assertEqual(builder.PORTABLE_SCHEMA, manifest["$schema"])
            self.assertEqual("career-copilot", manifest["name"])
            self.assertEqual("Apache-2.0", manifest["license"])
            core_manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
            self.assertEqual(core_manifest["version"], manifest["version"])
            self.assertFalse(builder.FORBIDDEN_MANIFEST_KEYS.intersection(manifest))
            self.assertEqual("Apache-2.0", provenance["license"])
            self.assertEqual(manifest["version"], provenance["source_version"])
            self.assertEqual(len(tree_hashes(CORE)), provenance["core_file_count"])
            self.assertEqual("Apache License", (output / "LICENSE").read_text(encoding="utf-8").splitlines()[0])
            copied = output / "plugins/career-copilot/skills/career-copilot"
            self.assertEqual(tree_hashes(CORE), tree_hashes(copied))

    def test_refuses_output_inside_the_repository(self) -> None:
        with self.assertRaisesRegex(ValueError, "outside the repository"):
            builder.build(ROOT / "generated-codex-marketplace")

    def test_refuses_existing_output(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "existing"
            output.mkdir()
            with self.assertRaisesRegex(ValueError, "already exists"):
                builder.build(output)

    def test_refuses_symbolic_link_in_the_source_tree(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "core"
            source.mkdir()
            target = source / "target.txt"
            target.write_text("synthetic", encoding="utf-8")
            (source / "linked.txt").symlink_to(target)
            with self.assertRaisesRegex(ValueError, "symbolic-link"):
                builder.source_files(source)


if __name__ == "__main__":
    unittest.main()
