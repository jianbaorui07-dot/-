# 云端待上传资料

本目录保存分类与关联清单。原始资料包仍在本任务云环境，尚未通过 GitHub Releases 归档，不能计入正式资料统计。

已校验 44,998 个新增去重文件、20,489 条新增记录，44 包；原文件共 8,535,396,378 字节。

Lunara 的 2,000 条、Google Fonts 选定的 10,768 个来源文件已在云端收齐；这两个范围的新增原文件尚未上传。

| 来源 | 新增记录 | 云端累计记录 | 云端选定范围 |
|---|---:|---:|---|
| [crello](graphic-design/layout-templates/crello.index.json) | 2,107 | 2,601 | in_progress |
| [lunara](aesthetics/curated-generated-style/lunara.jsonl) | 1,999 | 2,000 | complete |
| [lunara-variations](aesthetics/style-variation-studies/lunara-variations.jsonl) | 296 | 465 | in_progress |
| [imagereward](aesthetics/text-image-preferences/imagereward.jsonl) | 1,387 | 2,157 | in_progress |
| [aesmmit](aesthetics/human-critique/aesmmit.jsonl) | 5,098 | 6,486 | in_progress |
| [cleveland](art-design-reference/open-museum/cleveland.jsonl) | 576 | 746 | in_progress |
| [google-fonts](typography/font-families/google-fonts.jsonl) | 9,026 | 10,768 | complete |

[Crello 逐设计关联](derived/crello-designs.index.json)：新增 2,107 套设计，含成图、布局参数与上游描述。

[ImageReward 图片与偏好关联](derived/imagereward-preferences.jsonl)：2,153 条已采图片记录全部匹配标注；三份原始表共 55,247 行、8,878 个提示词 ID；其中 2,153 个标注图像路径已有图片记录，53,094 个路径的图片尚未采到，标注路径重复 0、已采图片缺失标注 0。去重只合并相同内容，保留每条偏好关系。来源版本与图片内容重复数见 [关联审计](derived/imagereward-summary.json)。

[图片解码、字体签名与文件校验](quality.json) · [完整统计及独立断点](summary.json)

去重按原采集规则保留所有来源引用、许可及变体关系。未进行逐项人工视觉审核或模型训练。

当前没有采集进程。恢复上传后，应先以一个真实新增小包验证上传、下载字节及 SHA-256，再归档队列、同步正式索引和可恢复数据库；随后从剩余五个来源的断点继续。

[最小上传身份配置审阅说明](../../intake/release-upload-review.json)。Releases 主机此前返回 401；根因尚未确定，不能认定仓库写权限不足。本轮未修改凭据、权限或重复失败上传。
