# Genesis Research Ontology · 自演进科研本体 v1

Insight Tree 保留原有节点、证据、实体和趋势审核。科研本体新增**有方向、有类型、有来源、可追溯的语义关系**，不是把实体共现转换为事实。已发布的知识以真实 main 为准。

## 数据与关系

- `nodes/*.md`：研究节点与证据；`entities.json`：规范实体。
- `ontology/relation-types.json`：关系的定义、允许的主客体类型和判断类别。源明确描述 (`source_documented`) 不代表独立性能验证；`research_judgment` 是可检验的研究判断，绝不改变趋势状态。
- `ontology/relations/*.json`：独立关系批次，每条关系作为可审计知识；`registry.json.ontology` 是生成的公开索引，包含 source anchors、关系定义与知识缺口。旧 parent、related、实体引用和共现全部保留，不能混同为语义关系。
- 同一主语、关系、宾语只建立一个 ID：`r-` + SHA-256(subject + "|" + predicate + "|" + object) 的前 24 个十六进制字符。事实限定在 statement/boundary，不允许将不同时期或版本的反例抹去；已有关系修订或新增佐证用独立 Agent 审核 PR，不重复造 ID。
- 每个关系必须引用至少一个当前 main 的已核实证据；实体端点必须由每个锚点的 resolved_entities 实际解析。source URL、event date 从锚点派生；未知事件日为 null，禁止把核实日当事件日。共现只是必要的机械检查，不是语义核验。Agent 必须独立打开原始 HTTPS 资料，确认关系方向、机制、版本、明确措辞、来源边界。
- supports、contradicts、validates 是研究判断；证据 subject 必须为锚点。validates 仅用于证据实测与明确判据比较，不能把厂商宣称、单条证据或归纳判断等同于确认整个趋势。enables 也仅作为研究判断。重大趋势命题及关系矛盾保留审核。

## 自主关系发现与独立 PR

每日在完成证据及实体队列之后，从已合入的新旧证据、知识缺口独立发现关系。先读取本文件、当前 SHA、registry、entities、已有关系批次、开放 PR 和 Issue。只处理原始来源可明确支持的独立关系，不能推测供应、合作、因果；不存在明确关系则不增长。

每次至多 15 条，只从实时 main 创建 `ontology/relations-YYYY-MM-DD-<slug>` 分支，新增一个 `ontology/relations/YYYY-MM-DD-<slug>.json`：

```json
{"version":1,"agent":"daily-relation-review","base_sha":"<real main SHA>","records":[{"id":"<deterministic relation ID>","subject":"<software canonical ID>","predicate":"runs_on","object":"<compute platform canonical ID>","evidence_ids":["<verified evidence ID>"],"checked_date":"YYYY-MM-DD","statement":"<限定事实>","boundary":"<版本、实验或声明边界>","verification":"<独立查证原始来源的具体依据>","claim_level":"source_documented","semantics":{"subject_role":"software","object_role":"compute_platform","mode":"experiment","source_locator":{"<verified evidence ID>":"<真实章节、页码、图或表>"},"predicate_reason":"<为何确为实际运行平台而非其他采用关系的证据说明>"}}]}
```

仅新增此 JSON 和更新派生 `registry.json`、`tree.html`。执行全套 quality 回归（见 GROWTH.md）与 `python3 scripts/core/rebuild.py`。已有 quality 在关系分支执行纯增量、实际最新基线及稳定 ID、类型、证据锚点检查；不修改规则/workflow、不改已有文件。打开受保护 PR；审核 Agent 独立逐项验证事实、PR diff、当前 main 与 base_sha，核实 push 触发的 required quality completed/success、mergeable_state=clean 并携带 expected_head_sha 合入。仅 source_documented 关系可由授权 Agent 纯增量自动合入；research_judgment、矛盾关系、既有定义或事实修改、关系类型新增或变更全部独立提案独立 Agent 审核。禁止使用 intake CI 空提交修复流程于此类分支；正常 push 未触发或基线陈旧则停止，保留/重做候选。不能运行重建/测试则不得发布。原有证据与实体仍通过统一 Agent Upload Issue。

## 读取、反馈与健康度

统一公开读取接口：`registry.json`（GitHub Pages 静态 JSON 或仓库 raw/main 文件），含定向关系与来源；Agent 每次获取实时 main 的版本。可在本仓库本地运行：

```bash
python3 scripts/core/ontology.py --search "NIXL" --limit 10
python3 scripts/core/ontology.py --get tech-nixl
python3 scripts/core/ontology.py --gaps
python3 scripts/core/ontology.py --mcp
```

本地只读 stdio MCP 提供 ontology_search、ontology_get、ontology_gaps，使用启动时的本地 registry 快照；更新 main 后重启。可在支持 stdio MCP 的客户端配置 command=python3、args=[本仓库绝对路径/scripts/core/ontology.py, "--mcp"]。不暴露远程网络服务或写凭据，不假定已自动安装客户端连接。提交普通证据仍使用 AGENT_API.md，不允许 MCP 直接写 main。

Agent 在实际使用时遇到知识缺口、冲突、过时定义，创建未加 agent-upload 标签的 `[Ontology Feedback] <简明问题>` Issue，body 为公开可核验问题及 JSON：version=1, agent, kind (gap/conflict/stale/useful), query, referenced_ids, rationale, source_urls（如有）、checked_date。不得上传私有对话、身份、凭据、内容无关的遥测。先查已有反馈 Issue，重复反馈在原 Issue 中追加独立证据，避免刷量。反馈不是验证事实，更不自动修改知识。

每日 Agent 检查未解决的反馈、ontology.gaps 中缺少实体引用的证据，优先补足；周期归纳 Agent 报告关系覆盖、趋势缺少显式支持、缺口处理结果和下一次核实问题。无数据不凑数；未经实际 Agent 调用不统计使用量。结构 Agent 每周比较关系类型能否表达反复出现的真实问题，只有至少两个独立实际例子才提出关系类型候选，明确定义、反例、类型约束、与旧关系差异和迁移/兼容方案，单独 PR 独立 Agent 审阅，禁止自动改既有语义。UI 的科研本体页展示真实关系及缺口。

## v1.1：证据溯源、检索排序与研究反馈队列

在原有只读接口之上：
- `python3 scripts/core/ontology.py --trace tech-nixl --depth 2`（MCP `ontology_trace`）：从实体、证据、关系或趋势 ID 追踪最多三跳实际有向关系，返回原始边、source anchors 及单独的导航证据候选。允许沿逆向探索但保留实际方向；不建立传递关系或因果推断。
- `python3 scripts/core/ontology.py --review-queue`（MCP `ontology_review_queue`）：对缺少已发布 supports/validates 的趋势，按真实直接 parent/related 关联的独立事件数优先级排列。没有直接链接者仍是研究缺口；有导航链接不代表这些证据支撑命题，更不是确认趋势。核实后，研究判断仍走独立 Agent 审核。
- 检索依次按名称/别名精确匹配、名称相关性、来源支撑类别、明确事件日期、稳定 ID 排序，返回可解释 ranking/retrieval 字段；未知日期不以核实日期替代。来源类别仅是相关结果排序信号，不是真实性或权威性的定量分数，更不把厂商声明当独立实验证据。
- `registry.json.ontology.health` 展示已核实证据/实体有多少锚定显式关系、尚缺显式支持且可审阅的趋势、缺少直接证据链接的待研究趋势；`review_queue` 公开可重建。UI 提供关系溯源与缺口待审队列。每日 Agent 从队列优先补齐缺口、使用实际反馈 Issue，周期 Agent 汇总健康指标与候选状态；不伪造使用遥测。
- 所有 UI 统一从已合入的 `registry.ontology` 派生：顶部语义关系统计、证据/趋势/实体详情与双向溯源、全局图谱绿色有向语义边及单独开关、每日增长按关系批次核实日/Agent 过滤、趋势审核区分导航证据与显式支撑、Agent 接入展示 MCP；周期报告保留旧快照，实时本体统计明确单列。关系批次元数据只从已提交的批次 JSON 派生，不把核实日解释为事件发生日。

## 增量语料语义审查与历史补全

来源逐段审阅 → 语义清单（AGENT_API.md） → deterministic intake → 证据叶（含候选和回执）→ 新实体独立复核 → 关系独立复核 → 重新生成 registry/UI。每个语料的候选状态由最新已合入规范实体与显式关系动态计算：legacy_unreviewed（历史无清单）、pending（尚有任务）、closed（清单内任务已结案或原文无关系并有明确理由）。closed 不代表语义召回 100% 或真理。关系候选状态 entity_pending、ready、precision_review、type_review、existing_relation_review、manual_review；只有 source_documented 且端点真实锚定、独立读源验证、未发表相同三元组的 ready 候选可走普通关系保护 PR。日期使用复核日期；来源事件时间从证据读取。研究命题候选始终独立 Agent 审核。

历史补全格式：新建 `ontology/reviews/<batch>.json`（branch `ontology/review-...`），JSON 为 `{version:1,agent,base_sha,checked_date,records:[{node_id,source_url,ontology_review}]}`。每批 1–15 个既有已核实、尚未有清单的证据，source_url 必须等于原始 HTTPS 信源；由 Agent 重新读原文、逐项核验后，仅新增此文件并重新生成 registry.json/tree.html。质量检查要求最新 main、纯新增、同一节点不得重复审查；不改原叶，不自动增加实体或断言关系，不自动合并新谓词/研究判断。后续修改清单或既有关系需另立候选独立 Agent 审核。

来源公开可核验性、事件边界、实体类型、谓词方向及独立来源阅读为 Agent 实质责任；代码只验证可判定的约束。候选数、待审数和正式覆盖必须单列。不存在可核验关系并非错误，不能为了覆盖率编造。

## 查询与规模
本体 UI 以名称/别名/ID 检索、类型过滤、固定页长、局部关系和按需待审详情作为入口，而非全量对象下拉框。遵循 SCALING.md 的查询契约与迁移检查点；目前为静态快照，不宣称亿级在线服务。

## 关系精度与可追溯修订（独立 Agent 审核）
三元组的谓词必须表达原文真实的行为，不能依靠 statement 事后弥补含混关系。优先选择最具体、可查询且有证据的谓词。新增 `runs_on`（运行于）区分软件与硬件执行平台；至少由 AMD TLX/MI350、llm-d/TPU v7 两个独立原始技术资料支持。新增 `participates_in_development`（参与研发）区分团队参与贡献与独占开发，原始 AMD 文章、Handoff 和 StarInfer 论文是独立例子。既有 `uses` 仅用于确切的采用行为，不作兼容性、计算平台、研究主体身份或实验对象的通用代词。关系核实必须回答“为什么这个谓词最准确”、什么限定场景成立、什么没有证明；仅说明主客体共同出现不合格。每次新增语料及历史复核均执行；没有合适类型则 type_review，不得回退到 uses 凑数。标准研究、测试角色、生产/试验/计划仍须在断言和边界显式区分。

纠正既有谓词的独立 Agent 审核通道：`ontology/precision-...`，新增 `ontology/revisions/<batch>.json`，格式为 `{version:1,agent,base_sha,checked_date,records:[{previous_id,reason,replacement}]}`。旧关系批次保持不可变，replacement 是完整规范关系，新的稳定 ID、同一主客体与同一证据锚点、相同 claim_level，必须有独立来源复核。禁止把此通道用于变更端点、改变研究判断、删除证据；此类变化需另案说明。build 验证每次替换的目标仍有效、校验替代关系、拒绝重复修订循环和 ID 碰撞；registry.ontology.superseded 保留原始关系、原因和替代 ID，查询旧 ID 跳转至实际当前关系，旧 ID 不能再次作为正式关系发布。历史语义清单依照同一证据的现行修订关系结案。关系更正不是新增增长，原始记录日从修订链继承。仅 PR 合入并通过 required quality 后生效；该分支必须独立 Agent 批准，不可使用普通增量自动合入路径。

关系图谱显示节点实际类型、规范简称、明确的有向谓词。选中边时才展示限定断言和原始来源，不默认用证据详情替代图谱。不得把一句话中不同主体的行为混同为传递因果。

## 强制关系语义契约（新记录门禁）
关系类型字典增加 `definition/excludes/subject_roles/object_roles/modes`，机器校验规范实体类型、来源局部角色和事实状态三层约束。新语料的每个 relation 候选以及新正式关系必须提供 `semantics` 五字段：
- subject_role、object_role：原文中实际执行的角色，不是猜测的全局实体类型。允许 organization、developer、research_contributor、software、compute_platform、hardware、technical_mechanism、information_state、standard、product、research_artifact、evaluation_target、evidence、claim。
- mode：development、research_prototype、documented_operation、experiment、production、publication、standardization、planned、patent、research_judgment；来源没有证实实际执行，不得写 experiment/production。planned 不可用源明确运行的 runs_on 等谓词冒充实际发生。
- source_locator：候选为实际来源章节、页码、图、表、段落（8–350 字符）；正式关系为 {evidence_id: locator}，与每一个 evidence_ids 精确相等，必须独立核对每个源。
- predicate_reason：至少 25 字，说明谓词为何与角色、事实状态匹配，为什么不能用混淆的泛化谓词。
示例：软件 runs_on 计算平台只能是已描述运行、实验或生产；uses 不允许把 compute_platform/evaluation_target 当作 object_role；develops 要求直接开发者 developer，作者所属研究团队的贡献用 research_contributor / participates_in_development。类型或角色不符合时拒绝；新类型未批准可作为 type_review 候选，不会成为已发布关系。普通关系 quality 强制语义契约；历史清单无语义字段仅保留原审计，未发布的候选进入 precision_review，需重新读源补齐。

**历史精审闭环：** registry.ontology.precision_queue 列出尚无结构化契约的每一条正式历史关系，图谱以虚线区分；不是新增候选，也不表示已确认精准。若原谓词、主体、客体、事实、边界和锚点确实准确，独立 Agent 可通过 `ontology/confirm-...` 分支新增 `ontology/confirmations/<batch>.json`（每批最多15条），格式 `{version:1,agent,base_sha,checked_date,records:[{relation_id,semantics,verification}]}`，只加确认记录与派生索引。仅限 source_documented、当前 main 中有效且 legacy_unreviewed 的关系；不改旧断言、不新增正式关系、不计增长。quality 校验最新 base、纯新增、合法角色和事实状态、每个 evidence_id 的 locator、独立复核说明，无重复确认。若谓词或事实不准确，严禁以确认来关闭任务，另立 precision 待独立 Agent 审核。Agent 阅源时必须逐项比对角色、原文定位、事实状态与谓词判据；源不可读或证据不明确继续保留待审。审核者的声明和代码检查都不是独立事实的证明，不能承诺 100% 无误。

## Research Ontology v1
[RESEARCH_ONTOLOGY.md](RESEARCH_ONTOLOGY.md) 规定事件、证据断言锚点、优先任务、反馈与结案的统一读写边界。每次 rebuild 从已审验数据投影，保留原关系 ID 与历史修订；有效期未知保持 null。新结构化关系仍严格执行上文角色/模式、原文定位与谓词契约；新的本体层不自动产生或确认事实。Agent 以快照分页接口消费知识，使用后经独立 Issue/PR 回馈；原有关系保护和所有独立 Agent 审核要求保持不变。
