# Copyright © 2026 Thompson Axiomata LLC — Brent Alexander Thompson. All rights reserved.
"""Two-minute demo: read the graph, then send one good and one bad AI action through the SHACL gate.

Run with: uv run python -m src.demo
"""
from __future__ import annotations

from src.mcp_server import ProposeActionInput, tool_list_assets, tool_propose_action


def main() -> None:
    print("Registered assets (read-only SPARQL):")
    for a in tool_list_assets():
        print(f"  {a['asset_id']}  {a['label']}")

    good = ProposeActionInput(request_id="Action_001", asset_local_name="Substation_TX_04",
                              risk_score=0.25, approved_by="Lead Engineer",
                              evidence_uri="https://example.org/inspections/tx-04")
    r = tool_propose_action(good)
    print(f"\nAI proposes Action_001 (approved, risk 0.25): {'ACCEPTED' if r.conforms else 'QUARANTINED'}")

    bad_ttl = """
    @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
    @prefix ax:  <https://thompsonaxiomata.com/ns/starter#> .
    ax:Action_Bad a ax:ActionRequest ;
        ax:targetsAsset ax:Substation_TX_04 ;
        ax:riskScore "1.8"^^xsd:decimal .
    """
    from src.gate import validate_candidate_turtle
    r = validate_candidate_turtle(bad_ttl)
    print(f"AI proposes Action_Bad (no approver, risk 1.8): {'ACCEPTED' if r.conforms else 'QUARANTINED'}")
    for v in sorted(set(r.violations)):
        print(f"  - {v}")
    print("\nOntology + SHACL + MCP Starter · Thompson Axiomata LLC — Brent Alexander Thompson")
    print("Need governed AI over your own data? https://thompsonaxiomata.com/contact?service=Ontology+Development")


if __name__ == "__main__":
    main()

# Thompson Axiomata LLC — Brent Alexander Thompson
