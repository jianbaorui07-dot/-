# 后续扩充来源与轮次计划

本表记录新发现来源及清洗/归档计划，尚未采集这些来源的原文件。发布者规模与已入库数量分别记录，不能相加当成已采集数量。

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
