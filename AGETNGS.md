# 实约化群知识库导出规约

- 源库为 jiajunma/realreductivegroups，导出目标为 git@github.com:jiajunma/realreductivegroupstacks.git 的 main 分支。源库只读。
- 仿 Stacks Project 按章、节、永久编号组织，保留每条陈述、证明、适用边界、证据状态、出处、直接依赖、反向依赖和文中引用。新增条目沿用源库编号，禁止重新分配旧编号。
- 只用程序转换源库内容。禁止用 LLM 生成、改写、摘要、翻译或补全知识条目。禁止手改导出结果。修正内容应先更新源库，再重新导出。
- 在 HPC 上运行 README 中的命令，不使用 GitHub Actions。保持站点纯静态、可离线阅读。提交前校验所有条目、证明、公式和站内链接，确认再次生成无差异。
- 不把自然语言证明标成 Lean 已验证。不可将未提交的源库快照标为某个已提交版本。不得发布凭据、本机路径或文献原件。
- 知识库必须用 TeX 编写。以 src/content.tex、src/common.tex 和 src/chapters/*.tex 为正文来源。程序从 TeX 全量构建 docs/，每个条目页应可查看对应陈述及论证的 TeX 原文。
- 保留用户设置的 main 分支 docs/ 目录发布方式。不得添加 GitHub Actions 工作流。

## Knowledge base language

- Write all new knowledge base content in English. English is the default for the TeX manuscript, Blueprint, book, statements, proofs, examples, notes, references, roadmap, indexes, search, navigation, and published pages.
- Existing Chinese content may be kept alongside its English counterpart. Both languages must share the same stable tags, hypotheses, proof status, sources, and dependencies. Do not discard the Chinese originals. Clearly mark any remaining Chinese-only material as a fallback until its English version is available.
- Write the mathematical content in TeX. Build the static site programmatically. Do not use an LLM to generate, rewrite, or translate knowledge entries during export. Do not add GitHub Actions workflows.
- The site defaults to English and lets readers switch to Chinese. Keep discussion with the user in Chinese.

Publish both HTML and PDF editions from the same TeX. Keep the full-book download, individual chapter downloads, and tag-to-page links working. Rebuild the PDFs after changes to the manuscript or print layout. Verify the page map and links before publishing.
