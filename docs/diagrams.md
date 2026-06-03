
# Diagram 1 — System Execution Flow

```mermaid

flowchart TD

    User[User Query]

    User --> Router[router.py]

    Router --> Extractor[parameter_extractor.py]

    Extractor --> Planner[planner.py]

    Planner --> StandardLoader[standard_loader.py]

    StandardLoader --> Standards[knowledge/standards]

    Planner --> DependencyEngine[dependency_engine.py]

    DependencyEngine --> Dependencies[knowledge/dependencies]

    Planner --> ConceptResolver[concept_resolver.py]

    ConceptResolver --> Ontology[knowledge/ontology]

    Planner --> GraphExecutor[graph_executor.py]

    GraphExecutor --> WorkflowGraph[workflow_graph.json]

    WorkflowGraph --> EngineeringGraph[engineering_graph.py]

    EngineeringGraph --> Calculation[Engineering Calculation]

    Calculation --> ReportGenerator[report_generator.py]

    ReportGenerator --> Report[Engineering Report]
```

# Diagram 2 — File Relationships

```mermaid
flowchart LR

    subgraph Knowledge Layer

        Ontology[engineering_concepts.json]

        Dependencies[asme_b31_3_dependencies.json]

        Workflows[workflow_graph.json]

        Standards[asme_b31_3_pipe_thickness.json]

    end

    subgraph Application Layer

        Loader[standard_loader.py]

        Planner[planner.py]

        DependencyEngine[dependency_engine.py]

        Resolver[concept_resolver.py]

        Executor[graph_executor.py]

    end

    Standards --> Loader

    Loader --> Planner

    Dependencies --> DependencyEngine

    Ontology --> Resolver

    Planner --> DependencyEngine

    Planner --> Resolver

    Planner --> Executor

    Workflows --> Executor
```

# Diagram 3 — Engineering Knowledge Flow
```mermaid
flowchart TD

    Goal[Pipe Thickness]

    Goal --> Pressure

    Goal --> Diameter

    Goal --> AllowableStress

    AllowableStress --> Material

    AllowableStress --> Temperature

    Material --> MaterialDatabase

    Temperature --> MaterialDatabase

    MaterialDatabase --> AllowableStress

    Pressure --> ThicknessCalculation

    Diameter --> ThicknessCalculation

    AllowableStress --> ThicknessCalculation

    ThicknessCalculation --> Validation

    Validation --> EngineeringReport
```

# Diagram 4 — Future Multi-Standard Architecture

```mermaid
flowchart TD

    User[User Query]

    User --> Planner

    Planner --> StandardLoader

    StandardLoader --> ASMEB313[ASME B31.3]

    StandardLoader --> ASMEVIII[ASME VIII]

    StandardLoader --> API570[API 570]

    StandardLoader --> API510[API 510]

    StandardLoader --> NACE[NACE MR0175]

    ASMEB313 --> KnowledgeGraph

    ASMEVIII --> KnowledgeGraph

    API570 --> KnowledgeGraph

    API510 --> KnowledgeGraph

    NACE --> KnowledgeGraph

    KnowledgeGraph --> Executor

    Executor --> Report
```