# Python migration inventory

Snapshot taken after the migration plan was merged. Run `pnpm --silent inventory:python`
for the complete catalog-backed, per-page JSON inventory: paths, published or
placeholder status, fenced languages and line numbers, and C++-specific prose
and links outside fences. Run `pnpm check:content` to check catalog/content
reconciliation. Re-run the inventory before each batch; line numbers and
counts will change as pages are migrated.

| Track | Cataloged | Published | Placeholders | Pages with C++ fences | C++ fences |
| --- | ---: | ---: | ---: | ---: | ---: |
| System Design Fundamentals | 44 | 44 | 0 | 1 | 1 |
| System Design LLD | 21 | 21 | 0 | 21 | 27 |
| System Design HLD | 35 | 35 | 0 | 9 | 9 |
| AI/ML Concepts | 43 | 43 | 0 | 0 | 0 |
| AI/ML Systems | 67 | 67 | 0 | 8 | 8 |

The snapshot contained 39 pages with C++ fences. The remaining pages and
their counts are tracked in `tests/python-examples/legacy-cpp.json` as
examples are converted. The inventory also identifies prose
and C++ Toolkit links to revisit during conversion. Absence of a marker does
not replace reading the page: language-specific assumptions can be implicit.
SQL and Mermaid fences are retained as domain notation.
