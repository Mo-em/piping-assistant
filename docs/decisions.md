# Architectural Decisions

## Decision 001

Date:

2026

Decision:

Store engineering knowledge in JSON files.

Reason:

Allows future expansion without modifying Python code.

Status:

Accepted

---

## Decision 002

Decision:

Separate ontology, dependencies, workflows, and standards.

Reason:

Allows independent evolution of each layer.

Status:

Accepted

---

## Decision 003

Decision:

Place engineering knowledge files under:

knowledge/

and loaders under:

app/knowledge/

Reason:

Separates data from executable logic.

Status:

Accepted

---

## Decision 004

Decision:

Use dependency-driven planning.

Reason:

Engineering requirements often have nested prerequisites.

Status:

Accepted

---

## Decision 005

Decision:

Build one complete vertical slice before expanding.

Current Slice:

ASME B31.3 Pipe Thickness

Status:

Active