"""Stage a read-only update of the English TeX edition from an upstream tree.

Only carry forward reviewed English text for a byte-identical historical block.
An unfamiliar Chinese passage requires an editorial review in TeX. The website
exporter never calls this tool or consults the upstream working tree.
"""
import argparse
from collections import Counter
from io import BytesIO
from pathlib import Path
import re
import shutil
from subprocess import check_output
import tarfile
from tempfile import TemporaryDirectory

from check import BLOCK, INPUT, PROOF, SRC, read_book, uncomment
from english_audit import HAN, scan


HISTORY = 'f5174dc5f3152bb3d0c6ae5bb075f4116af21a13'
CHAPTER = 'chapters/symmetric-series'
PREVIOUS = 'chapters/17-cohomology'


def old_chapters():
    """Read the historical sources from local Git, without changing a checkout."""
    data = check_output(['git', 'archive', '--format=tar', HISTORY, 'src/chapters'], cwd=SRC.parent)
    with tarfile.open(fileobj=BytesIO(data), mode='r:') as archive:
        for member in archive:
            if member.isfile() and member.name.endswith('.tex'):
                yield archive.extractfile(member).read().decode('utf8')


def key(match):
    if match.re is PROOF:
        return 'proof:' + match[1]
    return re.search(r'\\label\{([^}]+)\}', match[3])[1]


def blocks(chapters):
    result = {}
    for raw in chapters:
        for pattern in (BLOCK, PROOF):
            for match in pattern.finditer(raw):
                tag = key(match)
                if tag in result:
                    raise ValueError('Duplicate block ' + tag)
                result[tag] = match[0]
    return result


def english_chapters(snapshot, approved):
    historical = blocks(old_chapters())
    current = blocks(path.read_text() for path in (approved/'chapters').glob('*.tex'))
    counts = Counter()

    def carry(match):
        if not HAN.search(uncomment(match[0])):
            return match[0]
        tag = key(match)
        if historical.get(tag) != match[0] or tag not in current:
            raise ValueError('Review changed or missing source in TeX for ' + tag)
        counts['proofs' if match.re is PROOF else 'entries'] += 1
        return current[tag]

    for path in (snapshot/'chapters').glob('*.tex'):
        original = path.read_text()
        text = PROOF.sub(carry, BLOCK.sub(carry, original))
        if text != original:
            path.write_text(text)
    return counts


def compare(before, after):
    for tag, e in before.entries.items():
        other = after.entries[tag]
        for attr in ('kind', 'deps', 'proposed', 'evidence'):
            if getattr(e, attr) != getattr(other, attr):
                raise ValueError(f'Check {attr} for {tag}')
        if (tag in before.proofs) != (tag in after.proofs):
            raise ValueError('Check proof availability for ' + tag)
    for tag, proof in before.proofs.items():
        if after.proofs[tag].status != proof.status:
            raise ValueError('Check proof status for ' + tag)


def prepare(upstream, output, approved=SRC):
    upstream, output = upstream.resolve(), output.resolve()
    if output.exists() or upstream in output.parents or approved in output.parents:
        raise ValueError('Choose a new output directory outside both source trees')
    order = (upstream/'content.tex').read_text()
    inputs = INPUT.findall(uncomment(order))
    if not inputs or any(not re.fullmatch('chapters/[A-Za-z0-9_-]+', x) for x in inputs):
        raise ValueError('Check the upstream reading order')
    sources = {name+'.tex':(upstream/(name+'.tex')).read_bytes() for name in inputs}
    if order != (upstream/'content.tex').read_text() or any(
            (upstream/name).read_bytes() != raw for name,raw in sources.items()):
        raise ValueError('The manuscript changed during the snapshot')
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
        snapshot = Path(tmp)/'src'
        (snapshot/'chapters').mkdir(parents=True)
        for name,raw in sources.items():
            (snapshot/name).write_bytes(raw)
        (snapshot/'content.tex').write_text(order)
        for name in ('common.tex','web.tex','print.tex','reading.tex','plastex.cfg'):
            shutil.copyfile(approved/name, snapshot/name)
        before = read_book(snapshot)
        counts = english_chapters(snapshot, approved)
        if CHAPTER not in inputs:
            marker = r'\input{' + PREVIOUS + '}'
            if order.count(marker) != 1:
                raise ValueError('Review placement of the symmetric spaces chapter')
            order = order.replace(marker, marker + '\n' + r'\input{' + CHAPTER + '}')
            (snapshot/'content.tex').write_text(order)
            shutil.copyfile(approved/(CHAPTER+'.tex'), snapshot/(CHAPTER+'.tex'))
        after = read_book(snapshot)
        compare(before, after)
        previous = read_book(approved)
        if not previous.entries.keys() <= after.entries.keys() or not previous.proofs.keys() <= after.proofs.keys():
            raise ValueError('A published tag or proof would disappear')
        untranslated = list(scan(snapshot))
        if untranslated:
            raise ValueError('Review remaining non-English text in ' + str(untranslated[0]))
        snapshot.rename(output)
    print(counts['entries'], 'reviewed English entries,', counts['proofs'], 'proof notes restored')
    print(len(after.sections), 'chapters,', len(after.entries), 'tags,', len(after.proofs), 'proofs staged')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('upstream', type=Path, help='Blueprint src/ directory (read only)')
    parser.add_argument('output', type=Path, help='New staging directory for review')
    args = parser.parse_args()
    prepare(args.upstream, args.output)
