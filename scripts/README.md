# scripts

| 目录 | 内容 |
|---|---|
| `core/` | 知识构建与索引：去重（dedup）、重建（rebuild）、本体（ontology / indexed_ontology）、补全队列（enrichment）、研究任务（research）、趋势引擎（trend_engine） |
| `guards/` | 各写入通道的门禁：发现、信源、结构、周期报告、趋势 |
| `pipeline/` | 入库与采集流程：Issue 入库（intake / entity_review 及其 workflow）、每日信源采集（source_daily）、调度状态（scheduler_state）、全局写锁（write_lease） |
| `templates/` | 生成页面的模板与发布历史数据 |
| `tests/` | 全部测试 |

根目录下同名的 `*.py` / `*.sh` 只是转发文件，保证旧命令（例如 `python3 scripts/write_lease.py acquire ...`）在过渡期继续可用；新代码和文档请直接使用子目录路径。
