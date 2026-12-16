"""Offline, deterministic, assumption-only counterfactuals. No control interfaces."""
from pathlib import Path
from math import cos, sin, pi, isclose, isfinite
import hashlib, json

ROOT = Path(__file__).resolve().parent
read = lambda name: json.loads((ROOT / name).read_text(encoding="utf8"))
digest = lambda name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()


def flexibility(p, mode):
    """One batch, integer jobs, earliest run vs delayed run; no job migration."""
    a,b,c,d = (p[k] for k in ('release_h','base_end_h','recovery_start_h','deadline_h'))
    assert 0 <= a < b <= c < d <= 24
    n, job, fixed = p['job_count'], p['one_job_kWh'], p['fixed_IT_kW']
    assert n > 0 and job > 0 and p['rebound_fraction'] >= 0
    start, stop = (c,d) if mode=='SHIFT' else (a,b)
    rows = []
    for t in range(24):
        count = n//(stop-start) + int(t-start < n%(stop-start)) if start<=t<stop else 0
        work = count * job
        extra = work * p['rebound_fraction'] if mode=='SHIFT' else 0
        it = fixed + work + extra
        cooling = it * p['cooling_kW_per_IT_kW']
        total = it + cooling + p['other_kW']
        ef = p['event_EF'] if a<=t<b else p['recovery_EF'] if c<=t else p['background_EF_kgCO2e_kWh']
        assert ef >= 0
        rows.append(dict(hour=t, jobs=count, IT_kW=it, cooling_kW=cooling, other_kW=p['other_kW'],
                         total_kW=total, energy_kWh=total, EF_kgCO2e_kWh=ef, kgCO2e=total*ef,
                         recovery_IT_kWh=work if t>=c else 0, rebound_IT_kWh=extra))
    peak = max(r['total_kW'] for r in rows)
    completed = sum(r['jobs'] for r in rows[:d])/n
    ok = peak <= p['facility_cap_kW'] and completed == 1
    return dict(hourly=rows,peak_kW=peak,kWh=sum(r['energy_kWh'] for r in rows),
                kgCO2e=sum(r['kgCO2e'] for r in rows),completion_if_run=completed,
                recovery_IT_kWh=sum(r['recovery_IT_kWh'] for r in rows),
                rebound_facility_kWh=sum(r['rebound_IT_kWh'] for r in rows)*(1+p['cooling_kW_per_IT_kW']),
                feasible=ok, admitted_completion=completed if ok else None)


def building(p, control):
    """1 h Euler step. Both schedules restore the same state before occupancy and day end."""
    temp = p['T_initial_C']
    cap = p['C_Wh_K']
    start,end = p['occupied_start'],p['occupied_end']
    assert min(cap,p['COP_heat'],p['COP_cool'])>0 and 1<=start<end<=23
    rows=[]
    for t in range(24):
        occupied = start<=t<end
        people = p['people'] if occupied else 0
        flow = people*p['vent_L_s_person']
        ua = p['UA_W_K'] + flow*p['rho_cp_J_L_K']
        assert 0 < ua/cap < 1
        out = p['outdoor_mean_C'] + p['diurnal_amplitude_C']*cos((t-15)*pi/12)
        sun = p['peak_solar_W']*max(0,sin((t-6)*pi/12))
        internal = people*p['person_W']
        passive = ua*(out-temp)+sun+internal
        target = p['T_initial_C'] if not control or occupied or t in (start-1,23) else None
        needed = 0 if target is None else (target-temp)*cap-passive
        hvac = max(-p['Q_limit_W'],min(p['Q_limit_W'],needed))
        next_temp = temp+(passive+hvac)/cap
        violation = lambda x:max(0,p['T_min_C']-x,x-p['T_max_C'])
        deviation = (violation(temp)+violation(next_temp))/2 if occupied else 0
        el = (max(hvac,0)/p['COP_heat']+max(-hvac,0)/p['COP_cool']+
              p['fan_W']*bool(occupied)+p['controller_W']*control)/1000
        rows.append(dict(hour=t,T_start_C=temp,T_end_C=next_temp,T_out_C=out,solar_W=sun,internal_W=internal,
                         effective_UA_W_K=ua,HVAC_W=hvac,people=people,vent_L_s=flow,kW=el,
                         discomfort_K_h=deviation))
        temp=next_temp
    dev=sum(r['discomfort_K_h'] for r in rows)
    return dict(hourly=rows,kWh=sum(r['kW'] for r in rows),peak_kW=max(r['kW'] for r in rows),
                discomfort_K_h=dev,vent_m3=sum(r['vent_L_s']*3.6 for r in rows),
                feasible=dev<1e-8 and isclose(temp,p['T_initial_C']))


def cooling(p, tech):
    dry,wet = p['dry_C'],p['wet_C']
    intercept,ds,ws,share,service = p['technology_PUE_at_26dry_17wet_slope_per_K_evap_share_service_m3'][tech]
    share *= p.get('evap_multiplier',1)
    pue = intercept + ds*(dry-26)+ws*(wet-17)+p.get('PUE_delta',0)
    it = p['IT_kWh']
    e = pue*it
    reject = e-p['export_kWh_th']-p['storage_kWh_th']
    assert 0<=share<=1 and wet<=dry and pue>=1 and reject>=0 and it>0 and p['cycles']>1
    evap = reject*share*3600/p['latent_kJ_kg']/p['density_kg_m3']
    drift = evap*p['drift_over_evap']
    blow = evap/(p['cycles']-1)-drift
    # Service water returns separately. Basin is steady for concentration calculation.
    assert blow>=0 and p['tank_change_m3']==0
    withdrawn = evap+drift+blow+service+p['tank_change_m3']
    consumed = evap+drift
    return dict(technology=tech, dry_C=dry, wet_C=wet, PUE=pue, EF_kgCO2e_kWh=p['EF'], facility_kWh=e,
                auxiliary_kWh=e-it,kgCO2e=e*p['EF'],rejected_kWh_th=reject,rejected_MWth=reject/p['hours']/1000,
                evaporative_kWh_th=reject*share,non_evaporative_kWh_th=reject*(1-share),
                recovery_lower_kWh_th=0,recovery_upper_kWh_th=min(reject*p['recovery_fraction_ceiling'],p['coincident_sink_kWh_th']),
                withdrawal_m3=withdrawn,consumption_m3=consumed,evaporation_m3=evap,blowdown_m3=blow,drift_m3=drift,
                discharge_m3=blow+service,service_m3=service,water_cap_pass=withdrawn<=p['water_cap_m3'],
                WUE_withdraw_L_kWh_IT=withdrawn*1000/it,WUE_consume_L_kWh_IT=consumed*1000/it,
                upstream_kWh=None,usable_heat_measured_kWh_th=None)


def scenarios(m,p):
    for case,delta in {'reference':{},**p['sensitivities']}.items():
        q = {**p,**delta}
        if m=='W1':
            modes={mode:flexibility(q,mode) for mode in ('BASE','SHIFT','FAILSAFE')}
            modes["FAILSAFE"]["reason"]="No trusted signal at release: pre-emptive return to BASE, never a mid-job reset."
            a,b=modes['BASE'],modes['SHIFT']
            modes['admitted_base_minus_shift']={k:a[k]-b[k] for k in ('peak_kW','kWh','kgCO2e')} if a['feasible'] and b['feasible'] else None
            yield case,modes
        elif m=='W2':
            a,b=building(q,False),building(q,True)
            ok = a['feasible'] and b['feasible'] and a['vent_m3']==b['vent_m3']
            yield case,dict(BASE=a,CONTROL=b,saving_pct=100*(1-b['kWh']/a['kWh']) if ok else None)
        else:
            for region,loc in p['regions'].items():
                v={**q,**loc,**delta}
                v['wet_C']+=delta.get('wet_C_delta',0)
                yield region+'_'+case,[cooling(v,t) for t in p['technology_PUE_at_26dry_17wet_slope_per_K_evap_share_service_m3']]


def run():
    params=read('assumptions.json')
    def finite(x):
        if isinstance(x,dict):return all(map(finite,x.values()))
        if isinstance(x,list):return all(map(finite,x))
        return x is not None and (not isinstance(x,(float,int)) or isfinite(x))
    if not finite(params):raise ValueError('Missing or non-finite model input')
    for name,link in read('evidence.json')['model_links'].items():
        out=dict(grade='SCENARIO_ONLY',observed_inputs=None,context_only=link,
                 sha256={k:digest(k) for k in ['assumptions.json','evidence.json','models.py']},
                 cases=dict(scenarios(name,params[name])))
        (ROOT/(name+'.json')).write_text(json.dumps(out,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n')

if __name__=='__main__':
    run()
