"""Run the benchmark and save a CSV and a chart."""

import argparse
import csv
from collections.abc import Sequence
from dataclasses import asdict, fields
from pathlib import Path
from statistics import median

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from qiskit import __version__ as qiskit_version

from .benchmark import LEVELS, TOPOLOGIES, Sample, run_benchmark


def write_csv(path: Path, samples: list[Sample]) -> None:
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, [field.name for field in fields(Sample)])
        writer.writeheader()
        writer.writerows(asdict(sample) for sample in samples)


def write_chart(path: Path, samples: list[Sample]) -> None:
    figure = Figure(figsize=(10, 3.8), layout="constrained", facecolor="#f8fafc")
    FigureCanvasAgg(figure)
    axes = figure.subplots(1, 3)
    figure.suptitle(
        f"Qiskit {qiskit_version} · Compilation on synthetic topologies",
        fontsize=15,
        weight="bold",
        color="#0f172a",
    )
    metrics = (
        ("depth", "Circuit depth"),
        ("two_qubit_gates", "Two-qubit gates"),
        ("compile_ms", "Compilation time (ms)"),
    )
    colors = {"line": "#075985", "complete": "#b45309"}
    for axis, (metric, label) in zip(axes, metrics, strict=True):
        for topology in TOPOLOGIES:
            values = [
                median(
                    getattr(sample, metric)
                    for sample in samples
                    if sample.topology == topology
                    and sample.optimization_level == level
                )
                for level in LEVELS
            ]
            axis.plot(
                LEVELS,
                values,
                marker="o" if topology == "line" else "s",
                linestyle="-" if topology == "line" else "--",
                linewidth=2,
                color=colors[topology],
                label=topology.capitalize(),
            )
        axis.set_title(label, loc="left", fontsize=11, weight="bold")
        axis.set_xlabel("Optimization level")
        axis.set_xticks(LEVELS)
        axis.set_ylim(bottom=0)
        axis.set_facecolor("white")
        axis.grid(axis="y", alpha=0.3)
        axis.spines[["top", "right"]].set_visible(False)
    axes[0].legend(title="Topology", frameon=False)
    figure.savefig(path, dpi=160, metadata={"Software": "Quantum Circuit Bench"})


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results"))
    parser.add_argument("--repeats", type=int, default=5)
    args = parser.parse_args(argv)
    if args.repeats < 1:
        parser.error("--repeats must be positive")

    samples = run_benchmark(args.repeats)
    args.output.mkdir(parents=True, exist_ok=True)
    write_csv(args.output / "benchmark.csv", samples)
    write_chart(args.output / "benchmark.png", samples)
    print(f"Verified and exported {len(samples)} samples to {args.output}.")
    return 0
