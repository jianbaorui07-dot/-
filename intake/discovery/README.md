# 后续扩充来源与轮次计划

本表记录新发现来源及清洗/归档计划。Rapidata 已采集并整理 5 份小型标注文件子集，来源原图尚未取得；原始标注包尚未归档到同库 Releases。发布者规模、元数据子集和已验收原文件分别记录，不能相加当成已采集图片数量。

| 优先级 | 来源 | 数据用途 | 发布文件体量 | 许可声明 |
|---|---|---|---:|---|
| 1 | [ymhao/HPDv2](https://huggingface.co/datasets/ymhao/HPDv2) | human_preference | 35.58 GB | apache-2.0 |
| 2 | [Junjun2333/HPDv3-PlusPlus](https://huggingface.co/datasets/Junjun2333/HPDv3-PlusPlus) | human_aesthetic_and_text_following_preference | 287.54 GB | apache-2.0 |
| 3 | [MizzenAI/HPDv3](https://huggingface.co/datasets/MizzenAI/HPDv3) | human_preference | 140.80 GB | mit |
| 4 | [omron-sinicx/scipostlayout_v2](https://huggingface.co/datasets/omron-sinicx/scipostlayout_v2) | scientific_poster_layout | 32.16 GB | cc-by-4.0 |
| 5 | [lica-world/GDB](https://huggingface.co/datasets/lica-world/GDB) | derived_evaluation_tasks | 17.04 GB | apache-2.0 |

HPDv2：发布者声明约 79.8 万次偏好选择、43 万张图。HPDv3：约 108 万图文对、117 万条成对标注，并复用部分 HPDv2/ImageReward 来源。以上均为发布规模，未在本仓库验收。

HPDv3++：四个即用 split 的表格数量合计 201,556 对；发布简介约 212K 的口径仍待实际文件核对。优先读取 aes/tf 训练和测试子集，其他引用集、未标注 rollout 不计入新的人工偏好数据。

GDB 的 40 个任务集基于已收集的 1,148 套 LICA 设计，归为派生评测集，独立设计数量保持原口径。

GenPoster100K、PosterIQ、PosterRewardBench、AesEvalBench 分别保留为受限参考或许可待核对来源，未启动原文件采集。

后续循环：来源校验 → 限额采集 → 清洗/去重/关联核对 → 同库 Releases 上传与读回 SHA → 更新正式索引和断点 → 下一轮。当前归档认证阻塞、8 GiB 队列接近上限，没有新增下载进程或定时循环。

[来源版本、许可证据、重叠与适配工作](../../catalog/source-expansion-20261026.json) · [源卡及文件清单快照](20261026-source-evidence.json)

当前工具只返回云环境 ID，未返回显示名称、设置链接或界面字段名；具体配置入口尚未核实。故障证据仍为 uploads.github.com 的 401 Bad credentials，普通 API/Git 写入正常。

## 本轮新增核对

Rapidata 的 style/coherence/alignment 三组来源均声明 CDLA-Permissive-2.0。数据卡训练行数分别为 63,752、63,748、63,721；这些是发布者声明，尚未入库。三份 raw_files/images.zip 的发布 SHA-256 完全相同，后续按一份 1.34 GB 图片池关联三个维度的标注。

[已整理的标注批次](../../catalog/distilled/rapidata/batch-001/README.md)包含 20,384 条分维度记录与 87,487 次原始投票观察，分别保留原票数、加权汇总、明细选择、平票、缺失值及源行。全部仍为图片未取得、不可用于训练的标注状态；未将原文件计入 GitHub 已验收资料数量，也未声称完整覆盖三套数据。

一份图片 ZIP、27 个原始标注 JSON 和三份提示词文件合计发布体量约 1.53 GB。原始 JSON 对 Parquet 全量行数的覆盖率尚待实际解析；该体量不是已完成下载或等价节省量。

MSC 数据项目及实际数据组件声明 CC0，不能将论文的 NC-ND 许可直接套到数据上；第三方图片的具体来源和许可仍需随记录保留。父项目和数据组件中的 ZIP 哈希相同，按一份资料处理。DesignSense 和 DesignPref 暂列官方数据访问/许可待核对。

[本轮证据与清洗规则](../../catalog/discovery-round-20261026-rapidata-msc.json) · [Rapidata 源卡/文件清单](20261026-rapidata-evidence.json) · [MSC 项目、组件许可与文件哈希](20261026-msc-evidence.json)

## 2026-10-30 科学海报结构标注核对

[SciPostLayoutTree 固定版本与许可证据](20261030-scipostlayouttree-evidence.json)：新增的是既有 SciPostLayout 海报的阅读顺序、父子关系与区域类别标注，不能再计约 8,000 个独立设计。数据卡仅声明 `cc`，未指定许可版本；论文与代码许可不能替代数据许可，因此保持待核对，未下载标注或图片。许可明确的基础 SciPostLayout v2 与 CDLA 偏好来源分别按现有边界继续。

本页早期数量与运行状态属于历史轮次；最新蒸馏成果、实际断点及候选工作以 [handoff](../../catalog/handoff-20261026.json) 所指迭代和 [Rapidata 增量索引](../../catalog/distilled/rapidata/README.md) 为准。

## 科学海报布局标注增量

[固定版本 ZIP 范围读取与 CRC/SHA 证据](20261030-scipostlayout-annotations-evidence.json) · [1,000 份官方 dev/test 布局引用](../../catalog/distilled/scipostlayout/eval-layouts-001/manifest.json)：共 24,384 个原始区域，保留 9 类（包括 Unknown）、源 ID、原始框与归一化框；7 个源几何异常保留并标记。只读取目录和选定 JSON，未取得图片、PDF 或完整 ZIP，也不验证整个 ZIP 的发布哈希。原标注与分割字段留在云缓存，通过成员 SHA 与规范化源标注哈希追溯；Git 中保存派生关联和分类样本。官方 dev/test 不改作训练，图片 license=0 尚未解析为具体权利。

[海报来源与论文关系增量](../../catalog/distilled/scipostlayout/provenance-001/manifest.json)：核实 7,855 个唯一发布者元数据 ID，其中全部 1,000 份布局引用精确关联到原 poster idx；另有 100 条论文—海报关系。源海报许可声明包含 CC BY 3.0（5,048 条）与 CC BY 4.0（2,807 条）；这是数据内的发布者声明，尚未独立回原站核实，也不等于论文许可或 COCO 数字 license=0 的映射。无新增独立图片或原文件验收。

## MSC 原始评分直方图增量

[固定 OSF 文件版本与范围读取证据](20261030-msc-annotation-evidence.json) · [10,426 条可追溯评分样本](../../catalog/distilled/msc/ratings-001/manifest.json)：五档票数合计 1,042,600，每行 100；保留 471 行未确定峰值、原始空单元格、截断直方图拟合参数和可重叠修改角色。四行多层 CSV 表头按位置读取，不能用重复空表头的 DictReader 折叠字段。原档与 data component 共用同一发布 SHA，只读目录及一个小 CSV，不重复取图；无逐人投票明细、原图或训练资格。数据节点 CC0 不替代第三方图片来源许可，也不同于论文许可。

[科学海报原站抽查](20261030-scipostlayout-origin-review.json)：两个指定原站页面均返回 403，未取得许可 HTML，保持数据内声明与原站核实状态分离；不重复请求或改终点绕过拒绝。

[六个 jsMath 字体家族的固定版本来源复核](../../catalog/distilled/font-knowledge/jsmath-source-review/manifest.json)：当前 family 目录缺少许可文本，上游报告亦确认。保留 APACHE2 发布者元数据声明和已有正式缺口，不把来源报告当作独立许可结论。六条数学字体用途、设计者和 MetaFont/mftrace 来源均标为发布者报告声明，未检查字体二进制，也未执行报告中的构建相关文字。

[jsMath 历史家族许可关联](../../catalog/distilled/font-knowledge/jsmath-historical-notices/manifest.json)：固定历史提交中的真实路径含 `apache/` 前缀，六个家族均有相邻 `COPYRIGHT.txt`；内容是相同的 Apache 2.0 通知，其 SHA 与已有正式通知相同，按一份内容关联六个家族。六个历史 TTF 与当前固定版本的 Git blob 和大小均一致，未下载字体。当前目录通知缺失与历史来源通知存在分别记录，不改写旧产物，也不推进正式原文件或归档关联状态。

[固定版本字体家族元数据增量](../../catalog/distilled/font-knowledge/source-only-batch-001/manifest.json)：Poppins、Montserrat、Open Sans 三份家族资料含设计者、类别、轴和 22 个声明变体；以精确规范化家族名关联 900 条原有设计字体引用（566 个已有设计），保留字重后缀但不解析成已验证变体。六个小型 METADATA/OFL 文件经 blob/大小/SHA 核对，复核无新增下载。源资料与现有正式家族档案分开，未下载字体或提升原文件/正式许可状态；不把引用次数当作独立设计、字体偏好或字体文件数。

[字体元数据第二批](../../catalog/distilled/font-knowledge/source-only-batch-002/manifest.json)：League Spartan、Roboto、Lato 三个家族补充 299 条未重复的既有设计字体引用；与第一批来源关联交叉去重，原始字重后缀及正式档案状态保持。只读取小型家族元数据和相邻 OFL 通知。

[字体元数据批次 003](../../catalog/distilled/font-knowledge/source-only-batch-003/manifest.json)：Inter、Josefin Sans、Raleway，补充 298 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 004](../../catalog/distilled/font-knowledge/source-only-batch-004/manifest.json)：Nunito Sans、Playfair Display、Quicksand，补充 144 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 005](../../catalog/distilled/font-knowledge/source-only-batch-005/manifest.json)：Public Sans、Oswald、Prompt，补充 84 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 006](../../catalog/distilled/font-knowledge/source-only-batch-006/manifest.json)：Libre Baskerville、Francois One、Pacifico，补充 63 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 007](../../catalog/distilled/font-knowledge/source-only-batch-007/manifest.json)：Fredoka、JetBrains Mono、Rubik，补充 52 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 008](../../catalog/distilled/font-knowledge/source-only-batch-008/manifest.json)：Playpen Sans、Lilita One、DM Sans，补充 48 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 009](../../catalog/distilled/font-knowledge/source-only-batch-009/manifest.json)：Gaegu、Tenor Sans、Comfortaa，补充 44 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 010](../../catalog/distilled/font-knowledge/source-only-batch-010/manifest.json)：Space Mono、Cantarell、Dosis，补充 40 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 011](../../catalog/distilled/font-knowledge/source-only-batch-011/manifest.json)：Roboto Condensed、Cinzel、League Gothic，补充 37 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 012](../../catalog/distilled/font-knowledge/source-only-batch-012/manifest.json)：Questrial、Great Vibes、Pinyon Script，补充 28 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 013](../../catalog/distilled/font-knowledge/source-only-batch-013/manifest.json)：Lora、Courier Prime、DM Serif Display，补充 27 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 014](../../catalog/distilled/font-knowledge/source-only-batch-014/manifest.json)：Manrope、Knewave、Cormorant Garamond，补充 25 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 015](../../catalog/distilled/font-knowledge/source-only-batch-015/manifest.json)：Tomorrow、Radio Canada Big、Cormorant Infant，补充 23 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 016](../../catalog/distilled/font-knowledge/source-only-batch-016/manifest.json)：Fjalla One、Graduate、Oleo Script，补充 21 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 017](../../catalog/distilled/font-knowledge/source-only-batch-017/manifest.json)：Nunito、Cardo、Dekko，补充 21 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 018](../../catalog/distilled/font-knowledge/source-only-batch-018/manifest.json)：Sanchez、PT Sans、Righteous，补充 19 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 019](../../catalog/distilled/font-knowledge/source-only-batch-019/manifest.json)：Racing Sans One、Lexend Deca，补充 12 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

批次 019 只包含已核验的 Racing Sans One 与 Lexend Deca：Life Savers 的 GitHub blob 读取返回 503，未提升缺失内容；它保留为下一批首项，不把整个候选批次算作完成。

[字体元数据批次 020](../../catalog/distilled/font-knowledge/source-only-batch-020/manifest.json)：Life Savers、Lancelot、Fraunces，补充 18 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

批次 020 已按同一固定版本成功核验 Life Savers，补齐先前 503 中断项；其引用只计入本批，批次 019 的历史部分完成记录与产物保持不变。

[字体元数据批次 021](../../catalog/distilled/font-knowledge/source-only-batch-021/manifest.json)：Libre Franklin、IBM Plex Serif、Russo One，补充 17 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 022](../../catalog/distilled/font-knowledge/source-only-batch-022/manifest.json)：Caveat、Pathway Gothic One、Quattrocento，补充 15 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 023](../../catalog/distilled/font-knowledge/source-only-batch-023/manifest.json)：Merriweather、Kreon、Playball，补充 15 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 024](../../catalog/distilled/font-knowledge/source-only-batch-024/manifest.json)：Podkova、Rammetto One、Sacramento，补充 15 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 025](../../catalog/distilled/font-knowledge/source-only-batch-025/manifest.json)：Roboto Mono、Paytone One、Livvic，补充 15 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 026](../../catalog/distilled/font-knowledge/source-only-batch-026/manifest.json)：EB Garamond、Catamaran、Syne，补充 15 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 027](../../catalog/distilled/font-knowledge/source-only-batch-027/manifest.json)：Sue Ellen Francisco、Vollkorn、Rubik One，补充 12 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 028](../../catalog/distilled/font-knowledge/source-only-batch-028/manifest.json)：Parisienne、Noticia Text、Limelight，补充 12 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 029](../../catalog/distilled/font-knowledge/source-only-batch-029/manifest.json)：Gravitas One、Kalam、Yanone Kaffeesatz，补充 12 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 030](../../catalog/distilled/font-knowledge/source-only-batch-030/manifest.json)：Sansita One、Yeseva One、Gidole，补充 12 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 031](../../catalog/distilled/font-knowledge/source-only-batch-031/manifest.json)：Martel、Ibarra Real Nova、Six Caps，补充 11 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 032](../../catalog/distilled/font-knowledge/source-only-batch-032/manifest.json)：Cutive Mono、Patua One、Oxygen，补充 9 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 033](../../catalog/distilled/font-knowledge/source-only-batch-033/manifest.json)：Clicker Script、El Messiri、Poiret One，补充 9 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 034](../../catalog/distilled/font-knowledge/source-only-batch-034/manifest.json)：Nixie One、Pompiere、Grand Hotel，补充 9 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 035](../../catalog/distilled/font-knowledge/source-only-batch-035/manifest.json)：Titillium Web、Fredericka the Great、Carter One，补充 9 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 036](../../catalog/distilled/font-knowledge/source-only-batch-036/manifest.json)：Exo 2、Vidaloka、Caveat Brush，补充 9 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 037](../../catalog/distilled/font-knowledge/source-only-batch-037/manifest.json)：Mansalva、Exo、Lobster Two，补充 9 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 038](../../catalog/distilled/font-knowledge/source-only-batch-038/manifest.json)：Squada One、Lustria、Eczar，补充 9 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 039](../../catalog/distilled/font-knowledge/source-only-batch-039/manifest.json)：Red Hat Display、Cantata One、Cabin Sketch，补充 8 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 040](../../catalog/distilled/font-knowledge/source-only-batch-040/manifest.json)：Kaushan Script、Patrick Hand、Port Lligat Slab，补充 6 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 041](../../catalog/distilled/font-knowledge/source-only-batch-041/manifest.json)：Farsan、Nova Square、Damion，补充 6 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 042](../../catalog/distilled/font-knowledge/source-only-batch-042/manifest.json)：Dawning of a New Day、Josefin Slab、Kelly Slab，补充 6 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 043](../../catalog/distilled/font-knowledge/source-only-batch-043/manifest.json)：Frank Ruhl Libre、Rye、Play，补充 6 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[Droid Serif / Tinos 许可核查](20261031-droidserif-tinos-notice-review.json)：固定版本的候选 Apache 路径不存在；Tinos 实际位于 OFL 目录，但无相邻许可文本。保持候选，不扩展适配器、不提升原文件计数；目录名不能替代数据许可证据。

[字体元数据批次 044](../../catalog/distilled/font-knowledge/source-only-batch-044/manifest.json)：Dancing Script、Tulpen One、Italiana，补充 6 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 045](../../catalog/distilled/font-knowledge/source-only-batch-045/manifest.json)：Miriam Libre、Michroma、Gloria Hallelujah，补充 6 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 046](../../catalog/distilled/font-knowledge/source-only-batch-046/manifest.json)：Cinzel Decorative、Staatliches、Rakkas，补充 6 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[Noto Serif Display 元数据边界](20261031-notoserifdisplay-metadata-bound.json)：固定版本 METADATA.pb 为 18,029 字节，超过现有采集器 16 KiB 单文件限制，下载前停止。保留候选及已验证的同批其他缓存，未改变旧适配器或提升该家族索引。

[字体元数据批次 047](../../catalog/distilled/font-knowledge/source-only-batch-047/manifest.json)：IM Fell English SC、Medula One、Prata，补充 6 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 048](../../catalog/distilled/font-knowledge/source-only-batch-048/manifest.json)：Shrikhand、IBM Plex Mono、Marcellus，补充 6 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 049](../../catalog/distilled/font-knowledge/source-only-batch-049/manifest.json)：Rajdhani、Hammersmith One、Gilda Display，补充 6 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 050](../../catalog/distilled/font-knowledge/source-only-batch-050/manifest.json)：Fahkwang、IBM Plex Sans、Varela Round，补充 6 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 051](../../catalog/distilled/font-knowledge/source-only-batch-051/manifest.json)：Della Respira、Unna、Mr Dafoe，补充 5 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 052](../../catalog/distilled/font-knowledge/source-only-batch-052/manifest.json)：Nothing You Could Do、Reem Kufi、Contrail One，补充 3 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 053](../../catalog/distilled/font-knowledge/source-only-batch-053/manifest.json)：Overlock、Copse、Marcellus SC，补充 3 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 054](../../catalog/distilled/font-knowledge/source-only-batch-054/manifest.json)：Glass Antiqua、Mr De Haviland、Kurale，补充 3 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 055](../../catalog/distilled/font-knowledge/source-only-batch-055/manifest.json)：Mrs Saint Delafield、Old Standard TT、Julius Sans One，补充 3 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 056](../../catalog/distilled/font-knowledge/source-only-batch-056/manifest.json)：Philosopher、Crete Round、Just Me Again Down Here，补充 3 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 057](../../catalog/distilled/font-knowledge/source-only-batch-057/manifest.json)：Rationale、Montserrat Alternates、Neucha，补充 3 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 058](../../catalog/distilled/font-knowledge/source-only-batch-058/manifest.json)：Lalezar、Stint Ultra Expanded、Bungee Shade，补充 3 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 059](../../catalog/distilled/font-knowledge/source-only-batch-059/manifest.json)：Delius Swash Caps、Orbitron、Oranienbaum，补充 3 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 060](../../catalog/distilled/font-knowledge/source-only-batch-060/manifest.json)：Secular One、Dorsa、Reenie Beanie，补充 3 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 061](../../catalog/distilled/font-knowledge/source-only-batch-061/manifest.json)：Rokkitt、Mrs Sheppards、Radley，补充 3 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 062](../../catalog/distilled/font-knowledge/source-only-batch-062/manifest.json)：Covered By Your Grace、Pattaya、Junge，补充 3 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 063](../../catalog/distilled/font-knowledge/source-only-batch-063/manifest.json)：Over the Rainbow、Germania One、Sniglet，补充 3 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 064](../../catalog/distilled/font-knowledge/source-only-batch-064/manifest.json)：DynaPuff、Tangerine、Zhi Mang Xing，补充 3 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 065](../../catalog/distilled/font-knowledge/source-only-batch-065/manifest.json)：Herr Von Muellerhoff、Monda、Fira Code，补充 3 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 066](../../catalog/distilled/font-knowledge/source-only-batch-066/manifest.json)：Didact Gothic、Coustard、ZCOOL XiaoWei，补充 3 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 067](../../catalog/distilled/font-knowledge/source-only-batch-067/manifest.json)：Saira、Lacquer、Rufina，补充 3 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 068](../../catalog/distilled/font-knowledge/source-only-batch-068/manifest.json)：Gochi Hand、Lekton、PT Serif，补充 3 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 069](../../catalog/distilled/font-knowledge/source-only-batch-069/manifest.json)：Literata、Sorts Mill Goudy、Faustina，补充 3 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 070](../../catalog/distilled/font-knowledge/source-only-batch-070/manifest.json)：Quando、Economica、Merriweather Sans，补充 3 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 071](../../catalog/distilled/font-knowledge/source-only-batch-071/manifest.json)：Gamja Flower、Plus Jakarta Sans、Kanit，补充 3 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 072](../../catalog/distilled/font-knowledge/source-only-batch-072/manifest.json)：Stardos Stencil、Work Sans、Cherry Bomb One，补充 3 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 073](../../catalog/distilled/font-knowledge/source-only-batch-073/manifest.json)：Crimson Pro、Teko、Inria Serif，补充 3 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 074](../../catalog/distilled/font-knowledge/source-only-batch-074/manifest.json)：Saira Stencil One、Ranga，补充 2 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 075](../../catalog/distilled/font-knowledge/source-only-batch-075/manifest.json)：Noto Sans、Noto Serif Display，补充 4 条未重复的既有设计字体引用。固定版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[Noto 专用限量入口](20261031-noto-bounded-adapter.json)：四个固定文本 blob 共 59,115 字节，按独立白名单核验后补齐 Noto Serif Display / Noto Sans 的四条引用。旧 16 KiB 采集器与历史构建器未修改；原边界记录保留，未下载字体原文件。

[字体元数据批次 076](../../catalog/distilled/font-knowledge/source-only-batch-076/manifest.json)：Ubuntu，补充 2 条未重复的既有设计字体引用。固定版本元数据、家族专属 Ubuntu Font Licence 1.0、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

[字体元数据批次 077](../../catalog/distilled/font-knowledge/source-only-batch-077/manifest.json)：Baloo Tamma，补充 7 条未重复的既有设计字体引用。删除前固定历史版本元数据、家族专属 OFL、原始名称与字重后缀已核对；正式字体档案与原文件计数不变。

Baloo Tamma：官方删除提交的父版本保留原家族名、Ek Type 元数据与相邻 OFL 1.1，因此仅关联七条历史家族引用。没有将其替换为 Baloo Tamma 2，也未确认原设计使用的字体字节或版本。

[UICrit 原文批评与评分](../../catalog/distilled/uicrit/annotations-001/manifest.json)：固定版本 CSV 实际为 2,981 条评分行、1,000 个 RICO 界面引用和 11,430 条评论；全部评论文本哈希唯一。保留 8,230 条 human、1,856 条 both、1,026 条 llm 及 318 条未归属评论；83 行来源标签与评论数量不齐，不按位置猜测归属。一个评分空值、原拼写 `efficency`、原区域和同界面多行均保留。数据声明 CC BY 4.0；未下载 RICO 图片，不建立图片权利或视觉复核结论。

[新候选：Design Creativity Bench](20261031-design-creativity-bench-evidence.json)：固定公开版本声明数据 MIT，下一步限量核对提示、模型和评分小表；300 份模型生成 HTML 是发布规模，未下载或运行，不计作人类偏好。

[Datapoint 偏好候选访问边界](20261031-gated-design-preference-candidates.json)：Vibe Design Arena 为自动审批型访问，2M 图像偏好集为申请型访问；仅核对公开卡片与版本，不接受条件或申请，不把声明规模计入验收。

[Design Creativity Bench 小表蒸馏](../../catalog/distilled/design-creativity-bench/metadata-001/manifest.json)：固定 MIT 数据版本已验收五份小表，共 53,195 字节，保留 20 个原始任务、443 条带条件的原始验收标准、15 个模型配置，以及相互分开的论文/公开子集/阶梯评分。论文 `gold` 是汇总 Human reference，不是个人投票；未下载或运行 HTML、生成脚本或模型，不提升原文件计数。102 条原始表行和全部 443 条标准已逐项源对照。

[Design Creativity Bench 非 HTML 引用](../../catalog/distilled/design-creativity-bench/references-001/manifest.json)：八个非 HTML 列的 300 条模型/任务引用全部与既有小表精确关联；缓存范围共 6,001 字节，明确排除 HTML 载荷区间。未获取或运行页面、未复核视觉质量；发布者整文件 SHA 未作全量验证，原文件计数不变。

[Design Creativity Bench 受控编辑说明](../../catalog/distilled/design-creativity-bench/controlled-edits-001/manifest.json)：63 条记录覆盖六个场景，含 54 条原始编辑说明、六个 anchor、三个 seed。`spec` 内嵌完整参考页面，清洗后只保存明确标题边界前的原文；六个去重参考部分仅保留哈希，完整字段留在云端缓存且不执行。54 个变体按 study/facets/level 关联到两组已发表指标，共 108 条关系，模型 judge 与 shipped metric 不混同人类投票。HTML 列载荷未读取，整文件 SHA 未验收，原文件计数不变。

[UICrit 来源冲突覆盖层](../../catalog/distilled/uicrit/attribution-review-001/manifest.json)：进一步逐项核查发现，原 8,230 条 source=human 标签中有 2,171 条文本以 `LLM Comment` 开头。旧计数只是发布字段统计，不能视作已确认人类作者；覆盖层保留原标签，排除显式冲突后有 6,059 条来源字段候选，仍不声称独立作者验证。318 条错位评论继续保留待核。官方 CSV 仅初始提交且 blob 未变，上游问题 #1 未关闭、无修正评论；不猜测修复、不新增评论计数。归属敏感使用须同时读取此覆盖层。

[UICrit 原文片段偏移索引](../../catalog/distilled/uicrit/source-spans-001/manifest.json)：应用来源冲突覆盖层后，在 6,059 条来源字段候选中，3,054 条具备唯一且顺序明确的原始标准/现状/修改建议标记，共建立 9,162 个 Unicode 原文偏移片段；另外 3,005 条保留未分段状态。每个片段只引用原评论哈希与精确偏移，不复制改写为普遍审美规律，不新增评论或人类投票，不声称独立作者验证。

[RICO 验证标注与来源关联](../../catalog/iteration-20261031-rico-validation-annotation-context-002.json)：固定 Screen Annotation 验证 CSV 实际 2,311 行，列名也与 README 说明不同，原字段与差异均保留。RICO Semantics `val` 子集为 4,212 个界面引用、7,816 个元素标注，913 个空标注界面未删除。两者与 UICrit 按原 RICO ID 得到 246 条共享 ID 记录：两新来源相交 142 个 ID，与 UICrit 分别相交 41、67 个，三者共享两个。逐项源对照、哈希与八项测试通过；不推断像素相同、不把引用计作新增独立设计或人类投票。Screen Annotation 为 CC BY 4.0；RICO Semantics 标注及跨源索引保留 CC BY-SA 4.0，源许可分别记录。

[候选许可边界](20261031-ui-and-impressions-candidate-boundaries.json)：Screen2Words 原仓库所查版本尚缺明确数据许可；Enrico 通用 MIT 软件通知不自动扩展为数据/图片授权；Impressions 的 CC BY-NC-SA 4.0 仍作受限参考。本轮未下载这些候选的标注或素材。

[RICO 官方测试标注](../../catalog/iteration-20261031-rico-test-annotation-context-001.json)：Screen Annotation 实测 4,217 行（README 宣称 4,310），RICO Semantics 为 4,277 个界面引用、7,982 个元素，保留 918 个空标注界面。测试触及的关联增量 705 条中，697 个是此前未入关联索引的共享 RICO ID，8 个更新既有关系；不新增独立设计。两来源各自验证/测试无共享 ID，但跨来源有 351 个验证/测试共享 ID，逐来源保留划分并标记，未改成全局划分。原始测试文件只留忽略缓存，源与输出全量对照通过；五项测试及重复执行验证通过，未新增截图、人类投票或原文件归档计数。

[UICrit 原文训练候选](../../catalog/iteration-20261031-uicrit-source-training-candidates-001.json)：将既有 3,054 条评论的 9,162 个已校验原文片段组成“标准/现状→原修改建议”候选，保留原任务、评分关联、坐标、空划分和作者来源限制。复用 prepare_distillation 的字面主题规则建立 3,247 条精确原文命中索引；不视为人工主题标注或普遍审美规则。四项测试及固定 CSV 全量对照通过；未新增评论、投票或截图，缺失视觉上下文仍明确标记。

[配色词典候选](20261031-colour-dictionary-candidate-evidence.json)：固定上游 JSON 数据版本与明确 MIT 通知，下一批核对发布者宣称的 159 色/348 组合。另一个站点宣称的 378 组含 348 组上游复用，不能相加；其所指公开仓库返回 404，尚无可读 Git 固定版本。

[配色词典数值知识](../../catalog/iteration-20261031-colour-dictionary-metadata-001.json)：固定版本实测 159 色/348 组合/1,032 条原始成员关系，保留 CMYK、Lab/D50、RGB、hex 及来源 ID；其中一个 CMYK 通道为 106，原值保留并标记，不裁剪或重算。按精确 8-bit sRGB/颜色多重集合去重，348 组合均不同，与既有 Radix 的不透明六位 hex 比对无精确色值相交。原行顺序不等于书中视觉排列；未增加人类偏好投票、书页图片或已验收原文件。四项测试、全量源对照、重复零下载/输出不变验证通过。

[配色站点快照与上游复用](../../catalog/iteration-20261031-colour-website-metadata-001.json)：固定 URL/内容 SHA 快照实测 378 组，其中 348 组与已入库上游 RGB 多重集合完全相同，另 30 组仅相对于所查上游数值不同，不能把 378 与 348 相加。210 个颜色名称对应 209 个 RGB 值；9 个名称在色板中有不同 hex 原值，全部保留，按名称计的数量与源一致。71 个合集仅有计数/关键词，不虚构成员关系。原仓库不可读，不声称有上游 Git 固定版本；四项测试与所有 CSV 原字段/空格位回查通过。

[SlideAudit 许可与首批计划](20261031-slideaudit-qualification-evidence.json)：固定版本明确数据 CC BY 4.0，目录候选 2,400 份标注及对应描述。论文宣称 600 原稿与 1,800 合成/修改稿，不能视作 2,400 个独立原设计。README 所称来源元数据文件未在固定目录找到，不猜测来源或父子关系；先处理 16 对小型标注/描述，不取图片。[配色偏好研究](20261031-colour-pairing-access-boundary.json)的原始研究数据需联系作者，保留申请边界，论文许可不扩为数据许可。

[SlideAudit 首批可追溯标注](../../catalog/iteration-20261031-slideaudit-annotations-001.json)：16 对固定 JSON 得到 304 条源缺陷响应（35 true、269 false）和 59 个对象上下文，均完整重建回原 JSON。保留 144 个框字段缺失、143 个空列表及 17 个非空列表，不把一致性布尔值换算为个体票。一个归一化对象框越界已标记，未裁剪；整数/字符串 slide_id 的来源差异保留。四项测试与重复零下载/输出不变校验通过；未取图片、不推断原稿/改稿族或正式划分。下一批固定 128 对，必须校验所有前批清单去重。

[SlideAudit 第二批](../../catalog/iteration-20261031-slideaudit-annotations-002.json)：新增 128 对源文件、2,432 条缺陷响应（205 true、2,227 false）、634 个对象上下文；与首批无 ID 重复。7 处标注框越界，16 处对象零面积、12 处对象越界均保留原值并标记，不等同已视觉核验错误。全部 JSON 完整重建、前批哈希、重复零下载和输出不变校验通过。下一批 145—272 号已固定清单，分组读取器两项字节/节点边界测试通过，真实传输仍待下一批实际检验；不把普通读取能力当作 Releases 认证恢复。

[SlideAudit 已发布标注/描述全量索引](../../catalog/iteration-20261031-slideaudit-complete-source-020.json)：20 批覆盖固定目录全部 2,400 对 JSON，45,600 条原始缺陷响应（3,379 true、42,221 false）、12,760 个对象上下文；所有 JSON 都完整重建回查，跨批 ID 无遗漏或重复。2,324 个 IMAGE 类型是对象元数据，未取图片。缺失/空框/非空框分别为 21,445/22,664/1,491，异常原值均保留；全局 19 个原始分类关系通过父清单与行哈希定位，不能把每批重复分类计为新规则。4,802 个唯一元数据/通知路径共 15,586,472 字节的云缓存已按 Git blob 和 SHA 核对，未提升原文件 Releases 计数。论文所称 600 原稿/1,800 改稿的父子关系仍未知；本来源标注完成后立即接续整体循环。[下一项](20261031-auric-contrast-pairs-qualified-plan.json)固定版本、数据许可和发布 SHA 已核对，原 CSV 字节仍待实际验证。

[Auric 固定版本配色知识](../../catalog/iteration-20261031-auric-contrast-knowledge-001.json)：三个版本文件共 1,584,130 字节与发布 SHA 全符。实测 148 个名称/139 个 RGB、21,904 个有向名称对/19,321 个有向数值对，保留 13 个空色相字段；独立复算全部 WCAG 比率和 65,712 个未四舍五入阈值判断。仅将 650 个 WCAG AA 且绝对 APCA Lc<60 的方法对照案例以及颜色/别名索引写入派生知识，未将完整原 CSV 改塞 Git。APCA/CIEDE2000 原值与方向、D65 上下文保留，未独立复算其公式，不混为人类偏好、同等标准判定或普遍审美规则。三项测试、原字段/别名/先前颜色关联/哈希回查和重复执行通过；下一项复用既有海报元数据离线建立精确 ID 与题名关系索引。

[海报元数据精确 ID/题名索引](../../catalog/iteration-20261031-scipostlayout-publisher-index-001.json)：复用已校验的 7,855 条元数据，不计为新来源或新设计；保留所有原字段、逐行哈希及既有 1,000 条官方 dev/test 引用，未关联的 6,855 个元数据 ID 继续不分配 train。39 组完全相同题名涉及 80 条记录，只作字符串关联，不据此合并设计或像素。三项边界测试、全部源字段/前批引用/CRC/SHA 回查和重复不变校验通过，零新增下载。元数据许可与发布者海报许可声明分开，原站核验、论文权利和 COCO license=0 保持未解决。接续只试读之前延后的 Rapidata 分片 25 的有界非图片元数据，完整去重后才计新票。

[Rapidata 分片 25 去重回查](../../catalog/iteration-20261031-rapidata-shard25-reconciliation-026.json)：51 个严格 206 范围响应实际读取 1,121,630 字节非图片元数据，保留 3,608 条官方来源/提示词/train 关联；39,839 个投票观察均对应既有 JSON 标注，新增偏好关系和投票为 0，待源复核的隔离行数为 0。完整源字段、独立投票目标、分数空值/字段存在性及全部范围/前批/输出 SHA 检查和 9 项既有边界测试通过，重复运行不变。未校验完整 Parquet SHA 或取得图片，不提升原文件计数。停止连续零新增票的同队列扩展，下一项转入已核对许可及固定 blob 的 [RICO 官方 train 文本计划](20261031-rico-train-metadata-plan.json)，原 CSV/JSON 仍待读取，旧适配器与成果保持冻结。

[RICO 官方 train 原文上下文与 split 关联](../../catalog/iteration-20261031-rico-train-context-001.json)：实际读取两份文本 31,124,722 字节，Git blob/SHA 全符；复用 27,801 字节既有通知。Screen Annotation 实测 15,548 行（发布者宣称 15,743）、语义数据实测 33,945 屏/61,606 元素/7,521 空屏。完整原文件保留云缓存，只为既有审美建议提取 296 条屏幕原文与 455 条语义屏幕上下文（725 元素、131 空屏），共关联 2,153 条既有候选，不新增建议、投票或视觉训练就绪样本。12,251 条 train 触及的精确 ID 关联中，12,160 条为新共享 ID 索引、91 条更新旧索引；4,729 个跨来源 train/评估共享 ID 保留各来源 split，同源 train/评估冲突为 0。七项测试、全字段重建/源定位/旧引用/许可/脚本与输出 SHA 检查通过，重复零下载且字节不变。原始空值/空列表、1 个全源零面积框及未知序列化坐标语法不修补，不取得截图或推进原文件计数。接续 [grouping 的 val/test 固定文本计划](20261031-rico-grouping-eval-plan.json)，先读实际结构与任务映射，再提取有来源的关联。

[RICO grouping 区域原文与 split 关联](../../catalog/iteration-20261031-rico-grouping-context-001.json)：val/test 两份文本实际读取 15,229,644 字节，复用通知 25,610 字节；8,426 屏/81,279 区域/69 空屏的结构和哈希完整回查。为 373 条既有建议候选保留 113 屏/1,138 区域的原文上下文，8,351 条关联含 5,821 个新共享 ID 索引和 2,530 个旧 ID 更新；跨来源 train/评估重叠 1,744、val/test 重叠 350，grouping 同任务 val/test 冲突为 0，各来源 split 均保持。GROUP 是原始带框标签，无配对 ID，未推断成员、空间顺序或控件—文字配对；发布者处理代码只读未执行，目录名与论文任务名的映射仍未确认。五项测试、全字段/几何/旧上下文引用/SHA 回查及重复零下载不变检查通过；3 个全源零面积框保留。无新建议、独立设计或票数，原文件计数不变。继续 [iconnet val/test 固定文本计划](20261031-rico-iconnet-eval-plan.json)，先核实际标签再整理来源索引。

[RICO iconnet 原标签与语义标注坐标关联](../../catalog/iteration-20261031-rico-iconnet-context-001.json)：两份已核对 blob/SHA 的文本新增读取 13,749,302 字节，复用通知 25,610 字节；8,489 屏/69,722 区域/73 原标签。116 屏/944 区域的原文关联到 385 条既有建议候选；15,798 条既有语义元素均能按精确屏幕 ID 与原数值坐标找到来源关联，候选多义行数为 0，选定上下文中含 182 条此类关联。标签名不能替代语义：加号/叉号等保留不同功能词；所有逐条关联、标签原计数、近邻排除、旧引用、许可/脚本/输出 SHA 与反向连接覆盖检查通过，七项测试及重复零下载不变检查通过。8,489 条 ID 关联更新 8,377 个旧索引并新增 112 个共享 ID 索引，train/评估及 val/test 跨来源重叠分别 1,766/351；11 个全源零面积框保留。不据坐标或标签推断像素、原始配对 ID、人类偏好或视觉训练就绪状态，原文件计数不变。继续 [已核对内容许可的排版/配色/间距/布局原文知识计划](20261031-govuk-guidance-prose-plan.json)。

[新的原文知识来源候选](20261031-govuk-guidance-prose-plan.json)：GOV.UK Design System 的内容页明示 OGL v3，Crown copyright 与来源固定提交已核对；10 个小文本路径计划 36,227 字节，其中 4 份共 6,822 字节已通过连接读取并验证 Git blob。该新增候选只覆盖原文指导，不包括字体/品牌等第三方原件，不计新增设计或投票；代码 MIT 与内容 OGL 证据分别记录。[Pick-a-Pic 无图片版本访问边界](20261031-pickapic-no-image-access-boundary.json)：两条发布者链接的公开元数据请求为 401，版本和数据许可未建立，未取原始标注、切换镜像或更改身份；原有 HPDv3 复用关系保留，不相加规模。

[GOV.UK 原文排版/配色/间距/布局知识](../../catalog/iteration-20261031-govuk-guidance-prose-001.json)：七页正文源文件 30,452 字节，与固定 blob/SHA 全符；连同通知等 10 个文件总计 36,227 字节，本批只新增读取 29,405 字节，复用先前 6,822 字节，不再重复计来源候选。提取 91 条唯一原文知识、96 个来源段落位置（含 5 个短上下文连接段），54 条字面主题索引复用 prepare_distillation；全部 Unicode/UTF-8 区间、标题、相邻段落、文本/脚本/输出哈希与 113 行正文覆盖独立核对，重复零下载/不变检查通过。五项文本适配测试及三项元数据发布保护测试通过。OGL 内容许可、Crown/GDS 署名、来源条件及资产例外分别保留；标准许可正文 6,220 字节从固定 SPDX 版本验证，官方许可 URL 返回 403，未声称取得该 URL 字节。GDS Transport 的域名条件和 GOV.UK 使用语境不改写成普遍审美规则，未下载字体/品牌原件或训练权重。58 个模板/代码/静态表格源块仅保留哈希定位，接续 [4 个已缓存字号与间距表格](20261031-govuk-guidance-static-tables-plan.json) 的离线字面数据解析。

[既有 GitHub API 元数据发布证据](../../catalog/metadata-api-publication-20261031.json)：普通 Git 推送缺少用户名后，现有授权通过官方 Git Data API 提交了与本地完全相同的提交/树；PR #83 正常合并，33 个文件 29,610,256 字节已全部回读核 SHA。不读取/替换凭据或改环境，未写 main 引用，发布器仅处理经过审阅的派生元数据/代码，仍经任务 PR 与最新 head 合并。此证据不表示 Releases 上传身份恢复，不提升原文件计数。

[GOV.UK 字号与间距原始表格](../../catalog/iteration-20261031-govuk-guidance-tables-001.json)：离线解析 4 张已缓存原表，保留 119 个单元格、34 个来源行与 32 份结构化知识；两组大小屏相同字段按内容去重，但各自标题、来源位置和条件关系完整保留。所有原值、单位、行列序与 Unicode/UTF-8 偏移经独立 AST 数据遍历和 XML/正则定位回查，4 项边界测试及重复不变校验通过；未执行模板、下载原件或增加投票/设计/原文件计数。下一项 [功能色与网页色板固定数据](20261031-govuk-functional-palette-plan.json) 已单次读取并核对 9,037 字节 JSON/模板，网页内容 OGL 及数值对应已核对；保留 Print 隐藏状态和语义变量用途条件，不据颜色值取得品牌使用权。

[GOV.UK 功能色用途与网页色板关系](../../catalog/iteration-20261031-govuk-guidance-colours-001.json)：离线核对 21 条功能色用途、68 条色板变体及 7 条原始备注，89 个来源位置对应 69 个 RGB 值；4 个数值与既有颜色索引形成 20 条精确关联，保留全部角色关系和各来源许可。原文条件、字段缺失、Print 隐藏状态、JSON 字符/字节偏移均独立回查；未执行模板或公式，不视为通用配色、可达性认证或人类票数。3 项边界测试及重复不变检查通过，原文件计数不变。下一项 [USWDS 原始排版/间距指导与数据候选](20261031-uswds-type-spacing-qualified-plan.json) 的文档仓库明确 CC0，固定 12 份小文本计划 59,127 字节，已读取并核对其中 3 份 10,593 字节；发布者的目标 px 不等于字体归一化后的最终 rem，不扩张到字体/品牌等第三方原件。

[USWDS 原始排版/间距目标值与条件](../../catalog/iteration-20261031-uswds-type-spacing-001.json)：12 份小文本共 59,127 字节，新增读取 48,534 字节，复用 10,593 字节；5 个 YAML 表实测 91 行/195 个字段。24 段原文条件、9 条精确类型的主题默认值关联和 7 条既有主题规则命中保留来源位置。字距/行长正文各宣称 6 条，原表各 7 条（含 auto/none 原项），差异分别记录且原因未知；不重写声明或条目。保留字符串引号、数值/布尔/空值边界、负单位和未执行的原文链接，目标 px/行高不当作最终渲染值。5 项适用测试、全字段/源位置独立重建、许可/脚本/输出 SHA 与重复零下载不变校验通过，无新设计、投票或原文件归档计数。接续 [4 份已核对的字体角色/归一化/回退/字重元数据](20261031-uswds-font-metadata-plan.json)，新增 2,427 字节小文本单列计数，不下载字体原件、不执行模板。

[USWDS 字体角色/回退/字重原始关系](../../catalog/iteration-20261031-uswds-font-metadata-001.json)：复用 2,427 字节固定文本，42 条来源记录/110 个原始字段建立 38 条关系；7 个 false 默认项仍为布尔值且不虚构目标。10 个字体条目、6 类/5 角色、4 个完整回退栈和 9 个系统/7 个主题字重均保留原文类型、可选字段、词元和 Unicode/UTF-8 定位。4 条既有家族名称精确关联仅指名称，不证明文件、版本、许可范围、度量或渲染相同；不模糊替换 Source Sans Pro 等未匹配名称。3 项边界测试、全部源字段/反向关系/先前引用/许可/脚本/输出 SHA 与重复不变校验通过，未取字体、执行公式或提升正式字体/原文件计数。接续 [4 份配色数据与指导固定文本](20261031-uswds-colour-metadata-plan.json)，新读取 62,875 字节单列核对；gray-90 在原表不同集合有两个 hex，两个定义都保留，transparent 不转为不透明 RGB。

[USWDS 配色原始定义、用途候选与原文声明](../../catalog/iteration-20261031-uswds-colour-metadata-001.json)：复用 62,875 字节固定文本，完整核对 561 行/1,124 个字段；471 个六位 hex 出现位置对应 459 个 RGB，22 个布尔 false 与 1 个 transparent 均无不透明 RGB 别名。68 条默认值关系保留所有同名候选；27 条状态色按原文的 system 范围关联，3 条跨集合异值候选与 gray-90 的两个原定义均保留。26 段原文知识与 38 条字面主题索引保持来源条件，色级/对比/可读性/健康及情绪声明只是发布者原文，未独立认证或改写为普遍规则。9 个 RGB 与既有索引形成 18 条精确数值关系，原用途和许可不合并。4 项边界测试、全源字段/类型/偏移、候选/冲突/别名/旧引用、原文与 SHA 独立回查及重复不变校验通过。接续 [主题色范围证据覆盖层](20261031-uswds-theme-scope-overlay-plan.json)，新增 10,427 字节指导正文已按固定 blob 核对，补齐 30 条已有主题默认值的来源范围；旧成果冻结，不新增原文件或票数。

[UICrit 原文标记变体训练候选](../../catalog/iteration-20261031-uicrit-marker-variants-001.json)：优先补完既有可用标注。旧规则只接受 `The expected standard is that`；在未分段的 3,005 条归属覆盖层候选中，使用独立、保守的 `The expected standard is` 原始前缀适配器得到 2,798 份不重复训练候选、8,394 个精确原文片段和 5,025 条既有主题规则命中。旧 3,054 份任务与解析器/索引完全冻结，累计 5,852 份不重叠结构化候选；另 207 条保留待核（201 条标记缺失/重复、5 条额外前缀、1 条空段），不猜补或择取重复标记。原始 to/that/逗号/拼写/换行及 Unicode/UTF-8 区间均保留，所有任务、标签、评分行、框与 null 划分已逐条回到固定 CSV 独立核对，3 项边界测试与重复零下载不变检查通过。原文中操作指令只是数据，不执行；显式 LLM 前缀冲突及错位来源仍排除，作者和缺失图片未独立验证。不新增评论、投票、截图或原文件归档计数。接续 [剩余原文标记证据核对](20261031-uicrit-held-marker-review-plan.json)，已许可的主题色范围覆盖层继续保留为可推进项。

[UICrit 已核对标题家族的新增候选](../../catalog/iteration-20261031-uicrit-marker-variants-002.json)：只处理上一批仍待核的 207 条原文，按已观察到的空白、拼写、layout/design 和 fix-it/address-this 标题家族，再得到 139 份不重复训练候选、417 个原文片段及 286 条字面主题命中。原始 tandard/he、双空格和换行都留在标记记录中，没有改成标准拼写；for icons 等适用语境保留在原文输入字段。旧 5,852 份任务和所有旧适配器冻结，累计 5,991；68 条继续待核（62 条缺失/重复、5 条额外前缀、1 条空段），不选择重复标记或猜造目标。4 项边界/父版本测试、独立词序与空白解析、全部固定 CSV 原文/标签/任务/评分/框/null 划分/位置与 SHA 回查及重复不变检查通过，零新增下载。标题角色是有原文证据的结构解释，不是作者、视觉或审美正确性的独立认证，不新增评论、票数或原件。立即接续已核对的 [主题色范围覆盖层](20261031-uswds-theme-scope-overlay-plan.json)，保留完整 60/30/10 的非 base 条件与原图文边界。

[USWDS 主题色范围证据与条件原文](../../catalog/iteration-20261031-uswds-theme-scope-001.json)：复用固定的 10,427 字节正文，新增 30 条已有主题默认值到同名 system 定义的独立来源证据关系、6 段完整原文知识和 6 条字面主题记录。60/30/10 的非 base 条件、neutral base 可以占主要色调的例外，以及可缺省色级/false 设置全部保留；原文不是普遍配色定律。旧 561 行、459 个 RGB、68 条默认候选与两个 gray-90 原值冻结，2 条跨集合异值主题引用和 1 条 own-value/default 并存均保留，未确认运行时或 Sass 优先级。4 项边界测试、完整段落/条件/所有 30 条来源与目标记录 SHA 独立回查及重复不变校验通过，构建零下载、零新增 RGB/原件/票数。接续 [固定布局栅格正文](20261031-uswds-layout-grid-plan.json)，该 18,335 字节小型文本已核对原版本、文档项目 CC0 授权与 Git blob，尚不计为新训练成果。

[USWDS 栅格布局条件与原始静态表格](../../catalog/iteration-20261031-uswds-layout-grid-001.json)：复用已核对的 18,335 字节固定文本，蒸馏 17 段原始指导/完整嵌套列表，保留 min-width 响应式范围、无默认 gutter、容器边距/最大宽度和可定制条件。5 行原始 utility 表格保留 3 个表头与 15 个正文单元格，内嵌 span/code/br、05 原拼写、缺省 caption 及 data-title/表头词不同均不修补；原文 example of and  in-depth 的拼写也不改写。17 个来源标题语境和 18 条字面主题记录均有精确 Unicode/UTF-8 区间。4 项静态语法边界测试、独立 XML/原文切片/完整段落与旧知识去重/SHA 回查及重复不变验证通过。示例不执行，不宣称实际渲染、通用海报规则或新增设计/图片/票数。接续 [响应式文档范围与既有间距关系](20261031-uswds-responsive-scope-plan.json)：4,573 字节固定小型说明已核对，关联九个旧间距行；两个动态模板表格不作为静态结果读取。

[USWDS 响应式条件与既有间距引用](../../catalog/iteration-20261031-uswds-responsive-scope-001.json)：复用固定的 4,573 字节来源，新增 3 段完整原文、3 份字面引用证据及 9 条旧间距记录关系，原宽度和 token 词面均不改写。mobile-lg/tablet/desktop 只标为原始三名称列表成员，运行时启用状态保持未知；末段保留 page.utilities 的原始条件与未定义 map 项维持默认值的语境。两个动态表格和两个示例代码块仅记录未执行/未渲染区间，未生成模板结果，既有主题规则零字面命中亦如实保留。4 项证据/嵌套条件边界测试、全部原文/组路径/名称列表/条件/九个目标行/排除区间/SHA 独立回查及重复不变检查通过，零下载、零新增宽度/原件/票数。下一项优先 [新增 UICrit 候选与既有标注上下文补联](20261031-uicrit-additional-existing-context-plan.json)：已对冻结输入 SHA 做预检，2,937 份后续候选中初步有 2,141 份可形成 3,504 条精确 RICO ID 引用，尚待完整独立关系核验；不重采或复制旧上下文。

[新增 UICrit 候选的既有上下文补联](../../catalog/iteration-20261031-uicrit-existing-context-backfill-001.json)：对后续两批 2,937 份候选新增 3,504 条精确 RICO ID 关系，引用 1,085 份已冻结上下文并解析 189 条已有语义元素引用，覆盖 2,141 份候选；原 3,054 份任务及所有来源行均未重写或复制。每条任务/上下文/元素指针保留记录 SHA、来源许可与官方划分，187 份跨来源 train/评测上下文和 18 份 val/test 上下文并存情况原样标记，不给 UICrit 指定划分，不宣称像素、作者、框配对或图像训练就绪。5 项身份/前导零/重复/归属/划分边界测试、全部关系正反向完整重建和 SHA 独立核验通过；相对路径问题在验收前修正，未验收草稿留存且五个关系数据分片 SHA 不变，重复构建仅校验不生成。没有新增评论、训练候选、票数、原文件下载或归档计数。接续 [现有许可缓存的上下文缺口](20261031-uicrit-cached-context-gap-plan.json)：9 个既有原始元数据 blob 已核对，六个来源切片中有 127 份真正尚未物化的所需标注，可新增 581 条关系并覆盖另外 297 份当前未联候选；499 的预期剩余数不代表原始数据不存在。

[UICrit 已许可缓存的真正上下文缺口](../../catalog/iteration-20261031-uicrit-cached-context-gaps-001.json)：只物化六个既有来源切片中尚未进入旧上下文集的 127 行，原始序列化标注、空列表、列表顺序、重复元素、几何异常与官方划分/许可均保留；新增 581 条精确 ID 引用和 397 条任务索引增量，使另外 297 份后续候选有可追溯标注。后续两批覆盖 2,438/2,937、累计 4,085 条关系，499 未匹配只是当前核对范围的状态。26 条旧全局坐标关系仅按记录 SHA 复用，没有重建旧关系或声称像素相等；累计 238 份跨源 train/评测和 18 份 val/test 上下文情况继续标记。5 项字段/不透明标签/空值/重复/几何/语义边界测试、全部原始字段和真正缺口选择/正反向关系/旧指针/SHA 独立回查及重复不变检查通过，零原文件重采、零新票数/训练候选/原件归档。

[新来源资格证据](20261031-new-design-sources-qualification.json)：新增 2 条候选记录，其中 Cooper Hewitt 固定 2017 版本明确以 CC0 释放馆藏元数据、明确排除照片授权；已核对 10 份小文件/27,706 字节，下一项 [两张海报与人员/角色/配色元数据](20261031-cooperhewitt-poster-metadata-plan.json) 可离线推进。海报类型的 3,327 是原发布者计数，不是已收录设计/原文件数；显示尺寸与 raw 尺寸矛盾、原角色/空值/末尾空格键名和图片引用的范围均保留。超出 2 MiB 的类型总树未保留或计完整数量，改用经核对的固定 ID 路径。DreamSim/NIGHTS 固定来源文档已核对 19,386 字节，但 MIT 只明确覆盖软件及文档，数据/票数授权仍待核；20,019 过滤三元组与约 100,000 预过滤三元组不能相加，任务是感知相似性而非美感优劣。没有下载其数据、图片或模型，也不执行来源中的下载/联系指令。

[Cooper Hewitt 首批海报原文与来源关系](../../catalog/iteration-20261031-cooperhewitt-poster-metadata-001.json)：复用固定 CC0 元数据 10 文件/27,706 字节，物化 2 张海报、3 人物、3 角色、1 类型共 9 个来源实体及 92 个选定字段；6 条原文知识、10 条人员角色关系、2 条海报类型关系、6 个来源自身配色值与 18 个来源 nearest-name 字段分别保留。15 个尺寸变体只是 3 个发布者图片 ID 的元数据引用，未下载图片或取得其授权；海报类型 3,327 的字符串计数、尺寸显示/raw 数值矛盾、空值、原数组顺序、url 尾随空格键与 Artist/Designer/Manufacturer/Donor 等角色都不修补或归并。RGB 仅作数值别名，6 个自身颜色与核对的旧索引零精确引用，不把 nearest-name 当实际颜色或人类和谐评价。5 项边界测试、独立标准 JSON 词法区间/92 字段/全部原文/关系/许可/颜色/计数/源 blob 与 SHA 回查及重复不变验证通过，蒸馏零下载、零新原件/独立设计/票数。接续 [第二批的版本化增量适配](20261031-cooperhewitt-poster-metadata-002-plan.json)：另 10 个新元数据文件/19,634 字节已核对，复用旧类型/Designer 角色，不重新生成它们；区分 Featured Artist、Designer 与 Photographer，新增角色可单独补联旧端点。Art Chantry 简介显式包含 MoMA P.S.1 的外部引文，该字段仅保留哈希/来源待核，不把未建立权利范围的长引文直接算作 CC0 训练知识。

[Cooper Hewitt 第二批海报与人物增量](../../catalog/iteration-20261031-cooperhewitt-poster-metadata-002.json)：已校验的新元数据 10 文件/19,634 字节离线物化为 10 个新实体/100 个选定字段及 7 条原文知识、9 条人员角色关系、9 个自身配色观察与 27 个单独 nearest-name 字段。旧 Poster/Designer 实体与前批全部输出冻结复用；新 Donor 角色以两条旧关系哈希绑定的增量补联端点，旧关系不改写。20 个尺寸引用仅关联 4 个发布者图片 ID；Art Chantry 外署名引文字段只留哈希/来源待核，不复制其长文本。4 项适用边界测试、独立全部源字段/标准 JSON 区间/关系/引用/字段待核/许可/哈希审计及重复不变验证通过。继续 [11 张海报的排版、网格与设计角色资料](20261031-cooperhewitt-poster-metadata-003-plan.json)：23 个固定小文件/84,467 字节已核对，7 个人物或公司、5 个新角色明确保留；不从标题出现 Paul Rand/Wim Crouwel 推断设计师，Ralph Schraivogel 外部引文简介字段待核而其独立馆方海报说明仍可处理。没有新增候选、原文件、图片、独立设计计数或人类票数。

[Cooper Hewitt 排版/网格海报增量](../../catalog/iteration-20261031-cooperhewitt-poster-metadata-003.json)：固定 CC0 小元数据 23 文件/84,467 字节复用为 11 张海报、7 个人物或公司、5 个新角色的 23 个实体/326 字段，27 条原文知识与 19 个字面主题命中、38 条原角色关系、46 个自身 RGB 观察/138 个单独最近色字段。75 个尺寸 URI 仅对应 15 个发布者图片 ID；Wim Crouwel 标题仍按原关系关联设计师 Philippe Apeloig，Graphic Designer 与 Designer 分开，源描述中 2001/元数据日期 2011 及原拼写均不修补。新 Client 定义以一条旧关系 SHA 绑定的引用补齐旧 Client 端点，原 ID 与角色名一致；Ralph Schraivogel 包含外部引文的简介字段单独待核，其独立馆方海报说明仍保留。全部字段/原文/原区间/关系/引用/持有范围/许可/旧源与脚本/输出独立校验及重复不变验证通过，无生产脚本变更。继续 [15 个海报的可追溯训练上下文引用与字面 accession 关系索引](20261031-cooperhewitt-reference-contexts-plan.json)，不重复复制原文或新增独立素材/票数计数。

[Cooper Hewitt 原文训练上下文引用](../../catalog/iteration-20261031-cooperhewitt-reference-contexts-001.json)：三批已验证资料中 42 个实体和 40 条原文知识只校验与引用，不计新增。15 个海报元数据训练上下文连到 32 条对象原文绑定、16 条人物知识绑定和 57 条人员角色上下文；按原始 ID/角色名/显示名三元组保留 15 个分类，引用 3 条已存在端点增量并保留 2 处外部引文字段待核。独立字面查找核实一条完整 accession 原文引用，保留目标记录 SHA 及 Unicode/UTF8 区间，不推断视觉影响、身份或像素相等。3 项边界测试、全部上下文/原文/人员角色/引用图/旧源脚本与新输出哈希独立审计及重复不变验证通过，未复制原文、生成问答或偏好标签。立即继续 [下一批十张海报与六个人物/公司](20261031-cooperhewitt-poster-metadata-004-plan.json)：16 个固定小文件/56,855 字节已核对，空简介原样保留，两张 Santa 和两张 GARBAGE 仍按源 ID 分开，原文/RGB 按哈希复用而不声称新增独立设计；标题 Paul Rand 的 Art, Play, Design 保留实际 Designer/Donor Kenneth Hiebert。

第二轮逐字段审阅补充：上述第四批 Quality 海报的 description 转录整段署名 Paul Rand 的文字，独立段落权利范围尚未核实；已按精确源值 SHA 与 JSON 指针加入单字段待核，不复制这段长转录为新增 CC0 训练知识。六个人物/公司简介仍为原始 null；其他可用馆方字段独立处理。

[Cooper Hewitt 第四批海报元数据](../../catalog/iteration-20261031-cooperhewitt-poster-metadata-004.json)：复用固定 CC0 小元数据 16 文件/56,855 字节，新增 10 个海报源记录和 6 个空简介人物/公司，共 262 个选定字段、13 条馆方原文知识、34 条原角色关系、31 个自身配色观察与 93 个单独 nearest-name 字段；其中一个自身 RGB 引用旧数值记录，仅 30 个新 RGB 记录。60 个尺寸 URI 仅对应 12 个发布者图片 ID。Quality description 整段署名 Paul Rand 的转录按源值 SHA/JSON 区间保留字段待核，未复制为知识；未将 null 补写为描述。两张 Santa 与两张 GARBAGE 按不同源 ID 保留且不计新增独立设计；Art, Play, Design 的 Designer/Donor Kenneth Hiebert 与标题里的 Paul Rand 不混同，GARBAGE 所有原 co-designers 与公司 Donor 关系保持。冻结适配器未改动，独立完整字段/区间/原文/引用/复用 RGB/许可/旧源与输出哈希及重复不变验证通过。继续 [只为新十张海报建立训练上下文引用增量](20261031-cooperhewitt-reference-contexts-002-plan.json)，旧 15/57 上下文不重做，不虚构无可用对象原文的训练目标。

[Cooper Hewitt 训练上下文引用增量](../../catalog/iteration-20261031-cooperhewitt-reference-contexts-002.json)：只新增 10 个对象/34 条原始人员角色上下文、13 条对象原文/12 条人物知识绑定及 5 个角色索引引用增量，旧 15/57 上下文冻结。3 个对象以无可用原文目标的事实引用类型保留，Quality 长署名转录仍仅字段待核；原知识和素材不重复计数。3 项新选择完整性/旧端点禁止覆盖/独立源增量要求测试、全选择/缺席/引用/原文可用性/字面关联增量与旧源脚本输出独立验证、重复不变校验通过。继续 [字体与字形教育海报的固定元数据增量](20261031-cooperhewitt-poster-metadata-005-plan.json)：22 个新小文件/69,995 字节已核对，12 个对象、8 个人物/公司、Firm 与 Co-Designer 两个新角色；相同描述与同标题 NR.1/NR.5 按原文哈希复用而保留每条对象/人员关系。六个出版物铭文长转录和 Weingart 简介中的明确转录段落共 7 字段单独待核；独立馆方说明/Marian Bantjes 原简介另按元数据范围处理，不下载字体/图片、不执行源出版订购说明，也不将字体比较描述当作已独立测量或新字体授权。

[Cooper Hewitt 字形与排版教育原文](../../catalog/iteration-20261031-cooperhewitt-poster-metadata-005.json)：复用固定小元数据 22 文件/69,995 字节，12 个对象、8 个人物/公司和 Firm/Co-Designer 两个新角色共 334 字段；16 处原文按精确文本 SHA 合并为 11 条唯一知识，全部对象/原文来源关系和 30 条人员角色关系分别保留，新增 32 个自身 RGB/96 个独立最近色字段。45 个尺寸 URI 只对应 9 个发布者图片 ID。重复通用描述与 NR.1/NR.5 同标题来源按原文哈希复用，不按标题或图片路径推断独立设计；一份 NR.5 中的 Philip Burton 关系保留。六个长出版物铭文转录和明确引用源对象铭文的 Weingart 简介共 7 字段仅保留来源哈希待核，单独馆方说明和 Marian Bantjes 原简介另按元数据范围保留。完整独立源字段/区间/去重/角色/颜色/许可/旧源脚本与新输出哈希及重复不变验证通过。

[新原始偏好源：Simulacra Aesthetic Captions](20261031-sac-original-annotations-qualification.json) 固定 `JD-P/simulacra-aesthetic-captions@5b78f9eee45698ba8629fbaa461952952433553d`，发布者明确将提示词、输出和评分以 CC0 释放，许可证据来自数据发布说明。原生图片/模型未下载；只读注释索引 44,748,800 字节已完整核对 Git blob、SHA-256、SQLite 完整性。实际表含 40,385 条生成记录、238,892 个图像引用/路径记录、176,939 条评分观测、7,983 个调查答案行和 12,648 条放大选择；34,247 个不同的原始提示词字符串另计，不把发布者约数、生成次数、唯一文本、评分或原件混为一数。397 个源调查组含 376 个完整 20 题组及 21 个损坏组，调查组不等于已认证独立投票者；1,106 条评分和 148 条生成记录缺少对应调查组，原值保留。24,419 个调查组/图像组合有多条评分，其中 21,211 组评分值矛盾，5,566 个完全相同值组包含不同原始 rowid；均不能按最新/均值覆盖。调查表键是 `(id,qid)`，按调查行直接连接会放大评分，路径 rowid 与图像 ID 也不能按位置对齐；生成 ID 0、生成者与评分者、两种 method 命名空间和原 verified 字段均保持原义。SQL 汇总与独立 Python 全行流式复核一致。早期约 4,000 条评分被 LAION-Aesthetics 复用，不再当作独立新票；放大选择另计且不能直接当成评分或偏好对。云端新注释缓存 1 文件/44,748,800 字节与许可文档 1 文件/16,685 字节分别记录，旧队列未恢复/提升，同库验收原件及新归档包均为零。下一项 [512 行可追溯注释关系审阅切片](20261031-sac-rating-review-001-plan.json) 跨 100 个原始来源类别，保留总体类别计数；这是确定性覆盖审阅样本，不是随机/总体代表样本，尚未物化为训练关系，也不把完整 SQLite 或原始大表塞入 Git 替代 Releases。

[SAC 原始评分关联审阅切片](../../catalog/iteration-20261031-sac-rating-review-001.json)：复用完整 SHA/Git blob 已核对的固定 SQLite，跨 100 个原始类别物化 512 条评分观测，关联 144 份去重提示词、150 个生成上下文、436 个图像元数据引用、21 个完整保留的问卷组和 28 条另计放大关联；5 条字面主题引用复用既有规则。生成 ID 0、评分者与提示词作者、路径 iid 与图像 id、生成/放大 method 命名空间分别核实。272 条评分的问卷元数据完整，160 条异常、80 条缺失，均不修补或删除。每条原始 rowid/评分/verified/类型/哈希与全部源连接由独立只读审计复核，54 组切片内矛盾评分仍逐条保留；4 项源粒度测试和重复仅哈希校验通过。审阅切片不是随机/总体代表样本，176,939 是源总体观测数，不是已蒸馏样本数；原始库、全表、图片及模型均未进入 Git，没有新增原件或偏好对。下一项 [全来源重复与矛盾范围覆盖层](20261031-sac-review-integrity-001-plan.json) 的预检发现这 436 个源 sid/iid 组合实际关联全源 599 行，87 行在切片外；全源存在矛盾的 116 组影响 189 条已选评分。该新证据尚未物化为覆盖层，后续只添旧样本的哈希绑定分类引用与全源计数/成员哈希，不导出切片外原始大表、不重写旧评分。

[SAC 全来源评分完整性覆盖层](../../catalog/iteration-20261031-sac-review-integrity-001.json)：扫描固定注释索引全部 176,939 行，仅为已有 512 条样本补充 436 个源 sid/iid 组合的分类与哈希引用。全源相关 599 行含 87 条切片外观测；116 组原分数矛盾影响 189 条已选评分，3 组同分重复、317 组单行；62 组矛盾在仅切片视图中不可见。各组原 score/verified 联合分布、原始 rowid 与类型化内容哈希序列均保存证据，切片外原始行不导出，512 条原始样本不重写、不重新计数。四项跨切片矛盾/verified 与分数区分/重复行号/身份顺序边界测试、独立全源 SQL 分组与成员哈希及全部引用分类核查和重复不变验证通过。完整问卷、同分或单行均不等于认证人类身份、最终票意或图像训练就绪；新原始评分、来源、原件和偏好对计数为零。继续 [十二张字形教育海报的多父级上下文引用增量](20261031-cooperhewitt-reference-contexts-003-plan.json)，预检 12 对象/30 原角色、15 个对象原文发生位置和 6 个对象字段待核引用，旧 25 对象/91 角色与 Weingart 引文字段保持冻结，不重复制原文或推断新字体/图片授权。

[Cooper Hewitt 字形海报多父级训练上下文](../../catalog/iteration-20261031-cooperhewitt-reference-contexts-003.json)：同时校验两份冻结旧视图，旧 25 对象/91 角色不重做，只补齐 12 个新对象/30 条原角色。15 条对象原文绑定和 2 条人物知识绑定均为旧记录引用；六个长出版物铭文字段及十条 Weingart 人物引文字段关系继续待核，七个角色索引增量引用全部匹配的旧索引与旧增量，Firm/Co-Designer 和原姓名/显示名/次序保持。没有新增端点或完整 accession 关系，未复制原文或重计素材。四项多视图范围并集/重复对象角色/旧索引增量/非空未来覆盖层拒绝测试、独立五批来源与两旧视图及完整新增引用图/区间/许可/全部 SHA 核验和重复不变检查通过；当前适配器只处理已核对的无旧端点/字面覆盖层状态，未来若出现非空状态会明确停止供版本化补齐，不静默遗漏。继续 [USWDS 字体家族与字重原文说明](20261031-uswds-font-guidance-plan.json)：两份同一固定版本 CC0 文档通过连接的 GitHub 回读并核对 19,149 字节/Git blob/SHA，十四处完整原文与五份动态表格来源片段可关联三十七条旧字体元数据。此处仅固定后续选择，不计新知识或新字体；unused types false、First/Then 顺序、alternate 原词与 alt 原 token 分别保留，不执行模板/字体导入/示例或赋予外部字体许可。

[USWDS 字体家族/字重原文说明](../../catalog/iteration-20261031-uswds-font-guidance-001.json)：复用 19,149 字节固定 CC0 文档，十四处完整正文/lead 分别保留原始条件、标题、链接/行内代码及 Unicode/UTF8 区间；First/Then 与未用类型设 false 不裁剪，alternate 原文不静默改为 alt。五个动态表格仅按原始 for/assign 字面分组关联三十七条冻结字体元数据，不生成表格或推断活跃设置、字体许可、实测指标。新增四条字面主题引用，零新字体元数据/原件/票数。五项段落条件/格式前缀/精确命名空间/重复记录/多循环边界测试、独立十四原文与全部旧类型记录/模板片段/源许可/SHA 核验及重复不变检查通过。

[Google Fonts Knowledge 新内容范围资格](20261031-google-fonts-knowledge-qualification.json)：复用既有正式字体仓库版本 `google/fonts@e7db6ca603fd4862010383ff17ffd6cc4ffac1c0` 的 `cc-by-sa/knowledge`，上级专用 README 明确整层内容采用 CC BY-SA 4.0，原文教育资源说明、完整法律文本与贡献者名录均已按固定 Git blob/SHA 核对；不是把字体 OFL 或代码许可当作文章许可。新增一个未见的内容范围资格记录，独立仓库/字体数据集和字体家族均不增加。只缓存十一份小文本/44,884 字节，其中三篇正文和三份课文元数据已读取；两个候选目录仅观察 13+2=15 条文章路径，不当作已采集全文或全库规模，目录元数据字节另计。三篇共十七份图引用、三条原图注均为文字/路径，未下载图像/SVG/字体/视频/书籍。一段明确转录 Jason Santa Maria 著作的长引文仅留精确哈希区间待核，三个编辑 TODO 不作为训练知识；同设计师课文的 next_lessons 自指边保留，不自动修复。作者/评审是原文署名元数据，不是审美票数。立即继续 [三篇字体搭配原文与作者/图示关系蒸馏](20261031-google-fonts-knowledge-pairing-001-plan.json)，按 CC BY-SA 保留署名与相同方式共享；条件、语法和原次序不改写，不制造偏好对或原件计数。

[Google Fonts Knowledge 三篇搭配原文](../../catalog/iteration-20261031-google-fonts-knowledge-pairing-001.json)：复用固定 CC BY-SA 4.0 的十一份文本/44,884 字节，蒸馏二十九条完整原文及全部二十九处来源，三份文章上下文保留标题与原始条件、十四个贡献者记录/十八条作者或编辑评审关系、十三条模块课文链接/八条导航边/十一条来源主题。十七份图引用与原始 alt、三条原图注只是来源文字，未读 SVG 或检查像素；同名 thumbnail.svg 按完整文章源路径分开。六组原名搭配是作者建议，仅两条精确引用旧正式字体档案，不是偏好票。长外部书籍引文和三个编辑 TODO 以哈希区间待核/排除，文章有序上下文显式保留这些缺口；原始 next_lessons 自指边、语法与次序不修补。六项字面字段/空值/Unicode/注释引文与图块排除/明确搭配标题/同名资产路径边界测试、独立 Protobuf 字符串解码/HTML 事件/完整行段重建及全部署名/引用/许可/原文/SHA 核验和重复不变检查通过，十七条字面主题命中另计，零新字体档案、原件或票数。继续 [既有 source-only 字体档案引用补联](20261031-google-fonts-knowledge-source-profile-links-001-plan.json)：仅从全部七十七份已验收元数据批次预检出八条新的精确同名字体档案指针，不重采、不重计旧资料；Epilogue 和 Quattrocento Sans 在当前正式/已物化 source-only 范围仍未匹配，不代表上游不存在或许可缺失。

[Google Fonts Knowledge 既有字体档案补联](../../catalog/iteration-20261031-google-fonts-knowledge-source-profile-links-001.json)：全部七十七份已验收 source-only 元数据及三百三十四个正式档案按既有 SHA 校验后，只增加八条同版本精确同名引用和五个搭配索引增量；六组原建议、两条正式档案引用、原文与旧字体记录均不重写或重计。Epilogue/Quattrocento Sans 仍仅在该范围未匹配，不指称上游或许可不存在，不模糊配对。四项原名大小写/正式与 source-only 命名空间/重复或歧义/旧记录防重边界测试、完整独立正反向引用与源版本/SHA 核验通过；历史计数的整数 0 与可用性布尔 false 分别按原类型验证。验收前初稿已留存云缓存，压缩重复历史元数据及补齐版本检查后的三份引用数据逐字节未变；最终重复构建仅校验哈希。零新字体档案、知识、原件或票数。继续 [字重与 Grade、字宽、光学尺寸三篇原文增量](20261031-google-fonts-knowledge-weight-width-optical-001-plan.json)：同一已授权内容范围六份新小文本/17,588 字节已按固定 Git blob/SHA 核对，五份旧许可/模块/贡献者文档只复用不重采；预检新原文与十二份图引用/两条原图注尚不计新训练成果。外部书籍引文与 TODO 各一处独立待核/排除，保留软连字符、原 alt 重复 left/left 和多行图注，不读 SVG 或推断像素。

[Google Fonts Knowledge 字重、Grade、字宽与光学尺寸原文增量](../../catalog/iteration-20261031-google-fonts-knowledge-weight-width-optical-001.json)：三篇新指南新增 31 条唯一原文知识/31 个来源位置、3 个文章语境、2 个新贡献者语境及 11 条原始署名关系；五份旧许可/模块/贡献者文本和全部旧成果只校验哈希，五名既有贡献者直接引用。12 份图片路径/alt 与 2 条原图注为元数据，保留 alt 的 left/left 原词、多行图注和 screen/print、字宽命名、光学尺寸成本及阅读距离条件；一处带软连字符的外部书籍引文与一处 TODO 隔离，字重文章缺少 reviewers 仍缺少。新增 3 条旧模块成员和 1 条旧导航的独立精确目标解析，旧记录、自导航及未解析目标均未改写。五项边界测试、全部新原文/字段/图注/区间/旧引用/许可及输出 SHA 独立复建和重复不变检查通过；28 条字面主题命中不表示普遍审美结论。零新字体、像素、投票或原文件归档计数。继续 [情绪、可靠性与 x-height 原文计划](20261031-google-fonts-knowledge-emotive-reliability-xheight-001-plan.json)：六份固定小文本共 26,624 字节已核对，预检 44 段新原文尚未物化；三处第三方行内引文完整段落隔离、两个 TODO、独立 Markdown 图片和两种原列表须由新版本适配器处理，不重复发现来源或修改旧指纹。

[Google Fonts Knowledge 情绪、可靠性及 x-height 原文增量](../../catalog/iteration-20261031-google-fonts-knowledge-emotive-reliability-xheight-001.json)：三篇新指南新增 44 条完整原文知识/44 个来源位置、2 份原始列表/7 项、3 个文章语境及 25 条字面主题命中。19 条图片路径/alt 包括 1 条独立 Markdown 图片与 18 个 figure，9 条原图注均为元数据，独立图片没有进入正文；字体可靠性清单和内部文章引用列表保留不同原用途。5 个新贡献者语境与 13 个旧引用支撑 32 条署名记录；3 段含第三方引文的完整段落和 2 个 TODO 明确隔离。保留文化/受众/时间、Latin/典型度量、Pro 命名及书籍重绘示例的原条件和署名，不推定度量、兼容、可达性或普遍偏好。3 条旧模块成员和 1 条旧导航新增独立引用解析，旧 6 篇文章及先前解析均冻结。三项语法边界测试、全部源字段/原文/图注/列表/引用及输出 SHA 独立复建和重复不变检查通过；独立校验器的 figure 容器范围在验收前修正，产物字节未变。继续 [选字体清单与字体矩阵计划](20261031-google-fonts-knowledge-checklist-matrix-001-plan.json)：4 份固定小文本/40,047 字节已核对，矩阵原始 297 个 CRLF 从同一次连接响应恢复并通过 blob/SHA，未重复读取；下一批预检 79 个原文位置对应 78 个新文本及 1 个旧文本复用，尚不计新成果。嵌套清单、原 JPG 路径和命名差异均须用新版本语法保留；不下载字体/图片或增加票数、原文件归档计数。

[Google Fonts Knowledge 字体清单与矩阵原文增量](../../catalog/iteration-20261031-google-fonts-knowledge-checklist-matrix-001.json)：两篇指南新增 78 条原文知识，79 个来源位置中 1 个引用旧文本；四份完整列表保留 30 行、17 个顶层项、13 个子项及原数字/缩进/父项位置。矩阵原始 297 个 CRLF、28 个标题、38 条图片元数据（37 SVG/1 JPG）、31 条原图注和 HTML 链接均精确保留，不读取媒体。3 个新/5 个旧贡献者语境和 8 条署名保留两位原作者及评审角色；1 处外部书籍引文隔离，dynamic/rational 与 Fira Sans/Fira Code 两处原文差异分别绑定七份原始证据，不修补或当成人类票数。2 条旧模块成员和 1 条旧导航新增独立解析；旧 9 篇及所有旧图关系冻结。四项换行/嵌套/JPG/原引文边界测试、全部源字段/原文/列表/图注/措辞证据及 SHA 独立核验与重复不变检查通过。当前 Google Fonts 原文链累计 11 篇/182 条唯一正文/183 个来源位置是派生知识范围计数，不是新增字体、设计或 GitHub 原文件。继续 [网页字体指南与惰性视频原文计划](20261031-google-fonts-knowledge-web-guide-001-plan.json)：两份固定小文本/22,142 字节已核对；29 段正文尚未物化，4 段正文引文和 2 段视频访谈图注隔离，4 个 MP4 标签只记属性和来源路径，2 个非引文图注可保留原文。保留 grave (á)、Yuin Chen/Chien 原词及项目/字号适用条件，原 Google Design 链接只作发布别名，不计新来源、媒体或模型训练。

[Google Fonts Knowledge 网页字体指南与惰性视频标注](../../catalog/iteration-20261031-google-fonts-knowledge-web-guide-001.json)：新增 28 条完整原文知识/28 个来源位置，原“最初发布于 Google Design”句单独记录为来源别名，不计审美正文或独立来源。4 个相对 MP4 标签保留 16 个原始属性和位置，autoplay/muted 只是布尔属性存在状态；4 段正文引文与 2 段访谈图注明确隔离，另 2 段作者图注保留强调 Markdown/HTML 原文，图区分“存在但文字待核”与缺失/空值。保留 Charles Berret 原作者、8 条评审角色、8 个标题、29 条字面主题命中及项目/16pt 等原条件；grave (á) 和正文 Yuin Chen/评审 Yuin Chien 的两处原文证据不修补或合并身份。1 条旧模块目标新增独立精确解析，旧 11 篇和所有旧图关系冻结。四项惰性媒体/属性/引文图注边界测试、全部原文/HTML 事件/属性词面/来源区间/引用及 SHA 独立核验和重复不变检查通过；带 Unicode 前缀的测试在首次构建前纠正相对切片问题，未覆盖旧成果。原文链累计 12 篇/210 条唯一正文/211 个来源位置仅为派生知识范围，不含新媒体、字体或投票。继续 [可读性与可达性模块计划](20261031-google-fonts-knowledge-readability-accessibility-001-plan.json)：5 个固定小文本/37,614 字节已核对，69 段原文尚未物化；新模块、星号/短横/混合前导嵌套列表、PNG 原路径和两处 HTML/编辑占位排除须使用新适配器。读者差异、Latin 示例、临床统计及历史 WCAG 链接声明保留原文边界，不作独立认证或原文件计数。

[Google Fonts Knowledge 可读性与可达性新模块](../../catalog/iteration-20261031-google-fonts-knowledge-readability-accessibility-001.json)：新增原始模块/两条成员关系、69 条完整原文及来源位置、5 个贡献者语境/8 条署名、16 个标题和 60 条字面主题命中。8 份完整列表保留 41 项、1 行前导及两条嵌套 Incorrect/Correct 例子，0O/il1I/rn, m 字符、原字号/对比/单位条件和资源列表不改写或执行。18 条图片元数据含 15 SVG/3 PNG，12 条图注及 Intern Tights 原名保持原文，不做模糊字体别名、原件或可达性认证推断。1 段含 CAPTION 占位的完整段落和 1 段原智能引号 HTML 示例为惰性排除；读者/Latin/视力范围、临床统计及历史 WCAG20 链接声明均只是原文来源。旧 12 篇、旧模块与全部旧图关系冻结。四项新模块/重复 ID/嵌套前导列表/PNG/代码边界测试、完整原文/字段/引用/许可/输出 SHA 独立核验及重复不变检查通过。验收前排除项计数名修正为代码或编辑占位，初稿留存，17 份数据分片逐字节未变。原文链现有 2 模块/14 篇/279 唯一正文/280 来源位置是派生知识范围。继续 [Google Docs 字体说明原文计划](20261031-google-fonts-knowledge-docs-guide-001-plan.json)：两份新小文本/4,131 字节已核对，10 段正文尚未物化；复用旧 choosing_type 模块及两名旧贡献者，保留摘录 any 与正文 most/不支持字体的原声明差异，四条 SVG 仅为界面近似示意。资料中的点击、开标签、加字体等语句不授权用户应用操作；局部十五篇完成后继续原名到既有字体档案的可追溯关联，不把局部范围当成采集总体完成。

[Google Fonts Knowledge Docs/Slides 字体说明](../../catalog/iteration-20261031-google-fonts-knowledge-docs-guide-001.json)：新增 10 条完整说明原文/来源位置、4 条 SVG 界面近似示意引用、2 条署名及 1 条旧模块目标解析。按完整来源路径、版本和记录 SHA 复用原 choosing_type 模块和两名旧贡献者；旧 14 篇、另一模块和全部旧图关系冻结。摘录 any、正文 most 及不支持字体/颜色字体限制的三份原文证据保留，不修补声明或推定当前应用能力；点击、开标签、添加字体等始终是数据，未执行应用/浏览器操作。缺失标题/图注仍缺失。两项精确旧模块/歧义/记录哈希边界测试、全部字段/段落/图引用/缺省/旧目标/许可及 SHA 独立核验和重复不变检查通过。目前两模块 15 篇/289 唯一正文/290 个来源位置只覆盖已核对的局部候选，不代表发布者总量或总体任务完成。立即继续 [官方字体链接原名到既有档案计划](20261031-google-fonts-knowledge-explicit-name-profiles-001-plan.json)：只读已验收原文/图注和 334 正式/77 source-only 元数据预检 63 处原名，其中 46 处有同版本精确档案候选（11 正式/35 source-only）、17 处在该范围未匹配，尚未计交付。只处理带官方 specimen URL 的名称，排除旧标题搭配/待核引文/代码/alt 猜测等；不把 Slabo、Playfair、Source Serif 4 自动替换成相近名字，不新增字体、下载、原件、投票或来源计数。

[Google Fonts Knowledge 原文字体引用与档案增量](../../catalog/iteration-20261031-google-fonts-knowledge-explicit-name-profiles-001.json)：独立核对 349 个已验收正文/未隔离图注上下文，产出 63 处官方 specimen 链接原名（56 正文/7 图注）、46 条同版本精确旧档案引用（11 正式/35 source-only）、17 条限定范围未匹配和 21 条上下文索引；完整 Unicode/UTF8 位置、来源文件 SHA、记录 SHA 和两类档案命名空间保留。17 处未匹配不代表上游或许可不存在，Slabo、Playfair、Source Serif 4 等不自动替换相近名称。旧两模块/15 篇/289 唯一原文/290 来源位置、6 个标题搭配和 10 条旧档案引用均冻结，无新增字体、独立设计、正文样本或投票。四项边界测试、独立全量链接/源位置/引用/索引重建及 SHA 复查通过。下一批 [行高、行长与字距原文计划](20261031-google-fonts-knowledge-using-type-spacing-001-plan.json) 与 [固定 using_type 路径许可记录](20261031-google-fonts-knowledge-using-type-spacing-qualification.json) 已就绪：复用原目录 CC-BY-SA-4.0，7 个新小文本共 19,244 字节，24 个模块课程 ID 只是候选清单、仅 3 篇正文已读；预检 23 段原文、12 个 SVG 元数据引用、1 个三项原编号清单及 6 处第三方引文/注释/伪代码隔离，尚未计蒸馏交付。完成本增量正常 PR/main 后立即继续原文蒸馏，不把单个索引、来源或 PR 当总体完成。

[Google Fonts Knowledge 行高、行长与字距](../../catalog/iteration-20261031-google-fonts-knowledge-using-type-spacing-001.json)：新增 23 段完整原文/来源位置、3 篇文章及 using_type 模块的 24 项原课程顺序，21 项未采正文的目标保留 null；新增 12 条 SVG 元数据/5 条图注、3 个原文标题、1 份三项原编号清单，6 处完整外部引文/书籍归属/注释/多段伪代码仅留来源隔离记录。复用 14 个旧署名上下文，新增 1 个源注册表上下文与 23 条编辑署名；旧两模块/15 篇和原名字体关联冻结，旧 x-height 到行高导航仅添加准确标明跨模块范围的解析增量。保留拉丁字形、附加符号、x-height、字号、视口、行长和阅读场景条件及“无固定公式”原文，不把百分比或字体建议推为实测通则；原图注末尾多余 ] 不修补。四项模块子集/完整代码围栏/清单/隔离边界测试、全部字段/段落/图/空值/旧目标独立重建及 SHA 复查通过。范围现为三模块/18 篇/312 唯一原文/313 来源位置，非发布者总体或任务完成。下一批 [字偶距、孤行孤字、悬挂标点与规则例外计划](20261031-google-fonts-knowledge-using-type-wrapping-001-plan.json) 已核实 8 个新文本共 20,757 字节，复用同模块与既有许可，不重复计候选；待本 PR/main 后立即继续 36 段预检原文、4 处 HTML/CSS 围栏和 2 处注释隔离、4 项屏幕/印刷背景条件清单及 16 条原图引用，尚未计蒸馏交付。

[Google Fonts Knowledge 字偶距、孤行孤字、悬挂标点与规则例外](../../catalog/iteration-20261031-google-fonts-knowledge-using-type-wrapping-001.json)：新增 36 段完整原文/来源位置、4 篇文章、16 条 SVG 元数据/6 条图注和 9 个标题；1 份四项原始屏幕/印刷与深浅背景字重/grade 条件清单保留顺序，4 处 HTML/CSS 代码围栏及 2 处编辑注释仅留来源隔离记录，未执行。复用精确旧 using_type 模块和 15 个旧署名上下文，新增 1 个源注册表上下文与 32 条编辑署名；旧 18 篇/三模块及先前图解析冻结，4 个旧模块目标和 1 个旧字距导航目标仅增量解析，17 项正文仍未采。两次“左侧”的原 alt/图注以两份字段/位置/记录哈希证据保留，不根据未下载图像修补；旧文中 Safari/Adobe/Figma/字体功能仍是原文，未验证当前支持。三项代码围栏/四条件清单/旧模块唯一性测试、全量原文/字段/图/隔离/引用/索引独立重建及 SHA 复查通过，范围现为三模块/22 篇/348 唯一原文/349 来源位置，非总体完成。下一批 [标志过程、垂直系统、字体表现与语言参考计划](20261031-google-fonts-knowledge-using-type-system-001-plan.json) 已核实 8 个新文本共 52,493 字节：预检 97 处正文/96 唯一原文、62 条 SVG/JPG 元数据、两份原清单及 77 行/234 单元格语言表；保留 iw、源分类、原空格和三行缺尾分隔符，不改作已验证语言真值。尚未计蒸馏交付，当前 PR/main 后立即继续。

[Google Fonts Knowledge 设计师标志过程、垂直系统、字体表现与语言参考](../../catalog/iteration-20261031-google-fonts-knowledge-using-type-system-001.json)：新增 97 条唯一完整原文/98 个来源位置、4 篇文章、62 条 SVG/JPG 元数据（50/12）及 12 条图注/22 标题；同一 mockup 引导语保留两个来源位置。一处无空行的标题紧邻正文由 [独立边界补充记录](20261031-google-fonts-knowledge-using-type-system-001-boundary-refinement.json) 精确拆分，原预检漏的一段在验收前补齐，旧计划/来源字节保留。两份原清单共 7 项/1 个原始引导语，语言原表完整保留 77 数据行/234 表头与数据单元格、分隔语法和 3 个源分类索引；iw、Amharic/Hebrew 的源分类、Welsh 空格及 ja/ko/zh-Hans 缺尾分隔符均原样保留，不改成已验证语言真值。复用 7 份旧署名上下文、增 4 份源注册表上下文/14 条编辑署名，Material Design 是源组织标签而非已验证人类投票者。旧模块和 22 篇/全部旧关系冻结，4 个旧模块目标和 1 个旧导航仅加解析增量，13 项正文仍未采。五项边界测试及全量字段/段落/表行/单元格/引用/旧目标独立校验与 SHA 复查通过；虚构 LUNA 设计过程、历史平台/leading-trim/Noto 能力说法和图片引用均为数据，未执行应用、下载图像或训练权重。范围现三模块/26 篇/445 唯一原文/447 来源位置，非总体完成。下一批 [变量轴、感知字号与曲线排版计划](20261031-google-fonts-knowledge-using-type-axes-size-001-plan.json) 已核实 8 个新文本共 31,343 字节，预检 48 段原文、18 条图像元数据/12 图注、三清单/15 项，并隔离一处缩进 TODO 和两段 W3C 引文；外部功能请求/API/工具等字词仅为源数据。当前 PR/main 后立即继续，尚未计新一批交付。

[Google Fonts Knowledge 变量轴、感知字号与曲线排版](../../catalog/iteration-20261031-google-fonts-knowledge-using-type-axes-size-001.json)：新增 48 段完整原文/来源位置、4 篇文章、18 条 SVG/JPG 元数据（17/1）/12 图注和 6 标题；三份原始清单共 15 项及 1 个字号考量引导语，保留轴调节专家条件、视觉角/距离/物理单位与字号、曲率/宽度/字距/大小写/衬线的场景条件。缩进一空格的 TODO 和两段含 W3C 引文的完整段落只保留来源隔离，未进入作者训练正文；功能请求、API 和设备测试字词保持源数据，未执行任何相应操作。原始作者字段共 5 次，曲线排版保留两位作者；两篇没有评审者字段仍保持缺失。复用 3 份旧署名上下文，新增 4 份注册表上下文/9 条编辑署名；旧三模块/26 篇/语言表及原名字体关联、边界补充和图关系冻结，4 个旧模块及 1 个旧导航仅加解析增量，9 项正文仍未采。三项边界/元数据缺省测试、全量来源/清单/引用/隔离/字段/旧目标/索引独立核验与 SHA 复查通过，范围现三模块/30 篇/493 唯一原文/495 来源位置，非总体完成。下一批 [字体管理、网页基础、服务与自托管计划](20261031-google-fonts-knowledge-using-type-web-foundations-001-plan.json) 已核实 10 个新文本共 38,444 字节，预检 88 段原文、14 条 SVG 元数据、15 个完整代码围栏/3 个注释块；四项应用支持情形穿插两张原图，浏览器流程有两处分支，元数据中的注释 next_lessons 保持不活跃。先实现缺失的严格适配器再验收，原文中的安装/采购/同步/操作系统路径/字体 API 指令均不得作为本任务操作。当前 PR/main 后立即继续，尚未计下一批交付。

[Google Fonts Knowledge 字体管理与网页基础](../../catalog/iteration-20261031-google-fonts-knowledge-using-type-web-foundations-001.json)：新增 88 段完整原文及来源位置、5 篇文章、14 条 SVG 元数据/2 图注/17 标题，四份连续原始清单共 23 行及 1 引导语，浏览器流程保留两处分支缩进。四项应用支持情形逐项保留，并以非连续分组关联原引导语及穿插的两张源图；未合并为正文或人类排序。一个被注释的 next_lessons 仅作不活跃元数据，未生成导航边；15 个完整代码围栏及 3 个注释块仅作惰性来源隔离。复用 10 份旧署名上下文，新增 Erik Spiekermann 注册表上下文/24 条编辑署名；旧 30 篇/三模块/语言表/原名字体关联/边界记录全部冻结，旧模块与导航目标分别仅加 5/2 个解析增量，4 个正文目标仍未采。源文件名 wgth、系统路径空格/反斜杠、NBSP、产品支持与加载时间说法保持原文，未执行安装、同步、采购、浏览器、字体 API 或系统操作。四项边界测试、全量独立来源/引用核验和 SHA 复查通过，范围现三模块/35 篇/581 唯一原文/583 来源位置，非总体完成。下一批 [OpenType 与网页可变字体计划](20261031-google-fonts-knowledge-using-type-web-variable-001-plan.json) 已核实 8 个小文本共 32,292 字节，预检 69 段原文、13 条 SVG 元数据、五行两列轴/CSS 表、20 行特性参考；diga/dlig 及摘要/正文措辞差异保留证据、不修正。当前 PR/main 后立即继续适配、蒸馏与下一来源工作，尚未计下一批交付。

[Google Fonts Knowledge OpenType 与网页可变字体](../../catalog/iteration-20261031-google-fonts-knowledge-using-type-web-variable-001.json)：新增 69 段完整原文及来源位置、4 篇文章、13 条 SVG 元数据/4 图注/16 标题，两份条件清单保留 5 项。独立重建五行两列轴/CSS 表与 12 个表头/数据单元格、20 行原始特性名称及代码表达式，分隔符不计数据；ss01 to ss20 保持一条表达式。32 个完整代码围栏、3 个注释块和 1 份完整 Mozilla 引文仅作惰性来源隔离；特性参考逐行绑定其完整围栏。diga/dlig 和摘要 same/正文 almost the same 差异逐一绑定原字段、位置与记录 SHA，不做修正。复用 8 份旧署名上下文，新增 Rosalie Wagner 注册表上下文/17 条编辑署名；旧 35 篇/三模块/语言表/原名关联/边界记录冻结，旧模块与导航分别加 4/6 个解析增量。四项边界测试、全量独立原文/表格/清单/引用核验与 SHA 复查通过，范围现三模块/39 篇/650 唯一原文/652 来源位置；using_type 本地 24 项正文已覆盖，非总体完成。下一批 [字体基础与设计流程计划](20261031-google-fonts-knowledge-introducing-basics-001-plan.json) 已核实 9 个小文本共 29,694 字节，一个新模块路径/11 个候选 ID、四篇选定正文预检 50 段；十个 HTML h2 标题及紧接历史分类清单的惰性注释需先适配。当前 PR/main 后立即继续；书目、软件、视频、字体 API 和所有源指令仅为数据，未下载原素材、变更历史原包计数或训练模型权重。

[Google Fonts Knowledge 字体基础与设计师流程](../../catalog/iteration-20261031-google-fonts-knowledge-introducing-basics-001.json)：新增 50 段完整原文及来源位置、4 篇文章、18 条 SVG 元数据/5 图注/14 标题，含十个保留原始标记的 HTML h2 标题及四个 Markdown 标题。六份清单完整保留 23 项分类、设计简报问题和书目标签；紧接历史衬线清单的 Didone / modern 注释仅作不活跃来源行，原换行与后续三项清单由独立邻接记录关联，未将注释激活为分类、未丢失列表。一个新增的 introducing_type 模块路径有 11 个候选 ID，模块关系保留四篇正文引用/七项空值；新增 2 个旧导航解析增量。复用 16 份旧署名上下文，新增 Viviana Monsalve 注册表上下文/28 条编辑署名；旧 39 篇/三模块及所有表格、名字、特性参考和边界 SHA 冻结。四项边界测试、全量独立原文/结构/引用核验和 SHA 复查通过，范围现四模块/43 篇/700 唯一原文/702 来源位置，非总体完成。下一批 [字重、替代字形、数字与 OpenType 计划](20261031-google-fonts-knowledge-introducing-features-001-plan.json) 已核实 8 个小文本共 31,808 字节，预检 60 段及一份明确的作者个人命名意见脚注，需绑定原文与两个星号位置；不计人类评分投票。当前 PR/main 后立即继续；原文的字体软件、书籍、视频、API、设备及所有操作指令均仅为源数据。

[Google Fonts Knowledge 字重、替代字形、数字与 OpenType](../../catalog/iteration-20261031-google-fonts-knowledge-introducing-features-001.json)：新增 60 段完整原文及来源位置、4 篇文章、24 条 SVG 元数据（22 包裹/2 独立）/5 图注/18 标题，两份原始清单保留四类数字的编号描述和三条外部参考。作者关于 Regular Italic 命名的完整个人意见脚注保持原文，单独绑定作者编辑角色、已有注册表、原文样本、正文/脚注位置和两个星号，不计人类评分投票或通用规则。三份完整注释仅作惰性来源隔离；Tina 十类数字 TODO 未激活为额外类别。38 条编辑署名全部复用 20 份既有上下文，没有重复输出署名或空文件；旧模块/导航各加 4 个解析增量。旧 43 篇/四模块及所有表格、名字、特性参考和边界 SHA 冻结；四项边界测试、全量独立原文/脚注/清单/引用核验与 SHA 复查通过，范围现四模块/47 篇/760 唯一原文/762 来源位置，非总体完成。下一批 [标点、可变与彩色字体计划](20261031-google-fonts-knowledge-punctuation-variable-colour-001-plan.json) 已核实 6 个小文本共 20,699 字节，预检 44 段；双撇号正文 seconds/图注 minutes、调色板序数/索引与零起点措辞按原出处绑定保留，不修正、不重新编号。四个 HTML/CSS 围栏、字体 API 和外部试用网站均保持惰性数据，当前 PR/main 后立即继续。

[Google Fonts Knowledge 标点、可变与彩色字体](../../catalog/iteration-20261031-google-fonts-knowledge-punctuation-variable-colour-001.json)：新增 44 段完整原文及来源位置、3 篇文章、20 条包裹图像元数据（17 SVG/3 PNG）/3 图注/5 标题，一份六项试用网站参考清单。四个完整 HTML/CSS 围栏保持惰性来源间隔，保留 &x2009;、&x200A; 和实际细空格字节；未渲染、执行或请求字体 API。两份来源措辞观察及七处类型化引用分别保留双撇号正文 seconds/图注 minutes、调色板序数/索引/零起点说明与代码值，不修正、不重新编号。复用 15 份既有署名，新增 Cosimo Lupo/Rod Sheeter 注册表上下文/19 条编辑署名，旧模块/导航分别加 3/8 个解析增量；旧 47 篇/四模块及所有表格、名字、特性、脚注和边界 SHA 冻结。四项边界测试、全量独立来源/措辞/引用核验及 SHA 复查通过，范围现四模块/50 篇/804 唯一原文/806 来源位置，两处本地模块正文均已覆盖，非总体完成。下一项 [原始字体链接关联增量](20261031-google-fonts-knowledge-explicit-name-profiles-002-plan.json) 无需下载：排除旧 15 篇/349 个上下文后，35 篇新文章的 570 个可用上下文预检出 34 次原始显示标签、18 个同版本精确关联候选和 16 次范围内未解析记录。URL 形式的显示标签 fonts.google.com/specimen/EB+Garamond 保持原文，不从路径解码出字体名。当前 PR/main 后立即继续适配与独立验证，尚未计下一项交付。

[Google Fonts Knowledge 原始字体链接关联增量 002](../../catalog/iteration-20261031-google-fonts-knowledge-explicit-name-profiles-002.json)：离线新增 34 次原始显示标签（16 正文/18 图注）、18 条同版本精确条目引用（8 正式/10 source-only）、16 次范围内未解析与 26 个来源上下文索引。先按完整旧清单 SHA 排除 15 篇旧文章/349 个旧上下文，旧 63/46/17/21 及原图文、表格、脚注、字体元数据和配对全部冻结。一个原始显示标签就是 fonts.google.com/specimen/EB+Garamond，按 URL 形式的原始链接文字保留、明确未解析，不从路径解码或推断字体名。完整核对 334 份正式字体家族与 77 份 source-only 清单的名字、版本和命名空间，未将文章许可当作字体许可或认定当前原文件可用。四项边界测试、全量独立链接/源代码点与 UTF8 位置/引用/旧排除/目标/索引核验和 SHA 复查通过；两次增量合计 97 次显示标签/64 条已有条目引用/33 次范围内未解析/47 个上下文索引，均不计独立新增字体。下一批 [CJK 分类、排版与历史计划](20261031-google-fonts-knowledge-cjk-classification-layout-001-plan.json) 已核实 13 个小文本共 30,639 字节，预检 57 段原文及六篇正文；图像标记之后的两处图注、外部书籍草图出处和不同语境的宽度范围/Tsume 措辞需先严格适配。当前 PR/main 后立即继续，尚未计下一批交付。

[Google Fonts Knowledge CJK 分类、排版与历史原文增量](../../catalog/iteration-20261101-google-fonts-knowledge-cjk-classification-layout-001.json)：新增六篇原文、一个六条原始关系的模块、57 段唯一原文及出现位置、四个原始编辑署名上下文/24 条角色关系、18 个标题和 35 个惰性图片引用。原标记中的图内图注均为空；两处图后 figcaption 按准确单换行间隔、标签/文本位置和前图引用单独保留，一处外部 2014 书籍草图出处仅作溯源。两项措辞观察/六条完整语境引用保留三个不同宽度范围上下文及 Tsume 摘要/正文差异，不统一数值或修改原文。原 CJK 字符、类别子组、行首/行尾空格及历史/语言描述保持来源陈述，未认定字体、书籍或图片许可/原文件可用、视觉/科学真值或投票。四项边界测试、全量独立核验和 SHA 复查通过；累计五模块/56 篇/861 段唯一原文/863 次出现，两个旧名字关联增量及所有旧成果冻结。下一批 [Hangeul 设计原文计划](20261101-google-fonts-knowledge-designing-hangeul-001-plan.json) 已核实 11 个小文本共 33,100 字节，预检 111 段新原文、三段完整外部引语出处保留和三份书目/七条引用；当前 PR/main 后立即蒸馏，不计入本批已交付样本。

[Google Fonts Knowledge Hangeul 设计原文增量](../../catalog/iteration-20261101-google-fonts-knowledge-designing-hangeul-001.json)：新增五篇设计/易学性/字母细节/阅读书写/以人为本设计原文、一个五条原始关系的模块、111 段唯一完整原文及出现位置、17 个标题、10 个 SVG/图内图注引用、三个新/两个复用署名上下文及 25 条编辑角色。三段包含外部学术引语的完整段落仅保留出处位置；三份完整书目/七行引用单独作为溯源元数据，不混作作者正文。Lee 2021 正文与 Lee 1997 书目行通过两类准确引用保留，未修改年份或推断外部文献身份。旧 CJK 导航只新增一条目标解析记录；原边及所有旧成果冻结。来源自己的术语简化条件、未闭合括号、原始方括号、双空格及引号/历史/研究/UX 陈述均保持原样和归属。五项边界测试、全量独立核验和 SHA 复查通过；累计六模块/61 篇/972 段唯一原文/974 次出现。下一批 [AR/VR 排版基础原文计划](20261101-google-fonts-knowledge-ar-vr-foundations-001-plan.json) 已核实五个小文本共 25,358 字节，预检 39 段原文、外部论文图注出处及独立/行内两种资源引导格式。五个原始模块目标中仅选两篇正文，另外三个仅有候选路径/树哈希/声明大小；未下载、未计蒸馏交付。当前 PR/main 后立即继续，原文件及原始队列统计不提升。

[Google Fonts Knowledge AR/VR 排版基础原文增量](../../catalog/iteration-20261101-google-fonts-knowledge-ar-vr-foundations-001.json)：新增两篇原文、一个五条原始字段的模块/两个已选正文引用/三个原始空目标、39 段唯一完整原文及出现位置、九个标题、九个惰性图片/图内图注引用、两个新/一个复用署名上下文及六条编辑角色。两份三条项目的排版指导列表与两份资源列表/14 个链接按原始位置保留：简介的 Useful links 引导是独立元数据段落并准确关联后续列表，设计篇的引导与十条资源在同块。外部论文出处图注通过原图/图注/完整保留出处记录/使用上下文引用关联，未移动标记、推断论文或研究图像权利/原文件可用。五项边界测试、全量独立核验和 SHA 复查通过；累计七模块/63 篇/1011 段唯一原文/1013 次出现，旧成果全部冻结。下一批 [AR/VR 选字、空间分类与技术原文计划](20261101-google-fonts-knowledge-ar-vr-selection-classification-001-plan.json) 已核实原三个待处理目标的六个小正文/元数据共 27,133 字节，预检 40 段原文、一份六行六列表/42 个表头及数据单元格、六类原始行/标题语境和两项措辞差异。复用旧模块与候选，不重复发现；下一批尚未计交付，当前 PR/main 后立即继续。

[Google Fonts Knowledge AR/VR 选字、空间分类与技术原文增量](../../catalog/iteration-20261101-google-fonts-knowledge-ar-vr-selection-classification-001.json)：原三个待处理目标新增 40 段唯一完整原文及出现位置、21 个标题、16 个惰性图片引用/10 个图内图注/六个原始无图注、三份旧署名上下文/九条编辑角色、六份指导列表/25 项和两份资源列表/五个链接。一份六行六列空间分类表保留 42 个表头及数据单元格、六个分隔标记单元格和六类准确的原始行/标题/完整段落/无图注图片语境，未展开多值单元格、改写引号或推断偏好排名。FoV 正文的眼球转动/图注的头部转动，以及 Ticker 标题/ticket 替代文字，通过四种准确上下文引用保留；不修正措辞或判定生理/数值/视觉真值。只新增三个旧模块目标及一个旧导航目标的解析记录，不重写原边、模块或署名。五项边界测试、全量独立表格/原文审计和 SHA 复查通过；累计七模块/66 篇/1051 段唯一原文/1053 次出现、三表/288 个表头及数据单元格，旧成果冻结。下一批 [网页可变字体基础计划](20261101-google-fonts-knowledge-variable-web-foundations-001-plan.json) 已核实五个小文本共 13,275 字节，预检 11 段原文、三份带空行的松散列表/12 个完整条目、五个三行测试方案和五张作者报告的基准表/150 个单元格，其中五个原始空表头仍为空；并非实测性能或新增字体文件。当前 PR/main 后立即继续，另三篇仅保留候选树元数据。

[Google Fonts Knowledge 网页可变字体基础原文增量](../../catalog/iteration-20261101-google-fonts-knowledge-variable-web-foundations-001.json)：新增两篇原文、一个五条原始字段的模块/两篇正文引用/三个空目标、11 段唯一完整非列表正文及出现位置、八个标题、三份旧署名上下文/六条编辑角色。三份 Compress/Finesse/Express 松散列表保留 12 个完整条目段落、九处双换行及各自原始标题/前置正文语境；五个原始三行 Type Palette 方案保留标题、变体名、变体/轴/来源配置及后表间隔。五张作者报告的基准表保留 25 行指标/150 个表头与数据单元格，五个原始空表头仍为空字符串，25 个 :-- 对齐分隔单元格仅作语法。每个方案均关联四段原始问题/范围/测试字体/加载假设（四段唯一正文，20 次上下文引用），未重新计算百分比、实测性能、推断 HEX Franklin 原文件权利或当前浏览器支持。五项边界测试、全量独立原文/基准表审计和 SHA 复查通过；累计八模块/68 篇/1062 段唯一非列表原文/1064 次出现、八表/438 个表头及数据单元格，旧成果冻结。下一批 [网页可变字体布局、动画与效率计划](20261101-google-fonts-knowledge-variable-web-layout-animation-001-plan.json) 已核实原三个目标的六个小正文/元数据共 20,535 字节，预检 32 段原文、10 个问题条目及 15 个惰性 GIF/SVG 引用；图后单换行图注和原始 October 2022 CSS 条件需保持原位置/年代语境。当前 PR/main 后立即继续，下一批尚未计交付。

[Google Fonts Knowledge 网页可变字体布局、动画与效率增量](../../catalog/iteration-20261101-google-fonts-knowledge-variable-web-layout-animation-001.json)：新增三篇原文、32 段唯一完整非列表正文及出现位置、六个标题、15 个惰性图片引用（12 GIF、3 SVG），保留 14 个图内图注、一个图内图注空值与一个图后单换行的独立图注上下文。10 个问题条目和九处双换行保持一份松散原始列表，并关联两段原始前置语境；原文 October 2022 CSS 条件关联完整正文、出现位置及日期字面量，未推断当前支持或补造日期。三份旧署名上下文/九条编辑字段复用，以不可变增量解析三条旧模块目标与一条旧导航目标，旧模块与记录不重写。五项边界测试、全量独立审计、SHA 复查通过；累计八模块/71 篇/1094 段唯一完整非列表原文/1096 次出现、390 个惰性图引用、八表/438 单元格、三份原位置图后图注。下一批 [拉丁字体历史起源、展示与数字化计划](20261101-google-fonts-knowledge-latin-history-origins-001-plan.json) 已核实 13 个小文本共 50,038 字节，预检六篇/52 段作者原文，四段外部引文整段仅作出处空档；其余三篇正文仍只有树元数据。当前 PR/main 后立即继续，下一批尚未计交付。

[Google Fonts Knowledge 拉丁字体历史起源、展示与数字化原文增量](../../catalog/iteration-20261101-google-fonts-knowledge-latin-history-origins-001.json)：六篇原文新增 52 段唯一完整非列表作者正文及出现位置、19 个标题、23 个惰性 SVG 关联/22 个图内图注/一个图注空值。新模块保留九条原始目标、六个正文引用与三个空目标；新增 Ben Weiner 原始署名块，复用两份旧上下文，共 18 条编辑字段。四段含外部抄写员、Leibniz、Franklin、Didot 引文的完整段落仅作有序出处空档；Didone 图中 bracketed 替代文字与正文 unbracketed or nearly 语境以两条完整证据关联保留，未判断图像真伪或修正文案。五项边界测试、全量独立审计、SHA 复查通过；累计九模块/77 篇/1146 段唯一完整非列表原文/1148 次出现、413 个惰性图引用。下一批 [字体史行宽、对齐断词与光学字号计划](20261101-google-fonts-knowledge-latin-history-spacing-001-plan.json) 已核实六个小文本共 70,397 字节，预检 67 段作者原文与 34 段外部引文出处空档；两个没有段内署名的引文保留原空列表及前文出处语境，不补造作者。当前 PR/main 后立即继续，下一批尚未计交付。

[Google Fonts Knowledge 字体史行宽、对齐断词与光学字号原文增量](../../catalog/iteration-20261101-google-fonts-knowledge-latin-history-spacing-001.json)：三篇原文新增 67 段唯一完整非列表作者正文及出现位置、28 个标题、30 个惰性图关联（7 SVG、20 JPG、3 GIF）/29 个原始图注/一个空值。34 段外部引文整段仅作有序出处记录，两个没有段内署名的段落保留空列表及精确前文引文语境；原未闭合 Miller/Lupton 引号不修复。两条措辞记录/四项完整证据保留 Cheltenham 四种／五种宽度及行宽 wght 轴／weight-width 工具语境，不统一或猜测图像真伪。复用两份旧署名上下文/六条作者字段，保留三篇无 reviewer 字段；以不可变增量关联三条旧模块目标和一条导航目标。五项测试、全量独立审计、SHA 复查通过；累计九模块/80 篇/1213 段唯一完整非列表原文/1215 次出现、443 个惰性图引用。下一批 [加拿大音节文字介绍计划](20261101-google-fonts-knowledge-syllabics-introduction-001-plan.json) 已核实三个小文本共 38,572 字节，预检 32 段作者正文、八组 50 行原始分类及尾注/书目边界；保持源文字许可与地图、外部书信和图片原文件权利分开。当前 PR/main 后立即继续，下一批尚未计交付。

[Google Fonts Knowledge 加拿大音节文字介绍原文增量](../../catalog/iteration-20261101-google-fonts-knowledge-syllabics-introduction-001.json)：一篇原文新增 32 段唯一完整非列表正文及出现位置、26 个标题、四处原始标题／单换行／完整正文关联、23 个惰性 SVG/PNG 图注关联。八组 50 行原始地图分类保留八个组名、四个传统标题、两处行内／六处独立前导和 Unicode 空格；尾注邮件引文、致谢、18 段独立书目、两份外部书信／文本图注仅作出处记录，另存转义尾注标记与 Freepik 地图底图信用关联。f/v 示例和百分比措辞差异以五项完整证据保留，不校正、泛化或推断外部地图、书信、字体权利。新五字段模块保留一篇正文引用及四个空目标；新增两份原始署名上下文，复用一份旧记录。独立审计发现并在验收前修正一条出处文件后缀引用，回归测试确认修复；七项测试、全量独立审计和 SHA 复查通过。累计十模块/81 篇/1245 段唯一完整非列表原文/1247 次出现。下一批 [四篇地方音节文字传统计划](20261101-google-fonts-knowledge-syllabics-local-traditions-001-plan.json) 已核实八个小文本共 35,624 字节，预检 36 次正文出现／32 段新增唯一文本；四次摘要复用一个旧 SHA，27 次书目复用 18 份旧出处，不重复计数。当前 PR/main 后立即继续，下一批尚未计交付。

[Google Fonts Knowledge 四篇地方音节文字传统原文增量](../../catalog/iteration-20261101-google-fonts-knowledge-syllabics-local-traditions-001.json)：四篇新增 32 段唯一完整作者正文/36 次新出现，四次通用摘要精确复用一个旧文本 SHA/ref；27 次新来源书目出现复用 18 份既有出处记录，不复制或新增书目原文。23 个标题、两处标题／单换行／完整正文关联、14 个惰性 SVG/PNG 图注、五段完整外部邮件/PDF/采访尾注出处、四个转义尾注标记关联及一份无编号段落的原始前文关联均保留。两地图关联各自出处出现和旧 Freepik 信用文本，不推断地图权利或地理真实性；四条旧模块目标/一条旧导航以不可变增量解析，复用三份署名上下文。七项测试、完整独立来源/引用审计、SHA 复查通过；累计十模块/85 篇/1277 段唯一作者原文/1283 次出现。下一批 [第三份原文字体样本链接关联计划](20261101-google-fonts-knowledge-explicit-name-profiles-003-plan.json) 已离线预检八处新链接、三条既有字体元数据关联、五处限定未匹配和八个上下文索引，冻结前两份覆盖并排除三处外部出处图注，尚未计交付。当前 PR/main 后立即继续；已覆盖当前已知十模块不代表总体采集／蒸馏完成。

[第三份 Google Fonts Knowledge 原文字体名称关联增量](../../catalog/iteration-20261101-google-fonts-knowledge-explicit-name-profiles-003.json)：新增八处原文官方 specimen 链接名称、一条既有正式/两条 source-only 同版本精确字体引用、五处限定范围未匹配及八个上下文索引；完整冻结前两份覆盖并排除 919 个旧上下文，三处论文/外部信件/2021 文本信用图注单独保留出处隔离证明。七项新测试、四项既有选择检查、完整独立链接/位置/引用/字体/累计祖先校验和 SHA 复查通过；累计 105 次原名出现/67 条精确引用/38 条历史限定未匹配记录/55 份上下文索引，名称去重数不直接相加，无新正文、字体原文件或人类投票。下一份 [三字体来源元数据与旧未匹配引用解析计划](20261101-google-fonts-knowledge-source-profile-resolutions-001-plan.json) 已核对 Fira Sans、Newsreader、Recursive 的六个固定小型元数据/相邻 OFL 文本，共 26,701 字节；预检三份新 source-only 元数据档案/21 个声明变体/七轴、一项 opsz 默认覆盖、48 条惰性来源文件映射及六处旧原文引用关联，尚未计交付。元数据和许可年份差异分别保留，指南 CC-BY-SA 不套用于字体许可；当前 PR/main 后立即继续。

[三字体完整来源元数据与旧原文未匹配引用解析](../../catalog/iteration-20261101-google-fonts-knowledge-source-profile-resolutions-001.json)：复用既有解析器，新增 Fira Sans、Newsreader、Recursive 三份 source-only 元数据档案/21 个声明变体/七轴；三份原始出处上下文保留 307 个原字段、80 个消息块及 Unicode/UTF8 位置、48 个惰性上游文件映射和 Newsreader opsz 默认覆盖，两份元数据/许可年份差异仅作来源措辞记录。六条新同版本引用和六份上下文增量指向旧未匹配记录，旧 38 条状态不改写，限定范围内另有 32 处尚无档案引用；旧 105 次原名出现/67 条直接引用/55 索引、77 批/224 份 source-only 档案及 334 份正式元数据均冻结，现有 source-only 为 78 批/227 份元数据，不等于字体原文件新增。七项边界/实际引用测试、完整独立 token/FamilyProto/许可/源位置/档案/引用审计和 SHA 复查通过，无新正文、原字体/图片、投票或模型权重。下一份 [三字体扩展出处与九处原文/两处作者搭配引用计划](20261101-google-fonts-knowledge-source-profile-resolutions-002-plan.json) 已验证 Roboto Flex、Epilogue、Quattrocento Sans 六份固定小文本共 18,976 字节，完整保留 CRLF、保留字体名称前缀和惰性归档/config 字段，尚未计下一批交付；当前正常 PR/main 后立即继续。

[三字体扩展出处与九处原文/两处作者搭配引用解析](../../catalog/iteration-20261101-google-fonts-knowledge-source-profile-resolutions-002.json)：新增 Roboto Flex、Epilogue、Quattrocento Sans 三份 source-only 档案/七变体/14 轴，三份出处上下文保留 146 个原字段/32 消息块、七项 registry 覆盖、一个惰性上游文件映射、一个归档 URL/两个 config YAML 字段，均不执行或下载。Roboto Flex 93 处 CRLF 及 TypeNetwork/googlefonts 原始版权 URL 差异单独保留；Quattrocento Sans 完整四行版权/保留字体名称前缀与四份变体声明保留。九条新旧原文档案引用/九个上下文索引排除旧六条解析；两条作者搭配名称引用/两索引只补旧六个示例的档案，不新增示例或人类投票。累计 source-only 为 79 批/230 份元数据，15 条独立旧名称解析，六个作者搭配示例累计 12 条档案引用；旧 38 条历史限定未匹配状态不改写，当前范围另有 23 次名称未取得档案引用。六项扩展/去重/实际引用测试、完整独立 token/FamilyProto/许可/版权前缀/位置/祖先/引用审计和 SHA 复查通过，无新字体原文件、正文或权重。下一份 [三字体 Unicode/原始版权与限定未匹配引用计划](20261101-google-fonts-knowledge-source-profile-resolutions-003-plan.json) 已验证 Cabin、Scope One、Source Serif 4 六份小文本共 15,920 字节，保留元数据 RFN 与相邻许可头的不同文字、不推断放弃限制，尚未计交付；当前正常 PR/main 后立即继续。

[三字体 Unicode/原始版权与旧名称解析](../../catalog/iteration-20261101-google-fonts-knowledge-source-profile-resolutions-003.json)：新增 Cabin、Scope One、Source Serif 4 三份 source-only 档案/五变体/四轴；三份出处上下文保留 82 原字段/12 消息块、Frank Grießhammer/©/弯引号和 186 处许可 CRLF。两份完整元数据/许可措辞上下文保留 Cabin URL 后缀、Source Serif 4 原始版权/日期/项目/RFN 差异；一份元数据 RFN 上下文保留两个变体的 Reserved Font Name ‘Source’ 与不同的相邻许可头，均不推断修正或放弃限制。三条新旧原文档案引用/三上下文索引验证并排除旧 15 条解析；新累计祖先校验器冻结前两份解析清单与原始缺字段/002→001 SHA。六项累计哈希/去重/Unicode/实际引用测试、完整独立 token/FamilyProto/许可/位置/祖先/引用审计和 SHA 复查通过；累计 source-only 80 批/233 份元数据、18 条独立旧名称解析，旧 38 条历史状态保留，当前范围另有 20 次名称未取得档案引用；无新字体原文件、正文、投票或权重。下一份 [三字体行内保留名称/原始分类与旧引用计划](20261101-google-fonts-knowledge-source-profile-resolutions-004-plan.json) 已验证 Lobster、Spectral、Lexend 六份小文本共 20,829 字节，分类/脚本字段和行内 RFN 需独立扩展解析器，不改旧模块，尚未计交付；当前正常 PR/main 后立即继续。

[三字体行内 RFN/原始分类与旧名称解析](../../catalog/iteration-20261101-google-fonts-knowledge-source-profile-resolutions-004.json)：新增 Lobster、Spectral、Lexend 三份 source-only 档案/16 声明变体/一轴；三份出处上下文保留 195 字段/37 消息块、17 惰性来源文件映射/两个 config 路径，均不执行或下载。两份完整行内 RFN 前缀保留直引号 Lobster/弯引号 RevReading Lexend，Lexend 元数据 2019/许可 2018 与 RFN 声明分别保留不修正；两份分类上下文保留四个 stroke/classifications/primary_script 原字段及独立 category/subsets，不推断实际字形覆盖/视觉风格。Spectral 上游 ofl.txt 与相邻 OFL.txt 大小写/作用域差异单独保留，不断言同一文件或缺失。三条新引用/三索引排除前 18 条解析，冻结前三份清单；六项语法/完整前缀/累计祖先/实际引用测试、完整独立审计和 SHA 复查通过。累计 source-only 81 批/236 份元数据、21 条独立旧名称解析，旧 38 条历史状态保留，当前范围另有 17 次名称无档案引用；无新字体原文件、正文、投票或模型权重。下一份 [三字体 C 转义/原始顺序与共享上下文计划](20261101-google-fonts-knowledge-source-profile-resolutions-005-plan.json) 已验证 Carrois Gothic SC、Cormorant SC、Patrick Hand SC 六份小文本共 16,853 字节，三个名称来自同一旧段落，预检三引用/一个共享索引；合法 textproto 转义单引号需独立解码器，旧解析器不改，尚未计交付；当前正常 PR/main 后立即继续。

[三字体 C 转义/原始顺序与共享上下文解析](../../catalog/iteration-20261101-google-fonts-knowledge-source-profile-resolutions-005.json)：新增 Carrois Gothic SC、Cormorant SC、Patrick Hand SC 三份 source-only 档案/七变体/零轴，三份出处上下文保留 98 原字段/16 消息块、六惰性来源映射/一 config 路径和 93 处许可 CRLF。独立严格 C 字符串解码器保留原始转义单引号与解码值、明确拒绝未知转义；Carrois 一份精确出处上下文保留两处原始转义、source 先于 fonts 的消息/两换行间隔及完整单引号 RFN 前缀，旧 JSON-only 解析器不变。Cormorant 五份元数据 The/许可 the 和 Patrick 两个独立分类字段分别保留，不推断修正/身份/字形/许可。三个旧名称同属一处既有 web-guide 正文，只生成三条新档案引用与一个有序共享上下文索引，不增加正文样本；六项 C/原位/祖先/共享索引/实际引用检查、完整独立审计和 SHA 复查通过。累计 source-only 82 批/239 元数据档案、24 条独立旧名称解析/22 个上下文增量，旧 38 条历史未匹配状态保留，当前范围另有 14 次无档案引用；无原字体/图片、投票或模型权重新增。下一份 [三字体复数/混合引号 RFN 与重复分类计划](20261101-google-fonts-knowledge-source-profile-resolutions-006-plan.json) 已核对 Sriracha、Creepster、Encode Sans 六份固定小文本共 15,675 字节，需保留复数 RFN、混合引号、重复 classifications 与 24 边/22 索引不同计数，尚未计交付；当前正常 PR/main 后立即继续。

[三字体复数 RFN、混合引号与重复分类出处解析](../../catalog/iteration-20261101-google-fonts-knowledge-source-profile-resolutions-006.json)：新增 Sriracha、Creepster、Encode Sans 三份 source-only 元数据档案/三变体/两轴，69 原字段/十消息块、两惰性来源映射/一 config 路径、93 处许可 CRLF。保留 Creepster 两行复数保留名称与 DBA 署名、Encode 原 C 转义单引号/许可混合双引号及不等 UTF8 宽度、Sriracha 重复 DISPLAY/HANDWRITING 分类顺序和 Thai 原字段；不改写引号/名称/声明值或推断实体、字形、权利。三条新旧名称档案引用对应三份上下文增量，六项实质检查、独立完整审计和 SHA 复查通过；累计 source-only 83 批/242 元数据档案、27 条独立解析/25 份上下文增量，旧 38 条历史未匹配记录不变，当前范围另有 11 次无档案引用。无原字体/图片、原文样本、投票或权重新增。下一份 [Meddon、Rubik Mono One、Goldman 计划](20261101-google-fonts-knowledge-source-profile-resolutions-007-plan.json) 六份固定小文本共 15,379 字节已核对，需保留 Meddon 未加引号 RFN/日期与大小写差异、Goldman 完整定义段落中两处原始 U+2014 和 Rubik 原 CRLF；三条引用只涉及两处既有上下文，尚未计交付，当前正常 PR/main 后立即继续。

[三字体原始 RFN/许可定义与共享上下文解析](../../catalog/iteration-20261101-google-fonts-knowledge-source-profile-resolutions-007.json)：新增 Meddon、Rubik Mono One、Goldman 三份 source-only 元数据档案/四变体/零轴、67 原字段/七消息块，保留 Meddon 原始 C 转义单引号、完整两行未加引号 RFN/日期/大小写/版权声明差异，Rubik 93 处 CRLF 和三字体六个独立分类字段；Goldman 四行完整定义/两处原始 U+2014 保留字节与 Unicode 原位，不做标点/法律等价推断。三条旧名称档案引用只对应两处原上下文，六项实质检查、完整独立审计和 SHA 复查通过。累计 source-only 84 批/245 元数据档案、30 条独立解析/27 份上下文增量；旧 38 条历史未匹配记录不变，当前范围另有八次无档案引用，无原字体/图片、原文样本、投票或权重新增。下一份 [Playfair、Inter Tight、Noto Serif 计划](20261101-google-fonts-knowledge-source-profile-resolutions-008-plan.json) 六份固定小文本共 45,659 字节已核对；Noto 29,397 字节元数据超出旧 16 KiB 采集器界限后，由独立固定路径/哈希/32 KiB 单文件、64 KiB 总量小文本读取器补齐，未改旧采集器。其 775 条语言声明、774 原始行内注释、ak_Latn 注释缺失和显式布尔 is_noto 需由新封闭适配器逐项保留；不推断字形覆盖，未计交付，当前正常 PR/main 后立即继续。

[三字体原始语言/注释/布尔字段与精确引用解析](../../catalog/iteration-20261101-google-fonts-knowledge-source-profile-resolutions-008.json)：新增 Playfair、Inter Tight、Noto Serif 三份 source-only 档案/六变体/六轴，914 原字段/26 消息块、十一惰性来源映射/三 config 路径/一 archive URL、93 处 CRLF。Noto 775 语言声明、774 完整行内注释和原空白/Unicode/UTF8 原位、ak_Latn 注释缺失及显式 is_noto 布尔类型分别保留，不填造标签/认证字形覆盖。保留 Playfair 双 category 顺序和各变体版权 URL 差异、Inter Tight 版权与 source 仓库的不同作用域；三条新精确引用对应三份既有上下文增量，七项实质检查、完整独立审计和 SHA 复查通过。原 512 KiB 计划因保真出处展开先行阻止写入，经 [明确派生容量修订](20261101-google-fonts-knowledge-source-profile-resolutions-008-payload-refinement.json) 为本批设置合计 1.5 MiB/单文件 1 MiB 上限，实际合计 1,267,366 字节，原计划与原文件暂存/磁盘/下载边界保留。累计 source-only 85 批/248 档案、33 条独立解析/30 份上下文增量；旧 38 条历史未匹配记录不变，当前范围仍有五次无引用。下一份 [IM Fell 三家族计划](20261101-google-fonts-knowledge-source-profile-resolutions-009-plan.json) 六个固定路径/四份唯一内容/7,137 字节已核对，其中已验收 OFL 4,452 字节被旧的仅批内缓存采集器重复读取一次，真正新增内容为三份元数据/2,685 字节；新增跨批缓存适配器通过三项不下载/断点/损坏/原版本证据检查，旧脚本不改。下一批只允许 IM Fell English 一条精确引用，两个 IM FELL 大写旧名称继续保持未匹配，六条原变体 RFN/2007 与 2010 声明分别保留；尚未计交付，当前正常 PR/main 后立即继续。

[IM Fell 三家族原始变体 RFN 与字面名称边界](../../catalog/iteration-20261101-google-fonts-knowledge-source-profile-resolutions-009.json)：新增三份 source-only 档案/六变体/零轴，保留 69 原字段/九消息块、三份完整 © 2007 元数据与 2010 许可前缀差异、六条原始 Roman/Italic 保留名称声明及 © 的一字符/两字节原位。只为 IM Fell English 建立一条精确旧名称引用/一个上下文增量；两个大写 IM FELL 名称以负匹配出处记录保留，不做大小写/别名/全名词缀关联。许可三路径/一唯一正文分别保留 279/93 处 CRLF；六路径 16,041 字节/四唯一内容 7,137 字节/相对旧缓存三新增正文 2,685 字节与旧采集器一次重复读取的 4,452 字节分别计数。六项实质检查、独立完整审计和 SHA 复查通过，旧 Noto 专用容量修订按实际 SHA 校验，本批回到 512 KiB 上限。累计 source-only 86 批/251 档案、34 条独立解析/31 份上下文增量，旧 38 条历史未匹配记录不改，仍有四处字面/URL 歧义。下一份 [原文术语试批计划](20261101-google-fonts-knowledge-glossary-001-plan.json) 核实同一固定版本 CC BY-SA 术语库 185 候选目录；只采集对齐/层级/色彩/对比四项八小文本共 5,397 字节，十二完整段落与旧 1,277 样本无 SHA 重复，四摘要另计，八次 related_lessons 精确指向旧七篇指南，五图引用/一字体现有元数据引用不下载素材。尚未交付术语训练样本；保留双空格、作者缺失、字色密度/笔画对比原义及旧指南/字体计数，缓存兼容与边界两项检查通过，当前正常 PR/main 后立即继续。

[原文术语试批：对齐、层级、字色密度和笔画对比](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-original-001.json)：同一固定版本 CC BY-SA 术语范围交付四项/16 原元数据字段，四摘要与十二完整作者段落分别计数，十二出处与旧 1,277 条指南样本无 SHA 重复；八次原 related_lessons 精确关联旧七篇指南。保留作者字段缺失、In  paragraphs 双空格、原限定语/内联代码，字色/笔画对比不等同于调色板或 WCAG 评测。五图原路径/alt/一字幕及四字幕缺失只作惰性数据，Source Serif 4 一条原字幕名称引用只复用现有同版本元数据，不推断视觉字体/许可；四份完整上下文保留顺序及全部空白间隔，19 个字面主题索引另计。七项实质检查、完整独立审计和 SHA 复查通过，派生包 111,276 字节。185 为候选目录数，本批仅四术语；旧指南 26 清单/85 篇/十模块/1,277 样本/1,283 出处与字体引用史均不改，指南加术语合计 1,289 独特样本/1,295 出处；无原图/字体/视频、投票或权重。下一份 [字偶距、行高、易辨性、空格计划](20261101-google-fonts-knowledge-glossary-002-plan.json) 八固定文本 7,099 字节已核实，十四新完整段落/20 原字段/十旧指南关联尚未交付；需新适配器保留官方 alt_ids、惰性视频 URL、79 字符完整 CSS 围栏且不作正文目标、三出处观察/五处原重复词/标点/属性/尾空格。当前正常 PR/main 后立即继续。

[原文术语第二批：字偶距、行高、易辨性和空格](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-original-002.json)：四项原术语交付十四条完整作者段落/十四出处、20 原字段/四独立摘要、十次精确旧指南关联及四份完整上下文；旧 1,289 样本无 SHA 复用。完整 79 字符 CSS 围栏、原备用 ID/外链、三措辞观察/五原标点重复词属性尾空格分别保留为惰性出处，不执行、修订、合并语义或增加正文/偏好票。四图均无字幕，无新字体引用。八项边界检查、完整独立审计和 SHA 复查通过，派生包 125,842 字节。术语累计八项/26 独特段落/26 出处，指南加术语 1,303 独特样本/1,309 出处；185 候选、原图字体、真实投票、权重和历史队列另计且未推进。下一份 [行长、字间距、可读性和节奏计划](20261101-google-fonts-knowledge-glossary-003-plan.json) 八固定小文本 6,218 字节已核实，十一段落、两原定性图注/两图注缺失、七次旧六指南关联尚待蒸馏；原缺失括号、discreet base unit 与摘要尾空格不修正，Readability/Legibility 不合并。正常 PR/main 核对后立即继续。

[原文术语第三批：行长、字间距、可读性和节奏](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-original-003.json)：四项术语交付十一完整原文段落/十一出处、15 有序字段/四独立摘要、七次旧六指南关联、四份全覆盖上下文和 15 字面主题索引。保留 Measure/Rhythm 对同一行高指南的两次关系，Readability/Legibility 不合并；两条原定性图注/两缺失另计，不计正文、字体或偏好票，原缺失括号、discreet base unit 与摘要末空格不修正。八项实质测试、完整独立重建和 SHA 复查通过，104,495 字节；旧 1,303 样本无复用。术语累计十二项/37 独特段落/37 出处，指南加术语 1,314 独特样本/1,320 出处；185 候选和原文件队列另计。下一份 [设计师、排版师与排版概念计划](20261101-google-fonts-knowledge-glossary-004-plan.json) 八固定小文本 3,750 字节已核实，八实质段落/七次旧三指南关联尚待蒸馏；完整出版方推广段落将惰性保留并排除知识目标，两术语同配图目录 tree 的复用不计新作品。正常 PR/main 后立即继续，未训练模型或下载原图字体。

[原文术语第四批：字体设计师、排版师、排版与字体排印](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-original-004.json)：四术语交付八完整实质段落/八出处、15 有序字段/四独立摘要、七次旧三指南关联、四完整上下文和八字面主题索引；完整出版方推广语另作惰性出处，不计知识目标，不执行或推断技能/训练完成。部分截句/改词/改范围均被独立适配器拒绝，四图均无字幕；两术语共用配图目录 tree 的事实只计元数据复用，不计原图/像素核验或新独立作品。八项实质检查、完整独立重建和 SHA 复查通过，87,952 字节；术语累计十六项/45 独特实质段落/45 出处及一独立推广出处，指南加术语 1,322 独特样本/1,328 出处，旧史未改。下一份 [Font/Typeface/Type foundry/Family 计划](20261101-google-fonts-knowledge-glossary-005-plan.json) 八固定小文本 5,613 字节已核实，十一新独特段落/十二出处尚待蒸馏：一个完整段落精确 SHA 重复须合并知识样本但保留双出处，相近但不同的正文与原 alt 不模糊合并；23 字段/四独立摘要/十三次旧十指南关联及同值双惰性视频 URL 按来源分别计数。正常 PR/main 后立即继续，无原图字体、真实票或权重。

[原文术语第五批：Font、Typeface、Type foundry 与 Family](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-original-005.json)：四术语交付十一新完整原文样本/十二来源出处，一个 Font/Typeface 最后段落精确 SHA 共用知识样本但保留双 body 哈希/位置/术语引用；不同开篇、比喻、alt 和概念 ID 不作模糊合并。23 有序字段/四独立摘要（两同值）/十三次旧十指南关联、同值双惰性视频 URL、四无字幕图和四完整上下文均按来源保留，原 Roboto/六字重示例不计原字体或已验变体。七项实质检查、完整独立审计和 SHA 复查通过，111,347 字节；术语累计二十项/56 独特实质段落/57 出处，指南加术语 1,333 独特样本/1,340 出处，未下载原图字体/视频或训练权重。下一份 [既有原文术语链接关联计划](20261101-google-fonts-knowledge-glossary-term-relations-001-plan.json) 只复用五批/四十原小文本路径 28,077 字节，不重生或新增段落：预检 127 原链接、55 精确现有术语关联/54 有向术语对及 72 未解析链接/37 原 ID，均为已知目录候选，不重计发现或自动抓取；原标签/URL/完整 UTF8 跨度、重复出处与未解析 null 目标须保留。正常 PR/main 后立即推进，单次索引或 PR 不完成持续任务。

[既有原文术语链接关联首批](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-term-relations-001.json)：只复用五批/二十术语/56 独特原文/57 出处及四十已核实小文本路径 28,077 字节，新增 127 原链接出处、55 精确同版本已交付术语引用/54 有向术语对及 72 未解析出处/37 原 ID 索引。Readability→Legibility 两处原 legible/legibility 标签与不同位置均保留；未解析目标为 null，37 原 ID 只关联既有185候选目录 tree，不重计发现、虚构定义、跳转别名或自动抓取。原标签/markup/URL/native ID/完整绝对 Unicode 与 UTF8 跨度/出处/样本/术语引用经过八项实质测试、完整独立 URL 起始重建和 SHA 复查，486,384 字节，未增加或重生原文段落、原文件或偏好票。指南加术语仍 1,333 独特样本/1,340 出处。下一份 [衬线/无衬线/板状衬线/等宽原文计划](20261101-google-fonts-knowledge-glossary-006-plan.json) 按字体分类价值独立选取，八固定小文本 6,614 字节已核实，十五完整段落/七次旧两指南关联尚待蒸馏；保留类型限定语与二十原字体示例/十九惰性 URL，不推断原字体或实测分类。72 个旧 null 目标不改，七处可能新增目标只留后续独立关联机会。正常 PR/main 后立即继续，未训练模型权重。

[原文术语第六批：衬线、无衬线、板状衬线和等宽](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-original-006.json)：复用既有脚本交付十五新完整原文/十五出处、15 有序字段/四独立摘要、七次旧两指南关联、四完整上下文/四无字幕图和十一字面主题索引。原 sometimes/typically/generally/arguably/usually/例外/all or most 限定语、二十字体示例/十九完整原 URL 和一个无链接 Courier 全保留，不转成实测分类、原字体或已核验变体。七项实质检查、完整独立重建和 SHA 复查通过，109,015 字节；旧链接快照实际清单/脚本/输出 SHA 与72原 null 均验证不改。术语累计二十四项/71 独特实质段落/72 出处，指南加术语 1,348 独特样本/1,355 出处，未训练权重。下一份 [历史原链接新增目标引用计划](20261101-google-fonts-knowledge-glossary-native-target-resolutions-001-plan.json) 零下载复用原出处，七处原 null 链接可精确对应四新术语定义，尚未交付；须独立增量引用而不改旧 72/37 行或添加新段落链接，固定原127链接范围的派生视图才计62已解析/65未解析/33原ID，原标签大小写/术语别名不用于选择目标。正常 PR/main 后立即推进。

[原术语链接新增目标引用首批](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-native-target-resolutions-001.json)：新增七条精确 native ID 目标引用/七术语对索引增量，引用四个已验收分类定义，保留旧出处记录 SHA、原 null、标签与新目标独立引用。原大写 Serif 不通过显示名大小写匹配选目标；别名、URL 解码、模糊名称、不同版本/数据许可/路径/记录哈希或已解析旧链接均拒绝。原127链接/55引用/72 null/54索引/37原ID行清单脚本输出 SHA 验证不改，叠加视图仅在原范围内计62已解析/65未解析/33原ID。七项实质测试、完整独立重建和 SHA 复查通过，26,190字节；无新增段落/定义/链接出处/原图字体/票/权重。下一份 [正文、展示、文字内容与 Type 原文计划](20261101-google-fonts-knowledge-glossary-007-plan.json) 八固定文本5,217字节已核实，十二原段落、六次旧三指南关联及一惰性视频URL尚待蒸馏；原8–18 points/pixels不换单位、:root不执行、focussing和Today at Google Fonts源快照不改。现有底表/首引用增量均冻结，二十一处未来目标机会不在本批计解析。正常 PR/main后立即继续。

[原文术语第七批：正文、展示、文字内容与 Type](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-original-007.json)：复用既有脚本交付十二新完整原文/十二出处、15有序字段/四独立摘要、六次旧三指南关联、四完整上下文/四无字幕图、一惰性视频URL及八字面主题索引。原Body/Display双重语境、text/body尺寸语境可互用但原生ID不合并；原 `around 8 to 18 points/pixels` 不换单位、`:root` 不执行、`focussing` 及 `Today at Google Fonts` 历史源表述不修订或升级当前资产覆盖。八项实质检查、完整独立审计和SHA复查通过，97,334字节；实际底表/首引用增量清单脚本输出SHA均复查不改。术语累计二十八项/83独特段落/84出处，指南加术语1,360独特样本/1,367出处，无原图字体或权重。下一份 [旧链接目标引用第二批计划](20261101-google-fonts-knowledge-glossary-native-target-resolutions-002-plan.json) 零下载复用原证据，排除首批已引用七处后，二十一处旧链接可精确对应四新定义，尚未交付；独立增量和21术语对引用须保留全部旧null/索引/首引用历史，只在原127链接范围派生83已解析/44未解析/29原ID，不添加新段落链接或重复解析旧出处。正常PR/main后立即继续。

[原术语链接新增目标引用第二批](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-native-target-resolutions-002.json)：新增21精确原生ID目标引用/21术语对索引增量，引用四已验收文本用途定义；独立核实首批清单/源记录/目标/脚本/输出SHA和顺序，排除其七旧出处，缺失跳跃前缀/重复解析/更改旧源哈希标签目标均拒绝。原127链接/72null/37原ID及首批七引用记录和62/65/33历史视图全部不改，叠加后仅在原范围派生28累计引用增量/83已解析/44未解析/29原ID。七项实质检查、完整独立重建和SHA复查通过，68,096字节；无新增段落/定义/链接出处/原图字体/真实票或权重。下一份 [光学尺寸、x高度、字重和样式原文计划](20261101-google-fonts-knowledge-glossary-008-plan.json) 八固定文本5,378字节已核实：九独立完整段落与一完整比较上下文尚待蒸馏；原 `tend to have` 引导、三项列表、`than those` 续段完整保留，两依赖段和三项不作为独立断言。22字段/四摘要/十四次旧七指南关联/一描述图注和三图注缺失另计，Style原of of和Source Serif Pro不修复或桥接字体版本，现有底表/两引用增量均冻结。正常PR/main后立即继续。

[光学尺寸、x高度、字重和样式原文第八批](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-original-008.json)：四术语新增九条独立完整段落/九出处，另计一完整光学比较上下文，原 `tend to have` 引导、三项列表和 `than those` 续句的限定词、顺序、标点、间隙及 Unicode/UTF8 位置全部保留，两依赖段和三列表项不成为独立断言。22有序字段/四摘要、十四次原生ID关联至七旧指南、四惰性图关联/一描述图注/三图注缺失及四完整上下文独立计数。Style 原 `of of` 和 `Source Serif Pro` 两位置不修复或映射字体版本，内联CSS不执行；八项实质测试、逐行独立重建和SHA复查通过，109,982字节。词条累计32、独立段落92/出处93，指南加词条1,369/1,376，完整条件比较另计一；旧127链接/72历史空值及28增量引用不改，无新原图字体/票/权重。下一份 [原链接目标第三批计划](20261101-google-fonts-knowledge-glossary-native-target-resolutions-003-plan.json) 预检九精确目标引用/九对索引，尚未生成；正常PR/main后立即继续。

[原术语链接目标引用第三批](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-native-target-resolutions-003.json)：复用原生产器，新增九精确ID目标引用/九术语对增量；旧校验器的第二批21/7固定断言保留，新独立完整前缀校验器按实际记录、许可和计划重建全部计数，四项当前批次/错误计数/重复旧源/精确目标边界测试通过。原127链接/72历史空值和两旧增量28引用不改，派生累计37增量/92已解析/35未解析/25原ID；33,223字节及SHA复查通过，不增原段落/定义/原图字体/票/权重。下一份 [Glyph、Character、Letterform、Stroke 原文第九批计划](20261101-google-fonts-knowledge-glossary-009-plan.json) 八固定小文本4,778字节已核实：预检十一唯一完整段落/十二出处，仅一完全相同的Glyph/Character末段共享样本，两出处分别保留；相近文字不模糊合并，概念区分、原引号形态及惰性链接不修复或执行。十六字段/四摘要/八次旧七指南关联/四无图注图关联尚待蒸馏，旧完整光学比较和全部索引冻结。正常PR/main后立即继续。

[字形、字符、字母形与笔画原文第九批](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-original-009.json)：复用未修改适配器，四术语新增十一唯一完整段落/十二出处；Glyph与Character仅完全相同末段共享一个样本，两正文SHA、Unicode/UTF8位置和词条上下文分别保留，其余相近定义/Unicode映射/条件比较/摘要/alt均不模糊合并。原抽象字符与字形、多对一/一对多及sometimes限定不改，原 `“glyph“` 和混合引号 `“character."` 两位置保留，原 `/lesson/exploring_punctuation` 不纠正、不导航、不虚造元数据关系。16字段/四摘要、八次原生ID关系至七指南、四无图注惰性图关联和四完整上下文独立计数；八项实质测试、独立重建及SHA复查通过，95,217字节。词条累计36、独立段落103/出处105，指南加词条1,380/1,388，旧完整光学比较另计一，原链接及37引用增量不改，无新增原图字体/票/权重。下一份 [旧链接目标第四批计划](20261101-google-fonts-knowledge-glossary-native-target-resolutions-004-plan.json) 预检十二精确目标引用/十二术语对，尚未生成；正常PR/main后立即继续。

[原术语链接目标引用第四批](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-native-target-resolutions-004.json)：复用未修改生产器和独立完整前缀校验器，新增十二精确ID目标引用/十二术语对增量，逐项重建全部源/目标/历史前缀/记录引用/许可/计数与SHA，排除37旧出处；原127链接/72历史空值及三旧增量不改。派生累计49增量/104已解析/23未解析/21原ID，42,270字节及SHA复查通过，无新段落/原图字体/票/权重。下一份 [断词、孤行、文本边缘和基线第十批计划](20261101-google-fonts-knowledge-glossary-010-plan.json) 八小文本4,822字节已核实：预检十独立完整段落，加两组完整冒号引导与未标语言连字符例子、一个完整惰性外部资源指针；需独立封闭适配器，保留原引导限定、完整围栏、空语言标记、间隙、正文措辞及Rag末尾空格，不拆出两引导段、不执行例子或链接。13字段/四摘要/五次旧四指南关联/四图关联与两描述图注、两图注缺失独立计数；旧完整光学比较和全部索引冻结。正常PR/main后立即继续。

[断词、孤行、文本边缘与基线原文第十批](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-original-010.json)：四术语新增十条独立完整段落/十出处，另计两组完整引导与连字符例子知识上下文、一完整惰性外部资源指针。封闭生产器和独立行解析器保留原冒号引导、Generally/风格指南限定、未标语言围栏、例子、间隙及UTF8位置，不将两引导或片段变为独立断言，不执行例子/链接或推断外部许可。13有序字段/四摘要、五次原生关系至四旧指南、四惰性图关联/两描述图注/两图注缺失及四完整上下文独立计数。原 `both and left and right` 和Rag末尾ASCII空格保留；两种orphan含义、源绝对双连字符句、typically/if possible限定及16像素例子按原文保留，不视为实验、通用真理或单位换算。十项实质测试、完整独立重建及SHA复查通过，100,888字节；词条累计40、独立段落113/出处115，指南加词条1,390/1,398，旧完整光学比较另计一、当前完整例子另计二，无新增原图字体/票/权重。下一份 [旧链接目标第五批计划](20261101-google-fonts-knowledge-glossary-native-target-resolutions-005-plan.json) 预检四精确引用/四术语对、三目标ID，Rag不虚造旧引用；正常PR/main后立即继续。

[旧术语链接目标第五批及Roboto Serif同版本元数据](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-native-target-resolutions-005.json)：新增四精确目标引用/四术语对、三目标ID，原127链接/72历史空值及49旧增量不改，派生累计53增量/108已解析/19未解析/18原ID，19,167字节及完整独立重建/SHA复查通过；Rag不虚造旧引用。为新Grade原图注补齐 [源字体仅元数据087](20261101-source-font-metadata-087-evidence.json)：两固定METADATA/OFL小文件6,233字节原Git/SHA和CRLF核实，复用未修改生产器生成一档案/两声明变体/四轴，独立保留47原字段/九消息块/93CRLF、来源路径与原URL，四项错误范围/修订/原生就绪/原事实边界测试及逐字节复查通过，无设计新链接或正式提升。源档案累计87批252家族，正式334与既有指南引用不改；无新增原图字体/票/权重。环境ready后已复核待归档成果及八文本缓存，未重生成或声称接管旧队列。下一份 [可变字体、轴、实例与Grade原文第十一批计划](20261101-google-fonts-knowledge-glossary-011-plan.json) 八文本8,322字节已核实：预检十二独立完整段落，加一完整三项收益上下文；保留400/500/427等示例及限定、不拆引导/列表项、不执行CSS/视频/链接，Grade图注仅按原名与同版本087关联；24字段/四摘要/十四次旧六指南关系/四图关联/两图注及一原alt措辞观察独立计数，正常PR/main后立即继续。

[可变字体、轴、实例与Grade原文第十一批](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-original-011.json)：四术语新增十二完整独立段落/十二出处，另计一完整引导与三编号收益条目的知识上下文；完整保留1./2./3.、粗体标签、Markdown、400/500/427例子、might/for example/directly/indirectly限定及末尾LF，不把引导或条目变成独立断言/测量/偏好。24有序字段/四摘要、十四原生关系至六旧指南、四惰性图/两图注/两图注缺失、两相同URL的独立字段出处及四完整上下文分别计数。Grade图注仅以原名称和编码URL关联已验收同版本Roboto Serif元数据，复验原元数据/OFL和审计SHA，不重生成档案或推断视觉/字形/原字体许可；轴ID不合并，2016/五轴与CSS原文、Recursive Light例子、Grade印刷屏幕纸张限定和a their照录。十项实质测试、全行独立重建及SHA复查通过，133,508字节；词条累计44、独立段落125/出处127，指南加词条1,402/1,410，完整比较/例子/收益列表分别另计。下一份[旧链接目标第六批计划](20261101-google-fonts-knowledge-glossary-native-target-resolutions-006-plan.json)仅预检三精确引用/三术语对；正常PR/main后立即进入下一项。

[旧术语链接目标第六批](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-native-target-resolutions-006.json)：新增三精确目标引用/三术语对至Variable Fonts/Grade，排除53旧出处，原127链接/72历史空值和旧增量不改；只在固定范围派生累计56增量/111已解析/16未解析/16原ID。完整独立重建及SHA复查通过，16523字节，不新增原文或定义。下一份[字形轴与参数轴原文第十二批计划](20261101-google-fonts-knowledge-glossary-012-plan.json)已核实八文本7,109字节并零下载复查：预检十新独立段落/十一出处（仅一相同完整CSS大小写段落共享）、两完整API引导与四列表知识上下文、一惰性内部指针；保留88/116、-1000、2000、0和行单元格原文，不当作原字体实测值或现行规范认证，两引导不拆成独立断言。15字段/四摘要/七关系至三指南/四惰性图及四图注缺失独立计数，轴原ID区分；often be modified与YOPQ原标签/代码矛盾照录，不纠正/执行。全部旧上下文冻结，正常PR/main后立即进行完整表格/指针适配、实质测试与样本蒸馏。

[字形轴与参数轴原文第十二批](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-original-012.json)：四术语新增十独立完整段落/十一出处，仅一相同完整CSS大小写段落共享样本，保留两正文SHA/位置/原ID上下文，不合并近似定义。两完整API引导与四列表格知识上下文另计，四表头/分隔行/数据行/每格原符号空白及UTF8位置保留；XOPQ88与YOPQ116、-1000/2000/0保持字符串，不视为原字体默认值、实测范围或现行规范认证，两引导与单元格不变成独立段落。内部Explore more完整指针惰性且不新增知识断言/指南。15有序字段/四摘要、七元数据关系至三指南、四惰性图/四图注缺失独立计数；字形轴与可变轴区分，原expert-use/usually/some/typically/often限定、often be modified及YOPQ原Thin Stroke/XOPQ措辞照录不纠正或执行。十项实质边界测试、全行独立重建及SHA复查通过，120,156字节；旧上下文、两历史图注字体清单和六旧目标增量冻结。累计词条48、独立段落135/出处138，指南加词条1,412/1,421。下一份[旧链接目标第七批计划](20261101-google-fonts-knowledge-glossary-native-target-resolutions-007-plan.json)预检四精确引用，正常PR/main后立即连同下一原文资格推进。

[旧术语链接目标第七批](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-native-target-resolutions-007.json)：新增四精确目标引用/四术语对，排除56旧出处，原127链接/72历史空值及六旧增量不改；固定范围派生累计60增量/115已解析/12未解析/12原ID，完整独立重建及SHA复查通过。下一份[粗体、斜体、正体与超家族原文第十三批计划](20261101-google-fonts-knowledge-glossary-013-plan.json)已核实八文本6,275字节并零下载复查，预检十一新完整段落/十一出处，无精确重复；15字段/四摘要、七关系至四指南、四惰性图/四图注缺失独立计数。保留Bold相对字重限定、Italic与oblique及伪斜体原条件/原“faux“引号，Regular字重/正体/字宽多义和三行完整段落/CSS，Superfamily原家族/例子/查询链接，不纠错、执行或新建字体关系/原文件计数；复用未修改生产器与独立审计器，正常PR/main后立即蒸馏并测试。

[粗体、斜体、正体与超家族原文第十三批](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-original-013.json)：复用未修改生产器与独立审计器，四术语新增十一完整段落/十一出处，无精确重复；15字段/四摘要、七原生关系至四旧指南、四惰性图及四图注缺失分别计数。保留Bold usually/possibly/arbitrary/设计师决定限定与700原文、Italic almost-always/cursive/oblique/软件不可用条件及原绝对避免伪体建议、“faux“原引号；不当作独立实验或偏好结论。Regular字重400、正体/roman样式、较少明确命名字宽的区别和含两LF的三行澄清段落/CSS完整保留；Superfamily结构/家族例子与十九条原字体样张/查询链接惰性照录，不纠错/执行、合并名称/查询参数、建立新字体档案或推断原生参数/打包性能。八项实质语义/UTF8测试、全行独立重建和SHA复查通过，96,049字节；旧图谱及两历史图注字体清单/输出另行SHA校验不重生成。累计词条52、独立段落146/出处149，指南加词条1,423/1,432；下一份[旧链接目标第八批计划](20261101-google-fonts-knowledge-glossary-native-target-resolutions-008-plan.json)预检四精确引用，正常PR/main后立即继续下一原文资格。

[字体呈现/大写/连字原文第十四批及旧链接目标第八批](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-original-014.json)：在同一审阅增量交付八新完整段落/八出处和四旧链接目标引用/四术语对（只关联已验收第十三批原ID），原127链接/72历史空值/60旧引用不改，固定范围派生64增量/119已解析/8未解析。完整图库支持/筛选段落已在旧指南存在，仅新增带旧样本引用及新源位置的惰性上下文关系，输出不重放该正文、不新增独立样本或改写旧分类；URL/按钮方向及当时支持声明保持数据。16字段/四摘要、七关系至六指南、四惰性图/两普通图注/两缺失、一YouTube字段独立计数；monolinear通常/光学外观、全大写条件性间距建议、连字liga/dlig/可用条件/替代字形区别及四处QUIET/LOUD混合引号照录，不执行或当实测/偏好。八项实质测试、完整独立重建及SHA复查通过，原文派生98,173字节、目标引用20,259字节，原缓存八文本5,042字节只采一次且零下载复查。累计词条56、独立段落154/出处157，指南加词条1,431/1,440；下一份[旧目标第九批计划](20261101-google-fonts-knowledge-glossary-native-target-resolutions-009-plan.json)预检四引用，正常PR/main后立即与Em/Unit/Unicode/Dashes等原文核查继续。

[Em/Unit/Unicode/Dashes原文第十五批及旧目标第九批](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-original-015.json)：同一增量新增十三完整段落/十三出处，并补四条已验收旧词条目标/四术语对；排除64旧出处，原127链接/72历史空值及旧增量不改，固定范围派生68增量/123已解析/4未解析。八原文本5,269字节一次采集并零下载复查，复用未修改原文生产器/独立审计器；15字段/四摘要、七关系至六指南、五惰性图/五图注缺失独立计数。Em两前导LF、16px/12pt和字宽in-theory/approximately/many-fonts限定、Unit绝对/相对/物理像素条件、Unicode原普遍表述及三A例子/覆盖限定按源保留，不作单位换算/实测字形/cmap或每字形映射验证；“M;”与typically takes up typically两原文位置不纠正。八项实质测试、完整独立重建与SHA复查通过，原文派生101,655字节、旧引用20,426字节；累计词条60、独立段落167/出处170，指南加词条1,444/1,453。下一份[旧目标第十批计划](20261101-google-fonts-knowledge-glossary-native-target-resolutions-010-plan.json)仅预检最后四引用，预计只闭合原固定127链接视图；正常PR/main后仍立即继续其余有价值原文/标注。

[字形结构/大小写/变音符号原文第十六批及固定旧链接收口](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-original-016.json)：八术语新增21完整段落/21出处，另计一完整usually引导与两项目的知识上下文，保留1./2.、限定、示例、偏好措辞及全部UTF8位置，不把引导/条目作独立段落或真实票。27字段/八摘要、十一关系至八指南、十惰性图/十图注缺失及八正文上下文分别计数；三Ascenders文件路径原大小写、字形度量条件、cap-height平顶/曲顶区别、Counter/Terminal/Case/Small-caps语境、US/UNESCO、é/è/ø及two— are/merçi原文均保留，不纠正或执行CSS/字体动作。十项实质测试、全行独立重建及SHA复查通过，174,424字节；最后四旧目标引用/四对20,665字节，原127链接/72历史空值不改，仅固定派生视图72增量/127有目标/零未解。累计词条68、独立段落188/出处191，指南加词条1,465/1,474；这不表示持续任务完成。下一份[格式与样式第十七批采集计划](20261101-google-fonts-knowledge-glossary-017-intake-plan.json)只含八已核实目录/16固定Git blob与大小共11,291字节、许可与容量边界；正文尚未下载，不猜段落统计，正常PR/main后立即采集、独立资格核查、蒸馏并继续。

[字体格式、样式与 Weight-axis 原文第十七批](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-original-017.json)：八词条新增21完整段落/22出处，一段精确复用既有012样本；另计完整API引导/400-1-1000-1表格及完整CSS引导/350-780代码上下文，依赖引导、单元格和代码不作独立段落或实测参数。37原字段/八摘要、20关系至13指南、八惰性图/两图注/六缺失/一惰性视频分别保留；Epilogue图注仅关联既有079同版本元数据，原元数据和OFL核对，原轴100..900与API表格1..1000不混算。En末尾空格、条件与相对日期、Oblique/Faux区别、Stylistic-set个人口味措辞及”a”原引号、wght/UPPERCASE矛盾均不修正、不执行、不作票或当前规范认证。13项实质测试、全行独立审计及SHA复查通过，204,404字节。累计76词条、209独立段落/213出处，指南加词条1,486/1,496。下一[数字与标点第十八批采集计划](20261101-google-fonts-knowledge-glossary-018-intake-plan.json)只含八核实目录和16固定小文本共9,814字节；正文尚未下载，正常PR/main后立即采集和独立资格核查，不把本批或固定旧链接收口当作持续任务完成。

[数字与标点原文第十八批及并列图注元数据](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-original-018.json)：八词条新增21完整段落/21出处；另计完整英式出版风格条件段落与西班牙/法俄葡土/德语三项列表上下文，不拆作独立或普遍规则。27字段/八摘要、十一关系至七指南、九惰性图/一完整并列图注/八缺失分别计数；⅜重复、分数斜线差异、ordinal/faux/上下标条件、左对齐及左右阅读方向、双空格和原拼写引号均保留，源工具及URL不执行。三图注标签按原顺序及字面URL关联同版本026 EB Garamond、075 Noto Sans及本次独立校验的新088 Space Grotesk，后者与样本同PR审阅、前置状态不伪称已在main。088只新增一来源元数据档案/一声明变体/wght300..700范围，保留nominal400与Light名称、37标量/10消息及OFL原证据，两文本6,004字节、15,781字节派生；零原始字体、设计关系或正式提升。13项实质测试、全行独立重建及SHA复查通过，原文派生190,622字节；累计84词条230段落/234出处，指南加词条1,507/1,517，来源字体档案253/88批与正式334分别计数。下一[宽度与字形几何第十九批采集计划](20261101-google-fonts-knowledge-glossary-019-intake-plan.json)只含八核实目录、16固定文本共11,924字节，正文未采集；正常PR/main后立即接续，不把本批或图注/固定旧链接收口当作持续任务完成。

[宽度与字形几何原文第十九批](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-original-019.json)：八词条新增20完整段落/20出处；两段完整Scale引导与无语言标签数值围栏另计，保留17个原数字及1/2/4/8rem四行空格，依赖引导/数值不作独立结论或可执行CSS。33字段/八摘要、17关系至12指南、八惰性图/两图注/六缺失分别保留；宽度重绘/软件压缩区别及未闭合括号、multiplexed按钮条件、字号1/72英寸/1⅓像素/约70%/roughly-half/no-required-relationship、间距定义/无首末LF、Scale完整资源段及is-is、overshoot与ink-trap条件均为原文，不转换、纠正、执行或作实测/偏好票。David Libre图注仅关联本次同审阅的独立校验089来源档案，一档案/三声明normal400-500-700变体/无轴；两文本6,414字节、46字段/八消息及OFL保留，16,332字节派生，零字体原文件或正式提升。11项实质测试、全行独立审计及SHA复查通过，原文派生196,612字节；累计92词条250段落/254出处，指南加词条1,527/1,537，来源字体89批254档案与正式334分别计数。下一[分类与风格第二十批采集计划](20261101-google-fonts-knowledge-glossary-020-intake-plan.json)含八核实目录、16固定小文本10,437字节，正文未采集；使用独立命名采集器保留旧006代码，正常PR/main后立即接续，不把本批作为持续目标完成。

[分类、风格与定制字体原文第二十批](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-original-020.json)：八词条新增24完整段落/24出处，另计完整Classification末尾阅读引导，不作知识段落或新指南。26字段/八摘要、十关系至三指南、八惰性图/八图注缺失分别保留；历史/genre/usually/almost-always/not-necessarily-era、Geometric光学校正与90%原文、Humanist史述与有衬线/无衬线可能、Transitional与Didone限定、Fraktur具体风格、Script字体风格与文字系统区别均不作实测或普遍分类标签。Bespoke正文条件与摘要It's not normally not available双重否定分别保留；Google Sans图述不赋予字体下载许可，所有字体示例/查询/片段URL惰性，不新增档案或改旧未解关系。九项实质测试、全行独立审计及SHA复查通过，176,182字节；累计100词条274段落/278出处，指南加词条1,551/1,561；来源字体89批254档案及正式334维持原数。下一[文字系统第二十一批采集计划](20261101-google-fonts-knowledge-glossary-021-intake-plan.json)只含八核实目录及16固定小文本11,386字节，正文未采集；正常PR/main后立即接续，不把100词条或本批作为总体完成。

[文字系统原文第二十一批](../../catalog/iteration-20261101-google-fonts-knowledge-glossary-original-021.json)：八词条新增21完整段落/23出处，两段完全相同原文复用同一知识样本，Script与Writing-system及其原始alt_id保持独立。36字段/八摘要、15关系至七指南、八图/四图注/四缺失分别计数；保留Cherokee双零宽字符、空白行、尾空格及原始引号，历史/语言/字素/CJK覆盖陈述不作实测。三命名图注14原始锚点/16明确名称关联七个既有同版本档案；两个Noto Serif, Noto Sans组保留完整标签/URL及两个名称和逗号空格，Greek单数Typeface前缀仍含四名称。Roboto Slab只恢复与原归档成员SHA一致的两份小文本12,354字节，未重验整包或字体，历史available不能提升为本次可用；其余六字体只引用既有source-only档案。12项实质测试、完整独立审计及SHA复查通过，282,445字节；累计108词条295段落/301出处，指南加词条1,572/1,584，字体档案与原文件/Releases计数不变。下一[字形绘制与标志组合第二十二批计划](20261101-google-fonts-knowledge-glossary-022-intake-plan.json)仅八固定目录/16小文本10,962字节，正文未采集；正常PR/main后立即接续。
