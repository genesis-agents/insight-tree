---
id: "ai-infrastructure"
parent: "root"
kind: "theme"
title: "AI 算力基础设施"
status: "结构"
tags: ["AI infrastructure", "Accelerator", "HBM", "Data center"]
related: ["n-fabric", "n-kvdn", "o-cpo", "e-n-kv-llmd-tpu-20261222"]
source_key: ""
source_url: ""
source_type: ""
event_date: ""
checked_date: "2026-12-22"
updated_at: "2026-12-22"
summary: "围绕 AI 训练与推理的有效算力供给，研究加速器与存储体系、机架及数据中心电力、冷却与部署约束；与通信技术形成并列而互相关联的研究主题。"
entities: []
---

# AI 算力基础设施

## 节点定义 / 研究内容

围绕 AI 训练与推理的有效算力供给，研究加速器与存储体系、机架及数据中心电力、冷却与部署约束；与通信技术形成并列而互相关联的研究主题。

## 结构演进判断（分类依据，非已证实趋势）

既有根节点只有通信技术。通信的 AI 集群网络与互联（n-fabric）关注链路与协议，KVDN（n-kvdn）关注推理状态的跨位置共享；光器件集成（o-device）关注光电器件。这些不能完整容纳加速器内部算存设计及物理算力设施。11月 TPU 系统设计和本周 HBM 封装、模块化设施的独立原始披露支持新增两个不同三级领域。

## 研究范围与边界

不重复新建 Scale-up/Scale-out、CPO、跨数据中心互联、跨节点 KV 分发等通信分支；算力网络侧按 related 跨域关联。此主题是长期研究范围而非对产业演进速度的定论。

## 可验证研究问题

- 计算、片上存储、封装与供电冷却如何共同限制可用吞吐、能效及运维能力？
- 在同等工作负载、精度与故障约束下，如何量化有效算力和物理设施匹配程度？

## 结构原始证据（来源直接支持的事实）

- [Micron Technology · 2026-12-17](https://investors.micron.com/news/press-release/2026/Micron-to-Invest-25-Billion-in-Marcy-New-York-for-its-First-U-S--Advanced-Packaging-Site-for-High-Bandwidth-Memory/default.aspx)：Micron 宣布拟在纽约 Marcy 投资 250 亿美元建设先进封装基地用于未来 HBM，目标 2031 年开始生产；另计划 2028 年建立试验线。属于投资与建设计划，不是已量产证据。
- [Google Cloud · 2026-11-09](https://cloud.google.com/blog/topics/ai-infrastructure/tpu-8tx-and-tpu-8i-max)：Google 宣布 TPU 8i Max 将两颗 TPU 8i 芯片集成于单个封装，称相对 TPU 8i 算力、SRAM 容量和 HBM 带宽分别翻倍。为厂商系统设计与规格披露，不是所有应用的实测加速倍数。
- [Digi Power X · 2026-12-18](https://www.digipowerx.com/press-releases/digi-power-x-announces-1716-million-five-year-ai-compute-contract-with-a-leading-ai-compute-platform-idakc787hjwbm6zdxg549ypj)：公司宣布签订五年推理算力合同，拟采用 ARMS VR 工厂预制液冷模块、现有电力场址和 Vera Rubin NVL72，IT 负载 1.6 MW，目标 2027 年 6 月开始服务；并非已经投产。
- [Meta Engineering · 2026-10-19](https://engineering.fb.com/2026/10/19/data-center-engineering/inside-prometheus-meta-gigawatt-scale-supercluster/)：Meta 工程博客描述 Prometheus 高功率 GPU 集群使用模块化风助液冷与设施级液冷，结合机架备电、电容托盘、设施储能及功率上限控制；属于运营方工程披露，不代表所有场址的通用效率。

## 父节点

- [洞察树 Insight Tree](root.md)

## 关联节点

- [AI 集群网络与互联](n-fabric.md)
- [KVDN 与推理状态网络](n-kvdn.md)
- [CPO / 光 I/O](o-cpo.md)
- [llm-d 在 TPU 上引入三层 KV 缓存](e-n-kv-llmd-tpu-20261222.md)
