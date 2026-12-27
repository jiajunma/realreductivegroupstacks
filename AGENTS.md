# Real Reductive Groups Stacks

## Knowledge base language

- Write the entire knowledge base in English in the canonical TeX source. This applies to existing and new entries, the Blueprint, book, headings, statements, proofs, examples, captions, notes, scope and evidence descriptions, references, roadmap, indexes, search and navigation.
- Publish the default HTML edition, the full-book PDF and every individual chapter PDF entirely in English from the same TeX. Include English front matter, contents, headers and PDF bookmarks. A Chinese-only passage in any of these outputs blocks an English release. Before publication, check the English TeX, rendered pages, extracted PDF text and bookmarks for residual Chinese and verify that all tags and proofs remain present.
- Preserve existing Chinese originals in the optional Chinese edition or a clearly identified archive. Keep matching versions aligned on stable tags, hypotheses, proof status, sources and dependencies. Never hide, drop or replace an untranslated entry with a placeholder to pass the English checks.
- Write the mathematical content in TeX. Build the static site programmatically. Do not use an LLM to generate, rewrite, or translate knowledge entries during export. Do not add GitHub Actions workflows.
- The site defaults to English and lets readers switch to Chinese. Keep discussion with the user in Chinese.

## Publishing

Follow the export rules in AGETNGS.md. Treat the upstream manuscript as read-only during export. Use the checked-in TeX files in src/ to regenerate docs/ on the HPC. Retain stable tag pages, TeX source views, cross-references and reverse dependencies. Run the checks in README.md before committing. Keep the user-configured main branch and docs/ publishing directory.

Use the Stacks Project as a reference for permanent tags, navigation, references and citations. Link relevant Lean declarations by repository revision, file and line. State the scope of partial formalizations. A proposed name alone is insufficient for a code link.

Publish both HTML and PDF editions from the same TeX. Keep the full-book download, individual chapter downloads, and tag-to-page links working. Rebuild the PDFs after changes to the manuscript or print layout. Verify the page map and links before publishing.
