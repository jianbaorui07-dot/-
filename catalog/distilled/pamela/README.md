# PAMELA 个人审美评分样本

已将既有归档标注整理为 **69,904 条原始个人评分目标**，覆盖 **199 位评分者和 5,077 张生成图片**。这些是原始评分的可追溯整理，不是新增投票，也没有训练模型。逐文件哈希与来源见 [manifest.json](manifest.json)。

| 官方来源划分 | 样本数 | 用途 |
|---|---:|---|
| train | 50,222 | 训练目标 |
| val_seen | 6,551 | 已知用户、新图片的验证 |
| val_unseen | 926 | 新用户的验证 |
| test_seen | 9,735 | 已知用户、新图片的测试 |
| test_unseen | 2,470 | 新用户的测试 |

`ratings-*.jsonl` 保留评分者的源内匿名 ID、图片 ID、连续 `original_score`、原始 `quality_label`、官方划分和原表的零基行号。没有重标分数、平均个人意见或把验证／测试目标放进训练集。同一图片的不同评分分别保留。

`images.jsonl` 关联原归档素材、图像类别、风格及其他可用元数据；3,100 张写实图片的空风格标签保持为空。`participants.jsonl` 仅保留匿名评分者 ID 与各划分的评分计数，人口属性继续通过原始表追溯，没有复制为本轮预测输入。

发布者说明艺术类提示词来自 LAPIS。依照原资料库对 LAPIS 的参考用途边界，1,977 张艺术类图片的提示词没有复制进训练输入；`prompt_reference` 保留原字段和内容哈希，可经对应评分记录定位原文。个人评分和源图片关联保留。其他图像的提示词遵循 PAMELA 发布者声明的来源许可。

原始数据固定于 `pamela-dataset/pamela@14ebd68d2a2c34367d41020b62ee60b7504725fb`；五份评分文件与 README 均匹配既有归档 SHA-256。[许可声明](SOURCE_LICENSE.txt)保留标注 CC-BY-4.0 及生成图片所附的上游模型输出条件。

[独立核验](../../distillation-audits/pamela-validation-20261026.json)逐条比较了全部 69,904 条目标、分数、原行引用、素材关联及官方划分，确认新用户没有进入训练用户集合，seen 验证／测试图片也没有与训练图片共享规范化像素。

在授权云工作区以经哈希核对的六份元数据重建：

```sh
.venv/bin/python scripts/distill_pamela.py --metadata-cache /path/to/verified-pamela-metadata
```

脚本只读取缓存，不请求网络或下载图片；同一输入返回 `unchanged`，输入变化须使用新的 `--output` 目录。数据的有效范围仍是发布者的人群与生成图像场景，评分不代表普遍审美标准。
