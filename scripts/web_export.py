"""Refresh browser data after training. Run from repository root."""
import sys
import json
from pathlib import Path
import pandas as pd
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.features import load, engineer, split, features, targets
from src.prediction import forecast

daily = load()
x = engineer(daily)
train, valid, test = split(x)
scale = StandardScaler().fit(train[features])
out = {
    'daily': [[str(date.date()), *row] for date, row in daily.iterrows()],
    'scale': scale.scale_.tolist(),
    'features': features,
    'metrics': {},
    'pred': {},
    'latest': {},
    'correlation': train[features].corr().values.tolist(),
    'education': Path('docs/algorithms.fa.md').read_text(encoding='utf8'),
}
for key, data in [('train', train), ('validation', valid), ('test', test)]:
    out[key] = [[str(date.date()), *row] for date, row in
                data[features + ['Tomorrow', 'Up']].iterrows()]
for task in targets:
    out['latest'][task] = {}
    for period, frame in [('validation', valid), ('test', test)]:
        key = period + '_' + task
        rows = json.loads(Path(f'results/metrics/{key}.json').read_text())
        out['metrics'][key] = rows
        out['pred'][key] = {}
        for row in rows:
            name = row['Model']
            pred = pd.read_csv(f'results/predictions/{key}_{name}.csv')
            assert pred.Date.tolist() == frame.index.strftime('%Y-%m-%d').tolist()
            out['pred'][key][name] = pred.pred.tolist()
            if period == 'test':
                out['latest'][task][name] = float(forecast(name, task, x.tail(1))[0])
Path('web/study.json').write_text(json.dumps(out, allow_nan=False, separators=(',',':')),encoding='utf8')
