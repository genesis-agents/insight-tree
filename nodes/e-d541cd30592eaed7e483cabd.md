---
title: "Intel 公布 GPU D270 推理实测：单卡 160GiB LPDDR5X、350W，Qwen4-35B-A3B 聚合输出超 2,000 token/s"
source_type: "厂商官方技术新闻稿"
summary: "Intel 2026-12-23 官方页公布预生产 GPU D270 的软件就绪与推理实测：单卡 160GiB LPDDR5X、PCIe Gen5 x16、350W 功耗上限，vLLM 与 SGLang 双栈支持；MXFP4 量化 Qwen4-35B-A3B 在 8K 输入、1K 输出下，高吞吐场景聚合输出超过 2,000 token/s，交互场景接近 1,000 token/s 且平均每输出 token 时间低于 8 毫秒。"
source_url: "https://www.intel.com/content/www/us/en/newsroom/news/artificial-intelligence/gpu-d270-frontier-ai-models.html"
event_date: "2026-12-23"
checked_date: "2026-12-23"
event_key: "intel-gpu-d270-qwen4-inference-20261223"
parent: "ai-compute-memory"
source_key: "url:https://intel.com/content/www/us/en/newsroom/news/artificial-intelligence/gpu-d270-frontier-ai-models.html"
id: "e-d541cd30592eaed7e483cabd"
kind: "evidence"
status: "已核实"
tags: ["Intel GPU D270", "推理加速器", "LPDDR5X", "MXFP4"]
related: ["ai-operator-compiler"]
entities: ["project-ec8207a3dde607f7"]
updated_at: "2026-12-23"
additional_sources: []
metrics: [{"label": "高吞吐场景聚合输出", "value": "超过 2,000 token/s", "context": "单卡预生产 D270，Qwen4-35B-A3B MXFP4，8K 输入 1K 输出，多 token 预测开启，Intel 自测"}, {"label": "64 并发 vLLM 输出", "value": "2,119.5 token/s", "context": "同上条件，平均首 token 时间 2,137 毫秒，Intel 自测"}, {"label": "单卡显存与功耗上限", "value": "160GiB LPDDR5X，350W", "context": "预生产卡规格，PCIe Gen5 x16，原文脚注"}]
ontology_review: {"entities": [{"candidate": {"aliases": ["Intel Corporation", "英特尔"], "distinct_from": {"org-240389f4b730bad4": "AMD 与 Intel 为两家不同的半导体厂商，原文发布方为 Intel。", "org-nvidia": "NVIDIA 与 Intel 为两家不同的加速器厂商，原文硬件为 Intel GPU D270。"}, "name": "Intel", "type": "organization"}, "key": "intel", "mention": "Intel", "verification": "原文为 Intel 官方新闻页，发布机构与硬件厂商均为 Intel，身份明确且字典中尚无该机构。"}, {"candidate": {"aliases": ["GPU D270", "D270"], "distinct_from": {"product-b44b0fdeea656059": "AMD Instinct MI350 为 AMD 的加速器产品，D270 为 Intel 的预生产推理 GPU，厂商与产品均不同。", "product-cafe6b4e424e7347": "Amazon Ergo 为 Amazon 的产品，D270 为 Intel 的 GPU 硬件，两者无关。"}, "name": "Intel GPU D270", "type": "product"}, "key": "d270", "mention": "Intel GPU D270", "verification": "原文标题与脚注明确 Intel GPU D270 为预生产单卡硬件，给出显存、接口与功耗规格。"}, {"canonical_id": "project-ec8207a3dde607f7", "key": "vllm", "mention": "vLLM", "verification": "原文脚注列出 vLLM 容器版本与 Intel XPU 支持分支，即已登记的开源推理项目 vLLM。"}, {"candidate": {"aliases": ["SGLang inference framework"], "distinct_from": {"project-ec8207a3dde607f7": "SGLang 与 vLLM 为两个不同的开源推理框架，原文分别给出两者的容器与分支。", "project-llm-d": "llm-d 为 Kubernetes 原生推理编排项目，SGLang 为单机推理服务框架，层级不同。"}, "name": "SGLang", "type": "project"}, "key": "sglang", "mention": "SGLang", "verification": "原文称 SGLang 与 vLLM 双栈同步支持，并列出 SGLang 容器版本与 Intel XPU 分支。"}, {"candidate": {"aliases": ["Qwen4 35B A3B"], "distinct_from": {}, "name": "Qwen4-35B-A3B", "type": "product"}, "key": "qwen4", "mention": "Qwen4-35B-A3B", "verification": "原文以 Qwen4-35B-A3B 为实测模型，MXFP4 量化、8K 输入 1K 输出，模型身份与测试角色明确。"}], "no_relation_reason": "", "relations": [{"boundary": "预生产硬件，上市时间与价格未披露。", "object": "d270", "predicate": "develops", "statement": "Intel 开发预生产 GPU D270 并公布其软件就绪状态与推理实测。", "subject": "intel", "verification": "原文为 Intel 官方页，标题与脚注均以 Intel GPU D270 为主体。", "semantics": {"subject_role": "developer", "object_role": "hardware", "mode": "development", "source_locator": "标题与 GPU 脚注", "predicate_reason": "原文为 Intel 官方页公布自家预生产 GPU D270 的规格与实测，研发主体与硬件客体明确，故用 develops。"}}, {"subject": "vllm", "predicate": "runs_on", "object": "d270", "statement": "vLLM（Intel XPU 支持版）在单卡 D270 上运行 Qwen4-35B-A3B 实测。", "boundary": "仅限原文预生产硬件与测试版本。", "verification": "原文脚注列出 vLLM 容器与 XPU 分支，64 并发结果标注为 vLLM 单卡运行。", "semantics": {"subject_role": "software", "object_role": "compute_platform", "mode": "experiment", "source_locator": "GPU SW stack 脚注 vLLM 行", "predicate_reason": "原文证明推理软件实际运行于 D270 计算平台完成实测，属于软件运行于硬件平台的精确关系，故用 runs_on 而非 uses。"}}, {"subject": "sglang", "predicate": "runs_on", "object": "d270", "statement": "SGLang（Intel XPU 支持版）在单卡 D270 上运行同一模型实测。", "boundary": "仅限原文预生产硬件与测试版本。", "verification": "原文脚注列出 SGLang 容器与 XPU 分支，框架栏并列 SGLang 与 vLLM 双栈。", "semantics": {"subject_role": "software", "object_role": "compute_platform", "mode": "experiment", "source_locator": "GPU SW stack 脚注 SGLang 行", "predicate_reason": "原文证明 SGLang 实际运行于 D270 计算平台完成实测，属于软件运行于硬件平台的精确关系，故用 runs_on 而非 uses。"}}], "trend_candidates": []}
dedup_review: {"decision": "new_event", "matched_ids": [], "rationale": "既有节点为 AMD TLX 算子扩展至 MI350 与 vLLM 为 Amazon Ergo 引入激活稀疏内核；本条为 Intel 预生产 GPU D270 的硬件规格与单卡推理实测，主体、硬件与事件均不同，为独立事件。"}
ingestion: {"agent": "star-digest", "issue": 59, "base_sha": "3f40798e3b3fbc540d8ed6a1fa3b6282061d6e05"}
---

## 核心洞察（研究判断）
研究判断：大容量 LPDDR5X 加低功耗 PCIe 形态把长上下文与并发推理的显存门槛下移，软件双栈就绪度成为新加速器进入推理市场的先行标尺。

## 核实事实
原文脚注给出完整测试条件：单卡 TP1（4 卡安装用 1 卡），Xeon 6741P 主机，AIPerf 中性文本数据集，并发 1/8/16/32/64，前缀缓存开启，MXFP4 KV 缓存，多 token 预测投机解码开启；吞吐为聚合输出吞吐，64 并发 vLLM 结果 2,119.5 token/s、平均首 token 时间 2,137 毫秒。Intel 2026-12-12 测试，页面 2026-12-23 发布。原文同时列出在该 GPU 上使能的一批新模型与双框架演示。

## 验证判据与边界
预生产硬件的早期工程测量，Intel 自测未经独立复现；数字依赖 MXFP4 量化与投机解码接受率，原文明示性能随使用与配置变化；上市时间、价格与多卡扩展未披露。北美主体 Intel 官方发布。

## 研究机会与验证问题
可验证问题：量产版 D270 在相同模型与精度下，单卡吞吐、功耗与投机解码接受率能否复现预生产数字，多卡扩展效率如何？

## 核实记录
2026-12-23 打开 Intel 官方页核对发布日期、硬件规格、测试条件脚注与吞吐数字，并与树中既有加速器节点比对为独立事件。

## 原始来源
https://www.intel.com/content/www/us/en/newsroom/news/artificial-intelligence/gpu-d270-frontier-ai-models.html
