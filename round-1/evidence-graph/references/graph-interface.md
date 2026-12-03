# Optional graph helper

The helper schema is an internal option, never a replacement for the case contract:

```json
{"sources":[{"id":"paper-A","paragraphs":{"p1":"Synthetic method Alpha uses gel X."}}],"nodes":[{"id":"n1","label":"Alpha","type":"method","aliases":[],"evidence":[{"source_id":"paper-A","paragraph_id":"p1","quote":"method Alpha"}]},{"id":"n2","label":"gel X","type":"material","aliases":["X"],"evidence":[{"source_id":"paper-A","paragraph_id":"p1","quote":"gel X"}]}],"edges":[{"id":"e1","subject":"n1","predicate":"uses","object":"n2","conditions":"in the synthetic method","evidence":[{"source_id":"paper-A","paragraph_id":"p1","quote":"Alpha uses gel X"}]}]}
```

All values above are synthetic, not a formal case. Create the registry from actually inspected sources. Each substantive node/edge needs evidence. Whitespace-normalized quote matching is supported; it is not enough to establish scientific meaning. Empty quotes, unknown sources, missing paragraph IDs, dangling endpoints and duplicate IDs are errors.

Example query file:

```json
[{"id":"q1","kind":"entity","text":"X"},{"id":"q2","kind":"neighbors","node_id":"n1","direction":"out","predicate":"uses"},{"id":"q3","kind":"source","source_id":"paper-A"}]
```

Invoke the command in SKILL.md. The actual script outputs q1→n2, q2→e1 and n2, q3→all supported objects in paper-A, plus their evidence. An unknown entity correctly returns empty lists. A cross-paper question must refer to actual distinct sources; do not repurpose this one-source example as cross-paper validation. `source` query selects objects with evidence from that paper; it does not declare cross-paper identity automatically.

Input/JSON/read failure returns2; graph or query validation errors return1; a validated graph with executed queries returns0. Errors prevent a success result; query results are not manufactured for invalid graphs. Save the case's actual incremental/identity decision ledger separately or in its required fields. Helper JSON includes final graph SHA-256 to bind query evidence to the queried version.
