# Crello／OpenCOLE 布局评测样本

已从正式归档关联中整理 **494 个布局样本、5,118 个布局元素及组件素材引用**，供“生成说明 → 源布局结构”的评测使用。意图与说明来自 OpenCOLE 的模型生成标注；布局参数来自既有 Crello 源文件提取记录，没有把说明视作人类审美评论。

本批 Crello 底层布局全部属于官方 **test** 划分，而同一设计在 OpenCOLE 中分别标为 train 401、validation 38、test 55。每条记录都保留两个来源的划分；任何一方属于验证／测试都会阻止训练准入，因此本批 494 条均为 `held_out_evaluation`，`eligible_for_training=false`。

`layout-samples.jsonl` 关联意图、画布、组件素材、原布局元素、成图、源参数和注释文件。原坐标、超出画布的范围、字体与颜色参数均照原提取结果保存，没有裁剪或重写。494 条空审美评论字段及一条缺失／空说明原样保留，没有补写评语。Crello 以原 Parquet 文件和零基行号追溯，OpenCOLE 以原注释文件哈希及 design ID 追溯。

源版本、输入／输出哈希及数量见 [manifest.json](manifest.json)。[注释版本证据](../../../intake/discovery/20261026-opencole-archived-version.json)核对了 OpenCOLE 固定版本的三份 Parquet 发布哈希与既有归档相同，数据卡也匹配旧 SHA 并明确声明 Apache-2.0。[布局许可](LAYOUT_LICENSE.txt)和[注释许可](ANNOTATION_LICENSE.txt)分别保留。

[独立核验报告](../../distillation-audits/crello-validation-20261026.json)核对全部样本、元素、组件引用及两套划分。本次复核的是既有提取索引与归档引用，没有重新下载原 Parquet、恢复布局包或逐张查看图片。独立设计及原文件数量均未增加，也没有训练模型。

可直接使用仓库中的索引离线重建：

```sh
.venv/bin/python scripts/distill_crello.py
```
