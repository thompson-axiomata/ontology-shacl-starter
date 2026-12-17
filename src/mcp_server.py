# Copyright © 2026 Thompson Axiomata LLC — Brent Alexander Thompson. All rights reserved.
"""Governed MCP tool handler template: read-only SPARQL + SHACL-gated action proposal.

Wire these typed functions into FastMCP (`from mcp.server.fastmcp import FastMCP`)
or any Model Context Protocol server runtime.
"""
from __future__ import annotations

from pydantic import BaseModel, Field
from src.gate import GateResult, list_registered_assets, validate_candidate_turtle


class ProposeActionInput(BaseModel):
    request_id: str = Field(pattern=r"^[A-Za-z0-9_-]{3,40}$")
    asset_local_name: str = Field(pattern=r"^[A-Za-z0-9_-]{2,60}$")
    risk_score: float = Field(ge=0.0, le=1.0)
    approved_by: str = Field(min_length=3, max_length=80)
    evidence_uri: str = Field(pattern=r"^https?://.+")


def tool_list_assets() -> list[dict[str, str]]:
    """Read-only MCP tool: enumerate registered BFO-aligned OperationalAssets."""
    return list_registered_assets()


def tool_propose_action(req: ProposeActionInput) -> GateResult:
    """SHACL-gated MCP tool: validate an AI-proposed ActionRequest before state mutation."""
    ttl = f"""
    @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
    @prefix ax:  <https://thompsonaxiomata.com/ns/starter#> .

    ax:{req.request_id} a ax:ActionRequest ;
        ax:targetsAsset ax:{req.asset_local_name} ;
        ax:riskScore "{req.risk_score}"^^xsd:decimal ;
        ax:approvedBy "{req.approved_by}"^^xsd:string ;
        ax:evidenceUri "{req.evidence_uri}"^^xsd:anyURI .
    """
    return validate_candidate_turtle(ttl)

__ta_build__ = "e9cd9e97990e"  # Thompson Axiomata LLC — Brent Alexander Thompson, Ontology Engineer · TA-PROV-eb8b10bdf3
