"""Generate deterministic research outputs using only the Python standard library."""
import json
import sys
from dataclasses import asdict, replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pricing as p  # noqa: E402


def case(c, count, pilot, seed):
    x = p.simulate(c, count, pilot, seed)
    x.update(contract=asdict(c), geometric=p.geometric(c), matched=p.moment_match(c),
             vanilla=p.vanilla(c), bounds=p.bounds(c))
    if c.n == 2:
        x["quadrature"] = p.quad_two(c)
    return x


def main():
    c = p.Contract()
    study = {
        "base": case(c, 65536, 8192, 4150),
        "convergence": [case(c, size, 2048, 4150) for size in (1024, 4096, 16384, 65536)],
        "two": case(replace(c, n=2, sigma=.45), 65536, 4096, 4151),
        "grid": [case(replace(c, k=k, sigma=v, n=n), 8192, 2048, 4150)
                 for n in (1, 4, 12, 52)
                 for k in (85, 100, 115)
                 for v in (.10, .20, .25, .40, .60)],
    }
    (ROOT / "results/study.json").write_text(json.dumps(study, indent=2) + "\n")
    b = study["base"]
    print(f'Base: {b["plain"]["price"]:.6f} vs {b["cv"]["price"]:.6f}; '
          f'SE {b["plain"]["se"]:.6f} vs {b["cv"]["se"]:.6f}; '
          f'moment match {b["matched"]:.6f}')


if __name__ == "__main__":
    main()
