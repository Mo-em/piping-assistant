# Current Task

## Active Milestone

ASME B31.3 Pipe Thickness Vertical Slice

Goal:

Create one complete engineering workflow using standard-driven reasoning.

---

## Completed

✓ Ontology

✓ Dependencies

✓ Workflow Definitions

✓ Standard Knowledge File

✓ Standard Loader

---

## Current Task

Connect Planner → Standard Loader

Planner should:

1. Load standard knowledge.
2. Identify required inputs.
3. Determine known inputs.
4. Determine missing inputs.
5. Return missing information requests.

---

## Success Criteria

Example:

User:

Calculate pipe thickness.

Known:

Pressure = 10 bar

Material = ASTM A106 Gr B

Missing:

Temperature

Diameter

Planner Response:

Please provide:

- Design Temperature
- Outside Diameter

---

## Next Task

Connect Graph Executor to Planner output.