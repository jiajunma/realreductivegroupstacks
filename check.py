"""Check the shared TeX theorem register without invoking Lean or TeX."""
import argparse
from dataclasses import dataclass
from graphlib import CycleError, TopologicalSorter
from pathlib import Path
import re
import sys

SRC = Path(__file__).resolve().parent / "src"
KINDS = {
    "definition": "Definition", "theorem": "Theorem", "problem": "Problem", "lemma": "Lemma",
    "proposition": "Proposition", "corollary": "Corollary", "example": "Example", "remark": "Remark",
}
EVIDENCE_NAMES = dict(source="Source located", derived="Derived", conditional="Conditional",
                      conjecture="Conjecture", unverified="Source pending", gap="Gap")
EVIDENCE = set(EVIDENCE_NAMES)
PROOF_NAMES = {"complete": "Full proof", "draft": "Proof sketch", "reference": "Proof by reference"}
PROOF_STATUS = set(PROOF_NAMES)
PROVABLE = {"theorem", "lemma", "proposition", "corollary", "example"}
ENV = "(" + "|".join(KINDS) + ")"
BLOCK = re.compile(r"\\begin\{" + ENV + r"\}\[([^\]]+)\](.*?)\\end\{\1\}", re.S)
PROOF = re.compile(r"\\begin\{proofnote\}\{([^{}]+)\}\{([^{}]+)\}(.*?)\\end\{proofnote\}", re.S)
INPUT = re.compile(r"\\input\{([^}]+)\}")
SECTION = re.compile(r"\\section\*?\{([^{}\n]+)\}(?:\s*\\label\{([\w:-]+)\})?")
META = re.compile(r"\\(label|uses|record|audit|evidence)\b")
MARKERS = re.compile(r"\\(?:begin|end)\{(?:" + "|".join((*KINDS, "proofnote")) + r")\}")


@dataclass
class Entry:
    kind: str
    title: str
    file: Path
    line: int
    body: str
    section: str
    source: str
    proposed: str
    audit: str
    evidence: str
    deps: tuple


@dataclass
class Proof:
    status: str
    body: str
    file: Path
    line: int


@dataclass
class Book:
    nodes: dict
    order: tuple
    entries: dict
    proofs: dict
    sections: dict


def uncomment(text):
    return re.sub(r"(?<!\\)%[^\n]*", "", text)


def arguments(text, start, count):
    """Read the balanced braced arguments of one manuscript command."""
    args = []
    pos = start
    for _ in range(count):
        while pos < len(text) and text[pos].isspace():
            pos += 1
        if pos >= len(text) or text[pos] != "{":
            raise ValueError("missing argument near " + text[max(start - 12, 0):start])
        begin = pos + 1
        pos = begin
        depth = 1
        while pos < len(text) and depth:
            ch = text[pos]
            pos += 1
            if ch == "\\":
                pos += 1
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
        if depth:
            raise ValueError("unbalanced metadata argument")
        args.append(text[begin:pos - 1].strip())
    return args, pos


def metadata(body):
    fields, prose = {}, []
    pos = 0
    while True:
        match = META.search(body, pos)
        if not match:
            break
        prose.append(body[pos:match.start()])
        name = match[1]
        args, pos = arguments(body, match.end(), 3 if name == "record" else 1)
        if not all(args):
            raise ValueError(f"empty {name} field")
        if name in fields and name != "uses":
            raise ValueError(f"repeated {name} field")
        fields.setdefault(name, []).extend(args)
    prose.append(body[pos:])
    return fields, "".join(prose).strip()


def parents(uses):
    return tuple(name.strip() for group in uses for name in group.split(","))


def check_body(text, where):
    if not text.strip():
        raise ValueError(f"empty body: {where}")
    if MARKERS.search(text):
        raise ValueError(f"nested or unmatched environment: {where}")
    tokens = re.sub(r"\\(?:[{}$%]|\\)", "", text)
    if tokens.count("$") % 2 or tokens.count("{") != tokens.count("}"):
        raise ValueError(f"unbalanced formula or braces: {where}")


def parse_entry(match, file, line, section):
    kind, title, body = match.groups()
    if MARKERS.search(body):
        raise ValueError(f"nested environment in {file.name}:{line}")
    fields, prose = metadata(body)
    check_body(prose, f"{file.name}:{line}")
    labels = fields.get("label", [])
    record = fields.get("record", [])
    if len(labels) != 1 or len(record) != 3 or record[0] != labels[0]:
        raise ValueError(f"label or metadata mismatch in {file.name}: {title}")
    key = labels[0]
    if not re.fullmatch(r"[\w-]+", key):
        raise ValueError(f"invalid entry label: {key}")
    if "audit" not in fields:
        raise ValueError(f"missing audit for {key}")
    evidence = fields.get("evidence", [""])[0]
    if evidence and evidence not in EVIDENCE:
        raise ValueError(f"invalid evidence for {key}: {evidence}")
    deps = parents(fields.get("uses", []))
    if len(set(deps)) != len(deps):
        raise ValueError(f"duplicate dependency for {key}")
    return key, Entry(kind, title, file, line, body, section, record[1], record[2],
                      fields["audit"][0], evidence, deps)


def read_book(src):
    catalog = uncomment((src / "content.tex").read_text())
    chapters = INPUT.findall(catalog)
    if not chapters or len(set(chapters)) != len(chapters):
        raise ValueError("empty or duplicated chapter list")
    listed = {src / (name + ".tex") for name in chapters}
    if listed != set((src / "chapters").glob("*.tex")):
        raise ValueError("chapter list and chapter directory differ")
    for mode in ("print", "web"):
        entry = uncomment((src / (mode + ".tex")).read_text())
        expected = ["common", "content"]
        if mode == "print" and (src / "reading.tex").is_file():
            expected.insert(1, "reading")
        if INPUT.findall(entry) != expected:
            raise ValueError(f"{mode} must load {expected} in order")
    (src / "common.tex").read_text()
    entries, proofs, sections, proposed_names = {}, {}, {}, {}
    proof_deps = {}
    references, section_ids = set(), set()
    for chapter in chapters:
        file = src / (chapter + ".tex")
        text = uncomment(file.read_text())
        references.update(re.findall(r"\\(?:page|auto|eq)?ref\{([^}]+)\}", text))
        references.update(re.findall(r"\\hyperref\[([^\]]+)\]", text))
        headings = list(SECTION.finditer(text))
        sections[file] = tuple(m[1] for m in headings)
        for heading in headings:
            if heading[2]:
                if heading[2] in section_ids:
                    raise ValueError(f"duplicate section label: {heading[2]}")
                section_ids.add(heading[2])
        matches = list(BLOCK.finditer(text))
        rest = PROOF.sub("", BLOCK.sub("", text))
        rest = SECTION.sub("", rest)
        if not matches or MARKERS.search(rest) or META.search(rest):
            raise ValueError(f"incomplete or misplaced record in {file.name}")
        for m in matches:
            section = next((h[1] for h in reversed(headings) if h.end() <= m.start()), "")
            key, entry = parse_entry(m, file, text.count("\n", 0, m.start()) + 1, section)
            if key in entries:
                raise ValueError(f"duplicate {key}")
            if entry.proposed in proposed_names:
                other = proposed_names[entry.proposed]
                raise ValueError(f"duplicate proposed name {entry.proposed}: {other} and {key}")
            proposed_names[entry.proposed] = key
            entries[key] = entry
        for m in PROOF.finditer(text):
            key, status, body = m.groups()
            if status not in PROOF_STATUS or key in proofs:
                raise ValueError(f"invalid or repeated proof for {key}: {status}")
            if MARKERS.search(body):
                raise ValueError(f"nested environment in proof of {key}")
            fields, prose = metadata(body)
            if fields.keys() - {"uses"}:
                raise ValueError(f"misplaced statement metadata in proof of {key}")
            check_body(prose, f"proof of {key}")
            proof_deps[key] = parents(fields.get("uses", []))
            if len(set(proof_deps[key])) != len(proof_deps[key]):
                raise ValueError(f"duplicate proof dependency for {key}")
            proofs[key] = Proof(status, body, file, text.count("\n", 0, m.start()) + 1)

    collisions = entries.keys() & section_ids
    if collisions:
        raise ValueError("labels used for both sections and entries: " + ", ".join(sorted(collisions)))
    for key, proof in proofs.items():
        if key not in entries or entries[key].kind not in PROVABLE:
            raise ValueError(f"invalid proof target {key} at {proof.file.name}:{proof.line}")
        entry = entries[key]
        entry.deps = tuple(dict.fromkeys((*entry.deps, *proof_deps[key])))
    graph = {key: entry.deps for key, entry in entries.items()}
    proof_labels = {"proof:" + key for key in proofs}
    if proof_labels & section_ids:
        raise ValueError("a section label collides with a proof label")
    unknown_refs = references - entries.keys() - section_ids - proof_labels
    unknown_deps = {d for deps in graph.values() for d in deps} - entries.keys()
    missing = unknown_refs | unknown_deps
    if missing:
        raise ValueError("dangling references: " + ", ".join(sorted(missing)))
    order = tuple(TopologicalSorter(graph).static_order())
    nodes = {k: (e.deps, e.title, e.kind, e.file, e.line) for k, e in entries.items()}
    return Book(nodes, order, entries, proofs, sections)


def inspect(src):
    book = read_book(src)
    return book.nodes, book.order


def dot(nodes):
    lines = []
    lines.append("digraph Blueprint {")
    for key, (deps, *_) in nodes.items():
        lines.append(f'  "{key}";')
        for dep in deps:
            lines.append(f'  "{dep}" -> "{key}";')
    lines.append("}")
    return "\n".join(lines) + "\n"


def markdown(nodes, order):
    lines = []
    lines.append("# Theorem and definition index\n")
    lines.append("This index lists prerequisites first. Follow each title for hypotheses, statements, references and open checks.\n")
    lines.append("| Tag | Type | Entry | Prerequisites |")
    lines.append("|---|---|---|---|")
    for key in order:
        deps, title, kind, file, line = nodes[key]
        tag = f'<a id="{key}"></a>'
        url = f"../src/chapters/{file.name}#L{line}"
        parents = ", ".join(f"[{d}](#{d})" for d in deps) or "—"
        lines.append(f"| {tag}{key} | {KINDS[kind]} | [{title}]({url}) | {parents} |")
    return "\n".join(lines) + "\n"


def catalog(book):
    """Print the evidence and proof inventory in the order of the shared source."""
    lines = ["# Evidence and proof status", "",
             "Tags follow the reading order of the manuscript. "
             "Each proof status links to the corresponding proof note in the TeX source.", ""]
    for number, file in enumerate(book.sections, 1):
        text = uncomment(file.read_text())
        command = re.search(r"\\chapter\*?(?=\s*\{)", text)
        title = arguments(text, command.end(), 1)[0][0] if command else file.stem
        lines.extend([f"## Chapter {number}. {title}", "",
                      "| Tag | Entry | Evidence | Proof |", "|---|---|---|---|"])
        for key, entry in book.entries.items():
            if entry.file != file:
                continue
            tag = f"[{key}](THEOREM-INDEX.md#{key})"
            title = entry.title.replace("|", r"\|")
            target = f"[{title}](../src/chapters/{file.name}#L{entry.line})"
            evidence = EVIDENCE_NAMES.get(entry.evidence, "Unspecified")
            proof = book.proofs.get(key)
            if proof:
                proof_url = f"../src/chapters/{proof.file.name}#L{proof.line}"
                state = f"[{PROOF_NAMES[proof.status]}]({proof_url})"
            else:
                state = "Statement only" if entry.kind in PROVABLE else "—"
            lines.append(f"| {tag} | {target} | {evidence} | {state} |")
        lines.append("")
    return "\n".join(lines)


def new_permalinks(path, nodes):
    """Protect historical entry labels before suggesting any additions to the register."""
    registered = set()
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        tag = line.strip()
        if not tag or tag.startswith("#"):
            continue
        if not re.fullmatch(r"[\w-]+", tag):
            raise ValueError(f"{path.name}:{line_number}: invalid permanent tag {tag!r}")
        if tag in registered:
            raise ValueError(f"{path.name}:{line_number}: duplicate permanent tag {tag}")
        registered.add(tag)
    if not registered:
        raise ValueError(f"empty permanent tag register: {path}")
    removed = registered.difference(nodes)
    if removed:
        raise ValueError("registered tags missing from source: " + ", ".join(sorted(removed)))
    return sorted(nodes.keys() - registered)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--dot", action="store_true", help="emit the direct dependency graph")
    group.add_argument("--index", action="store_true", help="emit the topologically ordered register")
    group.add_argument("--markdown", action="store_true", help="emit docs/THEOREM-INDEX.md")
    group.add_argument("--catalog", action="store_true", help="emit docs/ENTRY-STATUS.md")
    group.add_argument("--check-generated", action="store_true", help="compare the saved index, graph and evidence catalog with the source")
    group.add_argument("--check-permalinks", action="store_true", help="check all permanent entry labels against blueprint/permalinks.txt")
    group.add_argument("--new-permalinks", action="store_true", help="list only unregistered entry labels after checking all historical labels")
    parser.add_argument("--require-evidence", action="store_true", help="require an explicit evidence status on every entry")
    args = parser.parse_args()
    book = read_book(SRC)
    if args.require_evidence:
        missing = [key for key, entry in book.entries.items() if not entry.evidence]
        if missing:
            raise ValueError("missing evidence: " + ", ".join(missing))
    nodes, order = book.nodes, book.order
    if args.check_permalinks or args.new_permalinks:
        new = new_permalinks(SRC.parent / "permalinks.txt", nodes)
        if args.new_permalinks:
            for tag in new:
                print(tag)
        elif new:
            raise ValueError("unregistered tags (review --new-permalinks): " + ", ".join(new))
        else:
            print(f"{len(nodes)} registered entry permalinks match the chapter sources")
    elif args.check_generated:
        root = SRC.parent.parent
        files = {
            "blueprint/dependencies.dot": dot(nodes),
            "docs/THEOREM-INDEX.md": markdown(nodes, order),
            "docs/ENTRY-STATUS.md": catalog(book),
        }
        for path, content in files.items():
            if (root / path).read_text() != content:
                raise ValueError(f"stale generated file: {path}")
        print("generated index, dependency graph and evidence catalog match the chapter sources")
    elif args.dot:
        print(dot(nodes), end="")
    elif args.catalog:
        print(catalog(book), end="")
    elif args.markdown:
        print(markdown(nodes, order), end="")
    elif args.index:
        for key in order:
            deps, title, kind, file, line = nodes[key]
            print(f"{key}\t{kind}\t{title}\t{','.join(deps)}\t{file.name}:{line}")
    else:
        edges = sum(len(row[0]) for row in nodes.values())
        print(f"{len({row[3] for row in nodes.values()})} chapters, {len(nodes)} nodes, {edges} edges, DAG OK")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, CycleError) as err:
        sys.exit(str(err))
