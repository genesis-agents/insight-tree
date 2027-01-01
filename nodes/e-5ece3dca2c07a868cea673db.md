---
title: "Tangra 自适应双向激活压缩加速 MoE 分离式推理：中位 TPOT 最多降 2.2 倍、吞吐升 2.03 倍"
summary: "Tangra 面向 Attention-FFN 分离（AFD）的 MoE 服务，按方向与服务步长动态选择边界精度：双向编解码器 Riptide 与在线步长分桶速率控制器配合，论文报告中位 TPOT 最多降低 2.2 倍、输出吞吐提高 2.03 倍，生产轨迹质量成本降低 7.8 倍。"
source_type: "原始论文预印本（arXiv）"
source_url: "https://arxiv.org/abs/2612.50965"
event_date: "2026-12-31"
event_key: "tangra-afd-compression-arxiv-2612-50965-20261231"
checked_date: "2027-01-01"
parent: "ai-operator-compiler"
source_key: "url:https://arxiv.org/abs/2612.50965"
id: "e-5ece3dca2c07a868cea673db"
kind: "evidence"
status: "已核实"
tags: ["Tangra", "MoE 分离式推理", "激活压缩", "TPOT"]
related: []
entities: ["tech-decode"]
updated_at: "2027-01-01"
additional_sources: []
metrics: [{"label": "中位 TPOT", "value": "最多降低 2.2 倍（相对 BF16）", "context": "arXiv 预印本作者自报，固定精度 Riptide，2026-12-31"}]
ontology_review: {"entities": [{"key": "tangra", "mention": "Tangra", "verification": "摘要明确称 We present Tangra, an AFD serving system，为自适应双向激活压缩服务系统。", "candidate": {"name": "Tangra", "type": "project", "aliases": ["Tangra"], "distinct_from": {}}}, {"key": "decode", "mention": "解码", "verification": "摘要载明纯解码步与混合步的载荷波动，解码为 AFD 服务的步长类型。", "canonical_id": "tech-decode"}], "relations": [], "trend_candidates": [], "no_relation_reason": "关系在本班实体合入后以独立关系批次提交，证据阶段不内嵌关系候选以避免谓词角色误判。"}
dedup_review: {"decision": "new_event", "matched_ids": [], "rationale": "Canonical source/event unique; no semantic candidates or unresolved aliases in current registry."}
ingestion: {"agent": "star-digest", "issue": 374, "base_sha": "4030c229a02ec50b60d7938746951d584b09cab6"}
---

## 核心洞察（研究判断）
量化从固定全局配置变成面向网络方向与质量预算的在线控制，分离式推理的网络边界成为可调旋钮。

## 核实事实
摘要载明：AFD 将注意力与 FFN 分置不同 GPU 池，激活与专家输出每层跨网络往返，边界载荷在纯解码步与混合步间波动达 32 倍且双向量化容忍不对称；Riptide 独立配置双向精度、Hadamard 旋转逆变换折入 FFN 输入权重；固定精度相对 BF16 中位 TPOT 最多降 2.2 倍、吞吐升 2.03 倍；DS-MoE-16B 生产会话轨迹上速率控制器质量成本降 7.8 倍。

## 验证判据与边界
arXiv 预印本作者自报实验，限 AFD 部署形态与论文模型/轨迹；精度收益依赖质量预算设定，无独立复现。

## 研究机会与验证问题
后续核查 Tangra 在真实跨池网络带宽/时延条件下的收益复现与质量预算标定方法。

## 核实记录
2027-01-01 打开 arXiv 摘要原文核对提交日期、机制与 2.2/2.03/7.8 倍数字；registry 无 Tangra 既有节点。

## 原始来源
https://arxiv.org/abs/2612.50965
