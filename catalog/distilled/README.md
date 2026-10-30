# 可追溯的审美训练资料

本目录是已归档资料的关系索引和知识样本，未训练模型。逐文件数量、SHA-256 和输入指纹见 [manifest.json](manifest.json)。本轮不新增原始图片或推进采集游标。

[PAMELA 个人评分目标](pamela/README.md)另有 69,904 条原始评分、199 位评分者与 5,077 张图，独立保留官方五套划分及自己的来源清单，不并入 TASTE 的派生偏好计数。

[ImageReward 评测关系](imagereward/README.md)另整理出 947 条严格偏好、116 条平票，保留官方 test 边界，并排除 6 次相同视觉输入的比较。历史待上传图片保持单独状态。

[Rapidata 标注子集](rapidata/batch-001/README.md)另有 20,384 条分维度记录与 87,487 次原始投票观察；图片尚未取得，全部保持不可用于训练的状态。

[Crello 布局评测样本](crello/README.md)另有 494 个布局、5,118 个元素与组件引用；同时保留 Crello 和 OpenCOLE 的源划分，阻止 401 条“底层布局为 test、说明为 train”的记录进入训练集。

[字体事实与设计引用](font-knowledge/README.md)另有 334 个家族档案、632 个已列出变体引用及 465 次家族精确匹配；保持每家族许可、未匹配引用和未列出的原生文件，不生成审美偏好标签。

[AesMMIT 原始指令候选](aesmmit/README.md)另有 27,113 条指令，关联 1,386 个正式图片引用；保留源角色、题型及重复标注，来源未声明划分，因此尚未分配训练／测试集。

[Radix 配色事实](radix-colors/README.md)另有 252 个色阶、3,024 个原值和 4,092 条不透明 sRGB 对比度计算；透明变体、Display-P3 与来源未声明的用途保持独立，不生成审美投票。

[Cleveland 艺术参考](cleveland/README.md)另有 170 件逐件 CC0 标记藏品与 1,344 条原字段检索引用；保留年代文本、空作者数组、多作者角色及正式图片关联，不补写审美判断。

[Unicode 精确符号参考](unicode-emoji/README.md)从新取得的官方小型文本中整理 5,244 条源序列，保留资格状态和每个码点，为后续图标风格关联提供身份依据；这不是新增图片或偏好投票。

[表情风格参考](emoji-styles/README.md)保留 4,565 条 OpenMoji 观察，已整理全部 1,595 份 Fluent 档案，形成 3,139 个可关联身份组；1 个 Fluent 源冲突家族的 6 个变体保持隔离。359 条 OpenMoji 源码点／字形冲突仍排除出分组，各来源许可及作者独立保留。

[Lunara 变化关系](lunara/README.md)保留 1 条生成图文参考、169 条原图→变化图关系和 17 个可用语境；152 条非相同输入候选与 17 条相同图片基线分别保留，没有将变化方向转成审美偏好。

- `taste/preferences.jsonl`：21,570 条由原排名导出的严格偏好，保留评委、评价语境、会话及原表行号。它们来自 3,595 个有效排名会话，不能计作同等数量的独立人工投票。
- `taste/contexts.jsonl`、`assets.jsonl`、`evaluators.jsonl`：通过 ID 关联提示词、原图归档位置和评委；`panels.jsonl` 保留意见分歧，不用多数票覆盖个人偏好。
- `taste/quarantine.jsonl`：10 组、80 行歧义排名，涉及源提示词 613 的场景碰撞；不推断配对，也不把重复名次当平票。真实平票单独写入 `ties.jsonl`，本快照为 0 条。
- `taste/hallucinations.jsonl`：原样保留 3,200 条标注。实际取值为 0/1/2，含 336 条 Major=2，与数据卡的二值说明有差异；20 条空资产引用和表观重复票保留，未补值或删票。
- `design-knowledge.jsonl`：1,148 条 LICA 知识样本，关联成图／视频、布局、设计意图及发布者说明；没有证据将这些说明认作逐项人工评论。
- `aesthetic-patterns.jsonl`、`evaluation-criteria.jsonl`：9 个原文主题索引和 9 个评价语境；摘录包含来源与字符位置，主题不代表普遍审美定律。

所有样本暂不分配训练／测试集。下游拆分应同时约束源提示词和规范化图像分组，避免相同素材或相关偏好跨集合泄漏。媒体使用来源各自的许可；TASTE 许可副本见 `taste/LICENSE.source.txt`，LICA 保留 CC-BY-4.0 归属信息。

[划分分组索引](split-groups/manifest.json)已将 TASTE 的 721 个语境、644 个素材引用连接为 160 组，并按原模板关系将 1,148 条 LICA 样本连接为 459 组，共 619 组。关系同时考虑源提示词、文件 SHA、规范化像素 SHA、比较双方及 LICA 模板 ID。同一组的所有成员应进入同一个下游集合；两个来源间未发现此次精确哈希规则定义的跨源组，这不排除其他近似重复。

`split-groups/taste-contexts.jsonl`、`taste-assets.jsonl` 和 `lica-designs.jsonl` 用原 ID 关联 `split_group_id`；`groups.jsonl` 保留每组的比较数与隔离行数。80 行歧义记录只用于保守约束分组，仍不参与偏好训练。这些分组没有分配 train/test，也没有改变任何原始标签或独立样本计数。

分组可完全离线重建，输入、生成脚本和输出均有哈希；相同输入运行会校验后返回 `unchanged`，输入变化时要求使用新输出目录以保留旧成果：

```sh
.venv/bin/python scripts/group_training_splits.py
```

[独立核验报告](../distillation-audits/split-groups-validation-20261026.json)从原始排名表和源目录以另一种图遍历算法重新计算了全部分组，并核对全部 21,570 条偏好关系。

[TASTE 语义与固定版本证据](../distillation-audits/taste-semantics-20261026.json)记录版本 `731a7f588d433214c6d864d2e9f47978d91aed6b`，小型元数据全部与既有归档 SHA 匹配。

在云端已有经验证的 7 份 TASTE 表、README、LICENSE 缓存时运行：

```sh
.venv/bin/python scripts/prepare_distillation.py --offline --metadata-cache /path/to/verified-taste-metadata --output /path/to/new-build
```

先在新目录构建并校验，再提升成果。`--offline` 在缓存缺失或损坏时停止，不恢复大包。相同输入再次运行会验证既有输出哈希并返回 `unchanged`。

[Fluent 图标结构参考](fluent-icons/manifest.json)保留 5,280 条 SVG 引用（5,047 份独立文件内容）、2,654 份发布者元数据与 3,038 个原目录组，其中 2,614 组同时含 24px regular/filled。单变体、仅元数据与目录关联缺口均保留，不把目录关系视为审美偏好或视觉等价。

[Open Doodles](open-doodles/manifest.json)与 [Open Peeps](open-peeps/manifest.json)分别整理既有快照中的 33 与 109 条 SVG 结构参考；这些是源网页采集到的 SVG 引用，可能含展示构图和页面插画，不能当成相同数量的独立角色设计或任意组合数。原归档和每项素材 SHA 已核验；没有下载新素材，没有渲染，也没有逐项视觉审核。

矢量参考由 `scripts/distill_vector_references.py SOURCE --archive-dir /path/to/verified-original-archives --output /path/to/new-output` 离线构建；CC0 网页来源另需 `--policy-evidence` 指向经核对的来源许可证据。只读取原归档，拒绝 DTD/实体、损坏素材和变化输入对旧输出的覆盖；SVG 的脚本与外部引用不会执行或请求。输出保留原始属性字符串、XML 元素计数、来源元数据、哈希和归档指针，不复制大块原始 SVG。

[Rapidata 标注批次索引](rapidata/README.md)新增第 002 批：3 份固定版本 JSON、12,500 条分维度关系与 75,831 次原始投票记录。原票数、权重、平票、空值和原行定位分别保留；没有下载或核验对应图片，不提升为可训练样本。

Rapidata 第 003 批新增 3 份固定版本 JSON、12,844 条分维度关系和 130,280 次原始投票记录。全部源行及可选原始聚合字段经独立校验，和先前批次无同维度图片对重复；图片仍未采集，原始素材计数保持不变。
