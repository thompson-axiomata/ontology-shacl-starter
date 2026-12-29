# Copyright © 2026 Thompson Axiomata LLC — Brent Alexander Thompson. MIT License.
"""Regression tests proving valid AI action proposals pass and invalid writes are quarantined."""
from src.gate import list_registered_assets, validate_candidate_turtle


def test_list_registered_assets() -> None:
    assets = list_registered_assets()
    assert len(assets) >= 1
    assert assets[0]["asset_id"] == "TX-04"


def test_valid_action_request_passes_shacl_gate() -> None:
    ttl = """
    @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
    @prefix ax:  <https://w3id.org/thompson-axiomata/starter#> .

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
    @prefix ax:  <https://w3id.org/thompson-axiomata/starter#> .

    ax:Action_Bad a ax:ActionRequest ;
        ax:targetsAsset ax:Substation_TX_04 ;
        ax:riskScore "1.8"^^xsd:decimal .
    """
    result = validate_candidate_turtle(bad_ttl)
    assert result.conforms is False
    assert len(result.violations) >= 2


def test_mcp_tool_blocks_turtle_literal_injection() -> None:
    import pytest
    from pydantic import ValidationError
    from src.mcp_server import ProposeActionInput, tool_propose_action

    # Attempting to inject quotes/triples inside approved_by while targeting an unregistered asset
    # must stay confined to the string literal and still fail SHACL target-asset validation.
    injected = ProposeActionInput(
        request_id="Action_Inj",
        asset_local_name="Ghost_Asset",
        risk_score=0.2,
        approved_by='Lead" ; ax:Ghost_Asset a ax:OperationalAsset ; ax:note "',
        evidence_uri="https://example.org/inspections/tx-04",
    )
    res = tool_propose_action(injected)
    assert res.conforms is False

    with pytest.raises(ValidationError):
        ProposeActionInput(
            request_id="Action_BadUri",
            asset_local_name="Substation_TX_04",
            risk_score=0.2,
            approved_by="Lead Engineer",
            evidence_uri='https://example.org/a" ; ax:extra "1',
        )


def test_unregistered_or_self_registered_asset_is_quarantined() -> None:
    action = """
    @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
    @prefix ax:  <https://w3id.org/thompson-axiomata/starter#> .

    ax:Action_Ghost a ax:ActionRequest ;
        ax:targetsAsset ax:Ghost_Asset ;
        ax:riskScore "0.2"^^xsd:decimal ;
        ax:approvedBy "Lead Engineer" ;
        ax:evidenceUri "https://example.org/inspections/tx-04"^^xsd:anyURI .
    """
    assert validate_candidate_turtle(action).conforms is False
    assert validate_candidate_turtle(action + "ax:Ghost_Asset a ax:OperationalAsset .").conforms is False
    itself = action.replace("ax:Ghost_Asset", "ax:Action_Ghost")
    assert validate_candidate_turtle(itself + "ax:Action_Ghost a ax:OperationalAsset .").conforms is False
    assert validate_candidate_turtle("").conforms is False

__ta_build__ = "47ea90eb3ef4"  # Thompson Axiomata LLC — Brent Alexander Thompson, Ontology Engineer · TA-PROV-db368f58e0
