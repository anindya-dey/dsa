"""Check reviewed Python examples and the shrinking C++ migration baseline.

Only examples registered with an exact source digest and a project-owned
fixture are executed. This is not a sandbox: review examples and fixtures
before running them. Use --syntax-only for untrusted changes.
"""

import argparse
import hashlib
import json
import re
import runpy
import sys
import textwrap
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
FIXTURES = Path("tests/python-examples")
FENCE_START = re.compile(r"^ {0,3}(`{3,}|~{3,})([^\n]*)$")
EXAMPLE_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


@dataclass(frozen=True)
class Fence:
    path: str
    line: int
    info: str
    source: str
    preceding: str


def fences(root: Path, file: Path):
    lines = file.read_text(encoding="utf-8").splitlines(keepends=True)
    index = 0
    while index < len(lines):
        start = FENCE_START.match(lines[index].rstrip("\r\n"))
        if not start:
            index += 1
            continue
        marker, info = start.groups()
        closing = re.compile(
            rf"^ {{0,3}}{re.escape(marker[0])}{{{len(marker)},}}[ \t]*$"
        )
        first = index
        index += 1
        while index < len(lines) and not closing.match(lines[index].rstrip("\r\n")):
            index += 1
        if index == len(lines):
            raise ValueError(
                f"{file.relative_to(root)}:{first + 1}: unclosed code fence"
            )
        yield Fence(
            file.relative_to(root).as_posix(),
            first + 1,
            info.strip(),
            "".join(lines[first + 1 : index]),
            "".join(lines[max(0, first - 5) : first]),
        )
        index += 1


def check(root: Path, syntax_only: bool = False) -> int:
    manifest = json.loads(
        (root / FIXTURES / "manifest.json").read_text(encoding="utf-8")
    )
    baseline = json.loads(
        (root / FIXTURES / "legacy-cpp.json").read_text(encoding="utf-8")
    )
    if not isinstance(manifest, dict) or not isinstance(baseline, dict):
        raise ValueError("manifest and C++ baseline must be JSON objects")

    errors = []
    examples = {}
    cpp = Counter()
    for folder in (root / "content/system-design", root / "content/ai-ml"):
        if not folder.is_dir():
            errors.append(f"missing content directory: {folder.relative_to(root)}")
            continue
        for file in sorted(folder.rglob("*.mdx")):
            for block in fences(root, file):
                parts = block.info.split()
                language = parts[0].lower() if parts else ""
                if language in ("cpp", "c++", "cxx"):
                    cpp[block.path] += 1
                if language not in ("python", "py"):
                    continue

                location = f"{block.path}:{block.line}"
                match = re.fullmatch(
                    r"id=([a-z0-9]+(?:-[a-z0-9]+)*)(?: (fragment))?",
                    " ".join(parts[1:]),
                )
                if not match:
                    errors.append(f"{location}: use python id=<id> [fragment]")
                    continue
                name, fragment = match.groups()
                if name in examples:
                    errors.append(f"{location}: duplicate example id {name}")
                    continue
                if fragment and not re.search(
                    r"\bfragment\b", block.preceding, re.IGNORECASE
                ):
                    errors.append(f"{location}: label the fragment in visible prose")
                examples[name] = (block, "fragment" if fragment else "runnable")

    for path in sorted(set(cpp) | set(baseline)):
        if cpp[path] != baseline.get(path, 0):
            errors.append(
                f"{path}: C++ fences {cpp[path]}, baseline {baseline.get(path, 0)}; new C++ fences are not allowed; reduce the baseline when converting"
            )

    sources = {}
    for name in sorted(set(examples) | set(manifest)):
        if not EXAMPLE_ID.fullmatch(name):
            errors.append(f"invalid example id: {name}")
            continue
        if name not in examples:
            errors.append(f"{name}: manifest entry has no Python fence")
            continue
        if name not in manifest:
            errors.append(f"{name}: Python fence has no reviewed manifest entry")
            continue
        block, kind = examples[name]
        entry = manifest[name]
        if not isinstance(entry, dict):
            errors.append(f"{name}: manifest entry must be an object")
            continue
        digest = hashlib.sha256(block.source.encode("utf-8")).hexdigest()
        if entry.get("path") != block.path or entry.get("kind") != kind:
            errors.append(f"{name}: manifest path or kind does not match the fence")
        if entry.get("sha256") != digest:
            errors.append(f"{name}: source digest mismatch (current sha256: {digest})")
        fixture = (root / FIXTURES / f"{name}.py").resolve()
        if (
            not fixture.is_relative_to((root / FIXTURES).resolve())
            or not fixture.is_file()
        ):
            errors.append(f"{name}: missing fixture {FIXTURES / f'{name}.py'}")
        else:
            try:
                compile(fixture.read_text(encoding="utf-8"), str(fixture), "exec")
            except SyntaxError as error:
                errors.append(
                    f"{name}: invalid fixture: {error.msg} at line {error.lineno}"
                )
        source = block.source
        if kind == "fragment":
            wrapper = (root / FIXTURES / f"{name}.wrapper").resolve()
            if (
                not wrapper.is_relative_to((root / FIXTURES).resolve())
                or not wrapper.is_file()
            ):
                errors.append(f"{name}: missing fragment wrapper")
                continue
            template = wrapper.read_text(encoding="utf-8")
            markers = list(
                re.finditer(r"^([ \t]*)# EXAMPLE[ \t]*$", template, re.MULTILINE)
            )
            if len(markers) != 1:
                errors.append(
                    f"{name}: wrapper must contain exactly one # EXAMPLE line"
                )
                continue
            marker = markers[0]
            source = (
                template[: marker.start()]
                + textwrap.indent(source, marker.group(1))
                + template[marker.end() :]
            )
        sources[name] = source
        try:
            compile(source, f"{block.path}:{block.line}", "exec")
        except SyntaxError as error:
            errors.append(f"{name}: invalid Python: {error.msg} at line {error.lineno}")

    # Never execute any examples if an unregistered or changed block is found.
    if errors:
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        return 1

    if syntax_only:
        print(
            f"Python syntax check passed ({len(examples)} examples; behavior not executed)."
        )
        return 0

    for name, (block, kind) in sorted(examples.items()):
        try:
            fixture = runpy.run_path(str(root / FIXTURES / f"{name}.py"))
            verify = fixture.get("verify")
            if not callable(verify):
                raise ValueError("fixture must define verify(namespace)")
            namespace = {"__name__": "__example__"}
            setup = fixture.get("setup")
            if setup is not None:
                if not callable(setup) or not isinstance(values := setup(), dict):
                    raise ValueError("setup() must return a dictionary")
                namespace.update(values)
            exec(
                compile(sources[name], f"{block.path}:{block.line}", "exec"), namespace
            )
            verify(namespace)
        except (Exception, SystemExit) as error:
            print(f"error: {name}: {type(error).__name__}: {error}", file=sys.stderr)
            return 1

    print(
        f"Python example check passed ({len(examples)} reviewed examples; {sum(cpp.values())} legacy C++ fences)."
    )
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=PROJECT)
    parser.add_argument("--syntax-only", action="store_true")
    args = parser.parse_args()
    try:
        return check(args.root.resolve(), syntax_only=args.syntax_only)
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
