<!-- Copyright © 2026 Thompson Axiomata LLC — Brent Alexander Thompson. MIT License. -->
<p align="center"><img src=".github/brand-mark.svg" width="72" alt="Thompson Axiomata"></p>

# Ontology + SHACL + MCP Starter

<p align="center"><b>by <a href="https://thompsonaxiomata.com/about?utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter">Brent Alexander Thompson</a> · <a href="https://thompsonaxiomata.com/?utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter">Thompson Axiomata LLC</a></b><br><a href="https://thompsonaxiomata.com/services?utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter">Services</a> · <a href="https://thompsonaxiomata.com/offerings/?utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter">Offerings</a> · <a href="https://learn.thompsonaxiomata.com/?utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter">Learn</a> · <a href="https://demo.thompsonaxiomata.com/?utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter">Demos</a> · <a href="https://thompsonaxiomata.com/atlas/?utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter">Ontology Atlas</a> · <a href="https://thompsonaxiomata.com/contact?service=Ontology+Development&utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter">Book a call</a></p>

**Let AI agents read your operational knowledge graph freely, and stop every unsafe write before it lands.**

<p align="center"><img src="docs/demo-output.png" width="860" alt="Demo: one approved AI action is accepted, one unapproved action is quarantined with readable SHACL violations"></p>

## Why it matters

AI agents are useful only when they can act on real operational data, and dangerous when nothing checks what they write. This starter puts a deterministic, standards-based gate between the agent and the graph: every proposed change is validated against closed-world W3C SHACL shapes, and anything without a named human approver, a valid risk score or cited evidence is rejected with a message a person can read.

It is built entirely on open standards (**BFO 2020 / ISO/IEC 21838-2**, **OWL 2**, **W3C SHACL**, **SPARQL 1.1**, **Model Context Protocol**), so the ontology and rules are plain-text Turtle files in Git that work with Oxigraph, GraphDB, Stardog, Apache Jena, Amazon Neptune or local `rdflib`. No platform licence fees, no lock-in.

## What's in the ontology

<p align="center"><img src="docs/ontology-map.svg" width="860" alt="Ontology architecture: BFO continuants and occurrents at the top, with operational assets, inspection processes and governed action requests built on them"></p>

[Explore it in WebVOWL](https://webvowl.thompsonaxiomata.com/#axiomata-starter) · [Atlas record](https://thompsonaxiomata.com/atlas/record/starter/?utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter).

## How it works

<p align="center"><img src="docs/how-it-works.png" width="860" alt="AI agent to MCP tool to SHACL gate, then accepted into the graph or quarantined"></p>

1. **Ontology** (`ontology/core.ttl`) separates physical assets (BFO continuants) from inspections and governed actions (BFO occurrents).
2. **Read tools** run fixed SPARQL queries, so an agent can answer questions without write access.
3. **Write tools** accept typed input (Pydantic), build RDF, and send it through the **SHACL gate** (`shapes/action_gate.ttl`) before anything changes.

Component, sequence and class diagrams: **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)**.

> **Thompson Axiomata LLC** builds this kind of system for clients. Want a production ontology, SHACL guardrails for your AI agents, or a knowledge graph proof of concept? [Talk to Brent Alexander Thompson](https://thompsonaxiomata.com/contact?service=Ontology+Development&utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter).

## Ontology documentation

<p align="center"><a href="https://thompson-axiomata.github.io/ontology-shacl-starter/"><img src="https://raw.githubusercontent.com/thompson-axiomata/ontology-shacl-starter/axiomata-docs/webvowl.png" width="860" alt="WebVOWL graph of Axiomata Open Operational Ontology Starter, vocabulary"></a></p>

| | |
|---|---|
| **Documentation** | [Term reference with embedded WebVOWL](https://thompson-axiomata.github.io/ontology-shacl-starter/) · 3 classes, 5 properties |
| **Persistent IRI** | <https://thompsonaxiomata.com/ns/starter> (Thompson Axiomata namespace) |
| **Atlas record** | <https://thompsonaxiomata.com/atlas/record/starter/> |
| **License** | [MIT](https://github.com/thompson-axiomata/ontology-shacl-starter/blob/HEAD/LICENSE) |

## Quickstart (60 seconds)

```bash
uv sync
uv run python -m src.demo     # the run shown above
uv run pytest                 # regression tests
```

## Use it from Rust or Go

Both check action requests with [Oxigraph](https://github.com/oxigraph/oxigraph) and the same two queries. Run them from the repository root.

```bash
# Rust: the store is embedded, nothing else to run
cargo run --manifest-path rust/Cargo.toml -- examples/*.ttl

# Go: standard library only, talks to an Oxigraph server
docker run --rm -d -p 7878:7878 ghcr.io/oxigraph/oxigraph serve --bind 0.0.0.0:7878
go run ./go/main.go examples/*.ttl
```

`queries/proposal.rq` rejects a request that tries to register its own asset. `queries/gate.rq` restates the SHACL shapes in SPARQL. If you change one, change the other; the tests compare them.

## What's inside

| Path | Purpose |
|---|---|
| `ontology/core.ttl` | BFO-aligned operational ontology with one sample asset |
| `shapes/action_gate.ttl` | Closed-world SHACL shapes: target asset, risk 0–1, named approver, evidence URI |
| `src/gate.py` | SHACL validation gate and SPARQL query runner returning typed results |
| `src/mcp_server.py` | MCP tool handlers: read-only `tool_list_assets`, gated `tool_propose_action` |
| `src/demo.py` | The demo shown at the top of this page |
| `tests/test_gate.py` | Proves valid writes pass and unsafe writes are quarantined |
| `queries/`, `examples/` | Shared SPARQL queries and sample requests |
| `rust/`, `go/` | Ports of the gate on Oxigraph |
| `docs/ARCHITECTURE.md` | Mermaid diagrams of the read path, write path and ontology |

To serve the tools to an agent, register the two functions in `src/mcp_server.py` with any MCP runtime (for example `FastMCP` from the official `mcp` package).

## Scope and next steps

This is the smallest complete version of the pattern. Client engagements extend it with a domain ontology built from your schemas, many more shapes, provenance on every write, and deployment against your graph store.

Further reading: [starter kit guide](https://thompsonaxiomata.com/starter-kit?utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter) · [open vs. proprietary calculator](https://thompsonaxiomata.com/compare/?utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter) · [docs](https://thompsonaxiomata.com/docs/?utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter)

## Work with Thompson Axiomata

Want a production ontology, SHACL guardrails for your AI agents, or a knowledge graph proof of concept?

- [Ontology Development service](https://thompsonaxiomata.com/services/ontology-development?utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter)
- [Knowledge Graph Consulting](https://thompsonaxiomata.com/services/knowledge-graph-consulting?utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter)
- [Ontology platform](https://thompsonaxiomata.com/platforms/ontology/?utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter)
- [Starter kit guide](https://thompsonaxiomata.com/starter-kit?utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter)
- [From schema to ontology (guide)](https://thompsonaxiomata.com/resources/schema-to-ontology?utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter)
- [Open vs. proprietary cost calculator](https://thompsonaxiomata.com/compare/?utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter)
- [Learn hub (free lessons)](https://learn.thompsonaxiomata.com/?utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter)
- **[Start a conversation with Brent →](https://thompsonaxiomata.com/contact?service=Ontology+Development&utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter)**

---

Created and maintained by **Brent Alexander Thompson**, expert ontologist and founder of **[Thompson Axiomata LLC](https://thompsonaxiomata.com/?utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter)**: data governance, ontology and AI consulting. [Contact](https://thompsonaxiomata.com/contact?service=Ontology+Development&utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter) · [About](https://thompsonaxiomata.com/about?utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter) · [Newsroom](https://thompsonaxiomata.com/newsroom/?utm_source=github&utm_medium=readme&utm_campaign=ontology-shacl-starter)

MIT licensed. © 2026 Thompson Axiomata LLC — Brent Alexander Thompson.
<!-- Thompson Axiomata LLC — Brent Alexander Thompson, Ontology Engineer · TA-PROV-9d1447fe76 · 75a376381dda -->
