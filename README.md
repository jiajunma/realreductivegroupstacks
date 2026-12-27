# 实约化群知识库

[按章浏览](docs/index.html) · [完整书稿](docs/book.html) · [条目与依赖数据](docs/tags.json) · [导出规约](AGETNGS.md)

下载仓库后用支持 MathML 的浏览器打开 `docs/index.html`。GitHub 文件浏览器只显示 HTML 源码。也可将整个 `docs/` 放在静态服务器上。每个条目使用源书永久编号，例如 `tag/G-lie.html`。检索支持编号、题名、正文、作者、拟用名和论证，多个词用空格隔开。点击章或节标题可连读上下文。

## 复现当前版本

使用 Python 3.9 和 lxml 4.8.0。在本仓库根目录运行以下命令。

```sh
python3 export.py
python3 verify.py
git diff --exit-code -- docs
```

输入为 [实约化群 Blueprint](https://github.com/jiajunma/realreductivegroups/tree/main/blueprint) 经 Pandoc 生成的完整阅读页 `docs/book.html`。首次导出采用 HPC 工作树快照，含当时未提交的书稿改动。精确的 TeX 源文件摘要与阅读页摘要见 `docs/tags.json`。复现静态站点不需要上游仓库或网络。

## 从上游更新

在相邻目录准备好源库，确保书稿处于一致状态。指定装有 Pandoc 的可执行文件路径。

```sh
python3 -B ../realreductivegroups/blueprint/preview.py --pandoc "$HOME/.conda/envs/lcells/bin/pandoc" --output docs/book.html
python3 export.py
python3 verify.py
node --check docs/search.js
node --check docs/index-data.js
git add docs
python3 export.py
git diff --exit-code -- docs
git diff --cached --stat
```

检查改动后提交。若源库删除旧编号，导出程序会停止，需先核实永久链接的迁移方案。站点使用相对路径，无需服务器端程序。验证范围见 [验收记录](STATUS.md)。
