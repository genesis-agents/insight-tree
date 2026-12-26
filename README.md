# Research Ontology｜Insight Tree 洞察演进树

这是一个以 Git 版本管理为基础、用于持续积累研究证据与技术判断的公开知识库。通信技术为首个主题，根节点可增加其他主题。

## 入口

公开仓库仅收录可公开验证的研究材料。

- [浏览洞察树](TREE.md)
- [互动树快照](tree.html)：下载或克隆仓库后打开本地 HTML，支持搜索、折叠及关联跳转；GitHub 不运行仓库中的 HTML。
- [节点查询索引](registry.json)
- [生长与证据规范](GROWTH.md)
- [每日增量日志](daily/)
- [双循环发现与历史补全](DISCOVERY.md) · [信源雷达](discovery/radar.json) · [发现审计记录](discovery/runs/)；实际覆盖查询 `python3 scripts/guards/discovery_guard.py --coverage --as-of YYYY-MM-DD`。
- [周期洞察](https://genesis-agents.github.io/insight-tree/tree.html#synthesis) · [规则](SYNTHESIS.md)：每周、每月、每季度动态梳理关键趋势、重点线索与大颗粒机会。
- [待审议趋势](proposals/)
- [Agent 工作规则](AGENTS.md)

## 数据结构

- `nodes/<id>.md` 是唯一知识源：YAML 前置元数据 + Markdown 正文。
- `registry.json` 、`TREE.md` 与 `tree.html` 是派生索引，便于 Agent 去重、机器读取以及交互式树状浏览。
- 节点具有稳定 ID、父节点、类型、状态及跨节点关联；新增叶子不会更改已有节点 ID。
- 本地可用 VS Code/Foam 或 Obsidian 编辑。用 Markmap 查看 TREE.md；在 GitHub 页面也可以按 Markdown 链接浏览。
- 每次增长通过 Git Commit 或 Pull Request 保留历史。新证据自动入库；每周纯新增主题、领域、技术分支通过 [结构演进门禁](STRUCTURE.md) 自动合入，新趋势、重大判断变化和既有分类层级重构仍须人工审核。

## 初始范围

通信技术 → 无线通信、光通信、网络通信。
各领域的起始趋势属于可验证研究命题；没有充分证据的节点一律标记待核实。已核实证据仅表示引用的原始资料支持该条记录，不代表相关趋势或厂商性能声明已独立证实。

## 本地验证

```bash
python3 scripts/core/rebuild.py
git diff -- TREE.md registry.json
```

不在仓库保存 API Key、认证凭证或未经授权的内部文档。

## 科研本体 · Genesis Research Ontology

- [Research Ontology v1：事件、断言、知识缺口、反馈及自进化协议](RESEARCH_ONTOLOGY.md)
- 本地快照分页：`python3 scripts/core/research.py tasks --limit 20`（MCP: ontology_research_query）。
- [本地 SQLite 索引与规模验收](SCALING.md)：`python3 scripts/core/indexed_ontology.py --db /tmp/insight-tree.sqlite build`；支持查询、分页邻接、研究任务与 stdio MCP。网页仍为静态快照；尚未部署亿级在线查询服务。

- [语义关系、Agent 接口与自演进规则](ONTOLOGY.md)
- [科研本体交互页](https://genesis-agents.github.io/insight-tree/tree.html#ontology)
- 公开 `registry.json` 中的 `ontology` 字段提供关系类型、证据锚定关系与知识缺口；本地只读查询和 stdio MCP 由 `scripts/core/ontology.py` 提供。新关系只走独立受保护 PR。


## 动态信源独立审核
遵循 [SOURCE_RADAR.md](SOURCE_RADAR.md)；实际打开原始来源、同域审查后，由来源发现 Agent 通过独立受保护 source-admission/ PR 纯追加信源与审计。每次 discovery 根据实际覆盖交错轮转，准入不计已访问。
