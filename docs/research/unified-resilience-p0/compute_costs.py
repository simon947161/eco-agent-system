"""Deterministic scenario arithmetic; no hardware measurement or network access."""
import csv,datetime as dt,json,math
from pathlib import Path
HERE=Path(__file__).resolve().parent

def calculate(a):
    def annual(w):return w*a['hours_per_year']/1000
    common=sum(a['common_capex_aud'].values()); rows=[]
    for n in a['nodes']:
        grid=(n['wall_w']+a['network_wall_w'])/a['ups_efficiency']+a['ups_standby_w']
        energy=annual(grid);cost=energy*a['tariff_aud_per_kwh'];capex=common+n['node_capex_aud']
        low=(n['wall_range_w'][0]+a['network_wall_range_w'][0])/a['ups_efficiency_range'][1]+a['ups_standby_range_w'][0]
        high=(n['wall_range_w'][1]+a['network_wall_range_w'][1])/a['ups_efficiency_range'][0]+a['ups_standby_range_w'][1]
        row={'node':n['id'],'node_wall_w_assumed':n['wall_w'],'network_wall_w_assumed':a['network_wall_w'],'grid_w_including_ups':grid,'annual_kwh':energy,'annual_energy_aud':cost,'capex_aud':capex,'annual_energy_low_aud':annual(low)*min(a['tariff_sensitivity']),'annual_energy_high_aud':annual(high)*max(a['tariff_sensitivity'])}
        for years in [3,5]:
            battery=sum(y<=years for y in a['battery_replacement_years'])*a['battery_service_allowance_aud']
            row[f'tco_{years}y_aud']=capex+years*cost+battery
            row[f'tco_{years}y_low_aud']=capex+years*row['annual_energy_low_aud']+battery
            row[f'tco_{years}y_high_aud']=capex+years*row['annual_energy_high_aud']+battery
        row['five_year_hot_battery_extra_aud']=a['battery_service_allowance_aud'] # years 2,4 versus year 3
        rows.append(row)
    cell=a['optional_cellular']; ccap=cell['router_quote_aud']+cell['accessories_allowance_aud']
    cenergy=annual(cell['assumed_router_wall_w']/a['ups_efficiency'])*a['tariff_aud_per_kwh']
    cellout={'capex_aud':ccap,'annual_plan_aud':12*cell['monthly_iot_plan_aud'],'annual_energy_aud':cenergy}
    for years in [3,5]:cellout[f'incremental_{years}y_aud']=ccap+years*(cellout['annual_plan_aud']+cenergy)
    gpu=a['optional_gpu_ups'];genergy=annual(gpu['assumed_no_load_w'])*a['tariff_aud_per_kwh']
    gpuout={'annual_overhead_aud':genergy,**{f'incremental_{y}y_aud':gpu['quote_aud']+genergy*y+gpu['battery_allowance_aud'] for y in [3,5]}}
    old=(4*350+20*80)/24;new=(4*350+20*3)/24+12
    duty={'assumed_compute_hours_daily':4,'assumed_active_w':350,'assumed_old_idle_w':80,'assumed_off_w':3,'assumed_new_box_w':12,'before_average_w':old,'after_average_w':new,'saved_kwh_year':annual(old-new),'saved_aud_year':annual(old-new)*a['tariff_aud_per_kwh'],'excludes':'differential UPS losses and capex; not GPU01 measurement or performance equivalence proof'}
    runtime=[{'model':'CP1600EPFCLCD','manufacturer_load_w':w,'manufacturer_minutes':m,'assumed_derating':0.7,'assumed_shutdown_reserve_min':2,'illustrative_ride_through_min':max(0,m*0.7-2),'is_gpu01_measurement':False} for w,m in [(500,9.7),(1000,2.6)]]
    return {'rows':rows,'optional_cellular':cellout,'optional_gpu_ups_overhead_only':gpuout,'gpu_duty_example':duty,'runtime_anchor_scenarios':runtime}

def main():
    a=json.loads((HERE/'cost_assumptions.json').read_text());out=calculate(a)
    # Independent unit anchors and monotonicity, not empirical validation.
    assert math.isclose(10*8760/1000,87.6)
    r=out['rows'][1];assert math.isclose(r['annual_kwh'],337.74666666666667)
    assert math.isclose(r['tco_3y_aud'],982.634)
    assert all(r['tco_5y_aud']>r['tco_3y_aud'] and r['annual_energy_low_aud']<r['annual_energy_aud']<r['annual_energy_high_aud'] for r in out['rows'])
    assert out['runtime_anchor_scenarios'][1]['illustrative_ride_through_min']==0
    assert math.isclose(out['optional_cellular']['annual_plan_aud'],173.64)
    out['validation']={'status':'PASS','scope':'arithmetic units, independent anchor, monotonicity, ranges, runtime reserve and monthly-to-annual billing only','calculated_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'wall_power_measurements':0,'network_requests':0}
    (HERE/'evidence/cost_results.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
    with (HERE/'evidence/cost_results.csv').open('w',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=out['rows'][0]);writer.writeheader();writer.writerows(out['rows'])
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
