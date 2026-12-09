from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]   # .../opsgraph-rag
DATA_DIR = ROOT / "data"
CORPUS_DIR = DATA_DIR / "corpus"
EVAL_DIR = DATA_DIR / "eval"
RESULTS_DIR = ROOT / "eval" / "results"
ARTIFACTS_DIR = ROOT / "artifacts"

from dotenv import load_dotenv
load_dotenv(ROOT / ".env")

EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
TOP_K = 5
GEN_K = 8