"""Confere a base fictícia, o estudo e os números citados no README."""
from pathlib import Path
import csv
import sys

import pytest

from service_desk_analytics.pipeline import load_tickets, monthly_summary

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import analysis  # noqa: E402
import generate_tickets  # noqa: E402


@pytest.fixture(scope="module")
def frame():
    return load_tickets(ROOT / "data/tickets.csv")


def test_generator_reproduces_the_versioned_file():
    with (ROOT / "data/tickets.csv").open(encoding="utf-8", newline="") as stream:
        assert generate_tickets.generate() == list(csv.DictReader(stream))


def test_dirty_rows_are_handled(frame):
    quality = frame.attrs["quality"]
    assert quality["rejected_rows"] > 0 and quality["duplicates_removed"] > 0
    assert quality["input_rows"] == quality["selected_rows"] + quality["rejected_rows"] + quality["duplicates_removed"]
    assert frame["ticket_id"].is_unique


def test_monthly_summary_covers_twelve_months(frame):
    monthly = monthly_summary(frame)
    assert len(monthly) == 12
    assert monthly["tickets"].sum() == len(frame)
    assert monthly["sla_met_percent"].between(0, 100).all()


def test_study_is_up_to_date_and_supports_its_claims(frame):
    facts = analysis.facts(frame)
    assert (ROOT / "docs/ANALISE.md").read_text(encoding="utf-8") == analysis.render(facts, frame.attrs["quality"])
    assert facts["network_rest"] - facts["network_outage"] > 10
    assert abs(facts["others_rest"] - facts["others_outage"]) < 3
    assert facts["equipment_missed_share"] > facts["equipment_share"]
    assert facts["response_after"] < facts["response_before"]


def test_readme_numbers_match_the_data(frame):
    facts = analysis.facts(frame)
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert f"de {facts['sla_rest']:.0f}% para {facts['sla_outage']:.0f}% em agosto" in readme
    assert f"de {facts['network_rest']:.0f}% para {facts['network_outage']:.0f}%" in readme
    assert f"tem {facts['equipment_share']:.0f}% dos chamados" in readme
    assert analysis.number(facts["total"], 0) in readme
