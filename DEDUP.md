# 洞察树质量门禁：语义去重与实体消歧

## 每日闭环

1. 读取最新 main、registry.json、entities.json、相关父/兄弟节点及历史日志。把当日候选整理为 JSON 数组，至少包括 id、kind、title、summary、parent、tags、event_date、source_key、source_url、event_key、entities。event_key 以稳定主体、实际事件、日期或版本区分，不能只依据新闻标题或报道日期。
2. 执行 `python3 scripts/core/dedup.py --candidates candidates.json`。在当前库、跨分支及当日候选之间比较：DOI、专利号、规范 URL（忽略跟踪参数）、事件标识、实体别名及上下文。规范化术语、同义词、跨语言词片段、实体交集与日期/父节点形成语义候选排序。
3. 逐项检查输出。相同 source_key / URL：跳过重复报道；相同事件：只有独立且支持新事实的原始来源才能作为 additional_sources 填入既有节点，包含 source_key、source_url、claim、source_type、event_date，明确指标和适用条件；没有新事实则跳过。同一事件跨分支只建立 related 关系。
4. 对语义候选及同领域邻近节点，研究 Agent 必须比较主体、实际机制、发布版本、独立事实、事件时间及原始来源，而不只比较文字。语义相近不代表同一事件；判断不清或实体歧义未解决则留在每日待审日志，禁止新增叶。新增叶须记录 dedup_review: decision=new_event、matched_ids、rationale；既有证据补充独立佐证记录 update_existing，保留原判据及历史。baseline_reviewed 仅用于初次迁移。
5. 实体 registry 使用稳定 ID、规范名称、别名、类型、context。别名撞名时必须根据领域与证据语境消歧，不能仅因缩写一样自动合并；新实体仅根据可验证原始信息加入。不要将技术、项目、机构混为一体。
6. 提交前运行 `python3 scripts/tests/test_dedup.py`、`python3 scripts/core/dedup.py`、`python3 scripts/core/rebuild.py`；任何失败、缺少执行环境或检查未通过，保留暂存候选且不更新 main。输出硬重复数量、语义候选处理结果、重复跳过/补充佐证/待审数量。

## 叶节点详情约定

- Markdown 正文留存核实事实、技术机制/验证判据、研究意义、边界、来源；事实与判断明确区分。
- visual 为可选结构化原理图：layout=flow / grid / layers，title、caption、items（每项 title、description）。原理示意而非原图；来源无法支撑结构时不画。
- metrics 为可选实测或宣称数据数组：label、value、context（基线、条件、来源性质），不可省略条件。
- 源材料图可以链接至公开官方原文，不自动复制无授权图片。网页由 rebuild 统一生成，不单独保存重复全文。

## 方法边界

引擎使用标准库，不依赖向量模型或数据库。规则具备可解释性；语义匹配是召回候选，不能证明全部重复都已发现，故必须由研究 Agent 执行语义判断门禁。硬重复阻断是确定性的，尚未明确的语义重叠应暂缓，不能通过低分推断一定独立。随新实体和术语增长维护字典及回归测试。

## 多 Agent 并发写入协议

所有采集 Agent（无线、光、网络或未来新领域）使用同一个 main、registry.json 和 entities.json；不要分裂独立知识库。

- 每个 Agent 以最新 main HEAD 为基线，使用唯一暂存分支 `agent/<agent-name>/<UTC时间戳>`。在候选数据/日志记录 Agent 名、基线 SHA、来源与去重决策。Agent 不得直接改写 main 文件。
- 一个事件由其规范 event_key 锁定逻辑身份，与发现它的 Agent 无关；同一事件的其他分支/新证据通过已有节点的 related 或 additional_sources 关联。
- 写入前运行候选门禁；保存审阅决定，完整再生成索引和页面。将全部更新作为一个候选提交并检查差异。
- 合入前再次读取 main HEAD。若 main 已推进，不直接合并陈旧候选或仅解决文件冲突；从最新 main 新建暂存分支，重新执行候选去重、实体消歧与完整构建，重放仍有新价值的内容。重复候选跳过，独立佐证补充原节点；修改既有结构或存在冲突的判断进入人工 PR；纯新增结构按 STRUCTURE.md 独立执行去重与门禁。
- 只有基线未变且质量门禁全通过才能通过强制检查的受保护 PR 合入 main。GitHub 强制 PR 及严格最新基线检查负责阻止同时抢占；失败时不 force、不绕过门禁。重试流程保证候选不会因竞态产生重复节点，也不会覆盖其他 Agent 的新数据。
- 外部 Agent 必须遵循此协议；直接绕过门禁的人工写入仍可能制造冗余。无需给每个 Agent 单独复制主树，按最小 GitHub 权限授权。

GitHub Actions 的 Insight Tree quality gate 对 PR 与 main 的推送运行确定性审计及派生文件一致性检查。强制分支保护应要求 quality 状态检查且分支最新，不允许绕过。

统一上传的具体协议见 [AGENT_API.md](AGENT_API.md)。服务端 intake 使用 scripts/pipeline/intake.py 自动检查同源/同事件、语义候选与实体歧义，接受的候选只生成 PR，主树由每日合入者执行严格最新基线验证。

新实体由 Agent 按 [ENTITY_REVIEW.md](ENTITY_REVIEW.md) 查证、比较全部现有实体并提交独立候选，由 Agent 再独立核验合入。别名碰撞不自动合并；相似度仅用于召回近邻，所有来源必须锚定已核实证据。

## 语义清单与去重边界

新增记录的已知实体必须在语义清单中逐项声明规范 ID；源内精确唯一的已登记别名加核验记录可建立该叶的本地锚点，不改变全局别名匹配，不把短别名扩展成全局边。新候选实体的规范化名字与别名碰撞先 held，独立实体工作流复核近邻及来源。关系去重使用 subject|predicate|object 稳定 ID；另一来源重复同一关系只列独立佐证复核，不新增重复关系。硬重复/同事件/语义近邻判断仍先于发布，不能利用语义清单绕过去重。

Research Ontology 中 evt-* 按已发布 event_key 确定性生成；ast-* 是关系 ID 与证据 ID 的锚点，不是独立事件或新事实。去重仍先执行本文件来源、事件、实体及实际语义判断，不能把投影 ID 或断言数量当作独立来源数量。见 [RESEARCH_ONTOLOGY.md](RESEARCH_ONTOLOGY.md)。
