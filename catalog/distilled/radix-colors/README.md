# Radix 配色事实

从 `radix-ui/colors@dbdb85470547c7d34b9001f48fddb08ded335979` 恢复的 7 份源文件共 121,385 字节，全部匹配正式归档 SHA-256 与固定版本 Git blob。保留 MIT [许可](SOURCE_LICENSE.txt)和[来源说明](SOURCE_README.md)。

- `color-scales.jsonl`：252 个命名色阶、3,024 个原始色值。保留导出名、原 token、明暗／通用透明模式、sRGB／Display-P3、RGBA 分量、源行号与字符位置。相同 token 在明暗导出中的定义分别保留。
- `opaque-srgb-contrast.jsonl`：仅对 62 个非 alpha 变体的 sRGB 色阶，计算每阶内部 66 个无序色值对，共 4,092 条对比度事实。阈值使用未四舍五入的比率。
- 128 个 alpha 变体完整保留，其中有 140 个原值省略透明度、实际 alpha=1；这些原值仍属于来源的 A 变体，不改写或迁移到不透明色阶。
- Display-P3 与 alpha 变体未做色域转换或背景合成，不输出其 sRGB 对比度。源文件没有逐步用途说明，`publisher_step_roles=null`，不从序号推断背景、边框或文字角色。

对比度是数值计算，不是人工偏好或整体可访问性结论。未生成审美投票、训练／测试划分或模型权重。原始材料计数与待上传队列未推进。

[清单与公式](manifest.json)记录输入指纹及全部输出 SHA；[独立核验](../../distillation-audits/radix-validation-20261026.json)以逐行状态机重建全部色阶，再以 50 位 Decimal 精度重算全部对比度。85 项本地测试通过，相同输入复跑为 `unchanged`。

```sh
.venv/bin/python scripts/distill_radix.py --metadata-cache /path/to/radix-metadata
```

缓存需含清单指定版本的 7 个原文件。解析器只读取固定格式的对象字面量，不执行 TypeScript 或 README 中的命令。
