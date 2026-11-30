# 设计资料目录

资料范围覆盖平面、字体、配色、品牌、插画、界面、摄影、三维、建筑、动效、艺术史与审美偏好。先按用途选类别，再按数据集入口核对来源和许可。[图片预览](../previews/)

## 按用途查找

| 要找的资料 | 入口 |
| --- | --- |
| 成图、版式与设计意图 | [平面设计分类](graphic-design/) · [LICA 逐设计记录](derived/lica-designs.jsonl) · [Crello 与 OpenCOLE 关联](derived/crello-designs.jsonl) |
| 页面、海报与幻灯片标注 | [界面设计分类](interface-design/) · [UICrit](distilled/uicrit/) · [科学海报布局](distilled/scipostlayout/) · [SlideAudit 来源索引](distilled/slideaudit-source-index/) |
| 字体、排版与网页规范 | [字体家族](typography/font-families/) · [Google Fonts 知识资料](distilled/google-fonts-knowledge/) · [CSS Fonts](distilled/w3c-css-fonts4/) · [CSS Grid](distilled/w3c-css-grid1/) · [CSS Text](distilled/w3c-css-text3/) |
| 配色、对比度与颜色规范 | [配色分类](color-design/) · [Radix 色阶与对比度](distilled/radix-colors/README.md) · [CSS Color](distilled/w3c-css-color4/) |
| 评分、偏好与设计评论 | [审美分类](aesthetics/) · [TASTE 偏好关系](distilled/README.md) · [PAMELA 个人评分](distilled/pamela/README.md) · [Rapidata 投票标注](distilled/rapidata/README.md) |
| 插画、角色和图标 | [插画分类](illustration/) · [Fluent 图标结构](distilled/fluent-icons/manifest.json) · [表情风格资料](distilled/emoji-styles/README.md) |
| 可用于设计参考的藏品、三维材质和照明 | [艺术与设计参考](art-design-reference/) · [Cleveland 藏品](distilled/cleveland/README.md) · [生产素材](production-assets/) · [Poly Haven](distilled/polyhaven/README.md) |

## 设计关联与训练资料

- LICA 按设计关联了 1,148 套成图或视频、布局和注释，覆盖 19 个用途分类。记录保留设计意图、字体、颜色、位置和元素数量。来源中的说明出自上游发布者。[关联统计](derived/lica-summary.json)
- Crello 关联了 494 套成图、布局参数和 OpenCOLE 记录，其中 493 套带有意图及描述。布局来自原文件，OpenCOLE 的意图和描述为模型生成，缺失字段保留为空。[关联与缺失统计](derived/crello-summary.json)
- PAMELA 保留 69,904 条个人评分，覆盖 199 位评分者和 5,077 张图，并沿用官方训练、验证和测试划分。偏好、知识和评测样本各自带有来源说明、输入指纹及使用条件。[PAMELA 说明](distilled/pamela/README.md) · [派生样本清单](distilled/manifest.json)
- 按共享素材、源提示词和模板关系整理出 619 组。下游可把同一组的记录分到同一个集合。分组尚待分配训练或测试标签。[划分分组](distilled/split-groups/manifest.json)

## 按归档状态查找

- **正式入库**。按来源查看记录数、素材类型和收录状态。原始文件的存放位置以各包清单为准。[入库统计](collection-status.md) · [资料包清单](packages/)
- **云端待归档**。查 2026-10-26 的暂存批次、待上传的包及其校验结果。[待归档资料](pending/README.md) · [批次核验](pending/summary.json)
- **待核查来源**。查新来源筛选、许可和访问条件。[新增来源计划](../intake/discovery/README.md) · [完整来源清单](../intake/sources.json)

按分类索引的 `assets` 找原始文件。使用前查记录中的 `license` 与上游条款。归档和还原流程见操作说明。[资料还原与采集接续](../docs/collection.md)
