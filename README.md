# Real Reductive Groups

[Read online](https://jiajunma.github.io/realreductivegroupstacks/) · [Full book](https://jiajunma.github.io/realreductivegroupstacks/book.html) · [TeX chapters](src/chapters) · [Export rules](AGETNGS.md)

Use the search box to find a tag, author, proposed Lean identifier, or phrase in a proof. Each entry provides its permanent tag, prerequisites, reverse references, source, chapter history and BibTeX citation. For example, [G-cover](https://jiajunma.github.io/realreductivegroupstacks/tag/G-cover.html) links to the algebraic double cover declarations in Lean. The links cover only the named declarations.

## Languages

The interface opens in English and remembers a reader's choice of English or Chinese in local storage when available. The legacy manuscript is in Chinese. The site preserves source text where English prose is unavailable. Proposed identifiers aid lookup and do not certify formalization.

Write new material in English. In a paragraph with parallel versions use `\bilingual{English text}{Chinese text}` for inline prose, including inline mathematics. Keep labels, proof environments, source metadata and dependencies outside the macro. Use separate pairs for separate paragraphs. The print edition selects English unless `\ChineseEdition` is defined before loading [print.tex](src/print.tex). The site never auto-translates entries.

## Rebuild from TeX

The [upstream Blueprint](https://github.com/jiajunma/realreductivegroups/tree/main/blueprint) supplied the original TeX snapshot. Synchronize the chapter files and content.tex when updating the manuscript. Preserve the bilingual macro in src/common.tex. Review changes to notation and shared macros before rebuilding.

The tested environment uses Python 3.9, lxml 4.8.0, and Pandoc 2.19.2. Set PANDOC to the executable path if needed.

```sh
python3 -B check.py
python3 -B export.py
python3 -B verify.py
node --check docs/search.js
node --check docs/index-data.js
node --check docs/language.js
node --check reader.js
```

With jsdom 26 installed, run `node test_ui.cjs` to check the language switch, search, citation, and source links. After staging generated files, run the export again and check `git diff --exit-code -- docs`. Open docs/index.html locally or use the GitHub Pages site configured by the repository owner from main and docs/. The repository contains no Actions workflow.

## Lean links

Maintain the explicit tag-to-declaration map and pinned upstream revision in [site_ui.py](site_ui.py). Check each declaration against its file and line in the pinned commit. Do not infer links from proposed names. The [manifest](docs/tags.json) includes these links and both the TeX and reader digests.
