# Real Reductive Groups Stacks

## Knowledge base language

- Write all new knowledge base content in English. English is the default for the TeX manuscript, Blueprint, book, statements, proofs, examples, notes, references, roadmap, indexes, search, navigation, and published pages.
- Existing Chinese content may be kept alongside its English counterpart. Both languages must share the same stable tags, hypotheses, proof status, sources, and dependencies. Do not discard the Chinese originals. Clearly mark any remaining Chinese-only material as a fallback until its English version is available.
- Write the mathematical content in TeX. Build the static site programmatically. Do not use an LLM to generate, rewrite, or translate knowledge entries during export. Do not add GitHub Actions workflows.
- The site defaults to English and lets readers switch to Chinese. Keep discussion with the user in Chinese.

## Publishing

Follow the export rules in AGETNGS.md. Treat the upstream manuscript as read-only during export. Use the checked-in TeX files in src/ to regenerate docs/ on the HPC. Retain stable tag pages, TeX source views, cross-references and reverse dependencies. Run the checks in README.md before committing. Keep the user-configured main branch and docs/ publishing directory.

Use the Stacks Project as a reference for permanent tags, navigation, references and citations. Link relevant Lean declarations by repository revision, file and line. State the scope of partial formalizations. A proposed name alone is insufficient for a code link.

Publish both HTML and PDF editions from the same TeX. Keep the full-book download, individual chapter downloads, and tag-to-page links working. Rebuild the PDFs after changes to the manuscript or print layout. Verify the page map and links before publishing.
