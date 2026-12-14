"""Project release checks, one entry point per plan gate."""
import json
import subprocess
import sys
from zipfile import ZipFile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
mode = sys.argv[1]
if mode == "project4-sources":
    brief = (ROOT / "docs/evidence.md").read_text()
    for term in ("_7223237_1", "_7513252_1", "SPX", "105%", "115%", "125%",
                 "daily monitoring", "weekly monitoring", "Zero in all three",
                 "trade-date field", "antithetic", "local volatility", "existing:"):
        assert term in brief, term
    print("Assigned Project 4 terms, required methods and primary references present")
elif mode == "project4-model":
    results = json.loads((ROOT / "results/study.json").read_text())
    assert [(r["case"], len(r["schedule"])) for r in results["base"]] == [(1, 126), (2, 126), (3, 26)]
    assert len(results["stress"]) == 6 and len(results["refinement"]) == 3
    for r in results["base"]:
        price = r["constant_reference"]
        lo, hi = r["models"]["constant"]["control"]["ci95"]
        assert lo <= price <= hi, r["case"]
        assert all({"plain", "antithetic", "control", "beta"} == set(v) for v in r["models"].values())
        assert r["count"] == 65536 and r["pilot"] == 8192
    graph = json.loads((ROOT / "graph.json").read_text())
    ids = {n["id"] for n in graph["nodes"]}
    assert len(ids) == len(graph["nodes"])
    assert {"case1", "case2", "case3", "bridge", "surface", "quad", "modelgap"} <= ids
    evidence = (ROOT / "docs/evidence.md").read_text()
    assert all(n["summary"] and all(f"| {key} |" in evidence for key in n["refs"])
               for n in graph["nodes"])
    assert all(a != b and {a, b} <= ids and relation for a, relation, b in graph["edges"])
    seen = {"brief"}
    for _ in ids:
        seen |= {b for a, _, b in graph["edges"] if a in seen}
        seen |= {a for a, _, b in graph["edges"] if b in seen}
    assert seen == ids, ids - seen
    print(f'{len(ids)} linked concepts; nine scenarios, six base model rows, independent GBM benchmark passes')
elif mode == "project4-package":
    subprocess.run([sys.executable, "scripts/build.py", "--check"], cwd=ROOT, check=True)
    subprocess.run(["node", "--test", "tests/preview.test.cjs"], cwd=ROOT, check=True)
    path = ROOT / "archive" / "FINA4150-project4-v1"
    with ZipFile(ROOT / "presentation/FINA4150-project4-v1.pptx") as deck:
        assert deck.testzip() is None
        slides = [item for item in deck.namelist()
                  if item.startswith("ppt/slides/slide") and item.endswith(".xml")]
        assert len(slides) == 8
        assert b'Case 3' in deck.read("ppt/slides/slide2.xml")
    with ZipFile(path.with_name(path.name + "-code.zip")) as code:
        assert code.testzip() is None
        source = "project4/pricing.py" if "project4/pricing.py" in code.namelist() else "pricing.py"
        assert code.read(source) == (ROOT / "project4/pricing.py").read_bytes()
        assert code.read("results/study.json") == (ROOT / "results/study.json").read_bytes()
    video = path.with_suffix(".mp4")
    with video.open("rb") as stream:
        assert stream.read(8)[4:] == b"ftyp"
    assert video.stat().st_size > 100_000
    print("Project 4 preview, eight editable slides, matching code ZIP and rehearsal MP4 verified")
else:
    raise SystemExit(f"unknown gate: {mode}")
