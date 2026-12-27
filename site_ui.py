"""Static controls shared by the reader, index, and tag pages."""
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = "https://jiajunma.github.io/realreductivegroupstacks/"
REPO = "https://github.com/jiajunma/realreductivegroupstacks"
REV = "521dca8f2abcc330804eecb1af55ca7d2de1375b"
LEAN = "https://github.com/jiajunma/realreductivegroups/blob/"+REV+"/RealCoveringGroup/"
# Only explicit correspondences, never inferred from a proposed identifier.
MATRIX = "Groups/Matrix.lean"
COVER = "Groups/DoubleCover.lean"
GENUINE = "Representations/Genuine.lean"
LEAN_MAP = {
    "G-class": [(MATRIX, 14, "RealGL")],
    "R-section": [(MATRIX, 17, "RealSL")],
    "G-cover": [(COVER, 17, "AlgebraicDoubleCover"), (COVER, 41, "IsAlgebraicallySplit")],
    "G-finite": [(COVER, 35, "preimage"), (COVER, 45, "same_fibre_iff")],
    "G-periodDescent": [(GENUINE, 23, "IsGenuine"), (GENUINE, 27, "Descends"),
                        (GENUINE, 39, "genuine_not_descends")],
    "R-weights": [(GENUINE, 23, "IsGenuine")],
    "R-pairing": [(GENUINE, 23, "IsGenuine")],
}


def pair(en, zh):
    return f'<span lang="en" data-version="en">{en}</span><span lang="zh" data-version="zh">{zh}</span>'


CONTROL = ('<div class="language" role="group" aria-label="Language / 语言">'
           '<button type="button" lang="en" data-set="en" aria-pressed="true">English</button>'
           '<button type="button" lang="zh" data-set="zh" aria-pressed="false">中文</button></div>')
NOTICE = ('<p class="notice" data-version="en">Legacy text is shown in Chinese where an English edition is unavailable.</p>')


def lean_links(tag):
    if tag not in LEAN_MAP:
        return ''
    links = ' · '.join(f'<a href="{LEAN}{path}#L{line}"><code>{name}</code></a>'
                       for path, line, name in LEAN_MAP[tag])
    return ('<div class="lean"><b>'+pair('Related Lean code', '相关 Lean 代码')+'</b>　'+links+
            '<br>'+pair('Algebraic declarations only. The full entry has not been verified in Lean.',
                        '仅涉及相应代数声明，整条内容尚未在 Lean 中验证。')+'</div>')


def tools(tag, entry, refs):
    path = entry.file.relative_to(ROOT).as_posix()
    url = SITE+'tag/'+tag+'.html'
    cite = '@misc{rrg-'+tag+',\n  title = {Real Reductive Groups, Tag '+tag+'},\n  url = {'+url+'}\n}'
    return ('<div class="tools"><a href="#cite">'+pair('Cite', '引用')+'</a>'
            f'<a href="{REPO}/blob/main/{path}#L{entry.line}">TeX</a>'
            f'<a href="{REPO}/commits/main/{path}">'+pair('Chapter history','本章历史')+'</a>'
            '<a href="#references">'+pair(f'{refs} referring tags',f'{refs} 个引用条目')+'</a>'
            + ('<a href="#lean">Lean</a>' if tag in LEAN_MAP else '')+'</div>',
            '<details id="cite"><summary>'+pair('Cite this tag','引用此条目')+
            ' · BibTeX</summary><pre><code>'+escape(cite)+'</code></pre></details>')


def bilingual_html(raw):
    # Pandoc expands the inline TeX macro before MathML is written.
    raw = raw.replace('RRGSTARTEN', '<span lang="en" data-version="en">')
    raw = raw.replace('RRGSWITCHZH', '</span><span lang="zh" data-version="zh">')
    return raw.replace('RRGENDPAIR', '</span>')

# Navigation topics only. The actual manuscript headings stay in the source.
TOPICS = {
    '01-scope': 'Real groups and covers', '02-structure': 'Structure and parabolic subgroups',
    '03-rank-one': 'Rank one and Cartan subgroups', '04-unitary': 'Unitary dual',
    '05-modules': 'Harish–Chandra modules', '06-induction': 'Parabolic induction',
    '07-geometry': 'Flags and localization', '08-characters': 'Characters',
    '09-cycles': 'Orbit invariants', '10-howe': 'Howe duality',
    '11-vogan': 'Vogan on characters', '12-abv': 'Geometric parameters',
    '13-covers': 'Blocks of covering groups', '14-atlas': 'Atlas and signatures',
    '15-hodge': 'Hodge theory', '16-plancherel': 'Plancherel theory',
    '17-cohomology': 'Cohomological induction', '18-relative': 'Relative cohomology',
}
