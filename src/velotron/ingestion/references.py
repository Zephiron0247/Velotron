import re
from dataclasses import dataclass

from velotron.ingestion.parser import CLAUSE_NUM, Clause

SEP = r"(?:,|\s+(?:and|or|to))+\s*"
CLAUSE_GROUP = re.compile(
    rf"\b(?:[Ss]ub)?[Cc]lauses?\s+({CLAUSE_NUM}(?:{SEP}{CLAUSE_NUM})*)"
)
AFTER_RE = re.compile(r"\s*(?:of|in)\s+(?:(?:TS|TR)\s+\d{2}\.\d{3}\s+)?\[(\d+)\]")
BEFORE_RE = re.compile(r"\[(\d+)\],?\s*$")
REF_ENTRY_RE = re.compile(r"^\[(\d+)\]\s+(?:3GPP\s+)?(?:TS|TR)\s+(\d{2}\.\d{3})")

@dataclass
class Reference:
    source: str      # id of the clause that contains the pointer
    target_spec: str # e.g. "38.321"
    target_number: str # e.g. "5.4.3"
    context: str     # the surrounding text, kept as evidence

def build_ref_map(clauses: list[Clause]) -> dict[int, str]:
    """Read this spec's own References list, e.g. {2: "38.300", 11: "38.306"}"""
    ref_map = {}
    for c in clauses:
        if c.number != "2":
            continue
        for b in c.blocks:
            m = REF_ENTRY_RE.match(b.content) if b.kind == "text" else None
            if m:
                ref_map[int(m[1])] = m[2]
    return ref_map

def find_references(clauses, spec_id, ref_map) -> list[Reference]:
    own_spec = spec_id.split("-")[0]
    refs = []
    for c in clauses: 
        for b in c.blocks:
            if b.kind != "text":
                continue
            text = b.content
            for m in CLAUSE_GROUP.finditer(text):
                target_spec = own_spec
                bracket = AFTER_RE.match(text, m.end()) or BEFORE_RE.search(text[: m.start()])

                if bracket: 
                    target_spec = ref_map.get(int(bracket[1]))
                    if target_spec is None:
                        continue
                context = text[max(0, m.start() - 60) : m.end() + 60].replace("\n", " ")
                for number in re.findall(CLAUSE_NUM, m[1]):
                    refs.append(Reference(c.id, target_spec, number, context))
    return refs

def target_id(ref: Reference, loaded: dict[str, str]) -> str | None:
    spec_id = loaded.get(ref.target_spec)
    return f"{spec_id}#{ref.target_number}" if spec_id else None