"""Pure function on invented DECODED fixtures, not a live vendor driver/writer."""
import hashlib
import json
import math
from datetime import datetime, timezone


def number(v,low,high):
    if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not low<=v<=high:
        raise ValueError('NUMBER_OR_RANGE')
    return v


def utc(s):
    t=datetime.fromisoformat(s)
    if t.tzinfo is None or t.utcoffset().total_seconds()!=0:
        raise ValueError('UTC_REQUIRED')
    return t


def adapt(envelope, issue_at, already_seen=()):
    result=dict(schema='box001.fixture-admission.v1', fixture_only=True, admission='QUARANTINE',
                writer_enabled=False, advisory_enabled=False, hardware_validation='NOT_PERFORMED')
    try:
        if envelope['schema']!='box001.decoded-fixture.v1' or envelope['fixture'] is not True:
            raise ValueError('LIVE_INPUT_FORBIDDEN')
        family=envelope['family']
        if family not in ('sensecap_s2105','ecowitt_wh51l','custom_sen0604'):
            raise ValueError('UNSUPPORTED_FAMILY')
        meta=envelope['meta']
        for field in ('owner_id','device_id','sensor_serial','hardware_version','firmware_version',
                      'private_location_reference','coordinate_datum','installation_id','consent_version',
                      'permitted_use','licence','retention_policy','calibration_id'):
            if not isinstance(meta.get(field),str) or not meta[field].strip():
                raise ValueError('MISSING_METADATA:'+field)
        if any(k in meta for k in ('latitude','longitude','api_key','password')):
            raise ValueError('PRIVATE_FIELD_FORBIDDEN')
        if meta['permitted_use']!='offline_fixture_research' or meta['support_kind']!='point':
            raise ValueError('USE_OR_SUPPORT')
        number(meta['point_depth_m'],0,2)
        number(meta['clock_uncertainty_seconds'],0,60)
        observed=utc(meta['observed_at_utc']); available=utc(meta['available_at_utc']); received=utc(meta['received_at_utc']); issue=utc(issue_at)
        if not observed<=available<=received<=issue or (issue-observed).total_seconds()>86400:
            raise ValueError('STALE_OR_FUTURE')
        if utc(meta['calibration_valid_to'])<observed:
            raise ValueError('CALIBRATION_EXPIRED')
        if meta['calibration_status']!='fixture_only':
            raise ValueError('NO_REAL_CALIBRATION_CLAIM')
        seq=envelope['sequence']
        if isinstance(seq,bool) or not isinstance(seq,int) or seq<0:
            raise ValueError('SEQUENCE')
        key=f"{meta['device_id']}:{meta['sensor_serial']}:{seq}"
        if key in already_seen:
            return result | dict(status='DUPLICATE',record_key=key,records=[])
        values=envelope['values']
        expected={'relative_moisture'} if family=='ecowitt_wh51l' else {'vwc','soil_temperature','bulk_ec'}
        if not isinstance(values,dict) or set(values)!=expected:
            raise ValueError('MEASUREMENT_SET')
        specs={'vwc':('%VWC',0,100,0.01,'m3/m3'), 'relative_moisture':('relative_percent',0,99,1,'relative_percent'),
               'soil_temperature':('degC',-10,50,1,'degC'), 'bulk_ec':('uS/cm',0,20000,0.1,'mS/m')}
        records=[]
        for variable, item in values.items():
            unit,low,high,scale,out_unit=specs[variable]
            if item['unit']!=unit:
                raise ValueError('UNIT_MISMATCH:'+variable)
            if item.get('qc') not in ('fixture_ok','missing'):
                raise ValueError('QC')
            value=item.get('value')
            if value is None:
                if item.get('qc')!='missing' or not item.get('missing_reason'):
                    raise ValueError('MISSING_REASON')
                converted=None; uncertainty=None
            else:
                if item['qc']!='fixture_ok' or item.get('missing_reason'):
                    raise ValueError('CONTRADICTORY_QC')
                converted=number(value,low,high)*scale
                uncertainty=number(item['uncertainty'],0.000001,high-low)*scale
            records.append(meta | dict(variable=variable,value_or_null=converted,unit=out_unit,source_kind='measured',
                synthetic_fixture=True,qc='MISSING' if value is None else 'UNVALIDATED_FIXTURE',
                missing_reason=item.get('missing_reason'),uncertainty=uncertainty,
                representation='point_relative_index' if variable=='relative_moisture' else 'point_measurement',
                upstream_record_key=key))
        digest=hashlib.sha256(json.dumps(envelope,sort_keys=True,allow_nan=False,separators=(',',':')).encode()).hexdigest()
        return result | dict(status='MAPPED_FIXTURE_ONLY',record_key=key,raw_sha256=digest,records=records)
    except (ValueError,TypeError,KeyError,OverflowError,AttributeError) as exc:
        return result | dict(status='REFUSE',reason=str(exc),records=[])
