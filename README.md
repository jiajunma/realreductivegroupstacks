# Real Reductive Groups

[Contents](https://jiajunma.github.io/realreductivegroupstacks/) · [Download PDF](https://jiajunma.github.io/realreductivegroupstacks/pdf/book.pdf) · [Read online](https://jiajunma.github.io/realreductivegroupstacks/book.html) · [TeX chapters](src/chapters) · [Export rules](AGETNGS.md)

The current edition has five parts, 32 chapters and 1,155 stable entries. Start with [real groups](https://jiajunma.github.io/realreductivegroupstacks/tag/G-lie.html), [reductivity](https://jiajunma.github.io/realreductivegroupstacks/tag/G-class.html) and [central coverings](https://jiajunma.github.io/realreductivegroupstacks/tag/G-cover.html). The [previous Chinese reader](https://jiajunma.github.io/realreductivegroupstacks/archive/book.html) preserves the 796-tag edition from commit 81a5c06. Earlier proofs and section numbers may differ.

Use the search box to find a tag, author, proposed Lean identifier, or phrase in a proof. Each entry provides its permanent tag, prerequisites, reverse references, source, chapter history and BibTeX citation. For example, [G-cover](https://jiajunma.github.io/realreductivegroupstacks/tag/G-cover.html) links to the algebraic double cover declarations in Lean. The links cover only the named declarations.

## Languages

The interface opens in English and remembers a reader's choice of English or Chinese in local storage when available. The manuscript combines English chapters and remaining Chinese material. The site preserves source text where English prose is unavailable. Proposed identifiers aid lookup and do not certify formalization.

Write new material in English. In a paragraph with parallel versions use `\bilingual{English text}{Chinese text}` for inline prose, including inline mathematics. Keep labels, proof environments, source metadata and dependencies outside the macro. Use separate pairs for separate paragraphs. The print edition selects English unless `\ChineseEdition` is defined before loading [print.tex](src/print.tex). The site never auto-translates entries.

## PDF editions

The contents page pairs every chapter with its PDF. The PDF button on a tag page opens the corresponding page of its chapter. The printed number follows the full book. PDF viewers that ignore URL fragments may open at the start of the chapter. Within a chapter, links stay local. References to other chapters open the full PDF online. Each printed tag links back to its web page.

The PDF and HTML editions share the same TeX source. The PDF uses the original Chinese prose where no English version is available. Print formatting is in [print.tex](src/print.tex). The [page map](docs/pdf/pages.json) records the source digest, PDF checksums, chapter boundaries and local page numbers.

## Rebuild from TeX

The [upstream Blueprint](https://github.com/jiajunma/realreductivegroups/tree/main/blueprint) supplied the original TeX snapshot. Synchronize the chapter files and content.tex when updating the manuscript. Preserve the bilingual macro in src/common.tex. Review changes to notation and shared macros before rebuilding.

The tested environment uses Python 3.9, lxml 4.8.0, Pandoc 2.19.2, PyMuPDF 1.24.14, and TeX Live 2026. Install XeLaTeX with ctex, Fandol, Droid Sans Fallback, rsfs, adjustbox, fancyhdr and the standard LaTeX packages. Set PANDOC to the executable path if needed.

```sh
python3 -B check.py
python3 -B build_pdf.py
python3 -B export.py
python3 -B verify.py
node --check docs/search.js
node --check docs/index-data.js
node --check docs/language.js
node --check reader.js
```

Build on a compute node with the dependencies already installed. For a web-only update with unchanged TeX, reuse the checked-in PDFs and skip build_pdf.py. With jsdom 26 installed, run `node test_ui.cjs` to check the language switch, search, citation, and source links. After staging generated files, run the export again and check `git diff --exit-code -- docs`. Open docs/index.html locally or use the GitHub Pages site configured by the repository owner from main and docs/. The repository contains no Actions workflow.

## Lean links

Maintain the explicit tag-to-declaration map and pinned upstream revision in [site_ui.py](site_ui.py). Check each declaration against its file and line in the pinned commit. Do not infer links from proposed names. The [manifest](docs/tags.json) includes these links and both the TeX and reader digests.


For the two group foundations files that were only available in the upstream working tree, [source snapshots](source-snapshots/) preserve the exact text used by the site. The generator checks the mapped declaration names and line numbers, then writes a content-addressed page for each file. The site does not build these listings. Recheck their scope against the upstream definitions when refreshing them.
