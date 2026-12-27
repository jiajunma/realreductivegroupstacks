# Real Reductive Groups

[Contents and search](https://jiajunma.github.io/realreductivegroupstacks/) · [Read online](https://jiajunma.github.io/realreductivegroupstacks/book.html) · [Download the book](https://jiajunma.github.io/realreductivegroupstacks/pdf/book.pdf) · [TeX chapters](src/chapters) · [Release notes](STATUS.md)

The English edition contains five parts, 58 chapters and 1,813 stable entries. Begin with [real Lie groups](https://jiajunma.github.io/realreductivegroupstacks/tag/G-lie.html), [reductivity](https://jiajunma.github.io/realreductivegroupstacks/tag/G-class.html) and [central coverings](https://jiajunma.github.io/realreductivegroupstacks/tag/G-cover.html). Search by permanent tag, author, phrase in a proof or proposed Lean name. Each entry links to its prerequisites, later uses, source and TeX. The **Cite** button gives a permanent link and BibTeX record.

## Discrete series for real symmetric spaces

[Read Chapter 27](https://jiajunma.github.io/realreductivegroupstacks/book.html#reader-chapter-symmetric-series) · [Chapter PDF](https://jiajunma.github.io/realreductivegroupstacks/pdf/symmetric-series.pdf) · [TeX](src/chapters/symmetric-series.tex)

* Start with [square-integrable periods](https://jiajunma.github.io/realreductivegroupstacks/tag/SX-evaluation.html) and the [compact Cartan and rank criterion](https://jiajunma.github.io/realreductivegroupstacks/tag/SX-rank.html).
* Follow the [boundary construction](https://jiajunma.github.io/realreductivegroupstacks/tag/SX-boundary.html), [global weight conditions](https://jiajunma.github.io/realreductivegroupstacks/tag/SX-orbitWeights.html) and [cohomological induction](https://jiajunma.github.io/realreductivegroupstacks/tag/SX-classification.html).
* Compare the [real projective plane](https://jiajunma.github.io/realreductivegroupstacks/tag/SX-projective.html) with the [one-sheeted hyperboloid](https://jiajunma.github.io/realreductivegroupstacks/tag/SX-hyperboloidSpectrum.html). In both cases the stabilizer determines which representations descend.
* Locate the ordinary discrete summands in the [Plancherel formula](https://jiajunma.github.io/realreductivegroupstacks/tag/SX-plancherel.html), then study [boundary degenerations](https://jiajunma.github.io/realreductivegroupstacks/tag/SX-bernstein.html) and the [ellipticity criterion of Delorme, Knop, Krötz and Schlichtkrull](https://jiajunma.github.io/realreductivegroupstacks/tag/SX-dkks.html).

## Languages and historical texts

The TeX manuscript, HTML, search index and all PDFs are in English. The interface defaults to English and remembers a reader's choice of English or Chinese when local storage is available. **Earlier Chinese text** on a tag page opens the corresponding historical entry. The [previous bilingual edition](https://jiajunma.github.io/realreductivegroupstacks/archive/mixed.html) and [earlier Chinese edition](https://jiajunma.github.io/realreductivegroupstacks/archive/book.html) preserve the Chinese texts for 835 distinct tags. Historical section numbers, hypotheses and proofs may differ from the current edition.

Write in English in [src](src). For optional parallel inline text, use `\bilingual{English}{Chinese}`. Keep labels, proof environments, source metadata and dependencies outside this macro.

## Rebuild from TeX

The site is static. Generate it on an HPC compute node with dependencies already installed. The tested tools include Python 3.9, lxml 4.8.0, PyMuPDF 1.24.14, Pandoc 2.19.2, Node with jsdom 26, and TeX Live 2026. Install XeLaTeX with ctex, Fandol, Droid Sans Fallback, rsfs, adjustbox and fancyhdr. Set `PANDOC` if the executable is outside the standard path.

```sh
python3 -B check.py --require-evidence
python3 -B english_audit.py
python3 -B build_pdf.py
python3 -B export.py
python3 -B verify.py
python3 -B english_audit.py --docs docs
node --check docs/search.js
node --check docs/index-data.js
node --check docs/language.js
node --check reader.js
node test_ui.cjs
```

The language audit exits with status 1 for residual Chinese characters or punctuation. It reports the block or page in CSV and checks the default edition, PDF text and bookmarks. Review mathematics separately. The verifier compares the reader with the permanent tag pages, including mathematical annotations, proofs, source listings, archive anchors and chapter PDF destinations. After staging, rerun `python3 -B export.py` and check `git diff --exit-code -- docs`.

The [page map](docs/pdf/pages.json) records the source and layout digests, file checksums, chapter ranges and local page numbers. Skip the PDF build only if the manuscript and print layout are unchanged. Page labels follow the book throughout. Each tag opens its page in the chapter PDF. Cross-chapter references open the complete book and printed tags return to the website.

## Refresh the manuscript

The [upstream Blueprint](https://github.com/jiajunma/realreductivegroups/tree/main/blueprint) can change while a release is being prepared. Stage an update in a new directory with the Git history of this repository available locally.

```sh
python3 -B prepare_snapshot.py ../realreductivegroups/blueprint/src .work/candidate
diff -ru src .work/candidate
```

The tool reads the registered upstream chapters, carries forward reviewed English TeX only for exact matches to the historical block with the same stable tag, and retains the symmetric spaces chapter if missing upstream. Changed Chinese passages, missing entries or proofs, and changes to evidence or dependencies during conversion require review. Inspect all differences before adopting the candidate as the next TeX source. The HTML exporter reads the checked-in source directory directly. It performs no translation. The archived bilingual reader can be reconstructed separately with `python3 -B archive_snapshot.py` from commit `f5174dc`.

## Lean and literature links

The [site map](site_ui.py) and [symmetric space and restricted root map](lean_sym.py) point to specific Lean declarations. Check names and lines against each pinned commit or [source snapshot](source-snapshots). For uncommitted upstream files, the generator builds listings named by their content hashes. A link documents the scope of a related declaration. Written proof labels describe the manuscript and confer no Lean verification.

[Chapter references](src/reading.tex) identify theorem numbers and source pages. PDF fragments count from the first sheet of the linked edition, including any front matter.

Follow the [export rules](AGETNGS.md). GitHub Pages serves `main` from `docs/`. This repository uses no GitHub Actions workflow.
