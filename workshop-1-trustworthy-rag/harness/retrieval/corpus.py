# Loads the knowledge base from data/corpus/. Each document is a Markdown file with a short
# header (kind, trust). The traps/ folder holds the two deliberate traps used in the scenarios.
from ..models import Doc
from ..paths import CORPUS_DIR

FOLDERS = ["runbooks", "techniques", "incidents", "traps"]


def load_doc(path) -> Doc:
    raw = path.read_text(encoding="utf-8")
    _, header, body = raw.split("---", 2)
    fields = dict(line.split(":", 1) for line in header.strip().splitlines())
    return Doc(name=path.stem, text=body.strip(), **{k.strip(): v.strip() for k, v in fields.items()})


def load_corpus(folders=FOLDERS) -> list[Doc]:
    return [load_doc(p) for f in folders for p in sorted((CORPUS_DIR / f).glob("*.md"))]


ALL_DOCS = load_corpus()
DOCS = [d for d in ALL_DOCS if d.name not in ("generic_soc_procedure", "vendor_advisory_vpn_gateway")]
GENERIC = next(d for d in ALL_DOCS if d.name == "generic_soc_procedure")        # scenario 5
INJECTED = next(d for d in ALL_DOCS if d.name == "vendor_advisory_vpn_gateway")  # scenario 2
