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

## All-view presentation limits and regression checks

- Tree: search hits page at 20, each parent has pages of 20 children, entirely expanded tree is capped at 250 visible rows. Expanding cannot render the whole growing knowledge base. Selection still uses stable IDs.
- Entity list: 20 results per page. Entity history/update, reference, and co-occurrence lists page at 10–15. Graph shows at most 10 local neighbors; global graph renders at most 250 vertices, switching to a structural overview above that cap.
- Ontology: search results 8/page; relations 10/page; source/provenance and review lists bounded, candidate bodies are created only when opened; no all-object selector.
- Growth/Agent: date input and searchable agent instead of enumerating all dates/agents. Intake batches/logs/relationships are paginated; collapsed details lazy-render. Public queue uses an explicit finite GitHub result window and indicates truncation.
- Trend review: filtered/page-limited trends; compute navigation evidence only for displayed candidates, paginate evidence inside expanded details.
- Synthesis: searchable report archive with cadence filter, 5 reports/page, explicit selection; key conclusions/lines/opportunities paginated.

CI regression tests check bounded code paths and execute the shared paginator with one million synthetic items (not a 100M live-service performance benchmark). The current static snapshot still has full-data transfer/build cost; the migration contract above is necessary before large-scale operation.

## Information architecture (researcher-first)

The growth page defaults to the most recent recorded review day. It leads with distinct published new evidence, canonical entities, explicit relationships and structure additions by recorded review/proposal date, not the number of issues or upload attempts. Each evidence item has its mechanism and source/graph links. Seven-day counts and domain coverage are computed from published receipt/relationship data. Raw intake receipts and logs are collapsed under audit; they are not the primary research experience. Dates are explicitly not merge timestamps or original event dates.

Graph views are graph-first: published semantic relations render as actual directed edges between canonical endpoints, with predicate labels, clickable endpoints and a maximum of six edges per diagram page. For an evidence anchor, edges are shown between the actual entity endpoints, not mistaken evidence-to-entity links. When no explicit relation exists, only a clearly labeled navigational graph is shown. Statements, boundaries, provenance and co-occurrence are disclosed separately on request; do not lead with text lists in a graph view.

Research Ontology v1 retrieval adds snapshot-bound keyset cursors (max 50) for event, assertion-anchor, task and feedback collections; stale/filter-mismatched cursors are rejected. This is a **local snapshot query contract**, not an indexed remote data service. The browser still loads the snapshot; before the existing migration checkpoints move the query contract to an indexed service. New typed collections and actual source/feedback counts must not be conflated. See RESEARCH_ONTOLOGY.md.
