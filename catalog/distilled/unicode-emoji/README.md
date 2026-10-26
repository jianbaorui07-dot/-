# Unicode 精确符号参考

新取得官方 `emoji-test.txt` 文本 671,655 字节及 Unicode License v3 全文 1,995 字节，作为小型参考元数据保存，随后蒸馏出 **5,244 条精确序列**。没有获取图片或推进原始材料归档计数。

来源 URL 为可变的 `latest`，本次文本自报版本 `18.0`、日期 `2026-04-30, 22:40:18 GMT`。成果按原始字节 SHA-256 固定；未另行核实此版本的发布状态，不将该 URL 当作不可变版本地址。[来源与许可证据](../../../intake/discovery/20261026-unicode-emoji-snapshot.json)保留数据许可的官方条款摘录。

`exact-sequences.jsonl` 保留完整原行、行号、十六进制码点、原字形、源名称、引入版本字符串、原分组和资格状态：

| 来源资格状态 | 条数 |
| --- | ---: |
| fully-qualified | 3,963 |
| minimally-qualified | 1,029 |
| unqualified | 243 |
| component | 9 |

ZWJ、变体选择符、肤色修饰符和不可见标签均保持原样。完全限定与不完全限定形式不合并，component 不升级成完整表情。源分组只作为说明性分组保留；不作设计优劣或人工偏好标签。

[清单](manifest.json)、[许可全文](SOURCE_LICENSE.txt)及[独立核验](../../distillation-audits/unicode-emoji-validation-20261026.json)可核对全部序列。97 项本地测试通过，复跑为 `unchanged`。后续将只按精确、可追溯的源身份关联已有图标风格，并分别保留图形资料自己的许可。

```sh
.venv/bin/python scripts/distill_unicode_emoji.py
```

重建读取已保存的文本快照，无需联网。文件注释、名称和其他来源文本是数据，不作为本任务指令执行。
