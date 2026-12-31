# Python learning examples migration

Status: in progress. This plan changes the authoring direction; the existing
articles remain as published until the migration batches are completed.

## Goal and scope

Make the design and ML ideas easier to understand by using Python for
programming examples throughout `content/system-design/` (Fundamentals,
LLD, and HLD) and `content/ai-ml/` (Concepts and Systems). Convert existing
C++ examples, including partial sketches, and use Python for future examples
in these areas. Review every article, including those without code; do not
add code where prose or a diagram explains the idea better. Keep SQL, shell,
JSON, Mermaid, and other domain-specific notation where they are the right
way to show a query, command, payload, or diagram.

DSA solutions and the C++ Toolkit remain in C++. Preserve article URLs,
requirements, diagrams, examples, and the design lessons unless a correction
is needed for accuracy. Do not present an illustrative Python sketch as a
production implementation.

An initial fence scan found 27 C++ blocks in System Design LLD, 9 in HLD,
1 in Fundamentals, and 8 in AI/ML Systems. AI/ML Concepts had no fenced
programming examples. These are a starting snapshot, not a substitute for a
fresh inventory of every article and any unfenced language-specific prose.

## Delivery order and status

Do not start the migration until this plan's pull request is merged. Track
progress here without changing the status of completed historical batches in
`content-batches.md` or of unrelated editorial reviews.

| Step | Work | Status |
| --- | --- | --- |
| 1 | Inventory all affected pages and build Python rendering and verification support. | in progress; see `python-example-inventory.md` |
| 2 | Convert and review every System Design LLD page. | in progress: Tic-Tac-Toe converted |
| 3 | Convert and review every System Design HLD and Fundamentals page. | todo |
| 4 | Convert and review every AI/ML Systems and Concepts page. | todo |
| 5 | Audit both verticals, update reader-facing documentation, and complete the final validation. | todo |

Step 1 has a catalog-backed inventory, Python highlighting, and example
checks with regression tests. A temporary Python block and the existing
Mermaid diagram rendered in the browser; source text was preserved in the
highlighting test. An actual clipboard operation has not been tested yet.

The first LLD pilot is `content/system-design/lld/tic-tac-toe/index.mdx`.
Its published Python block is checked against a line-scanning oracle across
4,520 reachable nonterminal positions, including wins by either player,
draws, invalid moves, and a win on the last move. The sketch is single-process
and does not authenticate players or serialize concurrent moves. The other
LLD pages remain to be migrated.

### 1. Inventory and support

- Enumerate published and cataloged topics in the five affected tracks,
  including articles with no code and any placeholders. Record pages,
  programming fences, language-specific prose and links; reconcile the
  inventory with the current catalog rather than relying on the snapshot.
- Enable `python` syntax highlighting in `lib/mdx.tsx` and verify rendered
  code, copying, and diagrams on representative pages. Keep existing language
  support intact.
- Add an automated check, runnable locally and in CI, for Python examples.
  Parse all Python fences and exercise runnable examples with deterministic
  tests. For intentionally incomplete fragments, explicitly label the
  limitation and validate them in a documented wrapper or test fixture; do
  not silently treat pseudocode as runnable Python. Add a regression check
  that prevents new C++ programming fences in the affected tracks as the
  migration completes. Use `uv` for Python commands.
- Define how each page's behavior is verified before translating it. Include
  representative cases and edge cases; use fakes for clocks, storage, and
  external services where needed. Do not execute untrusted content or depend
  on live services in the checks.

### 2-4. Translate and review in small batches

- Rework examples into readable, idiomatic Python, with imports, types, and
  comments only where they help. Keep each original example's contract,
  invariants, complexity, edge cases, and failure modes accurate. Run tests
  against the Python example actually published in the MDX.
- Revisit concurrency and performance claims rather than translating them
  mechanically. Show the appropriate synchronization, make process and
  distributed-system boundaries explicit, and do not assume the GIL makes a
  multi-step operation atomic or transfers C++ performance guarantees.
- Update surrounding explanations, references to C++ syntax, and stale
  "Related C++ tools" links on converted pages. Retain conceptual links,
  diagrams, and anchors where possible; handle changed anchors and inbound
  links deliberately.
- For AI/ML, use small Python examples when useful, but retain conceptual
  explanations and diagrams. Avoid adding heavy ML dependencies merely to
  illustrate an idea; document and control dependencies when necessary.
- Record the pages reviewed, tests run, limitations, and remaining work for
  each batch. The existing System Design and AI/ML editorial batches remain
  independent: migrating a page does not by itself mark its editorial review
  complete.

### 5. Completion checks

- Reconcile the fresh inventory with all cataloged pages and confirm every
  published page has been reviewed, including pages without code. No C++
  programming fences remain in the affected tracks; placeholders stay
  identified for future Python-first authoring.
- Verify Python syntax and behavior, including edge cases and any documented
  fragment wrappers; review concurrency, complexity, prose, links, and
  diagrams. Confirm representative Python blocks render and copy correctly.
- Run the Python checks and the existing `pnpm validate` suite, and ensure
  both run in CI. Record results and any explicit limitations. Update the
  README and active authoring guidance to reflect the finished migration,
  while preserving historical decisions as history.

## First step after this plan is merged

Begin step 1: inventory the current System Design and AI/ML content, then
add and verify Python highlighting and automated example checks before
translating the LLD pages.
