# 初次导出验收

2026-12-27，HPC 上的 Blueprint 工作树快照。源库当时的 HEAD 为 e2072a1，书稿另含未提交改动。本版以保留的阅读页和 tags.json 中的摘要为准。

- `python3 export.py` 生成 18 章、117 节的目录及 796 个条目页。1,918 条依赖的正反向记录一致。
- `python3 verify.py` 核对 798 个 HTML 文件、30,709 个链接及资源引用。796 条陈述与 698 份论证逐一比对文本和数学公式的 TeX 标注。
- `node --check docs/search.js` 和 `node --check docs/index-data.js` 通过。
- 暂存后再次运行 `python3 export.py`，`git diff --exit-code -- docs` 通过。

本次仅验证静态转换和数据一致性。未做浏览器界面测试、数学证明审核或 Lean 构建。
