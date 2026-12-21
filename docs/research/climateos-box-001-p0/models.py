"""BOX-001 P0: offline scenario arithmetic, not a device driver or field adviser."""
import json
import math
from datetime import datetime
from pathlib import Path


def number(value, low, high, label):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError(label)
    return value


def costs(inputs):
    fx = inputs['fx']
    usd_per_aud = number(fx['usd_per_aud'], 0.01, 100, 'fx')
    cny_per_aud = number(fx['cny_per_aud'], 0.01, 100, 'fx')
    fixed = sum(inputs['nre_usd'].values())
    rows = []
    for i, q in enumerate(inputs['quantities']):
        number(q, 1, 10000, 'quantity')
        bom = sum(p['count'] * p['usd_each'][i] for p in inputs['bom'])
        factory = bom / number(inputs['yield'][i], 0.01, 1, 'yield')
        duty = factory * inputs['duty_rate_scenario']
        landed = factory + duty + inputs['inbound_freight_usd'][i]
        warranty = landed * inputs['warranty_returns_fraction_of_landed']
        variable = landed + warranty + inputs['support_per_sold_unit_usd'] + inputs['fulfilment_per_unit_usd']
        for retail in inputs['retail_usd_equivalent_including_gst']:
            revenue = retail / (1 + inputs['gst_rate_scenario'])
            for channel, rate in inputs['channel_fraction_of_ex_tax_revenue'].items():
                net = revenue * (1 - rate)
                contribution = net - variable
                floor = (variable + fixed / q) * (1 + inputs['gst_rate_scenario']) / (1 - rate)
                # 30% contribution on manufacturer net receipts, after NRE allocation.
                ceiling = ((net * 0.7 - fixed / q - inputs['support_per_sold_unit_usd'] - inputs['fulfilment_per_unit_usd']) / (1 + inputs['warranty_returns_fraction_of_landed']) - inputs['inbound_freight_usd'][i]) / (1 + inputs['duty_rate_scenario']) * inputs['yield'][i]
                rows.append(dict(quantity=q, retail_usd=retail, channel=channel,
                    bom_usd=bom, factory_after_yield_usd=factory, duty_usd=duty,
                    landed_usd=landed, import_gst_cash_usd=landed * inputs['gst_rate_scenario'],
                    landed_aud=landed / usd_per_aud, landed_cny=landed / usd_per_aud * cny_per_aud,
                    variable_usd=variable, manufacturer_net_usd=net, nre_per_unit_usd=fixed / q,
                    contribution_before_nre_usd=contribution, contribution_after_nre_usd=contribution - fixed / q,
                    after_nre_margin=(contribution - fixed / q) / net,
                    break_even_units_at_this_cost_tier=math.ceil(fixed / contribution) if contribution > 0 else None,
                    retail_break_even_usd=floor, bom_ceiling_for_30pct_after_nre_usd=ceiling))
    return rows


def energy(e):
    probe = e['probe_count'] * e['probe_w_each'] * e['warmup_measure_seconds'] * e['samples_day'] / 3600
    idle = e['board_idle_v'] * e['board_idle_ma'] / 1000 * 24
    active = 3.3 * e['mcu_active_ma'] / 1000 * e['mcu_active_seconds_per_sample'] * e['samples_day'] / 3600
    radio = 3.3 / 1000 * (e['tx_ma'] * e['tx_seconds'] + e['rx_ma'] * e['rx_seconds']) * e['uplinks_day'] * e['retry_multiplier'] / 3600
    day = ((probe + active + radio) / e['conversion_efficiency'] + idle) * (1 + e['reserve_fraction'])
    battery = e['battery_v'] * e['battery_ah'] * e['usable_fraction'] * e['age_cold_derate']
    return dict(probe_load_wh=probe, radio_load_wh=radio, daily_wh=day, usable_battery_wh=battery,
                no_sun_days=battery / day,
                stuck_probe_daily_wh=(e['probe_count'] * e['probe_w_each'] * 24 / e['conversion_efficiency'] + idle) * (1 + e['reserve_fraction']),
                harvest=[dict(sun_hours=s, wh=e['panel_w'] * s * e['solar_derate'], surplus_wh=e['panel_w'] * s * e['solar_derate'] - day) for s in e['sun_hours_scenarios']],
                required_sun_hours=day / e['panel_w'] / e['solar_derate'])


def et0_penman(delta, gamma, rn, soil_heat, temp_c, wind_2m, vapour_deficit):
    """FAO56 daily equation, MJ/m2/day, kPa, Celsius, m/s; synthetic test only."""
    for value, lo, hi, name in [(delta, 0.001, 2, 'delta'), (gamma, 0.001, 0.2, 'gamma'),
                              (rn, -10, 40, 'rn'), (soil_heat, -10, 10, 'G'),
                              (temp_c, -30, 60, 'T'), (wind_2m, 0, 40, 'u2'),
                              (vapour_deficit, 0, 10, 'VPD')]:
        number(value, lo, hi, name)
    raw = (0.408 * delta * (rn - soil_heat) + gamma * 900 / (temp_c + 273) * wind_2m * vapour_deficit) / (delta + gamma * (1 + 0.34 * wind_2m))
    return max(0, raw)


def balance(depletion, taw, etc, rain, irrigation):
    raw = depletion + etc - rain - irrigation
    return dict(raw=raw, next_depletion=min(taw, max(0, raw)), drainage=max(0, -raw), unmet=max(0, raw - taw))


def advisory(c):
    """Always refuses real inputs; structured output contains no actuator command."""
    base = dict(synthetic_only=True, actuator_enabled=False, scientific_validation='NOT_PERFORMED')
    try:
        if c['schema'] != 'box001.synthetic-water.v1' or c['synthetic'] is not True:
            raise ValueError('REAL_OR_UNKNOWN_SCHEMA')
        if c['units'] != {'theta': 'm3/m3', 'depth': 'm', 'water': 'mm/day'}:
            raise ValueError('UNITS')
        if c['representation'] != 'SYNTHETIC_LAYER_MEANS':
            raise ValueError('POINT_IS_NOT_ROOTZONE')
        if c['qc'] != 'PASS_SYNTHETIC' or not all(c[k] for k in ('calibration_id', 'firmware_version', 'model_version', 'crop_stage')):
            raise ValueError('PROVENANCE_QC')
        times = [datetime.fromisoformat(c[k]) for k in ('observed_at', 'available_at', 'issue_at')]
        if any(t.tzinfo is None for t in times):
            raise ValueError('TIMEZONE')
        observed, available, issue = times
        if not observed <= available <= issue or (issue - observed).total_seconds() > 86400:
            raise ValueError('STALE_OR_FUTURE')
        if c['frozen_or_saline'] is not False:
            raise ValueError('UNSUPPORTED_SOIL_CONDITION')
        if c['et0_source_kind'] != 'modelled_synthetic' or c['rain_source_kind'] != 'modelled_synthetic':
            raise ValueError('FORCING_PROVENANCE')
        root = number(c['root_depth_m'], 0.05, 2, 'root_depth')
        if not isinstance(c['layers'], list) or not 1 <= len(c['layers']) <= 8:
            raise ValueError('LAYERS')
        end = 0
        taw = depletion = uncertainty = 0
        for layer in c['layers']:
            top = number(layer['top_m'], 0, 2, 'top')
            bottom = number(layer['bottom_m'], 0.001, 2, 'bottom')
            if abs(top - end) > 1e-9 or bottom <= top:
                raise ValueError('GAP_OR_OVERLAP')
            theta = number(layer['theta'], 0, 0.7, 'theta')
            fc = number(layer['field_capacity'], 0.01, 0.7, 'FC')
            wp = number(layer['wilting_point'], 0, 0.6, 'WP')
            u = number(layer['uncertainty_theta'], 0.001, 0.2, 'uncertainty')
            if not wp < fc or not wp <= theta <= fc:
                raise ValueError('UNSUPPORTED_RETENTION_STATE')
            thickness = bottom - top
            taw += (fc - wp) * thickness * 1000
            depletion += (fc - theta) * thickness * 1000
            uncertainty += u * thickness * 1000
            end = bottom
        if abs(end - root) > 1e-9:
            raise ValueError('ROOT_SUPPORT_MISMATCH')
        et0 = number(c['et0_mm_day'], 0, 15, 'ET0')
        kc = number(c['kc'], 0.1, 1.5, 'Kc')
        rain = number(c['effective_rain_mm_day'], 0, 300, 'rain')
        irrigation = number(c['irrigation_net_mm_day'], 0, 100, 'irrigation')
        forcing_u = number(c['forcing_uncertainty_mm'], 0.1, 50, 'forcing_uncertainty')
        p = number(c['depletion_fraction_p'], 0.1, 0.9, 'p')
        target = number(c['target_depletion_fraction'], 0, p, 'target')
        efficiency = number(c['irrigation_efficiency'], 0.1, 1, 'efficiency')
        cap = number(c['gross_cap_mm'], 0.1, 100, 'cap')
        raw = p * taw
        def step(d, forcing_offset=0):
            ks = min(1, max(0, (taw - d) / (taw - raw)))
            return balance(d, taw, et0 * kc * ks + forcing_offset, rain, irrigation)
        middle = step(depletion)
        low = step(max(0, depletion - uncertainty), -forcing_u)['next_depletion']
        high = step(min(taw, depletion + uncertainty), forcing_u)['next_depletion']
        # This low/high endpoint propagation is monotone only for the bounded daily map.
        if et0 * kc > taw - raw:
            raise ValueError('STEP_TOO_LARGE_FOR_INTERVAL')
        output = base | dict(taw_mm=taw, raw_mm=raw, initial_depletion_mm=depletion,
                             balance=middle, depletion_interval_mm=[low, high], uncertainty_kind='scenario_bounds_not_confidence_interval')
        if low <= raw < high:
            return output | dict(status='REVIEW_THRESHOLD_UNCERTAIN', gross_mm=None)
        if high <= raw:
            return output | dict(status='NO_SYNTHETIC_TRIGGER', gross_mm=0)
        gross = [(max(0, x - target * taw) / efficiency) for x in (low, middle['next_depletion'], high)]
        if gross[-1] > cap:
            return output | dict(status='REFUSE_GROSS_CAP', gross_mm=None)
        return output | dict(status='SYNTHETIC_REVIEW_ONLY', gross_mm=gross[1], gross_interval_mm=[gross[0], gross[2]])
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        return base | dict(status='REFUSE', reason=str(exc), gross_mm=None)


def run():
    root = Path(__file__).resolve().parent
    inputs = json.loads((root / 'inputs.json').read_text(encoding='utf-8'))
    case = json.loads((root / 'synthetic_case.json').read_text(encoding='utf-8'))
    result = dict(status='SYNTHETIC_SCENARIO_RESULTS_NOT_PRODUCT_VALIDATION',
                  costs=costs(inputs), energy=energy(inputs['energy']), advisory=advisory(case),
                  et0_example_mm_day=et0_penman(0.188, 0.0665, 12, 0, 25, 2, 1.5),
                  optional_service_contribution_usd_year=inputs['optional_service_usd_year']-sum(inputs['optional_service_cost_usd_year'].values()))
    (root / 'evidence').mkdir(exist_ok=True)
    (root / 'evidence' / 'calculated_results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k != 'costs'}, indent=2))


if __name__ == '__main__':
    run()
