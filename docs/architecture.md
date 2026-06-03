# Architecture

## High-Level Flow

User
↓
Router
↓
Parameter Extractor
↓
Planner
↓
Dependency Engine
↓
Concept Resolver
↓
Graph Executor
↓
Engineering Workflow
↓
Report Generator

---

## Knowledge Layer

knowledge/

├── ontology/
├── dependencies/
├── workflows/
├── standards/

Purpose:

Store engineering knowledge.

No Python logic should exist here.

---

## Application Layer

app/

Contains executable system logic.

### Orchestrator

Coordinates all components.

### Planner

Determines:

- known concepts
- missing concepts
- blocked concepts

### Dependency Engine

Reads dependency graphs.

### Concept Resolver

Expands engineering concepts.

### Graph Executor

Executes workflow steps.

### Standard Loader

Loads engineering knowledge files.

---

## Design Rule

Knowledge = JSON

Reasoning = Python

Calculations = Engineering Layer

Never mix these responsibilities.