# 可追溯的审美训练资料

本目录是已归档资料的关系索引和知识样本，未训练模型。逐文件数量、SHA-256 和输入指纹见 [manifest.json](manifest.json)。本轮不新增原始图片或推进采集游标。

- `taste/preferences.jsonl`：21,570 条由原排名导出的严格偏好，保留评委、评价语境、会话及原表行号。它们来自 3,595 个有效排名会话，不能计作同等数量的独立人工投票。
- `taste/contexts.jsonl`、`assets.jsonl`、`evaluators.jsonl`：通过 ID 关联提示词、原图归档位置和评委；`panels.jsonl` 保留意见分歧，不用多数票覆盖个人偏好。
- `taste/quarantine.jsonl`：10 组、80 行歧义排名，涉及源提示词 613 的场景碰撞；不推断配对，也不把重复名次当平票。真实平票单独写入 `ties.jsonl`，本快照为 0 条。
- `taste/hallucinations.jsonl`：原样保留 3,200 条标注。实际取值为 0/1/2，含 336 条 Major=2，与数据卡的二值说明有差异；20 条空资产引用和表观重复票保留，未补值或删票。
- `design-knowledge.jsonl`：1,148 条 LICA 知识样本，关联成图／视频、布局、设计意图及发布者说明；没有证据将这些说明认作逐项人工评论。
- `aesthetic-patterns.jsonl`、`evaluation-criteria.jsonl`：9 个原文主题索引和 9 个评价语境；摘录包含来源与字符位置，主题不代表普遍审美定律。

所有样本暂不分配训练／测试集。下游拆分应同时约束源提示词和规范化图像分组，避免相同素材或相关偏好跨集合泄漏。媒体使用来源各自的许可；TASTE 许可副本见 `taste/LICENSE.source.txt`，LICA 保留 CC-BY-4.0 归属信息。

[TASTE 语义与固定版本证据](../distillation-audits/taste-semantics-20261026.json)记录版本 `731a7f588d433214c6d864d2e9f47978d91aed6b`，小型元数据全部与既有归档 SHA 匹配。

在云端已有经验证的 7 份 TASTE 表、README、LICENSE 缓存时运行：

```sh
.venv/bin/python scripts/prepare_distillation.py --offline --metadata-cache /path/to/verified-taste-metadata --output /path/to/new-build
```

先在新目录构建并校验，再提升成果。`--offline` 在缓存缺失或损坏时停止，不恢复大包。相同输入再次运行会验证既有输出哈希并返回 `unchanged`。
