import os
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS_DIR = os.path.join(ROOT, "tools")

if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)

import check  # noqa: E402


def _write(base, rel, content):
    path = os.path.join(base, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)
    return path


class TestCheckTool(unittest.TestCase):
    def test_stage_syntax_catches_invalid_py38(self):
        with tempfile.TemporaryDirectory() as td:
            _write(td, "ok.py", "x = 1 + 2\n")
            with mock.patch.object(check, "ROOT", td):
                ok, _, _ = check.stage_syntax()
                self.assertTrue(ok)
                _write(td, "bad.py", "def f(x):\n    match x:\n        case 1:\n            pass\n")
                ok, msg, _ = check.stage_syntax()
                self.assertFalse(ok)
                self.assertIn("bad.py", msg)

    def test_stage_lint_catches_bare_except_and_mutable_default(self):
        with tempfile.TemporaryDirectory() as td:
            _write(td, "clean.py", "def ok(val=None):\n    return val\n")
            with mock.patch.object(check, "ROOT", td):
                ok, _, _ = check.stage_lint()
                self.assertTrue(ok)

                _write(td, "bare.py", "try:\n    pass\nexcept:\n    pass\n")
                ok, msg, _ = check.stage_lint()
                self.assertFalse(ok)
                self.assertIn("bare 'except:'", msg)

                os.remove(os.path.join(td, "bare.py"))
                _write(td, "mut.py", "def bad(items=[]):\n    return items\n")
                ok, msg, _ = check.stage_lint()
                self.assertFalse(ok)
                self.assertIn("mutable default", msg)

    def test_stage_safety_requires_allowlist_reason(self):
        with tempfile.TemporaryDirectory() as td:
            _write(td, "pqc-migration/scripts/safe.py", "import json\n")
            with mock.patch.object(check, "ROOT", td):
                ok, _, _ = check.stage_safety()
                self.assertTrue(ok)

                _write(
                    td,
                    "pqc-migration/scripts/allowed.py",
                    "import subprocess  # allowlist: runs local openssl CLI\n",
                )
                ok, _, _ = check.stage_safety()
                self.assertTrue(ok)

                _write(td, "pqc-migration/scripts/bad.py", "import requests\n")
                ok, msg, _ = check.stage_safety()
                self.assertFalse(ok)
                self.assertIn("requests", msg)

    def test_stage_docs_catches_banned_phrase_comments_zw_and_broken_links(self):
        with tempfile.TemporaryDirectory() as td:
            with mock.patch.object(check, "ROOT", td):
                _write(td, "other.md", "# Target\n")
                _write(td, "README.md", "# Title\nSee [other](other.md).\n")
                ok, _, _ = check.stage_docs()
                self.assertTrue(ok)

                _write(td, "README.md", "# Title\nThis is quantum-proof.\n")
                ok, msg, _ = check.stage_docs()
                self.assertFalse(ok)
                self.assertIn("quantum-proof", msg)

                _write(td, "README.md", "# Title\n<!-- hidden -->\n")
                ok, msg, _ = check.stage_docs()
                self.assertFalse(ok)
                self.assertIn("HTML comment", msg)

                _write(td, "README.md", "# Title\nZero\u200bwidth.\n")
                ok, msg, _ = check.stage_docs()
                self.assertFalse(ok)
                self.assertIn("zero-width", msg)

                _write(td, "README.md", "# Title\n[broken](missing_doc.md)\n")
                ok, msg, _ = check.stage_docs()
                self.assertFalse(ok)
                self.assertIn("broken relative link", msg)

    def test_stage_frontmatter_validation(self):
        with tempfile.TemporaryDirectory() as td:
            with mock.patch.object(check, "ROOT", td):
                _write(
                    td,
                    "pqc-migration/SKILL.md",
                    "---\nname: pqc-migration\ndescription: Short valid description.\n---\nBody\n",
                )
                ok, _, _ = check.stage_frontmatter()
                self.assertTrue(ok)

                _write(
                    td,
                    "pqc-migration/SKILL.md",
                    "---\nname: pqc-migration\ndescription: Bad <tag> desc\n---\nBody\n",
                )
                ok, msg, _ = check.stage_frontmatter()
                self.assertFalse(ok)
                self.assertIn("XML", msg)

                _write(
                    td,
                    "pqc-migration/SKILL.md",
                    "---\nname: pqc-migration\ndescription: ok\nunknown-key: 1\n---\nBody\n",
                )
                ok, msg, _ = check.stage_frontmatter()
                self.assertFalse(ok)
                self.assertIn("disallowed", msg)


if __name__ == "__main__":
    unittest.main()
