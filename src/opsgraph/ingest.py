import json
from collections import Counter

from opsgraph.config import CORPUS_DIR, EVAL_DIR

def parse_doc(path):
    """Read .md file: header (between the --- lines) becomes the metadata rest is text."""
    raw = path.read_text(encoding='utf-8')
    _, header, body = raw.split('---', 2)
    meta = {}

    for line in header.strip().splitlines():
        key, _, value = line.partition(':')
        meta[key.strip()] = value.strip()

    meta['text'] = body.strip()
    return meta


def load_corpus():
    """One Document = one chunk(since the .md files r small). returns a list of dicts: id, type, title, access, status, text."""
    return [parse_doc(p) for p in sorted(CORPUS_DIR.glob("*.md"))]


def load_questions(split='dev'):
    with open(EVAL_DIR / f'{split}_questions.jsonl', encoding='utf-8') as f:
        return [json.loads(line) for line in f]


if __name__ == '__main__':
    docs = load_corpus()
    print(len(docs), "documents")
    print(Counter(d["type"] for d in docs))
    print(Counter(d["access"] for d in docs))
    print(docs[0])
    print(len(load_questions("dev")), "dev questions")