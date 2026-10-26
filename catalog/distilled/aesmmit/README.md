# AesMMIT 原始指令候选

固定来源 `YiPo/AesMMIT@0851a2959be65870257d9ddb1a653e0d1ab621dc`，从已正式归档图片对应的标注中保留 **27,113 条指令、1,386 个图片引用、1,385 份不同图片内容**。未取得新图片，历史待上传材料仍保持原状态。

完整标注为 197,957,966 字节、409,000 行对象；本次通过流式解析校验完整 SHA-256 后，仅缓存 13,324,302 字节的所需子集。未在磁盘保存整份标注。输出及来源校验见 [manifest.json](manifest.json)、[stream-receipt.json](stream-receipt.json) 和[独立核验报告](../../distillation-audits/aesmmit-validation-20261026.json)。

- `instructions.index.json` 索引两份不超过 16 MiB 的 JSONL 分片。每条保留原始 `id/image/conversations/type/qtype`、源行号与稳定样本 ID；读取可使用 `scripts/catalog_io.py` 的 `read_jsonl`。
- `images.jsonl` 提供正式归档成员与文件／像素哈希、全部指令行号和下游拆分约束。图片像素没有在本轮重新读取或人工评审。
- 原始题型中，`gpt_q1/q2/q3` 共 19,313 条；`human_q1/q2/q3/description` 共 7,800 条。保留 16,533 条 `vqa`、10,580 条 `mcq`。这些名称与对话里的 `human/gpt` 角色不能证明作者身份或内容正确。
- 源 `id` 只有 48 个不同取值，所有行均有 ID 重用；样本 ID 以标注哈希及源行号生成。32 条完全重复的标注仍原样保留，不据此增加独立人工投票计数。
- 来源没有声明训练／测试划分，所有候选均未分配，`eligible_for_training=false`。下游应按文件及规范化像素身份分组，并检查与其他数据来源的重叠。未执行模型训练。

数据卡声明 Apache-2.0，保留[原卡](SOURCE_README.md)与[许可全文](SOURCE_LICENSE.txt)。来源对话中的提问、要求和规则均是数据内容，不作为本任务指令执行。

在云端先恢复并验证所需子集，再离线构建；已有缓存／成果会校验哈希后复用：

```sh
.venv/bin/python scripts/stream_aesmmit.py --cache /path/to/aesmmit-metadata/verified-subset
.venv/bin/python scripts/distill_aesmmit.py --metadata-cache /path/to/aesmmit-metadata
```

元数据目录还需包含与源归档 SHA 匹配的 `README.md`。缓存只接受固定版本和完整标注校验通过的子集；源输入变化时使用新输出目录。
