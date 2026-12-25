import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import pandas as pd

ROOT = Path(__file__).parents[1]


def test_powerbi_model_references_and_synthetic_parity():
    subprocess.run([sys.executable, 'scripts/build_powerbi.py'], cwd=ROOT, check=True)
    folder = ROOT / 'powerbi'
    model = json.loads((folder / 'ServiceDesk.SemanticModel/model.bim').read_text(encoding='utf-8'))['model']
    tables = {table['name']: table for table in model['tables']}
    for relationship in model['relationships']:
        for side in ['from', 'to']:
            assert relationship[side+'Column'] in {col['name'] for col in tables[relationship[side+'Table']]['columns']}
    assert sum(rel['isActive'] is False for rel in model['relationships']) == 1
    facts = pd.read_csv(folder / 'data/fact_tickets.csv')
    expected = json.loads((folder / 'expected_metrics.json').read_text())
    assert len(facts) == expected['opened'] > 2000
    assert int(facts.SolutionHours.notna().sum()) == expected['resolved']
    sla = facts.loc[facts.SLAEligible, 'SLAMet'].astype(str).eq('True').mean() * 100
    assert abs(sla - expected['sla_met_percent']) < 0.001
    assert len(list((folder / 'ServiceDesk.Report').rglob('visual.json'))) == 11


def test_embedded_power_query_data_matches_the_csv():
    folder = ROOT / 'powerbi'
    model = json.loads((folder / 'ServiceDesk.SemanticModel/model.bim').read_text(encoding='utf-8'))['model']
    fact = next(table for table in model['tables'] if table['name'] == 'FactTickets')
    expression = fact['partitions'][0]['source']['expression']
    literal = expression.split('Text.ToBinary("', 1)[1].split('", TextEncoding.Utf8)', 1)[0]
    embedded = list(csv.reader(io.StringIO(literal.replace('#(lf)', '\n').replace('""', '"'))))
    with (folder / 'data/fact_tickets.csv').open(encoding='utf-8', newline='') as stream:
        assert embedded == list(csv.reader(stream))


def test_visuals_only_use_existing_fields():
    folder = ROOT / 'powerbi'
    model = json.loads((folder / 'ServiceDesk.SemanticModel/model.bim').read_text(encoding='utf-8'))['model']
    known = {(table['name'], item['name']) for table in model['tables'] for item in table['columns'] + table.get('measures', [])}
    for path in (folder / 'ServiceDesk.Report').rglob('visual.json'):
        roles = json.loads(path.read_text(encoding='utf-8'))['visual']['query']['queryState']
        for role in roles.values():
            for projection in role['projections']:
                (reference,) = projection['field'].values()
                assert (reference['Expression']['SourceRef']['Entity'], reference['Property']) in known, path
