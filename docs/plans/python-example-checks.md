# Authoring Python examples

These checks cover System Design and AI/ML programming examples. DSA and
the C++ Toolkit are not in scope. Run `pnpm inventory:python` to inspect the
catalog and `pnpm check:python` to check the published examples. The checker
uses Python 3.12 through uv; no Python packages are required.

## Register an example

1. Use a unique lowercase, hyphenated ID on the fence:

   ````mdx
   ```python id=sample-counter
   def count(items):
       return len(items)
   ```
   ````

2. Add `sample-counter` to `tests/python-examples/manifest.json` with its
   `path` (the MDX path relative to the repository), `kind` (`runnable`),
   and `sha256` (the SHA-256 of the exact fence content, including the final
   newline). `pnpm check:python` reports the current digest when it differs.
3. Add `tests/python-examples/sample-counter.py` with a `verify(namespace)`
   function. It receives the namespace after the published code is executed.
   Assert normal cases and relevant edge cases; use deterministic fakes, not
   real services. An optional `setup()` can return a dictionary of names to
   add to the namespace before execution.
4. If C++ blocks were removed, reduce or remove that page's entry in
   `tests/python-examples/legacy-cpp.json` in the same change. Never increase
   the baseline to admit a new C++ example.

For a partial example, add `fragment` after the ID and label it as a fragment
in the preceding prose. Use `"kind": "fragment"` in the manifest and add
`tests/python-examples/<id>.wrapper`, a Python template containing exactly one
line with `# EXAMPLE`. The checker inserts the published fragment at that
indentation, compiles the result, and executes it with the same fixture
contract. The wrapper must provide any surrounding context the fragment needs.

## Trust and verification

The checker refuses unregistered, changed, duplicate, or syntactically invalid
examples before executing any example. It does **not** sandbox Python: the
manifest digest is an exact-content review aid, not a security boundary.
Review the snippets and fixtures before running the full check. Never run the
full check on untrusted content. `pnpm check:python --syntax-only` checks
fences, hashes, fixture syntax and wrappers without executing them. CI uses
syntax-only on pull requests and runs behavior checks on pushes to `main`,
after review and merge. Run `pnpm test:python` for checker regression tests
and `pnpm test:highlighting` for highlighting/source preservation.

The Tic-Tac-Toe LLD is the first registered Python example. Fixture tests must
exercise the actual published example and should include its requirements,
edge cases and failure modes.
