# Where the data lives. Code never hard-codes a data path anywhere else.
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CORPUS_DIR = DATA / "corpus"
GOLDEN_PATH = DATA / "golden_set.jsonl"
REPUTATION_PATH = DATA / "reputation.csv"
REPLAY_DIR = DATA / "replay"
FILLER_DIR = DATA / "filler"
