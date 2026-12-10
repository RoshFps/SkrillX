from __future__ import annotations

import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "validators" / "validate_documentation.py"
SPEC = importlib.util.spec_from_file_location("validate_documentation", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


class IgnoredFilesTests(unittest.TestCase):
    def make_repo(self, directory: str) -> Path:
        root = Path(directory)
        git(root, "init", "-q")
        (root / ".gitignore").write_text("node_modules/\n", encoding="utf-8")
        (root / "README.md").write_text("[guide](docs/guide.md)\n", encoding="utf-8")
        (root / "docs").mkdir()
        (root / "docs" / "guide.md").write_text("Guide\n", encoding="utf-8")
        package = root / "node_modules" / "pkg"
        package.mkdir(parents=True)
        (package / "README.md").write_text("[gone](./missing.md)\n", encoding="utf-8")
        return root

    def test_git_ignored_documents_are_not_link_checked(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_repo(directory)
            counts: dict[str, int] = {}
            self.assertEqual(MODULE.validate_markdown_links(root, counts), [])
            self.assertEqual(counts["markdown_files"], 2)

    def test_untracked_documents_that_are_not_ignored_are_checked(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_repo(directory)
            (root / "NOTES.md").write_text("[gone](./missing.md)\n", encoding="utf-8")
            failures = MODULE.validate_markdown_links(root)
            self.assertEqual(failures, ["NOTES.md has missing link target: ./missing.md"])

    def test_outside_git_every_document_is_checked(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text("[gone](./missing.md)\n", encoding="utf-8")
            self.assertEqual(len(MODULE.validate_markdown_links(root)), 1)


if __name__ == "__main__":
    unittest.main()
