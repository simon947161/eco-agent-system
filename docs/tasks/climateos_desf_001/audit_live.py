"""Offline P0 provenance/missingness audit; no acquisition, model or collector run."""
import argparse
import base64
import copy
import datetime as dt
import gzip
import hashlib
import json
from pathlib import Path

EXPECTED = ('Dinner Plain', 'Batlow', 'Tumut', 'Wagga Wagga')
DATA_SHA = 'be9448ab4d05e2a3eed40c0d5667e5b1dfbb7cb6'
BLOB_SHA = 'ff270e3f768f1c583c4b2f6e04d316f48a623829'

def sha(data):
    return hashlib.sha256(data).hexdigest()

def check(ok, message):
    if not ok:
        raise ValueError(message)

def audit(data):
    live = json.loads(data)
    history = live['history']
    receipt = history['evidence']['receipt']
    compressed = base64.b64decode(history['evidence']['inputGzipBase64'], validate=True)
    check(sha(compressed) == receipt['files']['input.json.gz'], 'input hash mismatch')
    raw = json.loads(gzip.decompress(compressed))
    check(set(raw['sites']) == set(EXPECTED) == set(history['sites']), 'site identity mismatch')
    dates = history['dates']
    check(len(set(dates)) == len(dates), 'duplicate displayed dates')
    check(all((dt.date.fromisoformat(b)-dt.date.fromisoformat(a)).days == 1
              for a, b in zip(dates, dates[1:])), 'displayed calendar gap')
    check(dates[-1] == history['cutoff'] == receipt['cutoff_utc'], 'cutoff mismatch')
    result = {
        'scope': 'P0_METADATA_AND_ARITHMETIC_ONLY', 'data_commit': DATA_SHA,
        'expected_blob_sha': BLOB_SHA,
        'actual_blob_sha': hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest(),
        'file_sha256': sha(data), 'input_gzip_sha256': sha(compressed),
        'source': raw['source'], 'model': raw['model'], 'timezone': raw['timezone'],
        'checked_at': live['checkedAt'], 'retrieved_utc': raw['retrieved_utc'],
        'as_of': history['asOf'], 'cutoff': history['cutoff'],
        'display_start': dates[0], 'display_end': dates[-1], 'display_days': len(dates),
        'duplicate_display_dates': 0, 'calendar_gaps': 0,
        'baseline': receipt['baseline'], 'recent_only': raw['recent'],
        'diagnostics_hash_reference': history['receiptSha'],
        'diagnostics_hash_verification': 'NOT_RECOMPUTED: diagnostics.json is not embedded',
        'sites': {}, 'weather': {
            'source': live['weather']['source'], 'valid_at': live['weather']['validAt'],
            'site_count': len(live['weather']['sites']),
            'missing_fields': {k: [f for f, v in s.items() if v is None]
                               for k, s in live['weather']['sites'].items()},
            'observation_class': 'MODEL_CURRENT_ESTIMATE_NOT_STATION_OBSERVATION',
            'forecast_skill': 'NOT_ASSESSED: no immutable issue/lead/verification pairs'
        }, 'checks': [], 'warnings': []
    }
    for name in EXPECTED:
        entry = raw['sites'][name]
        payload = entry['payload'].encode('utf-8')
        check(sha(payload) == entry['raw_sha256'] == receipt['sites'][name]['raw_sha256'],
              'payload hash mismatch: '+name)
        p = json.loads(payload)
        daily = p['daily']; times = daily['time']; units = p['daily_units']
        check(len(set(times)) == len(times), 'duplicate source dates: '+name)
        check(all(len(v) == len(times) for v in daily.values()), 'source length mismatch')
        check(units['precipitation_sum'] == units['et0_fao_evapotranspiration'] == 'mm',
              'water unit mismatch')
        indices = [times.index(d) for d in dates]
        fields = {}
        for field, values in daily.items():
            if field == 'time':
                continue
            valid = [t for t, v in zip(times, values) if v is not None]
            fields[field] = {
                'unit': units[field], 'source_n': len(values),
                'source_valid': len(valid), 'source_missing': len(values)-len(valid),
                'first_valid': valid[0] if valid else None,
                'last_valid': valid[-1] if valid else None,
                'display_missing_dates': [dates[j] for j, i in enumerate(indices) if values[i] is None]
            }
        comparisons = {}
        mapping = {'rain': ('precipitation_sum', 1), 'et0': ('et0_fao_evapotranspiration', 1),
                   'soilDaily': ('soil_moisture_0_to_100cm_mean', 1000),
                   'wind': ('wind_speed_10m_mean', 1), 'direction': ('wind_direction_10m_dominant', 1),
                   'mslp': ('pressure_msl_mean', 1), 'vpd': ('vapour_pressure_deficit_max', 1),
                   'tmax': ('temperature_2m_max', 1)}
        for target, (source, factor) in mapping.items():
            expected = [None if daily[source][i] is None else daily[source][i]*factor for i in indices]
            actual = history['sites'][name][target]
            check(len(actual) == len(expected), 'view length mismatch: '+target)
            check(all((a is None and b is None) or
                      (a is not None and b is not None and abs(a-b) < 1e-9)
                      for a, b in zip(actual, expected)), 'view/input mismatch: '+target)
            comparisons[target] = 'PASS'
        result['sites'][name] = {
            'request': entry['request'], 'raw_sha256': entry['raw_sha256'],
            'representative_coordinates': history['sites'][name]['coords'],
            'returned_grid': receipt['sites'][name]['grid'],
            'source_start': times[0], 'source_end': times[-1],
            'duplicate_source_dates': 0, 'fields': fields, 'view_input_comparisons': comparisons
        }
    if result['actual_blob_sha'] != BLOB_SHA:
        result['warnings'].append('TRANSFER_BYTES_DIFFER_FROM_GIT_BLOB: inspect text newline normalization')
    result['checks'] = ['embedded gzip hash', 'four raw response hashes', 'site identities',
                        'display calendar continuity', 'source date uniqueness', 'array lengths',
                        'water units', '32 raw-to-view array comparisons']
    result['limitations'] = ['No model run or scientific validation', 'No local collector inspection',
        'One published snapshot; not a scheduler continuity audit',
        'Forecast API current block does not preserve a full raw response or raw-response hash',
        'No climatological baseline in this snapshot; no official drought grade',
        'soilDaily conversion is 0-100 cm model volumetric content times 1000 mm depth']
    return result

def negative_checks(data):
    source = json.loads(data)
    variants = []
    bad = copy.deepcopy(source)
    bad['history']['evidence']['receipt']['files']['input.json.gz'] = '0'*64
    variants.append(('tampered compressed input receipt', bad))
    bad = copy.deepcopy(source)
    bad['history']['dates'][1] = bad['history']['dates'][0]
    variants.append(('duplicate displayed date', bad))
    bad = copy.deepcopy(source)
    bad['history']['sites']['Batlow']['rain'][0] += 1
    variants.append(('altered display rain', bad))
    results = []
    for label, candidate in variants:
        try:
            audit(json.dumps(candidate).encode())
        except ValueError as error:
            results.append({'case': label, 'result': 'REJECTED_AS_EXPECTED', 'reason': str(error)})
        else:
            raise AssertionError('corruption accepted: '+label)
    return results

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    data = args.input.read_bytes()
    report = audit(data)
    report['negative_checks'] = negative_checks(data)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({'status': 'PASS', 'sites': len(report['sites']),
                      'days': report['display_days'], 'negative_checks': len(report['negative_checks']),
                      'warnings': report['warnings']}, ensure_ascii=False))
