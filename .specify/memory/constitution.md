# Quantum Circuit Bench Constitution

## Reproducible experiments

Use explicit circuits, synthetic targets, a locked Python environment and named seeds. Publish the sample data and the command that generated it. Keep machine-dependent timing separate from circuit structure.

## Semantic verification

Validate complete unitary operations up to global phase in logical qubit order. Test initial placement and routing permutations and include an inequivalent control. Fail the command before writing reports if a case fails.

## Bounded scope

Keep the corpus small, offline and easy to inspect. Report compilation measurements without attributing physical performance or hardware advantage. Run tests and inspect generated artifacts before merging changes.
