# Copyright © 2026 Thompson Axiomata LLC — Brent Alexander Thompson. MIT License.
"""Deterministic SHACL validation gate and SPARQL query helper."""
from __future__ import annotations

from pathlib import Path
from pydantic import BaseModel, Field
from pyshacl import validate
from rdflib import RDF, Graph, Namespace

AX = Namespace("https://w3id.org/thompson-axiomata/starter#")

KIT_ROOT = Path(__file__).resolve().parent.parent
ONTOLOGY_PATH = KIT_ROOT / "ontology" / "core.ttl"
SHAPES_PATH = KIT_ROOT / "shapes" / "action_gate.ttl"


class GateResult(BaseModel):
    conforms: bool
    violations: list[str] = Field(default_factory=list)


def validate_candidate_turtle(candidate_ttl: str) -> GateResult:
    """Validate candidate RDF Turtle against core.ttl + action_gate.ttl before any write."""
    candidate = Graph().parse(data=candidate_ttl, format="turtle")
    # A proposal may only describe ActionRequests. It cannot register its own asset or edit the ontology.
    requests = set(candidate.subjects(RDF.type, AX.ActionRequest))
    registered = Graph().parse(ONTOLOGY_PATH, format="turtle")
    if (not requests or set(candidate.subjects()) != requests
            or set(candidate.objects(None, RDF.type)) != {AX.ActionRequest}
            or requests & set(registered.subjects())):
        return GateResult(conforms=False, violations=["A proposal may only contain new ActionRequests."])
    data_graph = registered + candidate

    shapes_graph = Graph()
    shapes_graph.parse(SHAPES_PATH, format="turtle")

    conforms, results_graph, _ = validate(
        data_graph,
        shacl_graph=shapes_graph,
        inference="none",  # RDFS would type any target as an OperationalAsset through rdfs:range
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
    PREFIX ax:   <https://w3id.org/thompson-axiomata/starter#>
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
