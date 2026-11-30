import json
from pathlib import Path
import pandas as pd

ROOT = Path('/data/phase5_audit/extracted')
OUT = Path('/data/phase5_audit/analysis')
OUT.mkdir(parents=True, exist_ok=True)

classification = pd.read_csv(ROOT/'audit/decision_audit_restored/rejection_classification.csv')
counts = classification['classification'].value_counts().to_dict()
assert len(classification) == 16, len(classification)
assert counts.get('negative estimated base economics', 0) == 10, counts
assert counts.get('positive base, negative 2x stress', 0) == 2, counts
assert counts.get('positive base and 2x, insufficient qualification', 0) == 4, counts
assert int(classification['qualification_reversal'].sum()) == 0

expected = {
    'base': {'TOM-L1-F2': 0.02297872, 'TOM-L1-F3': 0.03576719, 'TOM-L2-F2': -0.02057454, 'TOM-L2-F3': -0.00151660},
    '2x': {'TOM-L1-F2': 0.00425715, 'TOM-L1-F3': 0.01648937, 'TOM-L2-F2': -0.03891616, 'TOM-L2-F3': -0.02038050},
    '3x': {'TOM-L1-F2': -0.01371544, 'TOM-L1-F3': -0.00200098, 'TOM-L2-F2': -0.05650243, 'TOM-L2-F3': -0.03845953},
}
ledger_check = {}
for scenario in ('base', '2x', '3x'):
    df = pd.read_csv(ROOT/f'calendar/analysis/month_end_round/trades_{scenario}.csv')
    assert len(df) == 1026, (scenario, len(df))
    assert df['status'].eq('trade').all(), scenario
    means = df.groupby('candidate')['net_R'].mean().to_dict()
    ledger_check[scenario] = {k: round(float(v), 8) for k, v in means.items()}
    for cand, exp in expected[scenario].items():
        assert abs(means[cand] - exp) < 6e-8, (scenario, cand, means[cand], exp)

session = pd.read_csv(ROOT/'development/raw/audit/session_audit.csv')
assert len(session) == 1412
assert session['file_rows'].eq(391).all()
assert session['cash_rows'].eq(session['expected_cash_rows']).all()
assert session['missing_cash_rows'].eq(0).all()
calendar_check = {
    'rows': int(len(session)),
    'dates': [str(session['date'].min()), str(session['date'].max())],
    'file_rows_unique': sorted(session['file_rows'].unique().tolist()),
    'cash_rows_total': int(session['cash_rows'].sum()),
    'expected_cash_rows_total': int(session['expected_cash_rows'].sum()),
}

result = {
    'provenance': {
        'classification': str(ROOT/'audit/decision_audit_restored/rejection_classification.csv'),
        'calendar_ledgers': str(ROOT/'calendar/analysis/month_end_round/trades_{base,2x,3x}.csv'),
        'session_audit': str(ROOT/'development/raw/audit/session_audit.csv'),
        'method': 'Independent pandas aggregation and assertions; archived strategy engines were not executed.'
    },
    'classification_counts': counts,
    'qualification_reversal_count': int(classification['qualification_reversal'].sum()),
    'calendar_ledger_means_net_R': ledger_check,
    'calendar_integrity': calendar_check,
}
(OUT/'phase5_audit_integrity_check.json').write_text(json.dumps(result, indent=2, sort_keys=True))
print(json.dumps(result, indent=2, sort_keys=True))
