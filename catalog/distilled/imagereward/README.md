# ImageReward 可追溯评测关系

本批从正式归档中的 **769 个图片引用（766 份独立文件内容）**及固定版本的原始评分表，整理出 **947 条严格偏好关系、116 条平票关系**；**6 次相同视觉输入的比较**单独保留为排除项。全部来自官方 **test** 划分，仅供保留测试边界的评测使用，训练关系数为 **0**。

`preferences.jsonl` 保留比较双方、原名次、源表零基行号及官方划分；`ties.jsonl` 不制造胜者；`excluded-self-comparisons.jsonl` 记录重复图像的原始比较。`images.jsonl` 保留完整原始标注字段与既有归档关联，历史待上传图片没有进入本批可用集合。

`contexts.jsonl` 记录 247 个源提示词组，其中 16 组图片完整、231 组仍为部分图片。原名次可有间断：52 个源组的最大名次超过现有组内图片数，仍按发布者定义的相对顺序保留，没有重新编号。947 条关系共享原始排名判断，不能计作同等数量的新独立人工投票。

数据版本固定为 `zai-org/ImageRewardDB@c493721e19e296eb615420036f2a2eed08412bb4`。三份小型 Parquet 共 55,247 行，经既有待上传索引记录的 SHA 再核验；这不代表历史原表包已完成 GitHub 归档。[清单](manifest.json)明确保留原表待上传状态。

[排名方向证据](../../../intake/discovery/20261026-imagereward-rank-evidence.json)固定到发布者代码提交与原行：较小名次对应更优图片。数据许可由数据卡明确声明为 Apache-2.0，[随附许可](SOURCE_LICENSE.txt)保留完整条文；代码许可没有被用作数据许可的替代证据。图片仍保留 DiffusionDB 的来源关系。

[独立核验](../../distillation-audits/imagereward-validation-20261026.json)从原表重新计算并比较了完整的偏好、平票和排除集合，核对全部图片引用。没有新增原图、推进游标或训练模型。

在已有四份经哈希核对的元数据及许可文本缓存时，可离线重建：

```sh
.venv/bin/python scripts/distill_imagereward.py --metadata-cache /path/to/verified-imagereward-metadata
```
