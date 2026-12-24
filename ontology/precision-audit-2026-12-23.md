# 关系谓词精度复核 · 2026-12-23

以 main 960d59773ace2fa7c86d53f5bb8c0078fe20fad2 的 40 条已发布关系为基线。逐项检查现有关系的 statement/boundary/verification；其中 9 条由本轮独立重新读取原始来源确认需要更精确的谓词。下述修正须人工审核。不是所有 40 条均在本轮独立重新查源。

| 旧关系 | 更正 | 原始来源 |
|---|---|---|
| AMD uses TLX | participates_in_development | [AMD 官方技术文章](https://www.amd.com/en/developer/resources/technical-articles/2026/tlx-on-amd-instinct-gpus.html)，Motivation、Conclusion、Acknowledgements |
| TLX uses MI350 | runs_on | 同上，Getting Started、测试配置 |
| llm-d uses TPU | runs_on | [llm-d 原始技术文章](https://llm-d.ai/blog/scaling-256k-tpu-tiered-kv-cache-on-llm-d)，Multi-tier offloading、Compute |
| 两家 Handoff 作者机构 develops Handoff | participates_in_development | [原始论文](https://arxiv.org/html/2612.34363v2)，作者机构、摘要 |
| 四家 StarInfer 作者机构 develops StarInfer | participates_in_development | [原始论文](https://arxiv.org/html/2612.35240v1)，作者机构、摘要 |

原文还明确 AMD MI350 级 GPU 上的部分 Meta 生产模型使用 TLX。Meta 尚未在规范实体字典登记；必须通过独立实体发现审核后再提限定关系，不凭原文中的共现直接图示公司间合作，不构造未命名的模型 ID。

## 剩余优先复核（不改变既有关系）

- vLLM uses Amazon Ergo：原始 vLLM 文章说明稀疏内核以 Ergo 架构为优化和实验对象；需要区分“测试/优化对象”与“工具采用”。新谓词至少要求两个独立例子。
- 3GPP develops RAN：Ericsson 原始文章描述 6G RAN 标准研究进度，不能暗示 3GPP 制造 RAN 或已发布标准；需要规范化标准研究的谓词与精确版本对象。
- Prefill uses KV Cache：需区分状态生成、存储和消费；不能把专利实施例推断为所有 prefill 均如此。
- CPO uses Silicon Photonics、NVIDIA uses CPO/Silicon Photonics：需精确到原文所述产品或演示设计而非全称泛化；若必须新增产品实体，先走字典审核。
- Nokia/Airtel FDD Massive MIMO、Telefónica SEPP：注意产品方案与通用技术不同、PoC 不等于生产部署、母子机构不同。
- Hyperlume uses microLED、SoftBank uses AI-RAN：技术载体应尽量锚定明确产品或系统，避免把特定方案的技术关系泛化到公司。待核实和消歧。

其余关系也逐条安排源级复核，不因三元组结构或 quality 成功声称事实正确。
