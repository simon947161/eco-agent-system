"""Invented post-decoder examples. These are NOT captured vendor payloads."""


def fixture(family='sensecap_s2105'):
    meta=dict(owner_id='fixture-owner',device_id='fixture-device',sensor_serial='fixture-probe-01',
              hardware_version='fixture-hw1',firmware_version='fixture-fw1',
              observed_at_utc='2026-12-09T20:00:00Z',available_at_utc='2026-12-09T20:01:00Z',
              received_at_utc='2026-12-09T20:02:00Z',clock_uncertainty_seconds=10,
              private_location_reference='fixture-private-site',coordinate_datum='GDA2020-design-only',
              point_depth_m=0.10,support_kind='point',installation_id='fixture-install',
              consent_version='fixture-consent-v1',permitted_use='offline_fixture_research',
              licence='invented-research-fixture',retention_policy='research-package',
              calibration_id='NOT_A_REAL_CALIBRATION',calibration_status='fixture_only',
              calibration_valid_to='2027-01-01T00:00:00Z')
    def item(v,u,unc):
        return dict(value=v,unit=u,uncertainty=unc,qc='fixture_ok',missing_reason=None)
    values=dict(relative_moisture=item(40,'relative_percent',5)) if family=='ecowitt_wh51l' else dict(
        vwc=item(25,'%VWC',3),soil_temperature=item(20,'degC',0.5),bulk_ec=item(1000,'uS/cm',50))
    return dict(schema='box001.decoded-fixture.v1',fixture=True,family=family,meta=meta,sequence=1,values=values)
