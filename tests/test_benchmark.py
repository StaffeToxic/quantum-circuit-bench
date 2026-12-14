from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Operator

from quantum_circuit_bench.benchmark import BASIS_GATES, coupling_map, is_equivalent


def test_equivalence_accounts_for_layout_routing_and_global_phase():
    source = QuantumCircuit(3)
    source.h(0)
    source.cx(0, 2)
    source.s(1)
    compiled = transpile(
        source,
        basis_gates=list(BASIS_GATES),
        coupling_map=coupling_map("line", 3),
        initial_layout=[2, 1, 0],
        optimization_level=0,
        seed_transpiler=11,
    )
    compiled.global_phase += 0.31

    assert compiled.layout.initial_index_layout() == [2, 1, 0]
    assert compiled.layout.routing_permutation() != [0, 1, 2]
    assert not Operator(source).equiv(Operator(compiled))
    assert is_equivalent(source, compiled)

    compiled.x(0)
    assert not is_equivalent(source, compiled)


def test_topologies_are_bidirectional_and_have_the_expected_edges():
    assert set(coupling_map("line", 3).get_edges()) == {(0, 1), (1, 0), (1, 2), (2, 1)}
    assert set(coupling_map("complete", 3).get_edges()) == {
        (0, 1),
        (0, 2),
        (1, 0),
        (1, 2),
        (2, 0),
        (2, 1),
    }
