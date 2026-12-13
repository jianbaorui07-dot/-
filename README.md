# 审美与设计资料库 | Design & Aesthetic Corpus

**设计参考 · 人类审美偏好 · 结构化训练资料**

> **PRIVATE · 数据与研究资产**  
> 已验收资料、云端暂存资料、蒸馏样本及待授权来源采用独立统计口径。本页的进度来自已记录的 2026 年 10 月快照，不代表实时采集状态或已完成模型训练。

## 快速导航

| 目标 | 入口 |
| --- | --- |
| 浏览设计与预览 | [图片预览](previews/) · [统计与分类](catalog/summary.json) |
| 查找蒸馏成果 | [偏好与设计知识](catalog/distilled/README.md) · [PAMELA](catalog/distilled/pamela/README.md) |
| 查找素材与归档 | [资料分支](https://github.com/jianbaorui07-dot/-/tree/corpus-data) · [Release](https://github.com/jianbaorui07-dot/-/releases/tag/design-corpus-v1) |
| 核验数据 | [校验报告](catalog/verification.json) · [来源清单](intake/sources.json) |
| 恢复采集工作 | [待上传清单](catalog/pending/README.md) · [恢复与阻塞](catalog/continuation.json) |

## 数据成果与进度快照

**配音 Skill** · [中文真人感配音导演](skills/natural-speech-director/SKILL.md)，包含中文情绪演绎、同稿盲听和语料索引。 [云端交接与试音入口](skills/natural-speech-director/references/cloud-handoff.md)。

**PAMELA 蒸馏：已整理 [69,904 条个人评分样本](catalog/distilled/pamela/README.md)，覆盖 199 位评分者、5,077 张图；50,222 条官方训练目标与 19,682 条验证／测试目标分开保留。** 原始连续分数、空值和来源引用保持可追溯，没有新增原始图片计数或训练模型。

**2026-10-26 蒸馏增量：已整理 21,570 条可追溯偏好关系、1,148 条设计知识样本和 9 个原文主题索引，隔离 80 行歧义排名。** [成果与使用说明](catalog/distilled/README.md) · [输入、数量与校验值](catalog/distilled/manifest.json)。这是训练资料整理，尚未训练模型；本轮未增加原始文件计数。

[后续迭代：619 个训练／测试划分分组](catalog/distilled/split-groups/manifest.json)保留共享素材、源提示词与模板关系，供下游避免跨集合泄漏；尚未分配训练／测试标签。

**2026-10-26 本轮完成：新增 44,998 个去重文件、20,489 条记录，约 8.54 GB，分为 44 个云端暂存包；逐文件校验通过。GitHub 已验收资料仍为 50 包、46,503 个去重文件。**

[本轮进度与准确阻塞](catalog/progress-20261026.json) · [待上传分类清单](catalog/pending/README.md) · [校验统计](catalog/pending/summary.json)。新增分类索引已同步，原文件仍在云端；8 GiB 暂存预算已接近，下载停止，等待同库 Releases 上传身份审阅与恢复。

实际资料在独立 Codex 云环境采集、分类和去重后导入本仓库。存量原始文件分包位于同库 corpus-data 资料分支及 Releases；各包位置以分类索引和 catalog/packages 为准。后续原文件已选择同库 Releases，上传认证状态见修复计划。分类目录保留来源与许可，previews 提供实际图片预览。

**范围：平面、字体、配色、品牌、插画、界面、摄影、三维、建筑、动效、艺术史及人的审美偏好。来源清单或论文规模不作为已入库数量；来源状态不作为后台进程正在执行的证据。**

## 实际入库

| 指标 | 数量 |
|---|---:|
| 去重后的文件 | 46,503 |
| 去重后的位图文件 | 20,071 |
| 矢量文件 | 12,704 |
| 视频文件 | 137 |
| 三维／字体等原生文件 | 651 |
| 已合并的重复引用 | 1,067 |
| 实际资料体积 | 6453.98 MiB |

[实际资料包](https://github.com/jianbaorui07-dot/-/tree/corpus-data) · [图片预览](previews/) · [原有 Release](https://github.com/jianbaorui07-dot/-/releases/tag/design-corpus-v1) · [机器可读统计](catalog/summary.json) · [完整来源与待取得资料](intake/sources.json)

文件数不等于独立设计项目数；不同来源的图像、布局、标注与变体保持关联。模板样本、生产素材、技术质量数据和精选审美案例分别标明用途。

## 分类与进度

| 分类 | 来源 | 状态 | 位图 | 矢量／原生 | 记录 |
|---|---|---|---:|---:|---:|
| graphic-design/layered-layouts | [LICA 分层设计与审美说明](catalog/graphic-design/layered-layouts/lica.jsonl) | complete | 1011 | 0 | 3446 |
| aesthetics/designer-preferences | [TASTE 职业设计师审美偏好](catalog/aesthetics/designer-preferences/taste.jsonl) | complete | 644 | 0 | 651 |
| illustration/hand-drawn | [Open Doodles 手绘插画](catalog/illustration/hand-drawn/open-doodles.jsonl) | complete | 0 | 33 | 33 |
| illustration/characters | [Open Peeps 人物插画](catalog/illustration/characters/open-peeps.jsonl) | complete | 0 | 109 | 109 |
| color-design/interface-palettes | [Radix 明暗配色系统](catalog/color-design/interface-palettes/radix-colors.jsonl) | complete | 0 | 0 | 7 |
| graphic-design/layout-templates | [Crello 排版与设计结构](catalog/graphic-design/layout-templates/crello.jsonl) | in_progress | 5317 | 0 | 494 |
| production-assets/models-materials-hdri | [Poly Haven 三维材质与照明](catalog/production-assets/models-materials-hdri/polyhaven.jsonl) | complete | 2387 | 0 | 2387 |
| typography/font-families | [Google Fonts 字体与设计者资料](catalog/typography/font-families/google-fonts.jsonl) | in_progress | 0 | 651 | 1742 |
| interface-design/icons | [Fluent 界面图标设计](catalog/interface-design/icons/fluent-icons.jsonl) | complete | 0 | 5047 | 7936 |
| illustration/editorial-icons | [OpenMoji 编辑插画图标](catalog/illustration/editorial-icons/openmoji.jsonl) | complete | 0 | 4370 | 4568 |
| illustration/emoji-character-style | [Fluent 彩色与三维角色风格](catalog/illustration/emoji-character-style/fluent-emoji.jsonl) | complete | 3144 | 3145 | 7887 |
| aesthetics/personalized-ratings | [PAMELA 个人审美评分](catalog/aesthetics/personalized-ratings/pamela.jsonl) | complete | 5077 | 0 | 5083 |
| aesthetics/human-critique | [AesMMIT 人类审美评论](catalog/aesthetics/human-critique/aesmmit.jsonl) | in_progress | 1385 | 0 | 1388 |
| aesthetics/text-image-preferences | [ImageReward 人类图文偏好](catalog/aesthetics/text-image-preferences/imagereward.jsonl) | in_progress | 766 | 0 | 770 |
| aesthetics/curated-generated-style | [Lunara 筛选风格图与描述](catalog/aesthetics/curated-generated-style/lunara.jsonl) | in_progress | 1 | 0 | 1 |
| aesthetics/style-variation-studies | [Lunara 风格变化关系](catalog/aesthetics/style-variation-studies/lunara-variations.jsonl) | in_progress | 169 | 0 | 169 |
| art-design-reference/open-museum | [Cleveland 公版艺术与装饰设计](catalog/art-design-reference/open-museum/cleveland.jsonl) | in_progress | 170 | 0 | 170 |
| graphic-design/intent-annotations | [OpenCOLE 设计意图与描述](catalog/graphic-design/intent-annotations/opencole.jsonl) | complete | 0 | 0 | 4 |
| graphic-design/chinese-commercial-posters | PKU 中文商业海报 | application_required | 0 | 0 | 0 |
| graphic-design/chinese-ecommerce | CGL 中文电商海报 | license_review | 0 | 0 | 0 |
| aesthetics/photographic-composition | CADB 摄影构图标注 | license_review | 0 | 0 | 0 |
| aesthetics/localized-feedback | RichHF 问题区域与人类反馈 | license_review | 0 | 0 | 0 |
| aesthetics/text-image-preferences | Pick-a-Pic 图像偏好 | access_pending | 0 | 0 | 0 |
| aesthetics/art-personalization | LAPIS 艺术品个人审美 | reference_only | 0 | 0 | 0 |
| editorial-design/magazines | Magazine 杂志版式 | license_review | 0 | 0 | 0 |

## 使用与还原

1. 从分类 JSONL 找到目标记录及 assets。
2. 用 `.venv/bin/python scripts/restore_archive.py ARCHIVE.tar` 还原对应 archive，再按 member 路径取出实际文件；source_path 保留原来源的文件关系。还原脚本会核对每个分块和整包的 SHA-256。
3. metadata 和原始标注保留设计意图、字体、坐标、作者或评分信息，实际包含字段以各来源为准。
4. 查看来源自己的许可。仓库内容保留上游不同许可，未用一个统一许可证覆盖所有作品。

## 去重方式

按文件内容与解码后的规范化像素合并完全重复，所有引用指向同一份实际文件。保留感知哈希供相似设计聚类；不同题材、配色、语义或设计语言不会仅因缩略图相似而被删除。

## 远端接续

采集使用本任务的独立 Codex 云环境 `/workspace/-`，新增资料在独立暂存队列保留，目前没有采集进程，不关联其他服务器，不占用用户本机。state 中的游标和 SQLite 保存已上传资料的进度。

正式上传需先完成云环境上传身份配置审阅和真实小包的上传／读回 SHA-256 验证。release_upload_enabled=false 时，采集命令会在读取新资料前停止。

```sh
python -m venv .venv
.venv/bin/pip install -r requirements.txt
COLLECTION_STORAGE=releases COLLECTION_SOURCES=all .venv/bin/python scripts/collect.py --minutes 30 --source-minutes 3
```

GitHub 普通 API 与资料分支写入已验证可用，Releases 上传主机曾返回 HTTP 401 Bad credentials；不能据此认定仓库权限不足。现有 Git 分块包保留，不迁移或重复上传。

图片与原文件经 SHA-256 校验、上传成功后，索引和游标一并提交；中断后可接续。

恢复数据库以压缩快照分块保存，state/checkpoint.json 指向可校验的远端副本；新云环境会自动恢复。分类索引达到 16 MiB 后拆成 JSONL 分片，index.json 保存每片记录数、字节数和校验值。

原 GitHub Actions 工作流仍保留，但上次因账户账单／额度限制未能启动；当前云端采集不依赖 Actions。

## 设计结构整理

已按同一设计关联 1,148 套 LICA 的成图／视频、布局和注释，覆盖 19 个用途分类。

[逐设计结构化记录](catalog/derived/lica-designs.jsonl) · [实际关联统计](catalog/derived/lica-summary.json)

保留设计意图、审美说明、字体、颜色、文字位置和元素数量。说明来自上游发布者，布局参数从原文件提取；本轮完成素材和结构整理，尚未训练模型。

### Crello 与 OpenCOLE 的项目关联

已关联 494 套 Crello 的成图、源布局参数和 OpenCOLE 记录，其中 493 套同时具有意图与描述。

[逐设计记录](catalog/derived/crello-designs.jsonl) · [关联与缺失统计](catalog/derived/crello-summary.json)

字体、用途和元素类型采用原 Parquet 的官方标签映射；位置、字号、颜色和画布参数来自原布局。OpenCOLE 提供模型生成的意图和描述，没有独立的人类审美评论字段；缺失内容保留为空。

## 最近完成的完整校验

已校验快照：46,503 个去重文件，50 个资料包，0 个错误。时间：2026-10-25T11:08:33.404927+00:00。后续新增内容不计入这次校验快照。

[逐文件与分包校验报告](catalog/verification.json)

来源状态 complete 表示该来源当前选定范围已收完；in_progress 表示保留游标、可继续分批获取，不表示存在常驻采集进程。

## 全量接续与归档方式

[每小时自动接续](catalog/continuous-work.json)已启用并绑定原线程，持续开展来源核查、标注与索引整理；新增原文件下载仍需满足队列容量及 Releases 认证条件。

[新增来源筛选与多轮采集计划](intake/discovery/README.md)：累计核查 15 个来源/论文入口，9 个列入优先来源核对清单，6 个保留为受限参考或数据访问/许可待核对。Rapidata 已有 5 份小型标注文件子集的来源核验和蒸馏索引，原图尚未取得；原始标注包尚未进入 GitHub 验收计数。

[当前验收、未收全来源和归档问题](catalog/continuation.json)

用户已选择修复同库 Releases 上传授权。普通 GitHub API 可用；上传主机的认证与实测进度见修复计划。五个未收全来源的发布文件总量约 58.8 GB，包含已收集部分与打包开销。

[最小配置审阅与恢复计划](intake/release-upload-review.json) · [历史 Release 资产盘点](catalog/legacy-release-inventory.json)

历史 Release 有五个 LICA 包，仅一个被当前正式清单引用。另四个只核对了元数据，未纳入已验收包数，保持原样。

GitHub 官方建议仓库 .git 体积保持在 10 GB 内；这是推荐值。当前 100 MB 单对象限制由分块处理规避。
