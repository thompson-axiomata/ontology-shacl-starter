# Copyright © 2026 Thompson Axiomata LLC — Brent Alexander Thompson. All rights reserved.
"""Deterministic SHACL validation gate and SPARQL query helper."""
from __future__ import annotations

from pathlib import Path
from pydantic import BaseModel, Field
from pyshacl import validate
from rdflib import Graph

KIT_ROOT = Path(__file__).resolve().parent.parent
ONTOLOGY_PATH = KIT_ROOT / "ontology" / "core.ttl"
SHAPES_PATH = KIT_ROOT / "shapes" / "action_gate.ttl"


class GateResult(BaseModel):
    conforms: bool
    violations: list[str] = Field(default_factory=list)


def validate_candidate_turtle(candidate_ttl: str) -> GateResult:
    """Validate candidate RDF Turtle against core.ttl + action_gate.ttl before any write."""
    data_graph = Graph()
    data_graph.parse(ONTOLOGY_PATH, format="turtle")
    data_graph.parse(data=candidate_ttl, format="turtle")

    shapes_graph = Graph()
    shapes_graph.parse(SHAPES_PATH, format="turtle")

    conforms, results_graph, _ = validate(
        data_graph,
        shacl_graph=shapes_graph,
        inference="none",  # RDFS range inference would register any target as an asset
        abort_on_first=False,
    )
    violations: list[str] = []
    if not conforms:
        for _, _, msg in results_graph.triples((None, None, None)):
            if isinstance(msg, str) or hasattr(msg, "value"):
                pass
        q = """
        PREFIX sh: <http://www.w3.org/ns/shacl#>
        SELECT ?msg WHERE { ?r sh:resultMessage ?msg . }
        """
        violations = [str(row.msg) for row in results_graph.query(q)]
    return GateResult(conforms=bool(conforms), violations=violations)


def list_registered_assets() -> list[dict[str, str]]:
    """Deterministic SPARQL 1.1 query returning registered operational assets."""
    g = Graph()
    g.parse(ONTOLOGY_PATH, format="turtle")
    q = """
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    PREFIX ax:   <https://thompsonaxiomata.com/ns/starter#>
    SELECT ?asset ?id ?label WHERE {
      ?asset a ax:OperationalAsset ;
             ax:assetId ?id ;
             rdfs:label ?label .
    } ORDER BY ?id
    """
    return [
        {"iri": str(r.asset), "asset_id": str(r.id), "label": str(r.label)}
        for r in g.query(q)
    ]

__ta_build__ = "bcf978e0fd9a"  # Thompson Axiomata LLC — Brent Alexander Thompson, Ontology Engineer · TA-PROV-9d8a2f8a27
