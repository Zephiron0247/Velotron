from velotron.ingestion.parser import NUMBER_RE 

samples = ["1\tScope", "4.3.1.1     NG User Plane", "16.10.6.5A\tReception of MBS", "5.3.5.13b1\tSCG activation"]

for s in samples:
    m = NUMBER_RE.match(s)
    print(repr(s), "->", m.groups() if m else "NO MATCH")