# 实约化群知识库

[在线阅读](https://jiajunma.github.io/realreductivegroupstacks/) · [完整书稿](https://jiajunma.github.io/realreductivegroupstacks/book.html) · [TeX 目录](src/content.tex) · [章节源码](src/chapters) · [导出规约](AGETNGS.md)

知识库用 LaTeX 编写。[印刷入口](src/print.tex)和网页生成器共用 `src/common.tex`、`src/content.tex` 和各章的 TeX 原稿。每条定义、定理或问题沿用原书永久编号。在[条目页](https://jiajunma.github.io/realreductivegroupstacks/tag/G-diff.html)展开“查看 TeX 源码”可读陈述和对应的论证。首页支持编号、作者、题名和证明全文检索。

## 从 TeX 构建

使用 Python 3.9、lxml 4.8.0、Pandoc 2.19.2。在仓库根目录执行以下命令。Pandoc 在 PATH 中时可省略第一行。

```sh
export PANDOC="$HOME/.conda/envs/lcells/bin/pandoc"
python3 -B check.py
python3 -B export.py
python3 -B verify.py
node --check docs/search.js
node --check docs/index-data.js
```

导出程序先从 TeX 生成带 MathML 的全书阅读页，再生成条目、目录与检索索引。核对结果后暂存改动，再次运行导出并用 `git diff --exit-code -- docs` 检验可复现性。离线阅读可直接打开 `docs/index.html`。

## 更新书稿

本版原稿取自 [Blueprint](https://github.com/jiajunma/realreductivegroups/tree/main/blueprint) 的 HPC 工作树快照。后续更新从相邻源库同步 TeX，再执行上述构建，审阅版本差异后提交。程序会拒绝删除已有永久编号。

```sh
cp -R ../realreductivegroups/blueprint/src/. src/
```

发布目录为 main 分支的 docs/，由仓库所有者配置 GitHub Pages。仓库没有 Actions 工作流，内容生成和校验都在 HPC 完成。详见[验收记录](STATUS.md)。
