from pathlib import Path
import json
import sys

name = sys.argv[1] if len(sys.argv) > 1 else 'dense'
latest = sorted(Path('eval/results').glob(f"{name}_*.json"))[-1]
print('reading', latest.name)
rows = json.loads(latest.read_text())['rows']

for r in rows:
    if r['recall'] < 1 or r['rr'] < 1:
        print(r["id"], r["subtype"], f"recall={r['recall']:.2f} rr={r['rr']:.2f}")
        print("  gold:     ", r["gold"])
        print("  retrieved:", r["retrieved"])