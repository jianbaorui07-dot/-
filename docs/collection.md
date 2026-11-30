# 资料还原与采集接续

本页的命令从仓库根目录执行。读取私有资料包时，GitHub CLI 使用有该仓库读取权限的账号。

## 还原资料包

1. 从分类索引定位设计或素材记录，再到 `assets` 找 `archive`、`member` 和 `sha256`。`archive` 是资料包文件名，`member` 是包内路径，`source_path` 对应上游文件位置。分片索引记录每个 JSONL 分片的行数、体积和校验值。[设计资料目录](../catalog/README.md)
2. 按 `archive` 查包清单，确认来自 `corpus-data` 的 Git 分块还是 GitHub Releases。还原脚本优先读本机 Git 对象，缺失时由 GitHub CLI 获取分块。脚本按包的存储方式校验分块和整包的字节数及 SHA-256。[资料包清单](../catalog/packages/) · [资料分支](https://github.com/jianbaorui07-dot/-/tree/corpus-data) · [原有 Release](https://github.com/jianbaorui07-dot/-/releases/tag/design-corpus-v1)
3. 按 `member` 从还原后的包取出文件。记录的 `metadata` 和原始标注保留设计意图、字体、坐标、作者或评分信息，具体字段随来源变化。使用前核对标明的上游许可。[来源清单](../intake/sources.json)

以下用 Open Doodles 的已归档包演示还原并列出包内文件。[示例包清单](../catalog/packages/open-doodles-20261025095624-001.tar.json)

```sh
python -m venv .venv
.venv/bin/pip install -r requirements.txt
archive='open-doodles-20261025095624-001.tar'
.venv/bin/python scripts/restore_archive.py "$archive"
tar -tf ".collection-work/restored/$archive"
```

如果环境通过 Git 读取仓库，可以按照清单中的 `chunks[].git_blob` 先获取所需分块，再运行还原命令。下面是该示例包的唯一分块。

```sh
git fetch --no-tags --no-write-fetch-head origin a2084da80672bc6da471a2ab9d969a3ba937d85e
```

## 统计与校验

- 正式索引按文件内容及解码后的规范化像素合并完全重复的素材。上游各处引用保留。感知哈希用于相似设计聚类，明确保留不同题材、配色和语义的变体。文件计数与逐设计关联以各自的索引为准。[正式入库统计](../catalog/collection-status.md) · [机器可读统计](../catalog/summary.json)
- 2026-10-25 的完整校验覆盖 50 个包、46,503 个去重文件，记录 0 个错误。报告以当时的包和索引为准。[完整校验报告](../catalog/verification.json)
- 2026-10-26 的暂存核验覆盖 44 个待归档包、44,998 个去重文件和 20,489 条新增记录。原包在当时的采集环境暂存。Rapidata 来源核查及部分标注整理进度记录在批次说明里。[暂存统计](../catalog/pending/summary.json) · [本轮进度](../catalog/progress-20261026.json) · [新增来源核查](../intake/discovery/README.md)

## 接续采集

非暂存采集的目标是同库 Releases。启用前按已有配置记录核对上传身份，再用一个实际小包验证上传、下载和 SHA-256。历史记录中的 Releases 上传请求返回过 401，当前仓库配置里的 `release_upload_enabled=false` 会在下载新资料前终止该命令。[存储配置](../intake/storage.json) · [上传恢复记录](../intake/release-upload-review.json)

上传和读回通过后，可在原采集环境继续。`COLLECTION_SOURCES` 可填 `all`，也可填逗号分隔的来源 ID。[来源清单](../intake/sources.json)

```sh
COLLECTION_STORAGE=releases COLLECTION_SOURCES=all .venv/bin/python scripts/collect.py --minutes 30 --source-minutes 3
```

每批原始文件上传成功后，索引和游标才随批次发布。恢复数据库由分块的压缩快照提供，新的采集实例可从 `state/checkpoint.json` 指定的版本恢复。超过分片阈值的分类索引使用 `.index.json` 定位 JSONL 分片。[恢复检查点](../state/checkpoint.json)

暂存容量、剩余来源和下一个操作以接续记录为准。历史快照中五个未收全来源的发布文件总量约 58.8 GB，包含已收录部分与打包开销。历史 Release 的五个 LICA 资产中有一个被正式清单引用。[接续记录](../catalog/continuation.json) · [历史 Release 盘点](../catalog/legacy-release-inventory.json)

自动接续登记描述的是定时工作，检索进度以实际运行和发布记录为准。独立 GitHub Actions 工作流支持手动运行，历史运行曾受账户账单或额度影响。[自动接续登记](../catalog/continuous-work.json) · [采集工作流](../.github/workflows/collect.yml)
