"""Build an offline preview and refresh the machine-readable knowledge graph."""
import json
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
nodes = []
for line in (root / "docs/graph-nodes.tsv").read_text().splitlines():
    ident, title, group, refs, body = line.split("|")
    nodes.append(dict(id=ident, title=title, group=group,
                      refs=refs.split(",") if refs else [], summary=body))
edges = [s.split("|") for s in (root / "docs/graph-edges.tsv").read_text().splitlines()]
graph = dict(nodes=nodes, edges=edges)
evidence = (root / "docs/evidence.md").read_text()
refs = {key: [name, url] for key, name, url in
        re.findall(r"^\| (\w+) \| \[([^\]]+)\]\(([^)]+)\)", evidence, re.MULTILINE)}
study = json.loads((root / "results/study.json").read_text())
out = (root / "scripts/preview.template.html").read_text().replace(
    "__DATA__", json.dumps(dict(graph=graph, refs=refs, study=study), ensure_ascii=False,
                           separators=(",", ":")).replace("<", "\\u003c"))
outputs = {"graph.json": json.dumps(graph, ensure_ascii=False, indent=2) + "\n",
           "preview.html": out}
for name, data in outputs.items():
    path = root / name
    if "--check" in sys.argv:
        if path.read_text() != data:
            raise SystemExit(f"{name} is out of date")
    else:
        path.write_text(data)
print("Offline preview and graph are current")
