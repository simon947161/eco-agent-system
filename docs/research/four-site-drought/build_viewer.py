"""Build a standalone replay from one frozen ClimateOS diagnosis."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

from diagnose import SITES, parse


METRICS = ('rain', 'et0', 'wind', 'direction', 'mslp', 'vpd', 'tmax')


def payload_for(run):
    receipt = json.loads((run / 'receipt.json').read_text(encoding='utf-8'))
    source_files = {name: (run / name).read_bytes() for name in ('input.json.gz', 'diagnostics.json')}
    for name, data in source_files.items():
        if hashlib.sha256(data).hexdigest() != receipt['files'][name]:
            raise ValueError(f'Receipt hash mismatch: {name}')
    snapshot = json.loads(gzip.decompress(source_files['input.json.gz']))
    diagnosis = json.loads(source_files['diagnostics.json'])
    if diagnosis['cutoff_utc'] != receipt['cutoff_utc'] or diagnosis['as_of'] != snapshot['as_of']:
        raise ValueError('Snapshot, diagnosis and receipt disagree')
    day_rows = parse(snapshot)
    payload = {'asOf': diagnosis['as_of'], 'cutoff': diagnosis['cutoff_utc'],
               'source': snapshot['source'], 'receiptSha': receipt['files']['diagnostics.json'], 'sites': {}}
    for site, point in SITES.items():
        series = diagnosis['sites'][site]['series']
        if 'dates' not in payload:
            payload['dates'] = [day['date'] for day in series]
        if payload['dates'] != [day['date'] for day in series] or payload['dates'][-1] != payload['cutoff']:
            raise ValueError(f'{site}: dates are not aligned at receipt cutoff')
        lookup = {day.isoformat(): values for day, values in day_rows[site].items()}
        prior = [values['soil'] * 1000 if values['soil'] is not None else None
                 for day, values in sorted(day_rows[site].items()) if day.isoformat() < payload['dates'][0]][-13:]
        payload['sites'][site] = {
            'coords': point, 'grid': receipt['sites'][site]['grid'],
            'soil': [day['soil_storage_mm'] for day in series],
            'soilPrior': prior,
            'soilDaily': [lookup[d]['soil'] * 1000 if lookup[d]['soil'] is not None else None for d in payload['dates']],
            'deficit': [day['et0_minus_precip_mm'] for day in series],
            **{key: [lookup[d][key] for d in payload['dates']] for key in METRICS},
            'attribution': {key: diagnosis['sites'][site][key] for key in
                            ('precip_term_mm', 'et0_term_mm', 'deficit_delta_mm', 'low_precip_comparison')},
        }
    return payload


def build(run, output):
    payload = payload_for(run)
    template = Path(__file__).with_name('viewer.html').read_text(encoding='utf-8')
    if template.count('CLIMATEOS_FROZEN_DATA') != 1:
        raise ValueError('Expected one data placeholder')
    json_text = json.dumps(payload, allow_nan=False, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(template.replace('CLIMATEOS_FROZEN_DATA', json_text), encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    build(args.run, args.output)
