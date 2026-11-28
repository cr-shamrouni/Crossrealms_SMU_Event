# Words, for keyword search (BM25).
import re

TOKEN = re.compile(r"[a-z0-9]+")
STOPWORDS = set("a an the and or of to in on for from is are was were be been it this that "
                "with as by at we our us you your what do does how which when should any "
                "all not no".split())


def tokens(text: str) -> list[str]:
    return [t for t in TOKEN.findall(text.lower()) if t not in STOPWORDS]
