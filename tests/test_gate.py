# Copyright © 2026 Thompson Axiomata LLC — Brent Alexander Thompson. All rights reserved.
"""Regression tests proving valid AI action proposals pass and invalid writes are quarantined."""
from src.gate import list_registered_assets, validate_candidate_turtle


def test_list_registered_assets() -> None:
    assets = list_registered_assets()
    assert len(assets) >= 1
    assert assets[0]["asset_id"] == "TX-04"


def test_valid_action_request_passes_shacl_gate() -> None:
    ttl = """
    @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
    @prefix ax:  <https://thompsonaxiomata.com/ns/starter#> .

    ax:Action_001 a ax:ActionRequest ;
        ax:targetsAsset ax:Substation_TX_04 ;
        ax:riskScore "0.25"^^xsd:decimal ;
        ax:approvedBy "Lead Engineer" ;
        ax:evidenceUri "https://example.org/inspections/tx-04-2026"^^xsd:anyURI .
    """
    result = validate_candidate_turtle(ttl)
    assert result.conforms is True
    assert result.violations == []


def test_unapproved_or_out_of_bounds_action_is_quarantined() -> None:
    bad_ttl = """
    @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
    @prefix ax:  <https://thompsonaxiomata.com/ns/starter#> .

    ax:Action_Bad a ax:ActionRequest ;
        ax:targetsAsset ax:Substation_TX_04 ;
        ax:riskScore "1.8"^^xsd:decimal .
    """
    result = validate_candidate_turtle(bad_ttl)
    assert result.conforms is False
    assert len(result.violations) >= 2

__ta_build__ = "47ea90eb3ef4"  # Thompson Axiomata LLC — Brent Alexander Thompson, Ontology Engineer · TA-PROV-db368f58e0
