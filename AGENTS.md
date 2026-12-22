# Insight Tree agent instructions

任务：持续增量构建可审计的研究知识树。任何操作前读取 GROWTH.md、TREE.md、registry.json 和当前 Git 状态。

- nodes/ 的 Markdown 是知识源，前置 YAML 使用 JSON 兼容值。
- 新证据可直接提交；重大趋势命题与结构变化只允许形成候选 PR，未经人工批准不得合并。
- 每日只处理新出现或之前漏检的公开可验证信息，优先北美无线、光、网络通信；不制造虚假增长。
- 仅在本仓库操作；不写入其他仓库，不改可见性、不添加权限、不处理秘密。
- 使用从当前 main 创建的唯一暂存分支，完成验证后仅快进 main；不强制推送、不覆盖人工改动、不删除已存在节点。重大修正通过独立候选 PR 处理。
- 提交前验证 ID、父子层级、关联与来源唯一性，更新派生 TREE.md、registry.json 和 tree.html，记录 daily/YYYY-MM-DD.md。优先运行 scripts/rebuild.py。
