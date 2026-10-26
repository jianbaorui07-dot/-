# Fluent 嵌套变体参考

已核对全部 310 份正式来源元数据、1,860 个明确列出的 `unicodeSkintones` 变体和 3,720 个图形候选引用。原始元数据共 164,208 字节，均匹配既有归档 SHA 与固定版本 Git blob；没有下载图形。

关联依据是发布者检查代码中的六种肤色目录、元数据明确列出的允许序列，以及 Unicode 的五个肤色组件名称。Default 只接受与源 `unicode` 完全相等且不含修饰符的唯一序列；其他目录必须唯一对应一个允许序列，且其修饰符值唯一。**不按数组位置分配目录，不用完整表情的英文名相似度匹配。**

这是可追溯的属性关联，未从图形字节读取 Unicode 标签，也未独立核验图形视觉内容。计算出的变体字形明确标为计算结果，不冒充来源中单独提供的字形字段。

- `source-profiles.jsonl` 保留 310 个完整原始 JSON 对象、元数据归档引用及原始身份字段。
- `variant-observations.jsonl` 保留 1,860 个原始数组值、字段路径、码点、目录属性依据及图形候选；没有删除选择符、ZWJ 或肤色码点。
- `exact-style-groups.jsonl` 包含 1,854 个可关联变体组，其中 1,833 个同时关联 OpenMoji。没有偏好排名或人工投票含义。
- `quarantine.jsonl` 保留 6 个冲突变体及 12 个图形候选。来源 `Woman in motorized wheelchair facing right` 的 `unicode` 包含向右序列，但字形字段没有；整组隔离，不选择其中一个字段覆盖另一个。

所有 1,595 个 Fluent 元数据档案至此均已整理；共 3,139 个可关联身份组，另有上述 6 个源冲突变体隔离。原材料归档数量不变。

[清单](manifest.json)和[独立核验](../../../distillation-audits/fluent-nested-variants-validation-20261026.json)覆盖全部原始字段、变体、目录和图形关联。113 项本地测试通过，相同输入复跑为 `unchanged`。来源代码只通过 AST 读取常量，未执行其程序或文档命令。

Fluent 沿用 [MIT](FLUENT_LICENSE.txt)，OpenMoji 成员沿用 [CC BY-SA 4.0](OPENMOJI_LICENSE.txt)及共享基础记录中的源作者署名，Unicode 参考沿用 [Unicode License v3](UNICODE_LICENSE.txt)。原采集范围仅有 Color SVG 与 3D PNG，不声称取得其他发布者风格。

```sh
.venv/bin/python scripts/distill_fluent_variants.py --metadata-cache /path/to/emoji-style-metadata
```
