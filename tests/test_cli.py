import csv
import shutil
import subprocess
from itertools import product

import pytest

from quantum_circuit_bench.cli import main


def test_installed_cli_writes_all_case_combinations(tmp_path):
    command = shutil.which("quantum-circuit-bench")
    assert command is not None
    result = subprocess.run(
        [command, "--output", str(tmp_path), "--repeats", "1"],
        capture_output=True,
        check=True,
        text=True,
    )
    assert "Verified and exported 96 samples" in result.stdout
    with (tmp_path / "benchmark.csv").open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))

    dimensions = product(
        {
            "bell-swap",
            "ghz-chain",
            "star-entangler",
            "inverse-pairs",
            "qft",
            "long-range-layer",
        },
        {"line", "complete"},
        {"0", "1", "2", "3"},
        {"11", "29"},
    )
    assert len(rows) == 96
    assert {
        (row["circuit"], row["topology"], row["optimization_level"], row["seed"])
        for row in rows
    } == set(dimensions)
    assert all(float(row["compile_ms"]) > 0 for row in rows)
    assert (tmp_path / "benchmark.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n")


def test_nonpositive_repeats_are_rejected_before_writing(tmp_path):
    output = tmp_path / "unfinished"
    with pytest.raises(SystemExit) as caught:
        main(["--output", str(output), "--repeats", "0"])
    assert caught.value.code == 2
    assert not output.exists()
