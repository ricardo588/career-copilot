from __future__ import annotations

import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILDER_PATH = ROOT / "scripts" / "build_claude_marketplace.py"
SPEC = importlib.util.spec_from_file_location("claude_marketplace_builder", BUILDER_PATH)
assert SPEC and SPEC.loader
builder = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(builder)
CORE = ROOT / "skills" / "career-copilot"


def tree_hashes(root: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for path in builder.source_files(root):
        result[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


class ClaudeMarketplaceBuilderTests(unittest.TestCase):
    def test_builds_a_skill_only_marketplace_equal_to_the_canonical_core(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "marketplace"
            builder.build(output)
            marketplace = json.loads((output / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
            manifest = json.loads(
                (output / "plugins" / "career-copilot" / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
            )
            self.assertEqual("career-copilot-local", marketplace["name"])
            self.assertTrue(marketplace["description"])
            self.assertEqual("Career Copilot contributors", marketplace["owner"]["name"])
            self.assertEqual("Career Copilot contributors", manifest["author"]["name"])
            self.assertEqual("career-copilot", marketplace["plugins"][0]["name"])
            self.assertEqual("./plugins/career-copilot", marketplace["plugins"][0]["source"])
            self.assertNotIn("..", Path(marketplace["plugins"][0]["source"]).parts)
            self.assertEqual("career-copilot", manifest["name"])
            core_manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
            self.assertEqual(core_manifest["version"], manifest["version"])
            self.assertFalse(builder.FORBIDDEN_MANIFEST_KEYS.intersection(manifest))
            copied = output / "plugins" / "career-copilot" / "skills" / "career-copilot"
            self.assertEqual(tree_hashes(CORE), tree_hashes(copied))

    def test_ignores_generated_python_cache_directories(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "core"
            cache = source / "scripts" / "__pycache__"
            cache.mkdir(parents=True)
            (source / "SKILL.md").write_text("synthetic skill\n", encoding="utf-8")
            (cache / "synthetic.pyc").write_bytes(b"not a distributed file")
            files = builder.source_files(source)
            self.assertEqual([source / "SKILL.md"], files)

    def test_refuses_output_inside_the_repository(self) -> None:
        with self.assertRaisesRegex(ValueError, "outside the repository"):
            builder.build(ROOT / "generated-marketplace")

    def test_refuses_existing_output(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "existing"
            output.mkdir()
            with self.assertRaisesRegex(ValueError, "already exists"):
                builder.build(output)


if __name__ == "__main__":
    unittest.main()
