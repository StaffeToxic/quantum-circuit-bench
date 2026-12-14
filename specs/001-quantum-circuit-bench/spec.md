# Feature specification

## User story

A reviewer can reproduce a comparison of Qiskit compilation settings and see how connectivity and optimization level change circuit depth, two-qubit gate count and local compile time.

## Requirements

- Compile deterministic unitary circuits containing 3–5 logical qubits on fully connected and linear synthetic topologies with the same native gate basis.
- Cover Qiskit optimization levels 0–3 with fixed transpiler seeds. Record the case, setting, seed, compiled metrics and time for each sample.
- Account for placement, routing and global phase when checking operator equivalence. Fail on inequivalence.
- Write CSV and a legible plot with one CLI command. Provide English documentation and a measured sample.

## Acceptance

The offline command emits all 96 rows for six circuits, two topologies, four levels and two seeds. Tests exercise topology restrictions, equivalence including a nontrivial routed layout, a negative control and the CLI artifacts.
