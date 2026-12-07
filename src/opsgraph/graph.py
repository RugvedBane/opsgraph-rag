import csv
import networkx as nx

from opsgraph.config import DATA_DIR

RAW_DIR = DATA_DIR / 'raw'


def read_csv(name):
    with open(RAW_DIR / name, newline="", encoding='utf-8') as f:
        return list(csv.DictReader(f))


def suffix(svc_id):
    return svc_id.split('_')[1]


def build_graph():
    g = nx.DiGraph()

    for t in read_csv("teams.csv"):
        g.add_node(t["team_id"], kind="team", name=t["name"])

    for s in read_csv("services.csv"):
        g.add_node(s["svc_id"], kind="service", name=s["name"])
        g.add_edge(s["svc_id"], s["owner_team"],
                   relation="owned_by", doc=f"own_{suffix(s['svc_id'])}")

    for row in read_csv("dependencies.csv"):
        g.add_edge(row["svc_id"], row["depends_on"],
        relation="depends_on", doc=f"sd_{suffix(row['svc_id'])}")
        
    for row in read_csv("incidents.csv"):
        others = [s for s in row["also_affected"].split(";") if s]
        affected = [row["primary_service"]] + others
        doc = row["inc_id"].lower().replace("-", "_")
        for svc in affected:
            g.add_edge(svc, row["inc_id"], relation="affected_by", doc=doc)

    return g


if __name__ == "__main__":
    g = build_graph()
    print(g.number_of_nodes(), g.number_of_edges())
    for _, target, data in g.out_edges("svc_004", data=True):
        print(data["relation"], target, data["doc"])