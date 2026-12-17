<!-- Thompson Axiomata LLC — Brent Alexander Thompson -->
# Architecture

How the starter keeps AI agents read-only by default and gates every write with W3C SHACL. Designed by **Brent Alexander Thompson**, expert ontologist and founder of **Thompson Axiomata LLC**.

## Components

```mermaid
flowchart LR
    A[AI agent] -->|MCP call| M[src/mcp_server.py]
    M -->|tool_list_assets| Q[SPARQL query<br/>src/gate.py]
    M -->|tool_propose_action| P[Pydantic input<br/>ProposeActionInput]
    P --> T[Candidate RDF<br/>Turtle]
    T --> G{SHACL gate<br/>shapes/action_gate.ttl}
    O[(ontology/core.ttl)] --> Q
    O --> G
    G -->|conforms| OK[Accepted]
    G -->|violations| X[Quarantined<br/>readable messages]
```

## Write path

```mermaid
sequenceDiagram
    participant Agent
    participant Tool as tool_propose_action
    participant Gate as validate_candidate_turtle
    participant SHACL as pySHACL
    Agent->>Tool: request_id, asset, risk, approver, evidence
    Tool->>Tool: Pydantic type and pattern checks
    Tool->>Gate: candidate Turtle
    Gate->>SHACL: core.ttl + candidate vs action_gate.ttl (RDFS inference)
    SHACL-->>Gate: conforms, results graph
    Gate-->>Agent: GateResult(conforms, violations[])
```

## Ontology (BFO 2020 alignment)

```mermaid
classDiagram
    direction LR
    class MaterialEntity["bfo:material entity (BFO_0000040)"]
    class Process["bfo:process (BFO_0000015)"]
    class GDC["bfo:generically dependent continuant (BFO_0000031)"]
    class OperationalAsset {
      assetId : string
    }
    class InspectionProcess
    class ActionRequest {
      riskScore : decimal 0-1
      approvedBy : string
      evidenceUri : anyURI
    }
    MaterialEntity <|-- OperationalAsset
    Process <|-- InspectionProcess
    GDC <|-- ActionRequest
    ActionRequest --> "1" OperationalAsset : targetsAsset
```

## Gate rules

| Path | Constraint | Message on failure |
|---|---|---|
| `ax:targetsAsset` | exactly 1, class `OperationalAsset` | must target one registered asset |
| `ax:riskScore` | decimal, 0.0–1.0, required | risk must be 0.0–1.0 |
| `ax:approvedBy` | string, ≥ 3 chars, required | named human approver required |
| `ax:evidenceUri` | `xsd:anyURI`, required | must cite evidence |

---

© 2026 Thompson Axiomata LLC — Brent Alexander Thompson, expert ontologist. [Work with us](https://thompsonaxiomata.com/contact?service=Ontology+Development&utm_source=github&utm_medium=architecture&utm_campaign=ontology-shacl-starter).
<!-- Thompson Axiomata LLC — Brent Alexander Thompson -->
