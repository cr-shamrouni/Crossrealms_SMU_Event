# Splitting text into words and documents into chunks.
import re

CHUNK, OVERLAP = 600, 80
TOKEN = re.compile(r"[a-z0-9]+")
STOPWORDS = set("a an the and or of to in on for from is are was were be been it this that "
                "with as by at we our us you your what do does how which when should any "
                "all not no".split())


def tokens(text: str) -> list[str]:
    return [t for t in TOKEN.findall(text.lower()) if t not in STOPWORDS]


def chunk(doc) -> list[tuple]:
    """Fixed windows with overlap, so a sentence cut at a boundary appears whole in one chunk."""
    out, i = [], 0
    while i < len(doc.text):
        out.append((doc, doc.text[i:i + CHUNK]))
        i += CHUNK - OVERLAP
    return out
