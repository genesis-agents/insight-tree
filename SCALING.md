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
- Synthesis: current selected report conclusions appear first; searchable report archive is closed and unrendered by default, cadence filter, 5 reports/page, explicit selection; conclusions/lines/opportunities and source drilldowns paginated. Snapshots, comparison, audit and original report links are disclosed after research content. Empty sections do not occupy separate cards. Evidence matrices show at most 6 judgment rows and 5 columns per page; click a nonzero cell to page actual evidence (6/page). Source mechanism diagrams reuse published evidence visuals, 2 per page. No invented facts or cross-source causal links.

CI regression tests check bounded code paths and execute the shared paginator with one million synthetic items (not a 100M live-service performance benchmark). The current static snapshot still has full-data transfer/build cost; the migration contract above is necessary before large-scale operation.

## Information architecture (researcher-first)

The growth page defaults to the most recent recorded review day. It leads with distinct published new evidence, canonical entities, explicit relationships and structure additions by recorded review/proposal date, not the number of issues or upload attempts. Each evidence item has its mechanism and source/graph links. Seven-day counts and domain coverage are computed from published receipt/relationship data. Raw intake receipts and logs are collapsed under audit; they are not the primary research experience. Dates are explicitly not merge timestamps or original event dates.

The trend review page is judgment-first: the latest evidence-anchored periodic trend judgments retain their report dates and provisional status. Formal verified trends require the explicit GROWTH.md assessment gate; legacy pending trend-kind nodes are presented as research topics, not validated trends. Searchable topics are paginated (8 per page), prioritized by independent candidate event counts, with explicit stage filters and collapsed evidence. A clickable domain/stage bar chart shows real review counts (6 domains per page), filtering the bounded research topic list; counts are work queues, not confidence. Structure history and live PR audit are disclosed on demand.

Graph views are graph-first: published semantic relations render as actual directed edges between canonical endpoints, with predicate labels, clickable endpoints and a maximum of six edges per diagram page. For an evidence anchor, edges are shown between the actual entity endpoints, not mistaken evidence-to-entity links. When no explicit relation exists, only a clearly labeled navigational graph is shown. Statements, boundaries, provenance and co-occurrence are disclosed separately on request; do not lead with text lists in a graph view.

Research Ontology v1 retrieval adds snapshot-bound keyset cursors (max 50) for event, assertion-anchor, task and feedback collections; stale/filter-mismatched cursors are rejected. This is a **local snapshot query contract**, not an indexed remote data service. The browser still loads the snapshot; before the existing migration checkpoints move the query contract to an indexed service. New typed collections and actual source/feedback counts must not be conflated. See RESEARCH_ONTOLOGY.md.

## Phase 2：本地持久索引已实现（SQLite，非生产服务）

`scripts/core/indexed_ontology.py` 由本地已核实 registry 原子构建可丢弃的 SQLite 数据库（SQLite 3.34+、FTS5 trigram；无额外依赖、无网络写入）。不提交数据库文件。数据库只读打开，记录整个 registry 文件的 SHA-256；Agent 读取最新 main 后重新构建或验证哈希。一次打开的 MCP 会话绑定该快照；若 main 更新，重建并重新打开，过时/跨过滤条件的游标直接拒绝。保持 canonical 文件、旧 ID、修订和所有写入门禁不变。

- 实体、节点、关系（含已替代历史）、事件、断言、任务、反馈的稳定 ID 直接查找；默认搜索优先精确 ID/名称/别名，否则使用 FTS5 trigram 字面子串匹配；两个 CJK 字符用独立二元词倒排索引。单字符及不足三字符的非 CJK 查询仅支持精确模式。无 embedding 或语义相似自动判断。文本结果按索引 rowid 稳定分页，非相关性排序；如需全文结果，选择 `--mode text`；搜索返回摘要，get 获取详情。
- B-tree 邻接索引以 owner、方向、谓词和 ID 为键，支持主客体与反向证据锚定，只返回已发布有效关系及原始来源，单跳、最多40条，不推断。多跳由调用者以有界单跳探索；历史关系可通过 ID 查看而不进入邻接。
- B-tree 集合键以 collection、target、state、priority、ID 为序，支持子节点及事件/断言/任务/反馈；max 50。列表返回 next_cursor / has_more，而非为每次查询扫描计算精确匹配总数；metrics 读取预计算汇总。快速检索仍不保证常见词极高匹配数量下的延迟。
- 在 SQLite 读模型实现 keyset、exact terms、短中文词、FTS、索引邻接与排序；库构建仍一次完整读入目前的 JSON 并全量重建，**并非**增量流水线或分区数据库，公开网页依旧下载静态快照。逐步替换为经授权的增量、分区存储和在线查询服务前，不得宣称支持亿级生产访问。

```sh
python3 scripts/core/indexed_ontology.py --db /tmp/insight-tree.sqlite build
python3 scripts/core/indexed_ontology.py --db /tmp/insight-tree.sqlite search 缓存 --limit 20
python3 scripts/core/indexed_ontology.py --db /tmp/insight-tree.sqlite neighbors tech-kv-cache --direction in --limit 20
python3 scripts/core/indexed_ontology.py --db /tmp/insight-tree.sqlite collection tasks --state relation_precision --limit 20
python3 scripts/core/indexed_ontology.py --db /tmp/insight-tree.sqlite --expect-snapshot "$(sha256sum registry.json | cut -d ' ' -f1)" mcp
```

回归测试 `scripts/tests/test_indexed_ontology.py` 接入 required quality 的 test_dedup，验证当前数据与源索引一致、旧 ID、分页无重复、新旧快照隔离、只读和 EXPLAIN 查询计划。独立本地规模实验：`python3 scripts/core/benchmark_indexed_ontology.py --rows 100000`。合成对象只存在临时数据库，禁止入正式知识库；延迟为单进程本地热读，不代表冷启动、并发、高可用或 1 亿条生产服务。

### 2026-12-23 本地基准记录（合成，不是已核实证据）
本次 Python/SQLite 3.55.0、单进程、临时内存文件系统，300,002 个对象（100,002 节点、100,000 关系、100,000 任务），单一合成中心节点有 100,000 外向边。生成 DB 388.84 MiB，构建 15.193 s（不含生成合成输入）；真实 keyset 游标逐页到 50,000 边位置后测量深分页。每路径 100 次本地暖读，包含 Python 解码但不包含网络、服务排队、冷启动或数据库构建：

| 操作 | p50 ms | p95 ms |
|---|---:|---:|
| ID get | 0.011 | 0.082 |
| 英文全文首 20 | 0.168 | 0.306 |
| 中文二字首 20 | 0.048 | 0.090 |
| 10 万边节点首 40 | 0.091 | 0.143 |
| 同节点第 50,001–50,040 边 | 0.095 | 0.122 |
| 任务首 20 | 0.047 | 0.117 |

重复运行的数字会随硬件、SQLite 版本和分布变化。本实验没有合成事件/断言或索引全部 100M 语料；不能由此线性外推生产容量、并发 SLA、索引更新时延或磁盘成本。

## 结构生长可视化与发布日

树视图 NEW、每日增长、周期报告的结构生长地图由同一发布投影生成。只认当前快照中存在的规范对象与已合入的纯新增批次，使用公开 GitHub PR 的 `merged_at` 换算 America/Toronto 的日历日；事件日期、核实日期、提案日期和节点更新日期不得代用。初始基线、缺乏入库审计的对象、未核对合入日期的记录不计入新增，明确展示边界。既有关系的替代 ID 仍归原关系批次，精审或修订不计新增。

`scripts/templates/publication-history.json` 是一次性历史回填：每项以实际 merged PR、merge commit SHA 和 PR added file 证明对应批次的发布日。以后无需手动维护该文件；页面只查询当前快照中没有历史索引的追加批次，通过仓库公开 commits/path → commit/pulls → PR files 核对 main 合并和新增路径。成功结果缓存在本浏览器（最多 200 批）；每次最多核对 6 个批次，不逐实体/叶节点发请求；API 不可用时日期保留待核对，不伪造 NEW 或增长数。静态快照仍非亿级服务；迁移时此投影应由合并事件驱动的查询索引提供。

结构图按实际父子树路径分组并分页；活跃度仅汇总本期合入且直接归属该分支（含其层级后代）的证据，明确排除 related 导航和实体共现。无合入记录不等于无研究进展。周期视图按报告区间查询当前发布历史，不修改历史报告快照。
