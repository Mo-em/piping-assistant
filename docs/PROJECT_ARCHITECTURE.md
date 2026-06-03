# AI Engineering Copilot Architecture

---

## 🧠 Purpose

This document describes the architecture, responsibilities, and data flow of the Engineering AI system.

It serves as:
- A system blueprint
- A Copilot guidance file
- A single source of truth for architecture decisions

---

# 🧠 System Overview

The Engineering AI Copilot is a dependency-driven reasoning system that converts natural language engineering queries into validated engineering workflows.

It uses:
- Planner (decision-making)
- Concept Resolver (dependency expansion)
- Graph Executor (workflow execution)

---

## 🏗️ System Layers

The system is composed of five core layers:

1. Interface Layer (user input + orchestration)
2. Intelligence Layer (planner + concept resolver)
3. Knowledge Layer (ontology + dependency definitions)
4. Execution Layer (graph-based workflow engine)
5. Output Layer (reporting + validation)

---

# 🔁 High-Level Architecture Flow

USER INPUT  
   ↓  
Router (intent detection)  
   ↓  
Parameter Extractor (extract known values)  
   ↓  
Planner (decides readiness + missing inputs)  
   ↓  
Concept Resolver (expands dependency graph)  
   ↓  
IF missing inputs:  
    → return targeted engineering question  
ELSE:  
    → Graph Executor runs workflow  
        ↓  
    Engineering Graph (step execution)  
        ↓  
    Calculation Engine  
        ↓  
    Validation Layer  
        ↓  
    Report Generator  

---

# 📁 Project Structure

├───app
│   │   __init__.py
│   │   
│   ├───agents
│   ├───graph
│   │   │   concept_resolver.py
│   │   │   dependency_engine.py
│   │   │   graph_executor.py
│   │   │   planner.py
│   │   │   test_dependency_engine.py
│   │   │   __init__.py
│   │   │   
│   │   └───__pycache__
│   │           concept_resolver.cpython-312.pyc
│   │           dependency_engine.cpython-312.pyc
│   │           graph_executor.cpython-312.pyc
│   │           planner.cpython-312.pyc
│   │           test_dependency_engine.cpython-312.pyc
│   │           __init__.cpython-312.pyc
│   │           
│   ├───knowledge
│   │   │   standard_loader.py
│   │   │   __init__.py
│   │   │   
│   │   └───__pycache__
│   │           standard_loader.cpython-312.pyc
│   │           __init__.cpython-312.pyc
│   │           
│   ├───llm
│   │   │   openai_client.py
│   │   │   __init__.py
│   │   │   
│   │   └───__pycache__
│   │           openai_client.cpython-312.pyc
│   │           __init__.cpython-312.pyc
│   │           
│   ├───orchestrator
│   │   │   engineering_orchestrator.py
│   │   │   __init__.py
│   │   │   
│   │   └───__pycache__
│   │           engineering_orchestrator.cpython-312.pyc
│   │           __init__.cpython-312.pyc
│   │           
│   ├───standards
│   ├───tools
│   ├───ui
│   │       chat_app.py
│   │       __init__.py
│   │       
│   ├───workflows
│   │   │   workflow_registry.py
│   │   │   
│   │   └───__pycache__
│   │           workflow_registry.cpython-312.pyc
│   │           
│   └───__pycache__
│           __init__.cpython-312.pyc
│           
├───docs
│       architecture.md
│       current_task.md
│       decisions.md
│       diagrams.md
│       PROJECT_ARCHITECTURE.md
│       project_brain.md
│       roadmap.md
│       
├───knowledge
│   │   __init__.py
│   │   
│   ├───dependencies
│   │       asme_b31_3_dependencies.json
│   │       
│   ├───ontology
│   │       engineering_concepts.json
│   │       
│   ├───standards
│   │   └───asme
│   │           asme_b31_3_pipe_thickness.json
│   │           
│   ├───workflows
│   │       workflow_graph.json
│   │       
│   └───__pycache__
│           standard_loader.cpython-312.pyc
│           
├───scripts
│       inspect_openai_response.py
│       
├───tests
│   │   test_dependency_engine.py
│   │   test_planner.py
│   │   test_standard_loader.py
│   │   
│   └───__pycache__
│           test_standard_loader.cpython-312.pyc
│           
└───tools
    │   parameter_extractor.py
    │   report_generator.py
    │   router.py
    │   __init__.py
    │   
    └───__pycache__
            parameter_extractor.cpython-312.pyc
            router.cpython-312.pyc
            __init__.cpython-312.pyc
---

# 🧠 Knowledge Layer

The knowledge layer defines engineering knowledge WITHOUT execution logic.

---

## 📌 ontology/

Defines WHAT exists in engineering.

Examples:
- Pressure
- Temperature
- Material
- Allowable Stress
- Required Thickness

👉 Answers: "What concepts exist?"

---

## 📌 dependencies/

Defines WHAT each concept depends on.

Example:

Required Thickness  
→ Pressure  
→ Diameter  
→ Allowable Stress  

Allowable Stress  
→ Material  
→ Temperature  

👉 Answers: "What is required to compute this?"

---

## 📌 workflows/

Defines execution order.

Example:

Validate Inputs  
→ Material Lookup  
→ Calculation  
→ Validation  
→ Reporting  

👉 Answers: "What steps should be executed?"

---

## 📌 standards/standard_loader.py
Loader for engineering standard knowledge files (ASME, API, NACE).

looks inside the standard file (inside knowledge/standards/) and extracts:
- concepts
- rules
- values

related to each engineering topic (e.g. PIPE_THICKNESS).
---

# 🧠 Intelligence Layer

---

## 📌 planner.py

Responsible for:
- determining readiness of execution
- identifying missing inputs
- selecting next engineering question
- deciding execute vs ask-user

❗ Never performs calculations

Outputs:
- missing parameters
- next question
- readiness flag

---

## 📌 concept_resolver.py

Responsible for:
- expanding dependency tree recursively
- classifying concepts:

KNOWN → provided  
DERIVABLE → computable  
MISSING → not available  
BLOCKED → waiting on dependencies  

❗ No assumptions allowed (no default values)

---

# ⚙️ Execution Layer

---

## 📌 graph_executor.py

Responsible for:
- executing workflow steps in order
- running engineering calculations
- storing results
- logging execution

❗ Never asks user questions

---

## 📌 engineering_graph.py

Defines:
- ordered workflow steps
- dependencies per step
- mapping step → function

Example flow:
input_validation → material_lookup → calculation → validation → reporting

---

# 🧰 Tools Layer

Tools are lightweight utilities.

---

## 📌 router.py
- detects intent
- maps user input → task

---

## 📌 parameter_extractor.py
- extracts:
  - pressure
  - diameter
  - temperature
  - material

---

## 📌 report_generator.py
- formats final engineering output
- converts raw results → readable report

---

❗ Tools do NOT contain:
- dependency logic
- workflow logic
- engineering decisions

---

# 🧠 Core Design Principles

---

## 1. Separation of Concerns

Planner → decides WHAT is needed  
Resolver → determines WHAT is required  
Executor → performs HOW it is calculated  
Tools → assist only  

---

## 2. No Default Engineering Values

System must NEVER assume:
- temperature = 20°C
- pressure = default
- material = unknown

All values must be:
- user provided OR
- derived OR
- retrieved from standards

---

## 3. Dependency-Driven Execution

Execution only happens when:

ALL dependencies are resolved

Otherwise:
→ system must ask a question

---

## 4. Single Source of Truth Rule

| Responsibility | Owner |
|------|--------|
| Missing inputs | Planner |
| Dependency logic | Resolver |
| Execution | Executor |
| Workflow order | Graph |
| Knowledge | Ontology |

---

# 🔄 Execution Lifecycle

1. Input Processing  
2. Parameter Extraction  
3. Planning Decision  
4. Dependency Resolution  
5. Execution (Graph Engine)  
6. Validation  
7. Reporting  

---

# 🧠 Concept Model

Each engineering concept is:

- INPUT (user provides)
- DERIVED (calculated)
- LOOKUP (from standards)
- OUTPUT (final result)

---

# 📈 Scalability Design

This system is designed for:

- ASME standards
- API standards
- NACE standards
- Multi-domain engineering expansion
- Multi-agent architecture (future)

---

# ⚠️ System Constraints

- No circular dependency execution
- No hidden assumptions
- No workflow execution without planner approval
- No tool-level decision making

---

# 🚀 Architecture Maturity

Current stage:
✔ Dependency-driven reasoning system  
✔ Planner-based decision control  
✔ Modular execution graph  

Next stage:
→ Multi-standard reasoning engine  
→ Multi-agent decomposition  
→ Standards-aware dependency resolution  

---

# 🔥 Final Insight

This system is no longer a calculator.

It is a:
Dependency-driven engineering reasoning engine.