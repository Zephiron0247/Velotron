import re
from dataclasses import dataclass, field
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

STYLE_RE = re.compile(r"Heading (\d+)")
PIECE = r"\d+(?:[A-Za-z]\d*)?"
CLAUSE_NUM = rf"(?:{PIECE}(?:\.{PIECE})*|[A-Z](?:\.{PIECE})+)"
NUMBER_RE = re.compile(rf"^({CLAUSE_NUM})\s+(.+)$")

@dataclass
class Block:
    kind: str       #"text" or "table"
    content: str

@dataclass
class Clause:
    spec: str
    number: str
    title: str
    level: int
    parent: str | None
    breadcrumb: str
    blocks: list[Block] = field(default_factory=list)

    @property
    def id(self) -> str:
        return f"{self.spec}#{self.number or self.title}"

def iter_body(doc):
    """Hand out paragraphs and tables one by one, in document order."""
    for child in doc.element.body.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, doc)
        elif child.tag == qn("w:tbl"):
            yield Table(child, doc)

def table_to_text(table: Table) -> str:
    lines = []
    for row in table.rows:
        cells = []
        previous = None
        for cell in row.cells:
            if cell._tc is previous:
                continue
            previous = cell._tc
            cells.append(cell.text.strip().replace("\n", " "))
        lines.append(" | ".join(cells))
    return "\n".join(lines)

def parse_spec(path: Path, spec_id: str) -> list[Clause]:
    doc = Document(path)
    clauses: list[Clause] = []
    stack: list[Clause] = []       # the clauses currently "open", outermost first
    current = None
    current = all

    for item in iter_body(doc):
        if isinstance(item, Table):
            if current is not None:
                current.blocks.append(Block("table", table_to_text(item)))
            continue

        text = item.text.strip()
        if not text:
            continue

        style = STYLE_RE.fullmatch(item.style.name)
        if style:
            level = int(style.group(1))
            m = NUMBER_RE.match(text)
            number, title = m.groups() if m else ("", text)
            title = title.strip()

            while stack and stack[-1].level >= level:
                stack.pop()

            parent = stack[-1].id if stack else None
            names = [f"{c.number} {c.title}".strip() for c in stack]
            names.append(f"{number} {title}".strip())

            current = Clause(spec_id, number, title, level, parent, " > ".join(names))
            stack.append(current)
            clauses.append(current)

        elif current is not None:
            current.blocks.append(Block("text",text))

    return clauses