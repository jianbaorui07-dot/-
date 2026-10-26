# 精确身份的表情风格参考：首批

本批保留 4,565 条 OpenMoji 源观察及正式 SVG 向量引用，并取得 32 份 Fluent Emoji 原始元数据，关联 64 个正式图形引用。元数据与许可共恢复 2,261,936 字节，全部匹配固定版本 Git blob 与已有归档 SHA；没有下载图形素材或重读像素。

- `openmoji-observations.jsonl` 原样保留全部来源字段、作者、行号及向量关联。3,972 条 `hexcode` 可精确关联本仓库 Unicode 快照，593 条未匹配仍保留，未按英文名称推断为其他表情。
- 359 条来源 `hexcode` 与字形实际码点不一致；两者的原值和各自参考 ID 均保存，标记后排除出精确风格分组。没有删除变体选择符或擅自选择一个来源字段。
- `fluent-profiles.jsonl` 保留 32 个原始 JSON 对象及直接子目录中的图形。嵌套肤色／其他变体没有被赋予父目录身份。
- `exact-style-groups.jsonl` 有 32 个精确身份组，其中 22 组同时有 OpenMoji 与 Fluent 引用。剩余组保留 Fluent 自身的 3D／Color 来源风格。它们不是相似度验证、偏好配对或审美排名。

许可逐来源保留：OpenMoji 的图形／数据沿用 [CC BY-SA 4.0](OPENMOJI_LICENSE.txt)，署名为 [OpenMoji](https://openmoji.org/) 项目及每条源作者；[原 README](OPENMOJI_README.md)区分了图形／数据与代码许可。Fluent 沿用 [MIT](FLUENT_LICENSE.txt)，Unicode 身份参考沿用 [Unicode License v3](UNICODE_LICENSE.txt)。没有给混合资料统一改许可。

[清单](manifest.json)记录全部输入、来源快照及输出 SHA；[独立核验](../../../distillation-audits/emoji-style-batch-001-validation-20261026.json)逐条核对元数据、署名、归档引用及所有风格成员。105 项本地测试通过，复跑为 `unchanged`。没有新增人工投票、训练权重或原材料归档计数。

```sh
.venv/bin/python scripts/distill_emoji_styles.py --metadata-cache /path/to/emoji-style-metadata
```

后续批次可指定新的 `--source-evidence`，并用 `--reuse-openmoji catalog/distilled/emoji-styles/batch-001` 校验并复用本批 OpenMoji 观察，避免重复导出相同资料。只有原目录及 Unicode 输入哈希一致时才能复用。
