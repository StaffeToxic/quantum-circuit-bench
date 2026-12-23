# Contributing

Useful contributions include new circuits, new topologies and results from other machines or Qiskit versions.

## Setup

```bash
uv sync --locked
uv run --locked ruff check
uv run --locked ruff format --check
uv run --locked pytest
```

## Adding a circuit or topology

- Keep circuits unitary and at five qubits or fewer. The equivalence check compares full operators and grows exponentially with qubit count.
- Every reported configuration must pass the equivalence check.
- When sharing timings, state the CPU, operating system, Python and Qiskit versions.

Use [Conventional Commits](https://www.conventionalcommits.org/) in English, with one logical change per pull request.
