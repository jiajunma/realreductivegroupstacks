"""Return original TeX environments, including comments and metadata."""
from check import BLOCK, PROOF, SRC, read_book


def snippets():
    book = read_book(SRC)
    blocks = {}
    for path in book.sections:
        raw = path.read_text(encoding='utf8')
        for pattern in (BLOCK, PROOF):
            for match in pattern.finditer(raw):
                line = raw.count('\n', 0, match.start()) + 1
                blocks[path, line] = match[0]
    result = {}
    for tag, entry in book.entries.items():
        parts = [blocks[entry.file, entry.line]]
        if tag in book.proofs:
            proof = book.proofs[tag]
            parts.append(blocks[proof.file, proof.line])
        result[tag] = '\n\n'.join(parts)
    return result
