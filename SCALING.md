# Knowledge retrieval at scale

## Serving contract

The repository is presently a **small, static snapshot and provenance/audit plane**, not a billion-record database. GitHub Pages cannot offer indexed database queries; the browser currently parses registry data embedded in tree.html. The UI limits result pages and graph traversal, not the size of that snapshot. Do not claim it can load 100 million records.

The ontology workspace uses search by name/alias/identifier, fixed type filters, 8 results per page, 10 relation rows per page, lazy review details, maximum 40 relations/two hops per trace. There must never be a selector containing all record IDs, all rows rendered, or a global graph requiring every vertex. Counts are summaries, distinct from displayed records. Unknown/held candidates remain separate from published facts.

## Migration design (when repository size requires it)

Preserve versioned entity IDs, event keys, normalized source IDs and triple IDs, along with source provenance. Use the protected PR/audit workflow as the control plane, not a giant Git object as the serving index. Deploy a separately authorized read-only query service backed by partitioned storage; no outside service or repo is created by this design. The current local snapshot is the first implementation of the query contract.

| Query | Parameters | Result and bounds |
|---|---|---|
| search | q, kind/type, status, snapshot, cursor, limit | ranked summaries, total/estimated flag, opaque next cursor; default 20, max 50 |
| get | stable ID, snapshot | one entity/evidence/trend with provenance; no unbounded neighborhoods |
| neighbors | ID, direction, predicate, hop (1 by default, max 2), cursor, limit | bounded adjacency with evidence anchors; max 40 edges per query |
| children | parent ID, cursor, limit | lazy subtrees, default 20, max 50 |
| reviews | state, date, kind, cursor, limit | queued candidates, ordered by priority and age, max 50 |
| metrics | snapshot | precomputed aggregates and coverage, no client scanning |

Build indexes incrementally by accepted event: inverted index for titles, aliases, summaries and exact identifiers; unique keys for canonical source/event/entity/triple identity; adjacency index keyed by subject/object and predicate plus reverse evidence anchor; status/time/priority index for review tasks. Store large content separately, fetch evidence detail only when requested. Partition by stable ID and time; use secondary indexes for domain rather than copying evidence across domains. Cursor pagination is bound to snapshot + filters + stable sort key (not deep OFFSET at 100M). Global graphs show aggregated communities and drill down; no whole-graph client layout. Cache by version, invalidate affected entities/edges/metrics only, preserve immutable lineage and idempotent replay.

Operational migration checkpoints (proposed thresholds, to be validated with real benchmark): before 10,000 evidence records or 10 MB uncompressed browser snapshot, benchmark first paint and searches and move the search/adjacency/details/review paths to indexed lazy serving rather than continuing to grow the static bundle. At 100M, verify at minimum load tests, query p95, bounded fanout, dedup idempotency, incremental update lag, partition recovery, and completeness audit. No absolute performance figures are claimed without measurement. Until a backend is authorized and deployed, GitHub Pages remains an explicitly small-snapshot viewer with bounded presentation.
