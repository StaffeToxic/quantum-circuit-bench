"""Define the benchmark inputs, semantic check, and measurements."""

from dataclasses import dataclass
from statistics import median
from time import perf_counter_ns

from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import QFTGate
from qiskit.quantum_info import Operator
from qiskit.transpiler import CouplingMap

BASIS_GATES = ("rz", "sx", "x", "cx")
LEVELS = (0, 1, 2, 3)
SEEDS = (11, 29)
TOPOLOGIES = ("line", "complete")


@dataclass(frozen=True)
class Sample:
    circuit: str
    qubits: int
    topology: str
    optimization_level: int
    seed: int
    repeats: int
    input_depth: int
    input_two_qubit_gates: int
    depth: int
    two_qubit_gates: int
    compile_ms: float


def circuit_corpus() -> tuple[QuantumCircuit, ...]:
    bell_swap = QuantumCircuit(3, name="bell-swap")
    bell_swap.h(0)
    bell_swap.cx(0, 1)
    bell_swap.swap(1, 2)

    ghz = QuantumCircuit(5, name="ghz-chain")
    ghz.h(0)
    for q in range(4):
        ghz.cx(q, q + 1)

    star = QuantumCircuit(5, name="star-entangler")
    star.h(0)
    for q in (4, 2, 1, 3):
        star.cz(0, q)
    star.sx(0)

    cancellation = QuantumCircuit(4, name="inverse-pairs")
    cancellation.x(1)
    cancellation.cx(0, 3)
    cancellation.cx(0, 3)
    cancellation.rz(0.3, 2)
    cancellation.rz(-0.3, 2)
    cancellation.h(3)

    qft = QuantumCircuit(4, name="qft")
    # Decompose the library gate so input metrics count the underlying gates.
    qft.append(QFTGate(4), range(4))
    qft = qft.decompose()
    qft.name = "qft"

    layer = QuantumCircuit(5, name="long-range-layer")
    layer.ry(0.31, 0)
    layer.rx(-0.47, 2)
    layer.cx(0, 4)
    layer.cx(1, 3)
    layer.cz(4, 1)
    layer.cx(3, 0)
    layer.rz(0.23, 4)

    return bell_swap, ghz, star, cancellation, qft, layer


def coupling_map(topology: str, qubits: int) -> CouplingMap:
    if topology == "line":
        return CouplingMap.from_line(qubits, bidirectional=True)
    if topology == "complete":
        return CouplingMap.from_full(qubits, bidirectional=True)
    raise ValueError(f"Unknown topology: {topology}")


def two_qubit_count(circuit: QuantumCircuit) -> int:
    """Count instructions acting on exactly two qubits."""
    return sum(len(instruction.qubits) == 2 for instruction in circuit.data)


def is_equivalent(source: QuantumCircuit, compiled: QuantumCircuit) -> bool:
    """Compare full logical operators up to global phase."""
    return Operator(source).equiv(Operator.from_circuit(compiled))


def run_benchmark(repeats: int) -> list[Sample]:
    if repeats < 1:
        raise ValueError("repeats must be positive")

    samples = []
    for source in circuit_corpus():
        input_depth = source.depth()
        input_two_qubit_gates = two_qubit_count(source)
        for topology in TOPOLOGIES:
            coupling = coupling_map(topology, source.num_qubits)
            for level in LEVELS:
                for seed in SEEDS:
                    options = {
                        "basis_gates": list(BASIS_GATES),
                        "coupling_map": coupling,
                        "optimization_level": level,
                        "seed_transpiler": seed,
                    }
                    compiled = transpile(source, **options)
                    if not is_equivalent(source, compiled):
                        raise RuntimeError(
                            f"Inequivalent circuit: {source.name}, {topology}, "
                            f"level {level}, seed {seed}"
                        )

                    times = []
                    for _ in range(repeats):
                        start = perf_counter_ns()
                        transpile(source, **options)
                        times.append((perf_counter_ns() - start) / 1_000_000)

                    samples.append(
                        Sample(
                            circuit=source.name,
                            qubits=source.num_qubits,
                            topology=topology,
                            optimization_level=level,
                            seed=seed,
                            repeats=repeats,
                            input_depth=input_depth,
                            input_two_qubit_gates=input_two_qubit_gates,
                            depth=compiled.depth(),
                            two_qubit_gates=two_qubit_count(compiled),
                            compile_ms=median(times),
                        )
                    )
    return samples
