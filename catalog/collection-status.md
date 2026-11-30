# 正式入库统计

采集发布时自动生成。统计时间为北京时间 2026-10-25 20:10:35。

[设计资料目录](README.md) · [校验报告](verification.json) · [待归档资料](pending/README.md)

## 实际入库

| 指标 | 数量 |
| --- | ---: |
| 来源记录 | 36,845 |
| 去重后的文件 | 46,503 |
| 去重后的位图文件 | 20,071 |
| 矢量文件 | 12,704 |
| 视频文件 | 137 |
| 三维／字体等原生文件 | 651 |
| 已合并的重复引用 | 1,067 |
| 实际资料体积 | 6453.98 MiB |

成图、布局、标注和变体可以引用同一个设计。找逐设计关联时，从资料目录进入对应数据集。

[资料包清单](packages/) · [机器可读统计](summary.json)

## 分类与进度

| 分类 | 来源 | 状态 | 位图 | 矢量／原生 | 记录 |
| --- | --- | --- | ---: | ---: | ---: |
| graphic-design/layered-layouts | [LICA 分层设计与审美说明](graphic-design/layered-layouts/lica.jsonl) | complete | 1,011 | 0 | 3,446 |
| aesthetics/designer-preferences | [TASTE 职业设计师审美偏好](aesthetics/designer-preferences/taste.jsonl) | complete | 644 | 0 | 651 |
| illustration/hand-drawn | [Open Doodles 手绘插画](illustration/hand-drawn/open-doodles.jsonl) | complete | 0 | 33 | 33 |
| illustration/characters | [Open Peeps 人物插画](illustration/characters/open-peeps.jsonl) | complete | 0 | 109 | 109 |
| color-design/interface-palettes | [Radix 明暗配色系统](color-design/interface-palettes/radix-colors.jsonl) | complete | 0 | 0 | 7 |
| graphic-design/layout-templates | [Crello 排版与设计结构](graphic-design/layout-templates/crello.jsonl) | in_progress | 5,317 | 0 | 494 |
| production-assets/models-materials-hdri | [Poly Haven 三维材质与照明](production-assets/models-materials-hdri/polyhaven.jsonl) | complete | 2,387 | 0 | 2,387 |
| typography/font-families | [Google Fonts 字体与设计者资料](typography/font-families/google-fonts.jsonl) | in_progress | 0 | 651 | 1,742 |
| interface-design/icons | [Fluent 界面图标设计](interface-design/icons/fluent-icons.jsonl) | complete | 0 | 5,047 | 7,936 |
| illustration/editorial-icons | [OpenMoji 编辑插画图标](illustration/editorial-icons/openmoji.jsonl) | complete | 0 | 4,370 | 4,568 |
| illustration/emoji-character-style | [Fluent 彩色与三维角色风格](illustration/emoji-character-style/fluent-emoji.jsonl) | complete | 3,144 | 3,145 | 7,887 |
| aesthetics/personalized-ratings | [PAMELA 个人审美评分](aesthetics/personalized-ratings/pamela.jsonl) | complete | 5,077 | 0 | 5,083 |
| aesthetics/human-critique | [AesMMIT 人类审美评论](aesthetics/human-critique/aesmmit.jsonl) | in_progress | 1,385 | 0 | 1,388 |
| aesthetics/text-image-preferences | [ImageReward 人类图文偏好](aesthetics/text-image-preferences/imagereward.jsonl) | in_progress | 766 | 0 | 770 |
| aesthetics/curated-generated-style | [Lunara 筛选风格图与描述](aesthetics/curated-generated-style/lunara.jsonl) | in_progress | 1 | 0 | 1 |
| aesthetics/style-variation-studies | [Lunara 风格变化关系](aesthetics/style-variation-studies/lunara-variations.jsonl) | in_progress | 169 | 0 | 169 |
| art-design-reference/open-museum | [Cleveland 公版艺术与装饰设计](art-design-reference/open-museum/cleveland.jsonl) | in_progress | 170 | 0 | 170 |
| graphic-design/intent-annotations | [OpenCOLE 设计意图与描述](graphic-design/intent-annotations/opencole.jsonl) | complete | 0 | 0 | 4 |
| graphic-design/chinese-commercial-posters | PKU 中文商业海报 | application_required | 0 | 0 | 0 |
| graphic-design/chinese-ecommerce | CGL 中文电商海报 | license_review | 0 | 0 | 0 |
| aesthetics/photographic-composition | CADB 摄影构图标注 | license_review | 0 | 0 | 0 |
| aesthetics/localized-feedback | RichHF 问题区域与人类反馈 | license_review | 0 | 0 | 0 |
| aesthetics/text-image-preferences | Pick-a-Pic 图像偏好 | access_pending | 0 | 0 | 0 |
| aesthetics/art-personalization | LAPIS 艺术品个人审美 | reference_only | 0 | 0 | 0 |
| editorial-design/magazines | Magazine 杂志版式 | license_review | 0 | 0 | 0 |

`complete` 表示该来源选定范围已收齐。`in_progress` 表示已收录一部分并保留采集游标。

[来源及访问条件](../intake/sources.json) · [资料还原与采集接续](../docs/collection.md)
