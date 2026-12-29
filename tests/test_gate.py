# Copyright © 2026 Thompson Axiomata LLC — Brent Alexander Thompson. All rights reserved.
"""Regression tests proving valid AI action proposals pass and invalid writes are quarantined."""
import pyoxigraph as ox
import pytest

from src.gate import KIT_ROOT, list_registered_assets, validate_candidate_turtle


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


def test_unregistered_asset_is_quarantined() -> None:
    ttl = (KIT_ROOT / "examples" / "approved.ttl").read_text().replace("Substation_TX_04", "Unknown_Asset")
    assert validate_candidate_turtle(ttl).violations == [
        "Every ActionRequest must target exactly one registered OperationalAsset."]


@pytest.mark.parametrize("example", ["approved.ttl", "unapproved.ttl"])
def test_sparql_gate_matches_shacl(example: str) -> None:
    """The Rust and Go ports run queries/gate.rq, so it has to agree with the shapes."""
    store = ox.Store()
    for path in (KIT_ROOT / "ontology" / "core.ttl", KIT_ROOT / "examples" / example):
        store.load(path=str(path), format=ox.RdfFormat.TURTLE)
    messages = [row[0].value for row in store.query((KIT_ROOT / "queries" / "gate.rq").read_text())]
    assert messages == sorted(validate_candidate_turtle((KIT_ROOT / "examples" / example).read_text()).violations)

__ta_build__ = "47ea90eb3ef4"  # Thompson Axiomata LLC — Brent Alexander Thompson, Ontology Engineer · TA-PROV-db368f58e0
