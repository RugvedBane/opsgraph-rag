ROLE_ACCESS = {
    'engineer': ['general'],
    'security': ['general', 'security_only']
}

def allowed_doc_ids(docs, role):

    if role not in ROLE_ACCESS:
        raise ValueError(
            f'unknown role: {role!r}'
        )

    return {d['id'] for d in docs if d['access'] in ROLE_ACCESS[role]}

if __name__ == "__main__":
    from opsgraph.ingest import load_corpus
    docs = load_corpus()
    print(len(allowed_doc_ids(docs, "engineer")))
    print(len(allowed_doc_ids(docs, "security")))
    allowed_doc_ids(docs, "enginer")
