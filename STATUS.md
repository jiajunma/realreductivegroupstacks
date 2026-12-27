# Release history

## First export on 27 December 2026

The first HPC snapshot was based on upstream revision e2072a1 with additional working-tree changes. It contained 18 chapters, 117 sections, 796 entries, 698 proof notes and 1,918 direct dependencies. The verifier compared the text and TeX math annotations across 798 pages and checked 30,709 links and resource references. The search scripts passed syntax checks and a second export reproduced the staged output.

A subsequent TeX rebuild with Pandoc 2.19.2 reproduced the original reader and indexes byte for byte and added source views for every entry. GitHub Pages returned HTTP 200 for the home page, tag G-lie and search data. These first checks covered static conversion only.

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

## English edition and symmetric spaces on 28 December 2026

The snapshot at 00:10:09 Asia/Shanghai uses the 57 registered chapters of the upstream working tree based on ccd3527. It includes uncommitted material. The publishing repository maintains the English TeX, the additional chapter on discrete series and the shared bibliography. No files in the concurrent upstream manuscript were replaced during export.

The five parts now contain 58 chapters, 329 sections, 1,813 tags, 1,596 proof notes and 5,930 direct dependencies. Every tag and proof from f5174dc remains present. Of the 514 entries and 472 proof notes containing Chinese in that edition, the frozen upstream manuscript already supplied English versions for 31 entries and 26 proof notes. The remaining 483 entries and 446 proof notes matched the older TeX blocks exactly and received their reviewed English counterparts. The same tags, kinds, evidence, dependency lists, proposed names and proof statuses were checked against the frozen input. The two historical readers preserve Chinese originals for 835 different tags.

Formula comparison in the 929 translated blocks covered 9,116 inline expressions and 194 displays. Four displays have translated labels. The text repairs a broken subscript at L-wallRGroup and spells out the compact component group and the hypotheses from H-componentClifford at J-componentExt and J-inertiaExt. All upstream English blocks in that snapshot were preserved verbatim. The language audit checks characters and punctuation. It cannot certify mathematical accuracy.

[Chapter 27](src/chapters/symmetric-series.tex) has 41 entries with 18 direct proofs and 14 proofs by reference. It treats the rank theorem, square-integrable periods, closed boundary orbits, cohomological induction, finite descent, the hyperboloid calculation and the Plancherel decomposition. The projective plane distinguishes the connected stabilizer parameter convention from the global spherical weight condition. The final section separates the symmetric rank equivalence from the sufficient ellipticity criterion for real spherical spaces. The [reading links](src/reading.tex) identify 69 passages or references in 13 works, including all 22 source entries and 11 derived entries.

There are 140 links on 42 tags to the named Lean declarations. The new links use four pinned source listings for symmetric pairs, linear quotient models, restricted weights and restricted triples. The two SX tags concern the pair and the quotient under a full inverse image. No Lean job or new formal proof is part of this release.

Jobs 4870160 and 4870261 built and verified the first English version. The initial 843-page book had three overfull chapter headings. The revision below sets shorter title lines and prints the same literature links as the website.

Job 4870297 produced the final 841-page book and 58 chapter downloads. Chapter 27 occupies printed pages 269–286. The last XeLaTeX pass has no overfull boxes, unresolved references or missing glyphs. The final verifier compared the reader and the individual pages for 3,409 statements and proof notes, checked 1,823 HTML files and 138,632 internal links and resource references, and confirmed 1,813 PDF return links. It checked all 45 distinct literature destinations in the chapter and book. The language audit found no Chinese text in the English TeX, search data, default pages, PDF text or bookmarks.

Node syntax checks and the jsdom tests for language selection, author and tag search, source links, citations, archives and chapter downloads passed. A second export was byte-identical. Preparing a fresh candidate from the frozen manuscript reproduced the TeX source directory. Rebuilding the historical bilingual reader from f5174dc reproduced its checksum. The source and print layout digests are in [pages.json](docs/pdf/pages.json).
