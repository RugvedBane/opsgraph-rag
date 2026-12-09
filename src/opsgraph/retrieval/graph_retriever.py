import re

from opsgraph.graph import build_graph


class GraphRetriever:
    name = "graph"

    def __init__(self):
        self.g = build_graph()
        self.und = self.g.to_undirected()
        self.names = {
            attrs["name"].lower(): node
            for node, attrs in self.g.nodes(data=True)
            if attrs.get("kind") == "service"
        }

    def find_entities(self, query):
        q = query.lower()
        found = [node for name, node in self.names.items() if name in q]
        for m in re.findall(r"inc-\d+", q):
            if m.upper() in self.g:
                found.append(m.upper())
        return found

    def walk(self, start_nodes, hops=2):
        docs = {}
        seen = set(start_nodes)
        frontier = list(start_nodes)
        for hop in range(1, hops + 1):
            next_frontier = []
            for node in frontier:
                for neighbor in self.und.neighbors(node):
                    edge = self.und[node][neighbor]
                    cost = hop + (0.5 if edge["relation"] == "affected_by" else 0)
                    docs[edge["doc"]] = min(docs.get(edge["doc"], cost), cost)
                    if self.g.nodes[neighbor].get("kind") == "service" and neighbor not in seen:
                        seen.add(neighbor)
                        next_frontier.append(neighbor)
            frontier = next_frontier
        return docs

    def search(self, query, k=5, role=None):
        docs = self.walk(self.find_entities(query))
        ranked = sorted(docs.items(), key=lambda item: item[1])
        return [(doc_id, 1 / hop) for doc_id, hop in ranked[:k]]


if __name__ == "__main__":
    r = GraphRetriever()
    q = "If auth-service fails, which teams own the services that directly depend on it?"
    print(r.find_entities(q))
    docs = r.walk(r.find_entities(q))
    print(len(docs), "documents reached")
    for doc_id, hop in sorted(docs.items(), key=lambda item: item[1]):
        print(f"hop {hop}  {doc_id}")