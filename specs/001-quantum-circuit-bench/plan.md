# Implementation plan

1. Define the corpus and generate bidirectional linear and complete coupling maps sized to each input. Use Qiskit native RZ, SX, X and CX.
2. Transpile with constant inputs and fixed seeds, gather metrics, and compare logical operators with layout correction. Compute per-sample median time over repeated compilations.
3. Export CSV and plot per-topology medians for each optimization level. Document the sample run and its experimental scope.
4. Run tests and style checks on supported Python versions through CI. Verify report contents and inspect the plot locally.
