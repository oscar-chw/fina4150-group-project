"""Reproduce the Project 4 comparisons and dated input assumptions."""
import argparse
import json
import sys
from dataclasses import asdict, replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from project4.pricing import Contract, compare, discrete_reference, grid, local_refinement  # noqa: E402


def scenario(c, case, count, pilot, seed):
    result = compare(c, case, count, pilot, seed)
    result["vol"] = c.vol
    result["constant_reference"] = discrete_reference(c, case, 256)
    dates, barriers = grid(case, c)
    result["schedule"] = [
        [float(t), float(h) if h != float("inf") else None]
        for t, h in zip(dates, barriers)
    ]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tier", choices=("tiny", "sample", "full"), default="full")
    args = parser.parse_args()
    count, pilot = {"tiny": (128, 32), "sample": (4096, 512), "full": (65536, 8192)}[args.tier]
    default = Contract()
    base = [scenario(default, case, count, pilot, 4150 + case * 10)
            for case in (1, 2, 3)]
    stresses = [scenario(replace(default, vol=vol), case, min(count, 16384),
                         min(pilot, 2048), 4260 + case * 10)
                for vol in (.16, .24) for case in (1, 2, 3)]
    refinement = [dict(case=case, **local_refinement(default, case, count // 2, 5350 + case))
                  for case in (1, 2, 3)]
    result = {"contract": asdict(default), "base": base, "stress": stresses,
              "refinement": refinement}
    if args.tier == "full":
        (ROOT / "results/study.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    for row in base:
        print(f'Case {row["case"]}: GBM {row["constant_reference"]:.6f}; '
              f'control GBM {row["models"]["constant"]["control"]["price"]:.6f}; '
              f'control local {row["models"]["local"]["control"]["price"]:.6f}; '
              f'paired gap {row["paired_model_gap"]["price"]:+.6f}')


if __name__ == "__main__":
    main()
