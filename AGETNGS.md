# Real Reductive Groups export rules

- Read the upstream manuscript in `jiajunma/realreductivegroups` without modifying that checkout during export. Publish to the `main` branch of `git@github.com:jiajunma/realreductivegroupstacks.git` using the owner-configured `docs/` directory.
- Follow the Stacks Project organization by chapter, section and permanent tag. Preserve hypotheses, statements, proofs, scope, evidence, sources, prerequisites, reverse dependencies and citations. Never reuse a retired tag.
- Use the TeX source in `src/content.tex`, `src/common.tex` and `src/chapters/`. Correct the source before rebuilding. Each page must expose the TeX statement and proof.
- Convert source material programmatically. Do not use an LLM to generate, rewrite, summarize, translate or complete entries as part of the conversion. Never hand-edit generated pages.
- Run the documented build and checks on the HPC. Keep the site static and readable offline. Check every entry, proof, formula and internal link, then verify reproducibility. Do not add GitHub Actions workflows.
- Distinguish manuscript proofs from Lean verification. Describe uncommitted source snapshots accurately. Keep credentials, local paths and copies of research papers out of the public repository.

## Knowledge base language

- Write the entire knowledge base in English in the canonical TeX source. This applies to existing and new entries, the Blueprint, book, headings, statements, proofs, examples, captions, notes, scope and evidence descriptions, references, roadmap, indexes, search and navigation.
- Publish the default HTML edition, the full-book PDF and every individual chapter PDF entirely in English from the same TeX. Include English front matter, contents, headers and PDF bookmarks. A Chinese-only passage in any of these outputs blocks an English release. Before publication, check the English TeX, rendered pages, extracted PDF text and bookmarks for residual Chinese and verify that all tags and proofs remain present.
- Preserve existing Chinese originals in the optional Chinese edition or a clearly identified archive. Keep matching versions aligned on stable tags, hypotheses, proof status, sources and dependencies. Never hide, drop or replace an untranslated entry with a placeholder to pass the English checks.
- Write the mathematical content in TeX. Build the static site programmatically. Do not use an LLM to generate, rewrite, or translate knowledge entries during export. Do not add GitHub Actions workflows.
- The site defaults to English and lets readers switch to Chinese. Keep discussion with the user in Chinese.

Publish both HTML and PDF editions from the same TeX. Keep the full-book download, individual chapter downloads, and tag-to-page links working. Rebuild the PDFs after changes to the manuscript or print layout. Verify the page map and links before publishing.
