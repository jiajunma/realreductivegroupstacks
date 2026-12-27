"""Static controls shared by the reader, index, and tag pages."""
from html import escape
from hashlib import sha256
from pathlib import Path
from lean_sym import LEAN_EXTRA

ROOT = Path(__file__).resolve().parent
SITE = "https://jiajunma.github.io/realreductivegroupstacks/"
REPO = "https://github.com/jiajunma/realreductivegroupstacks"
REV = "521dca8f2abcc330804eecb1af55ca7d2de1375b"
LEAN = "https://github.com/jiajunma/realreductivegroups/blob/"+REV+"/RealCoveringGroup/"
# Only explicit correspondences, never inferred from a proposed identifier.
MATRIX = "Groups/Matrix.lean"
COVER = "Groups/DoubleCover.lean"
GENUINE = "Representations/Genuine.lean"
GROUP = 'RealLieGroup.lean'
ALGEBRA = 'ReductiveLieAlgebra.lean'
SNAPSHOTS = {GROUP, ALGEBRA, 'SymmetricSpace.lean', 'SymmetricPair.lean',
             'RestrictedWeights.lean', 'RestrictedTriples.lean'}
LEAN_MAP = {
    **LEAN_EXTRA,
    "G-lie": [(GROUP,29,"RealLieGroup"), (GROUP,55,"Lie")],
    "G-characterTangent": [(GROUP,82,"differential"), (GROUP,85,"adjoint"), (ALGEBRA,64,"conjugation")],
    "G-characterScope": [(ALGEBRA,29,"IsReductiveLieAlgebra"),(GROUP,59,"IsReductive")],
    "G-derivedSplit": [(ALGEBRA,35,"derived_decomposition"),(ALGEBRA,46,"derived_unique")],
    "G-analyticDerived": [(GROUP,71,"connectedDerived"),(GROUP,75,"HasFiniteDerivedCenter")],
    "G-diff": [(GROUP,161,"tangentEquiv"),(GROUP,166,"tangent_adjoint")],
    "G-class": [(GROUP,77,"IsConnectedLinearReductive"), (GROUP,133,"HarishChandraClass"), (MATRIX, 14, "RealGL")],
    "R-section": [(MATRIX, 17, "RealSL")],
    "G-cover": [(GROUP,144,"LieCover"), (COVER, 17, "AlgebraicDoubleCover"), (COVER, 41, "IsAlgebraicallySplit")],
    "G-finite": [(COVER, 35, "preimage"), (COVER, 45, "same_fibre_iff")],
    "G-periodDescent": [(GENUINE, 23, "IsGenuine"), (GENUINE, 27, "Descends"),
                        (GENUINE, 39, "genuine_not_descends")],
    "R-weights": [(GENUINE, 23, "IsGenuine")],
    "R-pairing": [(GENUINE, 23, "IsGenuine")],
}


def pair(en, zh):
    return f'<span lang="en" data-version="en">{en}</span><span lang="zh" data-version="zh">{zh}</span>'


def ui(label):
    """Mark a generated interface label for optional localization."""
    return '<span data-ui>' + escape(label) + '</span>'


def statistics(chapters, sections, entries, proofs, edges=None):
    en = f'{chapters} chapters · {sections} sections · {entries} tags · {proofs} proofs'
    zh = f'{chapters} 章 · {sections} 节 · {entries} 条目 · {proofs} 份论证'
    if edges is not None:
        en += f' · {edges} direct dependencies'
        zh += f' · {edges} 条直接依赖'
    return pair(en, zh)


CONTROL = ('<div class="language" role="group" aria-label="Language">'
           '<button type="button" lang="en" data-set="en" aria-pressed="true">English</button>'
           '<button type="button" lang="zh" data-set="zh" aria-pressed="false">中文</button></div>')
NOTICE = ('<p class="notice" data-version="zh" lang="zh">此处切换界面语言。'
          '当前书稿为英文，旧版中文书稿的编号和证明可能有差异。</p>')


def source_url(file, line):
    if file in SNAPSHOTS:
        digest = sha256((ROOT/'source-snapshots'/file).read_bytes()).hexdigest()[:16]
        return f'lean/{file}-{digest}.html#L{line}'
    return f'{LEAN}{file}#L{line}'


# State what a reader can check at the linked lines.
LEAN_SCOPE = {
    "SX-pair": "The links cover open subgroups of the fixed group and a linear quotient model. The component criterion assumes local connectedness of the fixed group. A commuting Cartan involution and the tangent identification require more information.",
    "SX-cover": "These lines give an equivariant homeomorphism for a full inverse image. Smoothness, smaller stabilizers, character projections and spectral multiplicities require separate arguments.",
    "S-twistedAdjoint": "The linked lemma treats the negative eigenspace under infinitesimal invariance.",
    "S-cartanOrbit": "The links concern injectivity and continuity for the full fixed subgroup and discreteness of the remaining fibers. They do not certify a smooth embedding.",
    "S-coverReflections": "The quotient comparison is topological. Reflection compatibility uses a given lift of the involution.",
    "S-root": "The links define restricted roots on an abelian negative subspace. Classification of real Cartan subgroups is a further problem.",
    "S-rootInteger": "The code includes normalized triples, integrality and permitted multiples. Identifying the pairing with the displayed ratio uses the chosen metric.",
    "S-reflect": "These lines construct real root triples. Realizing a reflection by a group element requires an additional argument.",
    "S-pairTangent": "The code gives the quotient of tangent spaces as a linear model. Identifying it with the tangent space of a smooth quotient requires further work.",
    "S-symmetricSpace": "The declarations give a quotient and a bilinear form on its linear model. The global Riemannian assertions need separate proofs.",
}


def lean_links(tag):
    if tag not in LEAN_MAP:
        return ''
    links = ' · '.join(f'<a href="{source_url(path,line)}"><code>{name}</code></a>'
                       for path, line, name in LEAN_MAP[tag])
    scope = LEAN_SCOPE.get(tag, 'Source references only. These links do not certify the full entry.')
    return ('<div class="lean"><b>'+pair('Related Lean code', '相关 Lean 代码')+'</b> '+links+
            '<br>'+escape(scope)+'</div>')


def tools(tag, entry, refs):
    path = entry.file.relative_to(ROOT).as_posix()
    url = SITE+'tag/'+tag+'.html'
    cite = '@misc{rrg-'+tag+',\n  title = {Real Reductive Groups, Tag '+tag+'},\n  url = {'+url+'}\n}'
    return ('<div class="tools"><a href="#cite">'+pair('Cite', '引用')+'</a>'
            f'<a href="{REPO}/blob/main/{path}#L{entry.line}">TeX</a>'
            f'<a href="{REPO}/commits/main/{path}">'+pair('Chapter history','本章历史')+'</a>'
            '<a href="#references">'+pair('1 referring tag' if refs == 1 else f'{refs} referring tags', f'{refs} 个引用条目')+'</a>'
            + ('<a href="#lean">Lean</a>' if tag in LEAN_MAP else '')+'</div>',
            '<details id="cite"><summary>'+pair('Cite this tag','引用此条目')+
            ' · BibTeX</summary><pre><code>'+escape(cite)+'</code></pre></details>')


def bilingual_html(raw):
    # Pandoc expands the inline TeX macro before MathML is written.
    raw = raw.replace('RRGSTARTEN', '<span lang="en" data-version="en">')
    raw = raw.replace('RRGSWITCHZH', '</span><span lang="zh" data-version="zh">')
    return raw.replace('RRGENDPAIR', '</span>')
