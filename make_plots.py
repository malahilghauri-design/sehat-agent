"""Make the evaluation figure for the README from the measured results.

Reads results/results.json (written by evaluate.py) and writes:
  results/evaluation.png  bars: accuracy per agent, plus education coverage

Run: python3 evaluate.py && python3 make_plots.py
Only uses numbers already measured by evaluate.py; it invents nothing.
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent


def main():
    with open(ROOT / "results" / "results.json") as f:
        r = json.load(f)
    labels = ["Triage\n(held out)", "Triage\n(all cases)",
              "Medicine\nlookup", "Medicine\ninteractions",
              "Education", "Coordinator\nrouting"]
    values = [r["triage"]["test_accuracy"], r["triage"]["all_accuracy"],
              r["medicine"]["lookup_accuracy"],
              r["medicine"]["pair_accuracy"],
              r["education"]["accuracy"],
              r["coordinator"]["routing_accuracy"]]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    bars = ax.bar(labels, values, color="#2b6cb0")
    coverage = ax.bar([4], [r["education"]["coverage"]], width=0.4,
                      color="#888888", label="Education coverage (answered)")
    for bar, value in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.02,
                f"{value:.3f}", ha="center", va="bottom", fontsize=9)
    ax.text(coverage[0].get_x() + coverage[0].get_width() / 2,
            r["education"]["coverage"] + 0.02,
            f"{r['education']['coverage']:.3f}",
            ha="center", va="bottom", fontsize=9)
    ax.set_ylabel("Accuracy")
    ax.set_ylim(0, 1.15)
    ax.set_title("SehatAgent evaluation (measured by evaluate.py)")
    ax.legend(fontsize=9)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(ROOT / "results" / "evaluation.png", dpi=150)
    plt.close(fig)
    print("wrote: results/evaluation.png")


if __name__ == "__main__":
    main()
