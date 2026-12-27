# 初次导出验收

2026-12-27，HPC 上的 Blueprint 工作树快照。源库当时的 HEAD 为 e2072a1，书稿另含未提交改动。本版以保留的阅读页和 tags.json 中的摘要为准。

- `python3 export.py` 生成 18 章、117 节的目录及 796 个条目页。1,918 条依赖的正反向记录一致。
- `python3 verify.py` 核对 798 个 HTML 文件、30,709 个链接及资源引用。796 条陈述与 698 份论证逐一比对文本和数学公式的 TeX 标注。
- `node --check docs/search.js` 和 `node --check docs/index-data.js` 通过。
- 暂存后再次运行 `python3 export.py`，`git diff --exit-code -- docs` 通过。

本次仅验证静态转换和数据一致性。未做浏览器界面测试、数学证明审核或 Lean 构建。

## TeX 原稿与网页

已纳入同一版 TeX 原稿。Pandoc 2.19.2 从 TeX 重建后，原全书阅读页、目录、索引和 tags.json 与首次导出逐字节相同。796 个条目页新增可展开的 TeX 原文。check.py 检查依赖无环，verify.py 核对源码摘要、条目和论证原文、公式及站内链接，重复导出无差异。未编译印刷版 PDF。

用户配置 Pages 后，正式域名的首页、G-lie 和检索数据返回 HTTP 200。

## English interface, bilingual TeX and Lean links

The English interface includes a Chinese switch. Original Chinese prose remains visible where there is no English text. No mathematical entries were translated. The full book, index and tag pages share the language preference.

All 798 pages passed link and source consistency checks. The 796 entries and 698 proofs retain the original manuscript content. A second export was identical. Node and jsdom tests passed for the language preference, tag lookup, BibTeX citation and source links. No browser automation was used.

Seven tags link to specific algebraic declarations in three Lean files at upstream revision 521dca8f2abcc330804eecb1af55ca7d2de1375b. Source lines were checked against that Git revision and all three remote files matched. No Lean compilation or additional theorem verification is claimed.

## Web and PDF release

SLURM job 4861929 ran build_pdf.py, export.py and verify.py successfully after the first typesetting pass in job 4861900. The build produced a 347-page A4 book and 18 chapter PDFs. Each of the 796 tag pages has a chapter PDF destination. The PDF checks compared each chapter's text and link counts with the full book and found all 796 return links. The site checks covered 798 HTML pages and 37,927 links and resource references.

The final XeLaTeX log reports no missing glyphs. One line extends 3.71 pt into the margin. This is the original Chinese manuscript with an English interface and print navigation. No new mathematical or Lean verification is implied.

## Five-part release on 2026-12-27

The TeX snapshot was taken at 22:16 Asia/Shanghai from the upstream working tree based on ccd3527. It includes uncommitted material and excludes later edits to the Vogan chapter. The five parts contain 32 chapters, 207 sections, 1,155 tags, 1,028 proof notes and 3,559 direct dependencies. All 796 earlier tags remain available. The previous Chinese reader is preserved at docs/archive/book.html. Thirteen entries link to Lean sources, including two explicitly marked source snapshots. These links make no claim of Lean verification.

Job 4867492 produced the PDFs. After correcting TeX conversion and a digest variable collision found during export and job 4868291, job 4868324 passed the export, verification and interface tests. Checks covered 1,160 HTML pages, 76,404 links and resource references, 2,183 statements and proofs, the 572-page book, all 32 chapter PDFs and 1,155 return links. The XeLaTeX log contains one 3.71 pt overfull line and no missing glyphs.
