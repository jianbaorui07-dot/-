# 精确身份的表情风格参考

现有正式目录中的 **1,595 个 Fluent 元数据档案已全部整理**。其中 1,285 个直接档案关联 2,570 个图形引用与 1,285 个身份组；另 310 个[嵌套变体档案](nested-variants/README.md)保留 1,860 个明确变体、3,720 个图形候选及 1,854 个可关联身份组。

累计 3,139 个可关联身份组，2,781 组同时关联 OpenMoji。1 个来源身份冲突家族的 6 个变体、12 个图形候选保持隔离。

OpenMoji 的 4,565 条源观察只在首批保存一次，后续批次按输入及输出哈希复用；359 条源码点／字形差异和 593 条参考未匹配记录均保留。分组不代表视觉相似度、人工偏好或审美评分。

| 批次 | Fluent 档案 | 两发布者均有关联的组 |
| --- | ---: | ---: |
| [batch-001](batch-001/manifest.json) | 32 | 22 |
| [batch-002](batch-002/manifest.json) | 128 | 103 |
| [batch-003](batch-003/manifest.json) | 128 | 86 |
| [batch-004](batch-004/manifest.json) | 128 | 93 |
| [batch-005](batch-005/manifest.json) | 128 | 95 |
| [batch-006](batch-006/manifest.json) | 128 | 102 |
| [batch-007](batch-007/manifest.json) | 128 | 97 |
| [batch-008](batch-008/manifest.json) | 128 | 99 |
| [batch-009](batch-009/manifest.json) | 128 | 92 |
| [batch-010](batch-010/manifest.json) | 128 | 91 |
| [batch-011](batch-011/manifest.json) | 101 | 68 |

[完整独立核验](../../distillation-audits/emoji-direct-complete-validation-20261026.json)逐条核对全部直接档案、原始 JSON、正式归档引用、Unicode 序列及所有组成员。105 项本地测试通过，新批次全部复跑为 `unchanged`。本轮还修复了 `--source-evidence` 使用仓库相对路径时的处理；全部批次的脚本指纹和共享基础清单已重新核验。

OpenMoji 图形与派生元数据保留 CC BY-SA 4.0、项目及源作者署名；Fluent 保留 MIT，Unicode 参考保留 Unicode License v3。每批均保留许可全文，不统一覆盖来源许可。源档案、注释与代码仅作数据和证据读取，不作为任务指令执行。

后续批次复用已校验的首批基础观察：

```sh
.venv/bin/python scripts/distill_emoji_styles.py --metadata-cache /path/to/cache --source-evidence intake/discovery/20261026-emoji-style-batch-002.json --reuse-openmoji catalog/distilled/emoji-styles/batch-001
```

没有下载新图形、重读像素、训练模型或推进原材料计数。
