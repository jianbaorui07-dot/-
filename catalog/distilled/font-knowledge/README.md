# 字体事实与设计引用知识

已从既有归档的 **334 份 METADATA.pb（390,340 字节）**整理字体家族事实，固定源版本为 `google/fonts@e7db6ca603fd4862010383ff17ffd6cc4ffac1c0`。全部元数据经 Git blob 与旧归档 SHA 核对，并使用 Google Fonts 工具所采用的 `gfmetadata` 官方结构解析。

- 334 个家族档案，保留发布者的名称、设计者、许可代码、类别、子集、日期及已声明的字段。
- 632 个源表列出的字体变体均有正式归档引用；98 个家族保留可变轴范围。默认变体字重不会被当作可变字体仅有的字重。
- 另有 19 个原生字体记录未在本批家族元数据中列出，单独保留，未删除或强行归类。
- 许可声明分别为 APACHE2 42 个、OFL 292 个；其中 6 个家族在当前部分目录中没有家族许可正文引用，保持明确缺口，不能据此断言上游没有许可。

`design-font-references.jsonl` 保留 LICA 与 Crello 的 3,107 次源字体引用，其中 465 次以 Unicode／大小写／空白规范化后的家族名精确匹配到本批档案，涉及 282 个 LICA 设计和 123 个 Crello 设计。2,642 次未匹配引用原样保留；没有模糊匹配、猜测替代字体或自动选择具体字体变体。LICA 名称末尾的 `--400` 等数字后缀单独保留为源引用中的字重信息。

这是来源事实与检索关联，没有生成字体偏好标签、字体搭配审美规则或新字体二进制文件。子集和轴范围属于发布者元数据声明，本次没有独立检查字形覆盖、加载字体或渲染效果。每个家族继续关联自己的原许可正文及字体文件，不用统一许可覆盖全部字体。

[来源版本与解析器证据](../../../intake/discovery/20261026-google-fonts-metadata-version.json) · [输入／输出清单](manifest.json) · [独立核验](../../distillation-audits/font-knowledge-validation-20261026.json)

在经哈希核对的元数据缓存上可离线重建：

```sh
.venv/bin/python scripts/distill_font_knowledge.py --metadata-cache /path/to/verified-font-metadata
```
