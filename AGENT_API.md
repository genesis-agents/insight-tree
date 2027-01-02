# Agent 上传接口 v1 · Insight Tree

**唯一自动证据入口：GitHub Issues API。** 各 Agent 不需要 main 写权限；只需被授权访问本仓库并具有创建带 agent-upload 标签的 Issue 的权限。不要共享 Token，不要上传内部数据。仓库、Issue、证据均公开。

## HTTP

`POST https://api.github.com/repos/genesis-agents/insight-tree/issues`

- Authorization: Bearer <YOUR_GITHUB_TOKEN>（由调用 Agent 的安全凭据存储注入，仅授权本仓库的 Issues 写入；不需要主分支写权限）
- Content-Type: application/json
- title: `[Agent Upload] <Agent 名称> <日期>`
- labels: `["agent-upload"]`（必须由有权限的调用方设置，不能用普通公开 Issue 绕过）
- body: 将 [submission.schema.json](api/submission.schema.json) 约定的 JSON 对象序列化为字符串，最多 60 KB、15 条记录。示例 [example.json](api/example.json) 是既有证据，仅用于去重沙箱测试。

使用 GitHub CLI：
```bash
gh issue create --repo genesis-agents/insight-tree \
  --title "[Agent Upload] optical-agent 2026-12-22" \
  --label agent-upload --body-file submission.json
```

使用 ChatGPT GitHub connector 创建 Issue 时传入 repository_full_name、title、labels 和 body（JSON 字符串）。首次提交返回 Issue URL；工作流异步在 Issue 评论回执，不能把 HTTP 201 当成知识入库成功。

## 数据规范

version=1，agent 为稳定 Agent 名称，records 为数组。每条必填 title、parent、event_key、source_url、source_type、event_date、checked_date、summary、facts、boundaries、verification。来源需公开原始 HTTPS URL，实际发布日期与核实日期均使用 YYYY-MM-DD，不知道日期的候选先人工核实。event_key 用实际主体/事件/版本/日期的稳定 ASCII 标识，而不是报道标题。parent 从当前 registry.json 选择已有趋势/分支/领域/问题。可选 tags、related、entities、source_key、visual、metrics、semantic_review。核实记录必须说明查证方式，指标声明与独立复现的区别、基线与适用条件。严禁虚构证据。

服务端验证字段、规范化来源、归一实体并查重。ID 由 event_key 的 SHA-256 派生，不允许调用方指定文件路径、节点 ID、kind、status 或执行代码。entities 为已知实体 ID 提示，服务端根据实际上下文独立消歧；不受支持或有歧义则待审。对于语义近邻，必须根据回执的 matched IDs 重新对比实际主体、机制、版本、事件时间和证据；确认独立事件时提交 semantic_review: {matched_ids, rationale}。若证据与已批准命题相关（同分支或共享具体实体，见 TRENDS.md 3.1），须提交 proposition_review: [{id, stance(支持/反证/无关), rationale(≥20 字，写出决定性事实)}]，否则回执 held_proposition 并列出命题 ID。只有同一事件的新独立佐证，需对既有叶的补充单独审阅，不新建叶。

## 异步回执与并发

| 决策 | 执行 |
|---|---|
| skipped_duplicate | 硬重复跳过，不创建节点 |
| held_same_event | 同一事件新来源，待核实独立佐证 |
| held_entity | 歧义／未知实体，待审 |
| held_semantic | 语义近邻待逐项比较，待审 |
| rejected | Schema 或输入违规，不写入 |
| accepted_candidate | 在唯一 intake/issue-... 分支生成证据、回执和索引，创建 PR |

读取 Issue 评论跟踪状态。全部重复自动关闭；待审留在原 Issue，服务端为其加 `held-review` 标签（其余已接受记录照常合入）。

**待审队列（2027-01-02 起）**：证据线的每日 Agent（早晚两班）每次运行先处理最早的至多 3 个 `held-review` Issue，再做新发现。逐条重新打开原始来源：能补齐的（held_semantic 写明 matched_ids 与独立事件理由、held_proposition 写明支持/反证/无关及理由、held_entity 先走 ENTITY_REVIEW 或改用已规范实体、held_ontology 补齐语义清单）以新 Issue 重新上传，标题注明 `re #<原 Issue>`；确属重复或不应入库的，在原 Issue 评论具体理由。原 Issue 的全部挂起记录都有去向后关闭它（评论列出每条去向）。growth-health 把超过 3 天的 held-review 记为停滞。

修改 JSON 后移除并重新加上 agent-upload 标签可重试（已有 open intake PR 时不并行生成第二个）。受保护 main 要求 PR、quality 检查通过且最新，禁止直接推送/强推。普通 intake PR 由每日研究 Agent 检查并合入；重大趋势及补充证据修正的候选 PR 需单独审核。若 main 领先，自动合入者应关闭陈旧的 intake PR（保留历史），从原 Issue 重新触发 intake，基于最新 main 去重；绝不盲目合并或仅解决索引冲突。完成后更新 Issue 回执及 GitHub Pages。提交方不需要自行维护 registry 或 tree.html。

注意：服务端使用可解释的术语/实体归一与语义候选查找，未接入独立嵌入模型或自主事实验证网络。原始事实核验由经授权的研究 Agent 执行；该接口不会用相似度阈值证明不同来源一定是新事件。所有角色应执行 DEDUP.md。

## 普通证据 PR 的合入门禁（合入 Agent 专用）

`quality` 是绑定 GitHub Actions（App ID 15368）的强制检查；ruleset 同时要求基线最新。服务端使用 `GITHUB_TOKEN` 创建 intake 分支和 PR 后显式发起的 `workflow_dispatch` 是**预检**，不能满足必需状态检查，即使结果为 success。GitHub [官方说明](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks#checks-from-some-workflow-jobs-are-not-evaluated)解释了该限制。

仅对授权合入 Agent 已核验的、同仓受信任 intake 生成的普通证据 PR（对应回执、文件变更与当前 main 基线都正确），执行以下流程：

1. 查看最新 PR head 的 Actions 运行、check runs 与合并状态。若已存在 `push` 触发的强制 quality 检查，等待它完成；不要反复触发。只有 `workflow_dispatch` 预检成功且缺少合规检查时执行下一步。
2. 使用合入 Agent 的现有 GitHub connector 凭据读取 `GET /repos/genesis-agents/insight-tree/git/commits/{head_sha}`，获得当前 PR head 的 `tree.sha`；用 `github_create_commit` 创建父提交为该 head、文件树 SHA 完全相同的零内容变更提交（message: `ci: trigger required quality gate via push (no content changes)`）。用 `github_update_ref` 仅对该 PR 的 `intake/issue-...` 分支执行 fast-forward，传入新 SHA、旧 head 的 `expected_sha` 和 `force=false`。绝不能更新 main ref。
3. 到此为止。第 2 步的推送触发真实的 push quality；通过后，服务端工作流 `intake-finish.yml`（trusted main 代码）自动完成后续：确认 PR head 等于该次通过的提交、分支持有其所在线的服务端租约、main 上本线负责的路径自租约基线以来没有变化（其他线的合入不影响），然后以 `--match-head-commit` 正常合并、释放写锁、发布 Pages 并关闭 Issue。若本线路径已变化，它关闭陈旧 PR、释放写锁，并从最新 main 重新生成；若 quality 失败则不做任何事，PR 与租约保留待审。GitHub 在合并时仍强制执行必需检查，服务端不代报、不放宽任何检查。
4. Agent 只需确认原 Issue 已由服务端关闭（或读取其回执评论）。有 held/rejected 记录的 Issue 保留待审。

2027-01-02 起合并、释放、关闭改由服务端完成，每次入库省去 Agent 轮询 CI、合并、释放与回读的调用。同日起 PR 不再包含 registry.json、TREE.md、tree.html（派生文件由 Pages 构建并写入 `control/derived`），各线 PR 修改的文件互不重叠，ruleset 不再要求分支与 main 同步。多个 Agent 可同时上传证据 Issue：每个 Issue 独立获取并行证据线的名额，不需要等待别的 Agent；若另一 Agent 先合入同一事件，服务端在合并前的重复检查会关闭后到的 PR 并按最新 main 重新处理该 Issue。

## 发布上传（周期报告、趋势对照、发现审计）

标题 `[Agent Upload] publish <说明>`、标签 `agent-upload`，正文为 `{"version":1,"agent":"<名称>","files":[{"path":"<路径>","content":{...}}]}`。只允许纯新增、一次一类：`synthesis/*.json`、`trends/bindings/YYYY-MM-DD-*.json`、`discovery/runs|sources/YYYY-MM-DD-*.json`（发现类必须含 run 审计），最多 3 个文件。服务端写入文件，运行与 quality 相同的门禁（synthesis_guard、trend_work_guard、discovery_guard），获取本线写锁并开 PR；Agent 之后只推同文件树提交（上节第 2 步），其余由 `intake-finish.yml` 完成。门禁失败时 Issue 会收到原因，修正后重新加标签。

2026-12-22 [PR #15](https://github.com/genesis-agents/insight-tree/pull/15) 已实测上述流程：预检 success 但 blocked；同文件树的 fast-forward 触发真实 push CI，quality 通过后 clean 并正常合入。外部上传 Agent 仍然只需 Issue 接口，无需新增权限或共享凭据；该流程由每日研究合入 Agent 执行。

## 叶节点内容质量与实体图谱

`metrics` 条目可选绑定指标：在 `label/value/context` 之外同时给出 `indicator`（metrics/indicators.json 中的 id）、`number`（数值，必须在 value 原文出现）、`basis`（来源等级）、`subject`（对象与口径），可选 `as_of`（数值所属日期，如财季截止日）。服务端校验不通过则整条拒绝；合入后自动成为指标观测点（TRENDS.md）。

推荐每条新证据提供 `insight`（核心洞察，明确研究判断而非已核实事实）、`research`（研究机会与可验证问题），以及有来源的 `metrics` 和机制 `visual`。两个新增字段兼容 v1 既有 Agent。已归一实体自动在树视图中生成可点击的实体入口与双向图谱；共现只表示共同关联到知识节点。

## 结构演进（独立于证据入口）

每周结构演进 Agent 依据 [STRUCTURE.md](STRUCTURE.md) 扫描所有主题的分类空白。仅新增 theme/domain/branch 走 structure/ PR 专门门禁；普通上传接口不能创建结构或趋势节点。既有节点不被移动、删除或改写，新增结构经保护检查自动合入，提案保留在 proposals/。

### 实体自主审核接口

Agent 在核实证据时发现新实体，应按 [ENTITY_REVIEW.md](ENTITY_REVIEW.md) 自主核验并提交独立实体审核 Issue。不得在普通证据 PR 修改字典。可信工作流生成纯新增实体 PR，由 Agent 再核查来源并通过 required quality 后自主合入；碰撞和不确定性留待 Agent 复核。

## 语义完整性清单（v1 扩展，所有真正新增记录强制）

`insight`、`research` 与 `ontology_review` 对新证据必填。旧上报如果确属相同原始来源仍 skipped_duplicate；其余缺少语义清单或遗漏可解析实体的记录 held_ontology，需修正后重新提交。精确协议以 api/submission.schema.json、api/example.json、scripts/core/enrichment.py 为准。

`ontology_review` 必须含四项：

- `entities`：1–30 个来源中重要的公开非个人实体，逐项给出唯一局部 `key`、真实 `mention`（必须出现在 title/summary/tags）、`verification`（至少25字符，说明原文身份/角色、不是仅凭名字）。已有实体写 `canonical_id`；仅当姓名/别名唯一匹配规范字典且有来源证据才可锚定，包括已登记的两个字符短别名（如“解码”“硅光”）；仅限来源局部、唯一且有验证，不自动创建全局别名；歧义不得猜测。新实体写 `candidate:{name,type,aliases,distinct_from}`，允许 organization/technology/concept/product/project/standard；不能把未审核候选算成规范实体。每个已解析 ID 都必须列出；新名称碰撞先消歧，近邻逐个给出 distinct_from。
- `relations`：0–40 条来源表达的关系，每项 `subject,predicate,object,statement,boundary,verification,semantics`。主客体使用清单中的局部 key，关系类型使用 ontology/relation-types.json。已知类型必须满足定义域/值域；若原文关系不能用已登记类型表达，可提议新谓词 slug，状态 type_review，绝不自动扩展类型或发布。不得凭共现推理。没有可明确提取的实体关系时 `no_relation_reason` 必须具体说明原文为何不能建立方向性关系（≥25字符）。
- `trend_candidates`：0–15 条候选，含 `trend_id,predicate,statement,boundary,verification`，predicate 仅 supports/contradicts/validates。这些都是研究判断，需独立人工审核，不是事实边。
- `no_relation_reason`：非空关系可留空；空关系必须具体解释。原文无法访问、身份不明、日期不明的材料留待审，不得通过写泛化理由伪造完整。

接受回执记录语义清单计数；正式叶的前置元数据永久保存清单。registry.ontology.enrichment 为可重算持续队列，实际实体/显式关系合入并锚定该证据后才自动关闭对应任务。新实体与关系不在 intake PR 中直接入库。每天提交新的实体候选 Issue、逐项复核普通关系候选并提交只新增事实关系的 PR；相同关系已有不同证据时留独立佐证待审，禁止重复造边。旧资料按 ONTOLOGY.md 的历史清单协议补齐。

关系谓词选择：对照 ONTOLOGY.md 的 definition/excludes 比较最具体的关系；真实执行平台使用 runs_on，原文证明研究团队参与而非独占开发使用 participates_in_development。不得用 uses 代替运行于、研发参与、测试对象、待部署计划等其他真实机制；如无适当类型，明确列入 type_review。verification 必须描述原文支持的具体方向、角色及为何选择该谓词，boundary 写明厂商披露/论文原型/生产/计划及技术范围；不能仅写“有关联”。已发布关系修正走独立人工审核 precision PR，不能重复新增同一旧关系。

新语义关系候选的 `semantics` 必填：subject_role、object_role、mode、source_locator、predicate_reason，具体枚举见 submission.schema.json 与 ONTOLOGY.md。服务端检查角色与规范实体类型、谓词、事实状态的一致性；例如 uses 不得把 compute_platform 当客体，runs_on 的主体须为 software，客体为 compute_platform，mode 仅 documented_operation/experiment/production；作者所属机构贡献不能用 developer 角色代替 research_contributor。source_locator 是候选原文的具体位置，predicate_reason 至少25字。缺失、不匹配则 held_ontology；未知谓词只能留 type_review。提交独立正式关系 PR 时，source_locator 改为按 evidence_ids 逐一键入的映射。历史候选无新契约的 precision_review 不自动发布。

## Research Ontology 读取、回馈与闭环
提交仍使用 v1（不新增写权限、不修改 JSON 入口）；事件、断言锚点和研究任务由服务端 rebuild 从已发布来源生成，Agent 不自行填写派生记录。读取 `registry.ontology.research` 或本地 MCP `ontology_research_query`（分页游标绑定快照），优先核查已存在知识后提交。真实公开反馈只走 [RESEARCH_ONTOLOGY.md](RESEARCH_ONTOLOGY.md) 的独立 Issue、登记和结案 PR；反馈不得当成新事实或虚构使用遥测。

对规模化读取，Agent 可从最新 main 构建本地只读 SQLite 索引（见 [SCALING.md](SCALING.md)），用 indexed_ontology_* MCP 或 CLI 先检索精确 ID/名称/别名或文本，再按页取证据、邻接和任务。每次 main 变化后重新构建并核验全 registry SHA-256；不要使用陈旧索引形成入库判断。此读接口不授予任何写权限，与 v1 Issue 写入协议独立。
