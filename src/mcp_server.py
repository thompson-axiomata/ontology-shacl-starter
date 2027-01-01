# Copyright © 2026 Thompson Axiomata LLC — Brent Alexander Thompson. MIT License.
"""Governed MCP tool handler template: read-only SPARQL + SHACL-gated action proposal.

Wire these typed functions into FastMCP (`from mcp.server.fastmcp import FastMCP`)
or any Model Context Protocol server runtime.
"""
from __future__ import annotations

from decimal import Decimal
from pydantic import BaseModel, Field
from rdflib import Graph, Literal, Namespace, RDF, XSD
from src.gate import GateResult, list_registered_assets, validate_candidate_turtle

AX = Namespace("https://w3id.org/thompson-axiomata/starter#")


class ProposeActionInput(BaseModel):
    request_id: str = Field(pattern=r"^[A-Za-z0-9_-]{3,40}$")
    asset_local_name: str = Field(pattern=r"^[A-Za-z0-9_-]{2,60}$")
    risk_score: float = Field(ge=0.0, le=1.0)
    approved_by: str = Field(min_length=3, max_length=80, pattern=r"^[^\x00-\x1f\x7f]+$")
    evidence_uri: str = Field(max_length=512, pattern=r"^https?://[^\s\"<>\\^`{}|\x00-\x1f\x7f]+$")


def tool_list_assets() -> list[dict[str, str]]:
    """Read-only MCP tool: enumerate registered BFO-aligned OperationalAssets."""
    return list_registered_assets()


def tool_propose_action(req: ProposeActionInput) -> GateResult:
    """SHACL-gated MCP tool: validate an AI-proposed ActionRequest before state mutation.

    Builds RDF triples programmatically via RDFLib rather than raw string interpolation
    so untrusted quotes or punctuation in tool arguments can never inject RDF triples.
    """
    g = Graph()
    g.bind("ax", AX)
    g.bind("xsd", XSD)
    subj = AX[req.request_id]
    g.add((subj, RDF.type, AX.ActionRequest))
    g.add((subj, AX.targetsAsset, AX[req.asset_local_name]))
    g.add((subj, AX.riskScore, Literal(Decimal(str(req.risk_score)), datatype=XSD.decimal)))
    g.add((subj, AX.approvedBy, Literal(req.approved_by, datatype=XSD.string)))
    g.add((subj, AX.evidenceUri, Literal(req.evidence_uri, datatype=XSD.anyURI)))
    return validate_candidate_turtle(g.serialize(format="turtle"))

__ta_build__ = "e9cd9e97990e"  # Thompson Axiomata LLC — Brent Alexander Thompson, Ontology Engineer · TA-PROV-eb8b10bdf3
