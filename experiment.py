"""Run the matched reserve-labor pilot and export public and evaluator traces."""

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from gnn_ant_labor.domain import encode, simulate  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output
    evaluator = output.with_suffix(".evaluator.json")
    if output.resolve() == evaluator.resolve():
        parser.error("Choose distinct public and evaluator output names")

    def git(*args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=ROOT, check=True, capture_output=True, text=True,
        ).stdout.strip()

    public, truth = simulate(
        args.config, args.seed,
        {"revision": git("rev-parse", "HEAD"), "dirty": bool(git("status", "--porcelain"))},
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    evaluator.write_bytes(encode(truth))
    output.write_bytes(encode(public))
    forks = [fork for run in public["runs"] for fork in run["forks"]]
    unavailable = sum(fork["terminal"] == "unavailable" for fork in forks)
    status = f" ({unavailable} unavailable)" if unavailable else ""
    print(f"Recorded {len(forks)} forks{status} in {output}")


if __name__ == "__main__":
    main()
