import json
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parents[1]


def read(name):
    return (root / name).read_text()


mode = sys.argv[1]
if mode == "sources":
    evidence = read("docs/evidence.md")
    for token in ("_7513252_1", "_7223217_1", "11 December", "30%", "existing:",
                  "0378426690900395", "monte_carlo_methods_security_pricing",
                  "341.pdf", "10.1086/260062", "2331213", "2160453"):
        assert token in evidence, token
    print("Brief and primary-source references present")
elif mode == "content":
    graph = json.loads(read("graph.json"))
    ids = {n["id"] for n in graph["nodes"]}
    assert len(ids) == len(graph["nodes"])
    assert {"payoff", "q", "ito", "gbm", "geometric", "pilot", "bounds", "stress"} <= ids
    seen = {"payoff"}
    evidence = read("docs/evidence.md")
    for node in graph["nodes"]:
        assert node["summary"] and all(f"| {s} |" in evidence for s in node["refs"])
    edges = {(a, b) for a, _, b in graph["edges"]}
    assert len(edges) == len(graph["edges"])
    assert all(a != b and {a, b} <= ids for a, b in edges)
    for _ in ids:
        seen |= {b for a, b in edges if a in seen} | {a for a, b in edges if b in seen}
    assert seen == ids, ids - seen
    result = json.loads(read("results/study.json"))
    assert result["base"]["cv"]["se"] < result["base"]["plain"]["se"]
    assert len(result["grid"]) == 60
    print(f"Connected knowledge graph: {len(ids)} nodes / {len(edges)} relationships; 60 scenarios")
elif mode == "package":
    subprocess.run([sys.executable, "scripts/build.py", "--check"], cwd=root, check=True)
    subprocess.run(["node", "--test", "tests/preview.test.cjs"], cwd=root, check=True)
    with ZipFile(root / "deliverables/FINA4150-v1-code.zip") as code:
        assert code.testzip() is None and code.read("pricing.py") == (root / "pricing.py").read_bytes()
    with ZipFile(root / "deliverables/FINA4150-v1.pptx") as deck:
        slides = [n for n in deck.namelist() if n.startswith("ppt/slides/slide") and n.endswith(".xml")]
        assert len(slides) == 8 and deck.testzip() is None
    video = root / "deliverables/FINA4150-v1.mp4"
    with video.open("rb") as media:
        assert media.read(32)[4:8] == b"ftyp"
    assert video.stat().st_size > 100_000
    print("Standalone preview matches inputs; eight editable slides and MP4 container present")
else:
    raise SystemExit(f"unknown check: {mode}")
