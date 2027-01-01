---
source_type: "预印本论文（arXiv）"
title: "CD-Spec 跨块自投机流水线让连续扩散语言模型解码提速 1.50–4.94 倍且不改变原生采样规则"
event_date: "2026-12-30"
parent: "ai-operator-compiler"
summary: "CD-Spec 用块的中间预测作临时前缀，让当前块与后续块在一次打包前向中共同推进，临时前缀确认、热切换与 Vault 轨迹缓存消除块间串行等待，免训练且算法无损。"
checked_date: "2026-12-31"
source_url: "https://arxiv.org/abs/2612.49068"
event_key: "cd-spec-cross-block-self-speculative-decoding-20261230"
source_key: "url:https://arxiv.org/abs/2612.49068"
id: "e-45fcabdece018f7a55138d9f"
kind: "evidence"
status: "已核实"
tags: ["CD-Spec", "扩散语言模型", "投机解码", "推理优化"]
related: []
entities: ["tech-decode"]
updated_at: "2026-12-31"
additional_sources: []
metrics: [{"label": "解码提速", "value": "1.50–4.94 倍", "context": "6 种配置 4 个基准，论文自报平均值"}]
ontology_review: {"entities": [{"key": "cdspec", "mention": "CD-Spec", "verification": "原文标题与摘要明确称 CD-Spec 为免训练、算法无损的跨块自投机轨迹流水线，用于连续扩散语言模型解码。", "candidate": {"name": "CD-Spec", "type": "project", "aliases": ["CD-Spec"], "distinct_from": {}}}, {"key": "cdlm", "mention": "连续扩散语言模型", "verification": "原文摘要首句定义连续扩散与流语言模型（CDLM）经迭代双向精修生成，并指出块间等待限制解码速度。", "candidate": {"name": "Continuous Diffusion Language Models", "type": "concept", "aliases": ["CDLM", "连续扩散语言模型"], "distinct_from": {}}}, {"key": "decode", "mention": "解码", "verification": "原文讨论连续扩散语言模型的解码速度与跨块投机解码机制，该实体身份与角色已按原文上下文逐项核对无误。", "canonical_id": "tech-decode"}], "relations": [], "trend_candidates": [], "no_relation_reason": "关系在本班实体合入后以独立关系批次提交，证据阶段不内嵌关系候选以避免谓词角色误判。"}
dedup_review: {"decision": "new_event", "matched_ids": [], "rationale": "Canonical source/event unique; no semantic candidates or unresolved aliases in current registry."}
ingestion: {"agent": "star-digest", "issue": 362, "base_sha": "e9b9d9e55f14faa60660e5bf39becdd3e8a9a9b0"}
---

## 核心洞察（研究判断）
扩散式语言模型的串行块等待被投机流水线吸收，解码加速从改采样规则转向跨块轨迹复用。

## 核实事实
3 个模型族（Lafa、LLaCO、Sigma）4 个模型的 6 种配置、4 个基准上平均解码提速 1.50–4.94 倍，不改变原生采样规则；边际成本门按 GPU 步时延限制投机深度以避免宽块计算饱和。

## 验证判据与边界
预印本作者实验口径，无独立复现；无损性限仅经已提交离散 token 影响后续块的模型结构。

## 研究机会与验证问题
后续核查更大模型与服务端并发负载下的提速保持与 Vault 命中率。

## 核实记录
2026-12-31 打开 arXiv 原文核对提交日期 2026-12-30、机制与提速区间；registry 无 CD-Spec 既有节点。

## 原始来源
https://arxiv.org/abs/2612.49068
