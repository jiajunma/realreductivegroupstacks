"""Render the checked TeX manuscript as an offline HTML/MathML reader."""
import argparse
from site_ui import CONTROL, NOTICE, bilingual_html, lean_links, pair, statistics, ui
from sx_sources import SOURCES
from collections import defaultdict
from hashlib import sha256
from html import escape
import os
from pathlib import Path
import re
import subprocess
from tempfile import NamedTemporaryFile

from check import KINDS, PROOF_NAMES as STATES, EVIDENCE_NAMES as EVIDENCE
from check import BLOCK, INPUT, PROOF, PROVABLE, SECTION, SRC, arguments, metadata, read_book, uncomment

ASSETS = Path(__file__).resolve().parent
REF = re.compile(r"\\(?:auto|page|eq)?ref\{([\w:-]+)\}")
HREF = re.compile(r"\\hyperref\[([\w:-]+)\]")


def source_digest(src):
    """Bind the page to the exact TeX files used as its manuscript."""
    paths = [src / "common.tex", src / "reading.tex", src / "content.tex", *sorted((src / "chapters").glob("*.tex"))]
    digest = sha256()
    for path in paths:
        data = path.read_bytes()
        digest.update(path.relative_to(src).as_posix().encode() + b"\\0")
        digest.update(len(data).to_bytes(8, "big") + data)
    return digest.hexdigest()


def link(target, caption, rel=None, *, localize=False):
    attr = ' rel="' + rel + '"' if rel else ""
    text = ui(caption) if localize else escape(caption)
    return '<a href="#' + escape(target, quote=True) + '"' + attr + '>' + text + '</a>'


def citation_id(source):
    return "source-" + sha256(source.encode()).hexdigest()[:20]


def link_row(label, tags, relation):
    if not tags:
        return ""
    links = ", ".join(link(t, t) for t in tags)
    return '<p class="' + relation + '"><b>' + ui(label) + '</b> ' + links + '</p>'


class HtmlFragments:
    """Preserve reader structure around Pandoc's typesetting of the mathematical prose."""

    def __init__(self):
        self.parts = []

    def add(self, html):
        index = len(self.parts)
        self.parts.append(html)
        return "\n\\par BPREADERFRAGMENT" + str(index) + "END\\par\n"

    def replace(self, html):
        seen = []

        def restore(match):
            index = int(match[1])
            seen.append(index)
            return self.parts[index]

        html = re.sub(r"<p>\s*BPREADERFRAGMENT(\d+)END\s*</p>", restore, html)
        if sorted(seen) != list(range(len(self.parts))):
            raise ValueError("Pandoc did not preserve all reader markers")
        return html


SYMMETRIC_SERIES = [
    ("SX-rank", "Rank criterion", "秩判据"),
    ("SX-boundary", "Boundary values", "边界值"),
    ("SX-classification", "Classification", "分类"),
    ("SX-hyperboloidSpectrum", "Hyperboloid spectrum", "双曲面谱"),
    ("SX-dkks", "DKKS criterion", "DKKS 判据"),
]


def symmetric_guide(entries, *, reader):
    if not all(tag in entries for tag, _, _ in SYMMETRIC_SERIES):
        return ""
    title = pair("Discrete series for symmetric spaces", "对称空间的离散系列")
    links = []
    for tag, en, zh in SYMMETRIC_SERIES:
        url = "#" + tag if reader else f"tag/{tag}.html"
        links.append(f'<a href="{url}">{pair(en, zh)}</a>')
    return '<strong>' + title + '</strong> <span>' + ' → '.join(links) + '</span>'


def reading_guide(book):
    routes = [
        (("Characters", "特征标"), [
            ("C-traceConventions", "From traces to functions", "从迹到函数"),
            ("C-linearDictionary", "Cartan values and multiplicities", "Cartan 取值与重数"),
            ("C-slTwoCharacterBasis", "The cases for SL₂", "SL₂ 的全部情形"),
            ("C-osborneRecovery", "Homological index", "同调指数")]),
        (("Cohomological induction", "上同调诱导"), [
            ("Q-AqDefinition", "One-dimensional Levi representations", "一维 Levi 输入"),
            ("Q-AqGood", "Good range", "好范围"),
            ("Q-AqFundamental", "Character formula", "特征标公式"),
            ("Q-AqCohomology", "Converse classification", "反向分类")]),
        (("Geometric comparison", "几何比较"), [
            ("Q-geoAdjoint", "Right adjoint", "右伴随"),
            ("Q-geometricAveraging", "Geometric averaging", "几何积分"),
            ("Q-standardCohomology", "Standard sheaves", "标准层"),
            ("Q-partialFlagComparison", "Partial flag varieties", "部分旗簇"),
            ("Q-su21PartialCharacter", "An SU(2,1) calculation", "SU(2,1) 验算")]),
        (("Real Howe duality", "实 Howe 对偶"), [
            ("T-oscillator", "Oscillator model", "振子模型"),
            ("T-graph", "Algebraic correspondence", "代数对应"),
            ("T-auto", "Automatic continuity", "自动连续性"),
            ("T-oStarSixStandard", "Six-dimensional example", "六维算例")]),
    ]
    items = []
    symmetric = symmetric_guide(book.entries, reader=True)
    if symmetric:
        items.append('<li id="symmetric-series-guide">' + symmetric + '</li>')
    for title, route in routes:
        available = [f'<a href="#{tag}">{pair(en, zh)}</a>' for tag, en, zh in route if tag in book.entries]
        if available:
            items.append("<li><strong>" + pair(*title) + "</strong><span>" + " · ".join(available) + "</span></li>")
    stats = statistics(len(book.sections), sum(map(len, book.sections.values())), len(book.entries), len(book.proofs))
    note = pair("Research draft. Proofs rely on the stated hypotheses. The labels distinguish proofs by reference "
                "from open questions. Select a tag for a permanent link.",
                "研究书稿。完整证明依赖各条列明的前提。文献证明和未决问题分别标记。点击编号可取得永久链接。")
    return (f'<div id="study-guide"><p class="statistics">{stats}</p>'
            + '<h2>' + pair('Reading guides', '专题阅读') + '</h2><ul>' + "".join(items) + '</ul>'
            + f'<p class="edition-note">{note}</p></div>')


def render(pandoc, output):
    version = source_digest(SRC)
    book = read_book(SRC)
    entries = book.entries
    chapters = INPUT.findall(uncomment((SRC / "content.tex").read_text()))
    by_file = defaultdict(list)
    for tag, item in entries.items():
        by_file[item.file.resolve()].append(tag)
    ordinals = {}
    for chapter_number, name in enumerate(chapters, 1):
        tags = by_file[(SRC / (name + ".tex")).resolve()]
        tags.sort(key=lambda tag: entries[tag].line)
        ordinals.update((tag, f"{chapter_number}.{i}") for i, tag in enumerate(tags, 1))
    paths = [(SRC / (name + ".tex")).resolve() for name in chapters]
    ids = [tag for path in paths for tag in by_file[path]]
    positions = {tag: i for i, tag in enumerate(ids)}
    children, mentions, by_source = defaultdict(list), defaultdict(list), defaultdict(list)
    for tag in ids:
        item = entries[tag]
        by_source[item.source].append(tag)
        for dep in item.deps:
            children[dep].append(tag)
        text = item.body + "\n" + item.audit + "\n" + (book.proofs[tag].body if tag in book.proofs else "")
        for dst in dict.fromkeys(REF.findall(text) + HREF.findall(text)):
            if dst != tag:
                mentions[dst].append(tag)
    fragments = HtmlFragments()

    def statement(match):
        kind, title, raw = match.groups()
        fields, body = metadata(raw)
        tag = fields["label"][0]
        item = entries[tag]
        i = positions[tag]
        proof = book.proofs.get(tag)
        attrs = " ".join('data-' + key + '="' + escape(value or "", quote=True) + '"'
                         for key, value in [("source", item.source), ("name", item.proposed), ("section", item.section)])
        labels = [link(tag, tag), ui(KINDS[kind]) + " " + ordinals[tag],
                  ui(EVIDENCE.get(item.evidence, "Evidence pending"))]
        if proof:
            labels.append(link("proof:" + tag, STATES[proof.status], localize=True))
        elif kind in PROVABLE:
            labels.append(ui("Statement only"))
        header = '<article class="entry" id="' + tag + '" ' + attrs + '><header><p>' + " · ".join(labels)
        header += '</p><div class="entry-title" role="heading" aria-level="3">'
        footer = "<footer>" + lean_links(tag) + "<p>" + ui("Source") + " " + link(citation_id(item.source), item.source)
        footer += " · " + ui("Proposed name") + " <code>" + escape(item.proposed) + "</code></p>"
        if tag in SOURCES:
            refs = "".join(f'<li><a href="{escape(url)}">{escape(label)}</a></li>'
                           for label, url in SOURCES[tag])
            footer += ('<div class="reading"><b>' + pair("Further reading", "参考文献")
                       + "</b><ul>" + refs + "</ul></div>")
        footer += link_row("Prerequisites", item.deps, "prerequisites")
        footer += link_row("Used by", children[tag], "dependents")
        footer += link_row("Cited by", mentions[tag], "mentions")
        nav = []
        if i:
            nav.append(link(ids[i - 1], "Previous " + ids[i - 1], "prev", localize=True))
        if i + 1 < len(ids):
            nav.append(link(ids[i + 1], "Next " + ids[i + 1], "next", localize=True))
        nav.extend([link("reader-contents", "Contents", localize=True),
                    link("reader-sources", "Bibliography", localize=True)])
        footer += '<nav aria-label="Tag navigation">' + " · ".join(nav) + "</nav></footer></article>"
        audit = r"\par \textbf{Scope and open checks.} " + item.audit
        return (fragments.add(header) + title + fragments.add('</div></header><div class="statement">')
                + body + audit + fragments.add("</div>" + footer))

    def proofnote(match):
        tag, state, raw = match.groups()
        _, body = metadata(raw)
        header = '<aside class="proof" id="proof:' + tag + '"><h3>'
        header += ui(STATES[state]) + " · " + link(tag, tag) + "</h3>"
        return fragments.add(header) + body + fragments.add("</aside>")

    catalog = []
    macros = (SRC / "common.tex").read_text()
    macros = '\n'.join(line for line in macros.splitlines() if not line.startswith(r"\newcommand{\bilingual}"))
    macros += r"\newcommand{\bilingual}[2]{RRGSTARTEN#1RRGSWITCHZH#2RRGENDPAIR}"
    tex = [r"\documentclass{report}", macros, r"\begin{document}", r"\maketitle"]
    search = ('<section id="entry-search" hidden><label for="entry-query" data-ui>Search text or tag</label> '
              '<input type="search" id="entry-query" placeholder="Tag, keyword or author" autocomplete="off"><p aria-live="polite" id="entry-count"></p>'
              '<ol id="entry-matches"></ol></section>')
    tex.append(fragments.add(""))
    for path in paths:
        text = uncomment(path.read_text())
        chapter_head = re.search(r"\\chapter\*?\s*\{", text)
        chapter_title = arguments(text, chapter_head.end() - 1, 1)[0][0]
        chapter_anchor = "reader-chapter-" + path.stem
        sections = [(0, "", chapter_anchor)]
        occurrences = defaultdict(int)

        def scope_marker(anchor, name, kind, permalink):
            attrs = ' data-kind="' + kind + '" data-title="' + escape(name, quote=True)
            attrs += '" data-permalink="' + escape(permalink, quote=True) + '"'
            return fragments.add('<span class="reader-scope" id="' + anchor + '"' + attrs + '></span>')

        def section_marker(match):
            title = match[1]
            occurrences[title] += 1
            slug = sha256(title.encode()).hexdigest()[:12]
            anchor = f"reader-section-{path.stem}-{slug}-{occurrences[title]}"
            permalink = match[2] or anchor
            line = text.count("\n", 0, match.start()) + 1
            sections.append((line, title, permalink))
            return scope_marker(anchor, title, "Section", permalink) + match[0]

        text = scope_marker(chapter_anchor, chapter_title, "Chapter", chapter_anchor) + SECTION.sub(section_marker, text)
        groups = ["<p>" + link(chapter_anchor, "Read chapter", localize=True) + "</p>"]
        lists = [[] for _ in sections]
        section_index = 0
        for tag in by_file[path]:
            item = entries[tag]
            while section_index + 1 < len(sections) and sections[section_index + 1][0] <= item.line:
                section_index += 1
            lists[section_index].append("<li>" + link(tag, tag + " · " + item.title) + "</li>")
        for (_, title, anchor), items in zip(sections, lists):
            heading = "<h3>" + link(anchor, title) + "</h3>" if title else ""
            groups.append(heading + ("<ol>" + "".join(items) + "</ol>" if items else ""))
        catalog.append("<details><summary>" + escape(chapter_title) + "</summary>" + "".join(groups) + "</details>")
        text = PROOF.sub(proofnote, BLOCK.sub(statement, text))
        tex.append(REF.sub(lambda m: r"\hyperref[" + m[1] + "]{" + m[1] + "}", text))
    fragments.parts[0] = (
        '<div id="shelf">' + search +
        '<nav id="reader-contents"><span id="TOC"></span><h2 data-ui>Contents</h2>'
        + "".join(catalog) + '</nav></div>' + reading_guide(book))
    citations = []
    for source, tags in sorted(by_source.items()):
        links = ", ".join(link(tag, tag) for tag in tags)
        citations.append('<dt id="' + citation_id(source) + '">' + escape(source) + "</dt><dd>" + links + "</dd>")
    tex.append(fragments.add('<section id="reader-sources"><h2 data-ui>Bibliography</h2><dl>' + "".join(citations) + "</dl></section>"))
    tex.append(r"\end{document}")
    # Expand legacy TeX only for Pandoc. Preserve original TeX in source views.
    document = re.sub(r"\\rm\s+([^{}]+)(?=\})", r"\\mathrm{\1}", "\n".join(tex))
    document = document.replace(r"\varprojlim", r"\mathop{\underset{\leftarrow}{\mathrm{lim}}}")
    # texmath accepts the single inclusion arrow, not its TeX construction.
    document = document.replace(r"\lhook\joinrel\longrightarrow", r"\hookrightarrow")
    result = subprocess.run([pandoc, "-f", "latex", "-t", "html5", "--standalone", "--mathml", "--wrap=none",
                             "-V", "lang=en"], input=document, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, check=True, env={**os.environ, "GHCRTS": "-N1"})
    if result.stderr.strip():
        raise ValueError("Pandoc diagnostics: " + result.stderr.strip())
    if source_digest(SRC) != version:
        raise ValueError("manuscript changed during rendering; regenerate from the settled sources")
    html = bilingual_html(fragments.replace(result.stdout))
    # Use the typeset title in the contents too, without duplicating anchors.
    for tag, item in entries.items():
        if "$" not in item.title and r"\bilingual" not in item.title:
            continue
        start = html.index('<article class="entry" id="' + tag + '"')
        heading = html.index('class="entry-title"', start)
        title = html[html.index(">", heading) + 1:html.index("</div>", heading)].strip()
        title = re.sub(r"^<p>|</p>$", "", title)
        if re.search(r'<a\b|\bid="', title):
            raise ValueError("entry title cannot be nested in contents link: " + tag)
        old = link(tag, tag + " · " + item.title)
        new = '<a href="#' + tag + '">' + tag + " · " + title + "</a>"
        html = html.replace(old, new, 1)
    # Older Pandoc templates add a network-loaded shim for obsolete versions of IE.
    html = re.sub(r"<!--\[if lt IE 9\]>.*?<!\[endif\]-->", "", html, flags=re.S | re.I)
    html = html.replace("</head>", '<meta name="blueprint-source" content="' + version + '"></head>')
    html = html.replace("</head>", "<style>" + (ASSETS / "reader.css").read_text() + "</style></head>")
    toolbar = ('<nav id="bookbar" aria-label="Navigation">'
               '<a class="wordmark" href="#title-block-header" data-ui>Real Reductive Groups</a>'
               '<a href="#shelf" data-ui>Contents</a><a href="#study-guide" data-ui>Topics</a>'
               '<a href="#reader-sources" data-ui>Bibliography</a>'
               '<a href="archive/book.html" data-ui>Chinese archive</a>'
               '<button hidden type="button" id="proof-switch" aria-pressed="false">Hide proofs</button>'
               '<a href="pdf/book.pdf">PDF</a>' + CONTROL + '</nav>')
    html = html.replace('<html xmlns="http://www.w3.org/1999/xhtml" lang="en" xml:lang="en">','<html lang="en">')
    html = html.replace('<body>', '<body>'+toolbar+NOTICE)
    html = html.replace('</head>', '<style>'+(ASSETS/'docs/language.css').read_text()+'</style></head>')
    html = html.replace('</body>', '<script>'+(ASSETS/'docs/language.js').read_text()+'</script></body>')
    html = html.replace("</body>", "<script>" + (ASSETS / "reader.js").read_text() + "</script></body>")
    output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", dir=output.parent, delete=False, encoding="utf-8") as f:
        temp = Path(f.name)
        try:
            f.write(html)
            f.flush()
            temp.chmod(0o644)
            temp.replace(output)
        finally:
            temp.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pandoc", default="pandoc")
    parser.add_argument("--output", type=Path, default=SRC.parent / "build" / "book.html")
    config = parser.parse_args()
    render(config.pandoc, config.output)
