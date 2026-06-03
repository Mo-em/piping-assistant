# Engineering AI Copilot - Project Brain

## Vision

Create an Engineering AI Copilot capable of performing engineering reasoning across multiple engineering standards.

The system should:

- Understand engineering concepts
- Understand dependencies between concepts
- Determine required information
- Execute engineering workflows
- Perform calculations
- Validate engineering requirements
- Generate engineering reports

The long-term goal is to support:

- ASME B31.3
- ASME Section VIII
- API 570
- API 510
- NACE MR0175

through a common reasoning architecture.

---

## Core Design Philosophy

Separate knowledge from logic.

Knowledge belongs in JSON.

Logic belongs in Python.

Avoid hardcoded engineering rules inside application code.

---

## System Principles

### Ontology

Defines what engineering concepts exist.

Example:

- Pressure
- Temperature
- Material
- Allowable Stress
- Required Thickness

---

### Dependencies

Defines what concepts require.

Example:

Required Thickness

requires:

- Pressure
- Diameter
- Allowable Stress

---

### Workflows

Defines engineering processes.

Example:

Collect Inputs
→ Property Lookup
→ Calculation
→ Validation
→ Report

---

### Standards

Defines engineering rules.

Example:

ASME B31.3

Contains:

- Required inputs
- Validation rules
- Formula references
- Assumptions
- Limitations

---

## Long-Term Goal

Create a machine-readable engineering knowledge graph capable of supporting engineering reasoning across multiple standards.