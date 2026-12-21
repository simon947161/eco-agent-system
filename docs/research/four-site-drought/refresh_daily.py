"""Prepare the one GitHub JSON document used by the daily ClimateOS viewer."""

import argparse
import base64
import json
import math
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlencode
from urllib.request import urlopen
from zoneinfo import ZoneInfo

from build_viewer import payload_for
from diagnose import SITES


FORECAST = 'https://api.open-meteo.com/v1/forecast'
CURRENT = {'temperature_2m': '°C', 'relative_humidity_2m': '%', 'precipitation': 'mm',
           'wind_speed_10m': 'km/h', 'pressure_msl': 'hPa'}


def weather(now):
    positions = list(SITES.values())
    query = urlencode({'latitude': ','.join(str(p[0]) for p in positions),
                       'longitude': ','.join(str(p[1]) for p in positions),
                       'current': ','.join(CURRENT), 'timezone': 'GMT', 'timeformat': 'unixtime'})
    request = f'{FORECAST}?{query}'
    with urlopen(request, timeout=30) as response:
        content = response.read(100_001)
    if len(content) > 100_000:
        raise ValueError('current response exceeds size limit')
    raw = json.loads(content)
    if not isinstance(raw, list) or len(raw) != len(SITES):
        raise ValueError('expected four current-model sites')
    result = {}
    times = set()
    for i, ((site, (lat, lon)), point) in enumerate(zip(SITES.items(), raw)):
        if (point.get('location_id', 0) != i or abs(point['latitude'] - lat) > .45
                or abs(point['longitude'] - lon) > .45 or point.get('utc_offset_seconds') != 0):
            raise ValueError(f'{site}: current-model position or time zone mismatch')
        row = point['current']
        times.add(row['time'])
        for key, unit in CURRENT.items():
            if point['current_units'].get(key) != unit or not math.isfinite(row[key]):
                raise ValueError(f'{site}: missing or invalid {key}')
        result[site] = {key: row[key] for key in CURRENT}
    if len(times) != 1 or not -900 <= now.timestamp() - next(iter(times)) <= 6 * 3600:
        raise ValueError('current-model times are inconsistent or stale')
    return {'source': 'Open-Meteo Forecast API · model current conditions', 'request': request,
            'validAt': datetime.fromtimestamp(times.pop(), timezone.utc).isoformat(), 'sites': result}


def archive(as_of):
    with TemporaryDirectory() as work:
        run = Path(work)
        completed = subprocess.run([sys.executable, str(Path(__file__).with_name('diagnose.py')),
                                    '--as-of', as_of, '--recent', '--output', str(run)],
                                   capture_output=True, text=True, timeout=260, check=False)
        if completed.returncode != 0:
            raise ValueError(completed.stderr.strip()[:250] or 'archive runner failed')
        return frozen_history(run)


def frozen_history(run):
    history = payload_for(run)
    history['evidence'] = {
        'receipt': json.loads((run / 'receipt.json').read_text(encoding='utf-8')),
        'inputGzipBase64': base64.b64encode((run / 'input.json.gz').read_bytes()).decode('ascii'),
    }
    return history


def refresh(previous, now):
    prior_history = previous.get('history')
    prior_weather = previous.get('weather')
    as_of = now.astimezone(ZoneInfo('Australia/Sydney')).date().isoformat()
    result = {'schema': 1, 'checkedAt': now.isoformat(), 'history': prior_history,
              'weather': prior_weather, 'archiveStatus': 'unavailable', 'weatherStatus': 'unavailable'}
    try:
        latest = archive(as_of)
        if prior_history is None or latest['cutoff'] > prior_history['cutoff']:
            result.update(history=latest, archiveStatus='advanced')
        elif latest['cutoff'] == prior_history['cutoff']:
            result['archiveStatus'] = 'no_new_day'
        else:
            raise ValueError('source returned an older cutoff')
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        print(f'Archive retained: {error}', file=sys.stderr)
    try:
        current = weather(now)
        if prior_weather is None or current['validAt'] >= prior_weather['validAt']:
            result.update(weather=current, weatherStatus='updated')
        else:
            raise ValueError('source returned older weather conditions')
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f'Weather retained: {error}', file=sys.stderr)
    if result['history'] is None:
        raise ValueError('no validated archive available for publication')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--previous', type=Path)
    parser.add_argument('--seed-run', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--skip-if-checked-today', action='store_true')
    args = parser.parse_args()
    if bool(args.previous) == bool(args.seed_run):
        parser.error('provide exactly one of --previous or --seed-run')
    previous = (json.loads(args.previous.read_text(encoding='utf-8')) if args.previous else
                {'history': frozen_history(args.seed_run)})
    now = datetime.now(timezone.utc)
    sydney = ZoneInfo('Australia/Sydney')
    if (args.skip_if_checked_today and args.previous and previous.get('checkedAt') and previous.get('history')
            and datetime.fromisoformat(previous['checkedAt']).astimezone(sydney).date() >= now.astimezone(sydney).date()):
        args.output.write_bytes(args.previous.read_bytes())
        print('Sydney calendar day has already been checked')
        sys.exit(0)
    result = refresh(previous, now)
    args.output.write_text(json.dumps(result, ensure_ascii=False, allow_nan=False, separators=(',', ':')) + '\n', encoding='utf-8')
    print(f'{result["checkedAt"]} / {result["history"]["cutoff"]} / {result["archiveStatus"]} / {result["weatherStatus"]}')
