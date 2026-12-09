"""Reproducible sensitivity workbook; no new observations or API calls."""
import copy
import json
from pathlib import Path
from models import costs, energy

ROOT = Path(__file__).resolve().parent
data = json.loads((ROOT/'inputs.json').read_text(encoding='utf-8'))
rows = []
scenarios = {
    'base_unquoted_volume_targets': {},
    'probes_at_observed_10plus_price': {'probe_price': 65},
    'all_bom_plus30pct': {'bom_scale': 1.3},
    'yield_85pct': {'yield': .85},
    'nre_100k': {'nre': 100000},
    'zero_duty_sensitivity_not_classification': {'duty': 0},
    'warranty_returns_15pct': {'warranty': .15},
    'support_50usd': {'support': 50}
}
for name, change in scenarios.items():
    d = copy.deepcopy(data)
    if 'probe_price' in change: d['bom'][0]['usd_each'][2] = change['probe_price']
    if 'bom_scale' in change:
        for part in d['bom']: part['usd_each'][2] *= change['bom_scale']
    if 'yield' in change: d['yield'][2] = change['yield']
    if 'nre' in change: d['nre_usd'] = {'scenario_total': change['nre']}
    if 'duty' in change: d['duty_rate_scenario'] = change['duty']
    if 'warranty' in change: d['warranty_returns_fraction_of_landed'] = change['warranty']
    if 'support' in change: d['support_per_sold_unit_usd'] = change['support']
    selected = [r for r in costs(d) if r['quantity']==1000 and r['retail_usd']==399]
    rows.append(dict(scenario=name, results=selected))
energies = []
for warmup in (10, 30, 60):
    for retries in (2, 10):
        e = copy.deepcopy(data['energy'])
        e['warmup_measure_seconds'] = warmup
        e['retry_multiplier'] = retries
        energies.append(dict(warmup_s=warmup, retries=retries, result=energy(e)))
out = dict(status='ASSUMPTION_SENSITIVITY_NOT_FORECAST', economics=rows, energy=energies,
           gateway_allocations_usd={str(n):data['gateway_usd_scenario']/n for n in (1,5,20)},
           fx_usd_to_aud=1/data['fx']['usd_per_aud'],fx_usd_to_cny=data['fx']['cny_per_aud']/data['fx']['usd_per_aud'])
(ROOT/'evidence'/'sensitivity.json').write_text(json.dumps(out, indent=2)+'\n', encoding='utf-8')
for row in rows:
    print(row['scenario'], [(r['channel'],round(r['contribution_after_nre_usd'],2),round(r['after_nre_margin']*100,1)) for r in row['results']])
print('energy', [(r['warmup_s'],r['retries'],round(r['result']['daily_wh'],3)) for r in energies])
