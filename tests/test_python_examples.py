"""Black-box tests for the Python example checker."""

import hashlib
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


CHECKER = Path(__file__).resolve().parents[1] / "scripts/check_python_examples.py"
PAGE = "content/system-design/lld/example/index.mdx"


class PythonExampleCheckerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for directory in (
            "content/system-design/lld/example",
            "content/ai-ml",
            "tests/python-examples",
        ):
            (self.root / directory).mkdir(parents=True)
        self.write("tests/python-examples/manifest.json", "{}")
        self.write("tests/python-examples/legacy-cpp.json", "{}")

    def write(self, path, text):
        (self.root / path).write_text(text, encoding="utf-8")

    def register(self, name, source, kind="runnable", fixture=None):
        manifest = {
            name: {
                "path": PAGE,
                "kind": kind,
                "sha256": hashlib.sha256(source.encode()).hexdigest(),
            }
        }
        self.write("tests/python-examples/manifest.json", json.dumps(manifest))
        self.write(
            f"tests/python-examples/{name}.py",
            fixture or "def verify(namespace):\n    pass\n",
        )

    def run_checker(self, *args):
        return subprocess.run(
            [
                "uv",
                "run",
                "--no-project",
                "--python",
                "3.12",
                str(CHECKER),
                "--root",
                str(self.root),
                *args,
            ],
            capture_output=True,
            text=True,
            timeout=30,
            env=os.environ.copy(),
        )

    def test_registered_example_executes_and_verifies_edge_cases(self):
        source = "def total(values):\n    return sum(values)\n"
        self.write(PAGE, f"```python id=total\n{source}```\n")
        self.register(
            "total",
            source,
            fixture="def verify(ns):\n    assert ns['total']([]) == 0\n    assert ns['total']([2, -1]) == 1\n",
        )
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("1 reviewed examples", result.stdout)

    def test_failing_behavior_test_fails_the_check(self):
        source = "value = 1\n"
        self.write(PAGE, f"```python id=value\n{source}```\n")
        self.register(
            "value",
            source,
            fixture="def verify(ns):\n    assert ns['value'] == 2, 'incorrect value'\n",
        )
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("incorrect value", result.stderr)

    def test_fixture_can_supply_deterministic_dependencies(self):
        source = "value = clock()\n"
        self.write(PAGE, f"```python id=clock\n{source}```\n")
        self.register(
            "clock",
            source,
            fixture="def setup():\n    return {'clock': lambda: 123}\ndef verify(ns):\n    assert ns['value'] == 123\n",
        )
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_unregistered_or_changed_code_is_never_executed(self):
        marker = self.root / "executed"
        source = f"from pathlib import Path\nPath({str(marker)!r}).write_text('bad')\n"
        self.write(PAGE, f"```python id=unsafe\n{source}```\n")
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no reviewed manifest entry", result.stderr)
        self.assertFalse(marker.exists())

        self.register("unsafe", "different = True\n")
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("source digest mismatch", result.stderr)
        self.assertFalse(marker.exists())

    def test_syntax_only_does_not_run_registered_code_or_fixture(self):
        marker = self.root / "executed"
        source = f"from pathlib import Path\nPath({str(marker)!r}).write_text('bad')\n"
        self.write(PAGE, f"```python id=unsafe\n{source}```\n")
        self.register(
            "unsafe", source, fixture="raise RuntimeError('fixture executed')\n"
        )
        result = self.run_checker("--syntax-only")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("behavior not executed", result.stdout)
        self.assertFalse(marker.exists())

    def test_invalid_python_and_missing_fixture_fail(self):
        source = "def broken(:\n"
        self.write(PAGE, f"```python id=broken\n{source}```\n")
        self.register("broken", source)
        (self.root / "tests/python-examples/broken.py").unlink()
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid Python", result.stderr)
        self.assertIn("missing fixture", result.stderr)

    def test_fragment_requires_visible_label_and_compilable_wrapper(self):
        source = "return value + 1\n"
        self.write(
            PAGE,
            f"This fragment shows the operation.\n\n```python id=part fragment\n{source}```\n",
        )
        self.register(
            "part",
            source,
            kind="fragment",
            fixture="def verify(ns):\n    assert ns['increment'](4) == 5\n",
        )
        self.write(
            "tests/python-examples/part.wrapper",
            "def increment(value):\n    # EXAMPLE\n",
        )
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stderr)

        self.write(PAGE, f"```python id=part fragment\n{source}```\n")
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("label the fragment", result.stderr)

    def test_cpp_baseline_rejects_new_fences_and_requires_updates_after_removal(self):
        self.write(PAGE, "~~~c++\nint x;\n~~~\n")
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("C++ fences 1, baseline 0", result.stderr)
        self.write("tests/python-examples/legacy-cpp.json", json.dumps({PAGE: 1}))
        self.assertEqual(self.run_checker().returncode, 0)
        self.write(PAGE, "No code.\n")
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("C++ fences 0, baseline 1", result.stderr)

    def test_nested_fence_text_is_not_treated_as_python(self):
        self.write(PAGE, "````text\n```python\nnot python\n```\n````\n")
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("0 reviewed examples", result.stdout)

    def test_missing_id_and_duplicate_ids_are_rejected(self):
        source = "value = 1\n"
        self.write(PAGE, f"```python\n{source}```\n")
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("use python id=<id>", result.stderr)

        self.write(
            PAGE, f"```python id=one\n{source}```\n```python id=one\n{source}```\n"
        )
        self.register("one", source)
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("duplicate example id one", result.stderr)

    def test_fragment_wrapper_must_compile_without_executing_fixture(self):
        source = "return value + 1\n"
        self.write(PAGE, f"A fragment:\n```python id=part fragment\n{source}```\n")
        self.register(
            "part", source, kind="fragment", fixture="raise RuntimeError('executed')\n"
        )
        self.write("tests/python-examples/part.wrapper", "# EXAMPLE\n")
        result = self.run_checker("--syntax-only")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid Python", result.stderr)
        self.assertNotIn("executed", result.stderr)


if __name__ == "__main__":
    unittest.main()
