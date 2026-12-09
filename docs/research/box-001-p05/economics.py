"""BOX-001 P0.5 cost arithmetic. USD scenarios, no quote/order/network code."""
import math


def finite(value, low=0, high=1e9):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError('invalid numeric input')
    return value


def crossover(fixed_a, fixed_b, variable_a, variable_b):
    for x in (fixed_a, fixed_b, variable_a, variable_b):
        finite(x)
    delta = variable_a - variable_b
    if delta <= 0:
        return None  # no positive-volume savings can pay a larger B NRE
    return max(1, math.ceil((fixed_b - fixed_a) / delta))


def full_system(cfg, route, zones, q, scenario='target_cost_unquoted', overrides=None):
    """One zone, two POINTS, 3y same stated service; A2 is explicitly non-equivalent."""
    if route not in ('A1', 'A2', 'B'):
        raise ValueError('route')
    if isinstance(zones, bool) or not isinstance(zones, int) or not 1 <= zones <= 100:
        raise ValueError('gateway sharing')
    if isinstance(q, bool) or not isinstance(q, int) or not 1 <= q <= 1000000:
        raise ValueError('sold quantity')
    a, p = dict(cfg['assumptions']), dict(cfg['prices_usd'])
    for k, v in (overrides or {}).items():
        if k in a:
            a[k] = v
        elif k in p:
            p[k] = v
        else:
            raise ValueError('unknown override')
    for v in p.values():
        finite(v)
    for k,v in a.items():
        if isinstance(v, (int,float)):
            finite(v)
    if a['points_per_zone'] != 2 or a['years'] != 3:
        raise ValueError('comparison support/horizon fixed')
    probability = finite(a['replacement_probability_per_point_3y'], 0, 1)
    electronics_probability = finite(a['custom_electronics_failure_probability_3y'], 0, 1)
    duty, gst = finite(a['duty_rate'],0,1), finite(a['gst_rate'],0,1)
    c = cfg['custom_scenarios'][scenario]
    if route == 'B':
        probe = finite(c['probe'])
        factory = (finite(c['nonprobe_bom']) + 2*probe) / finite(c['yield'],0.01,1)
        sensor_landed = factory*(1+duty) + finite(c['freight'])
        gateway = p['m2_au915']
    else:
        probe = p['sensecap_s2105'] if route == 'A1' else p['wh51l_1m_displayed']
        factory = 2*probe
        sensor_landed = factory*(1+duty) + a['purchased_sensor_freight_per_zone']
        gateway = p['m2_au915'] if route == 'A1' else p['gw2000_displayed']
    gateway_landed = (gateway*(1+duty)+a['gateway_freight'])/zones
    initial_hardware = sensor_landed+gateway_landed
    finance = initial_hardware*a['financing_rate_annual']*a['inventory_months']/12
    commissioning = a['installation_labour_hours']*a['labour_usd_hour'] + a['installation_travel'] + a['site_calibration'] + a['civil_mounting']
    visit = a['maintenance_hours_year']*a['labour_usd_hour']+a['maintenance_travel_year']
    annual = a['support_per_zone_year']+a['liability_compliance_reserve_per_zone_year']+visit+(a['existing_host_ops_per_site_year']+a['gateway_electricity_per_site_year'])/zones + a['local_api_per_zone_year']
    replacements = 2*probability*(probe*(1+duty)+a['replacement_freight_each']) + (1-(1-probability)**2)*visit
    # Independent electronics event and point failures: explicit stressable planning assumption.
    if route == 'B':
        replacements += electronics_probability*(sensor_landed+visit)
    battery = finite(a['battery_set_3y'][route])
    common_nre = a['common_adapter_nre']+a['common_independent_validation_nre']
    nre = common_nre + (a['custom_additional_nre'] if route == 'B' else 0)
    variable = initial_hardware+finance+commissioning+3*annual+replacements+battery+a['sales_admin_per_zone_once']+a['end_of_life_return_per_zone']
    total = variable+nre/q
    return dict(route=route, measurement_equivalent_candidate=route!='A2', scenario=scenario if route=='B' else 'public_price_with_cost_assumptions',
                gateway_zones=zones, sold_quantity=q, currency='USD', sensor_landed=sensor_landed,
                gateway_landed_allocated=gateway_landed, initial_import_gst_cash=initial_hardware*gst,
                financing=finance, commissioning=commissioning, annual_service=annual,
                sales_admin_once=a['sales_admin_per_zone_once'],end_of_life_return=a['end_of_life_return_per_zone'],
                expected_replacement_3y=replacements, planned_battery_3y=battery, fixed_nre=nre,
                variable_3y_ex_recoverable_gst=variable, fully_allocated_3y_ex_gst=total,
                consumer_3y_cost_including_10pct_gst_scenario=total*(1+gst),
                total_aud_ex_gst=total/cfg['fx']['usd_per_aud'])


def retail_bundle(cfg, cost, retail, channel):
    """Hypothetical price including entire 3y service; no separate service revenue."""
    if channel not in ('direct','dealer'):
        raise ValueError('channel')
    a=cfg['assumptions']
    net=finite(retail)/(1+a['gst_rate'])*(1-a[channel+'_fee_rate'])
    if net<=0:
        raise ValueError('zero revenue')
    total=cost['fully_allocated_3y_ex_gst']
    return dict(route=cost['route'], gateway_zones=cost['gateway_zones'], retail=retail, channel=channel,
                net_receipts=net, contribution=net-total, margin=(net-total)/net,
                break_even_including_gst=total*(1+a['gst_rate'])/(1-a[channel+'_fee_rate']),
                price_for_30pct_margin_including_gst=total*(1+a['gst_rate'])/(0.7*(1-a[channel+'_fee_rate'])))


def point_reference(wet_g, dry_g, volume_cm3, water_density_g_cm3=0.9982):
    wet=finite(wet_g,0.001); dry=finite(dry_g,0.001); volume=finite(volume_cm3,0.001)
    rho=finite(water_density_g_cm3,0.95,1.05)
    if wet<dry:
        raise ValueError('negative water mass')
    theta=(wet-dry)/volume/rho
    if theta>1:
        raise ValueError('impossible water fraction')
    return dict(gravimetric=(wet-dry)/dry, bulk_density_g_cm3=dry/volume, theta=theta)


def wilson_lower(successes, total, z=1.96):
    if isinstance(total,bool) or not isinstance(total,int) or total<1 or isinstance(successes,bool) or not isinstance(successes,int) or not 0<=successes<=total:
        raise ValueError('counts')
    p=successes/total
    return (p+z*z/(2*total)-z*math.sqrt(p*(1-p)/total+z*z/(4*total*total)))/(1+z*z/total)


def calibration_counts(p):
    strata=p['textures']*p['salinity_levels']*p['temperatures']
    dev=strata*p['development_batches_per_stratum']
    hold=strata*p['holdout_batches_per_stratum']
    visits=(dev+hold)*p['moisture_states']*p['wet_dry_directions']
    iid=(1.96*p['planning_residual_sd_theta']/p['bias_ci_half_width_theta'])**2
    effect=1+(p['moisture_states']*p['wet_dry_directions']-1)*p['within_cluster_rho']
    return dict(strata=strata, independent_development_packs=dev, independent_holdout_packs=hold,
                visits_per_family=visits, independent_probe_units_per_family=p['probes_per_family'],
                bias_iid_planning_n=math.ceil(iid), illustrative_cluster_design_effect=effect,
                illustrative_adjusted_visits=math.ceil(iid*effect),
                nominal_holdout_effective_n=hold*p['moisture_states']*p['wet_dry_directions']/effect,
                trend_33_of_36_wilson_lower=wilson_lower(33,36),
                trend_34_of_36_wilson_lower=wilson_lower(34,36),
                status='PLANNING_ARITHMETIC_NOT_POWER_PROOF_OR_VALIDATION')
