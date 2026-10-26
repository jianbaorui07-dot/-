# Lunara 原图与变化关系

从正式目录中的 **1 条 Lunara 图文记录、169 条变化记录**恢复了原始标注。使用固定版本 Parquet 的文件头尾和非图片列，累计读取 **60,054 字节**；未读取任何 `image.bytes` 列载荷，也没有整文件下载或完整 Parquet SHA 验证。170 份重建 `record.json` 均与原归档字节数及 SHA 完全一致。

- `generated-reference-samples.jsonl` 保留 1 条生成图／提示词参考。生成来源与“提示词经人工润色”均标为发布者声明，不认作独立人工审美投票。
- `variation-records.jsonl` 原样保留 169 条原图→变化图关系、提示词、变化类别列表及浮点 `variation_set`，关联 339 个逻辑图像引用、170 份不同图片内容。
- 17 条原图与变化图完全相同，是保留的基线，未放入变化目标候选；其余 152 条为非相同输入候选，见 `change-candidates.jsonl`。关系方向不代表“更好／更差”或 chosen/rejected 偏好。
- `contexts.jsonl` 有 17 个可用语境。只描述已归档子集，不声称覆盖完整发布者变化组；文件／像素键约束后续拆分。保留官方 train、表文件及源行号，全部候选暂未分配下游训练划分。

[完整清单](manifest.json)、[元数据恢复收据](metadata-recovery-receipt.json)和[独立核验](../../distillation-audits/lunara-validation-20261026.json)可核对来源与哈希。独立核验从 Parquet 页偏移重新检查，确认所有 HTTP 范围均不与图片字节列载荷重叠，并逐条核对元数据、归档引用、基线和分组。127 项本地测试通过，复跑为 `unchanged`。

两份发布者数据卡均声明 Apache-2.0，保留[主数据卡](lunara-SOURCE_README.md)、[变化数据卡](lunara-variations-SOURCE_README.md)及[许可全文](SOURCE_LICENSE.txt)。发布者的预期变化类别没有在本轮进行图像内容核验；提示词、代码示例和文档命令均按数据保存，不执行。

在元数据目录已备好清单指定的原卡后，先恢复，再完全使用已验证缓存构建：

```sh
.venv/bin/python scripts/recover_lunara_metadata.py --cache /path/to/lunara-metadata/verified-records
.venv/bin/python scripts/distill_lunara.py --metadata-cache /path/to/lunara-metadata
```

原始图片计数、待上传队列及采集游标保持原状态；未训练模型或重读图片像素。
