# Quantum Circuit Bench

[![CI](https://github.com/StaffeToxic/quantum-circuit-bench/actions/workflows/ci.yml/badge.svg)](https://github.com/StaffeToxic/quantum-circuit-bench/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Which Qiskit optimization level should you use, and does it keep your circuit correct?**

Compare Qiskit's four optimization levels on two synthetic device topologies. The CLI writes a CSV and a chart after checking that each reported configuration preserves its input's logical operation.

![Benchmark medians by optimization level for linear and fully connected devices. On the line, two-qubit counts fall from 13.5 to 5. Compilation time rises on both topologies.](examples/sample-run/benchmark.png)

## Run locally

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) with Python 3.12–3.14. The project uses a locked dependency set and runs offline after installation.

```bash
uv sync --locked
uv run --locked quantum-circuit-bench --output results --repeats 5
```

Open `results/benchmark.png` or use `results/benchmark.csv` to inspect individual circuits. Run `uv run --locked pytest` to verify the installed command and the equivalence check.

## Experiment

The corpus contains six circuits with three to five qubits. It covers Bell-state routing, a GHZ chain, a star entangler, inverse gate pairs, a quantum Fourier transform and a long-range layer. Each circuit runs on a bidirectional line and a bidirectional complete graph. Both targets offer the same gates (`rz`, `sx`, `x`, `cx`) and use exactly as many physical qubits as their input. Optimization levels 0–3 and seeds 11 and 29 yield 96 cases.

Each case gets one untimed compile for structural metrics and validation, followed by five timed compilations. Depth is the longest sequence of dependent gates. The two-qubit count includes every two-qubit gate in the compiled basis. Time is the median of the warm compilation calls, including pass-manager setup. Each plotted point is the median across the six circuits and two seeds for that topology and level.

The semantic check compares complete operators with [Qiskit's layout-aware conversion](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.quantum_info.Operator). It restores logical input and output qubit order and accepts a global phase difference. The tests exercise a case with both a nontrivial initial placement and a routing permutation, then add an unintended gate to confirm rejection.

## Sample result

In the [committed run](examples/sample-run/benchmark.csv), the median line-topology circuit depth fell from **16 to 11** and its median two-qubit gate count fell from **13.5 to 5** between levels 0 and 2. Median compile time rose from **2.38 ms to 5.04 ms**. For the star entangler on the line at seed 11, level 2 used fewer two-qubit gates than level 1 (6 vs. 10), with greater depth (25 vs. 22). The best setting can depend on which metric matters.

The sample used Qiskit 2.6.3 and Python 3.13.5 on Windows 11 with an AMD Ryzen 7 8845HS. Timing varies with the machine and background load. These small, unitary workloads use idealized connectivity. Results describe the compiler's output and CPU runtime for this corpus. The full-operator check grows exponentially with qubit count, which motivates the five-qubit limit.

## Support and contributing

This is a small research project with one maintainer. Questions and bug reports are welcome as [issues](https://github.com/StaffeToxic/quantum-circuit-bench/issues), answered on a best-effort basis. To add a circuit or topology, see [CONTRIBUTING.md](CONTRIBUTING.md).

## License and citation

Released under the [MIT License](LICENSE). To cite this project, use [CITATION.cff](CITATION.cff).
