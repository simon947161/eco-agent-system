"""Build inventory from pinned receipts and audited support, not new observations."""
import csv
from admission import FIELDS,manifest,save,unit

m=manifest()
with open('coverage.csv') as f:
    coverage={r['variable']:r for r in csv.DictReader(f)}
rows=[]
for k,(src,u,op,z,bound,use) in FIELDS.items():
    sta=src=='station'
    rec=m['sources'][src]
    n=int(coverage[k]['months'])
    nature='observation' if sta else 'reanalysis estimate'
    if k=='midpoint':
        nature='derived station proxy'
    if use=='demand':
        nature='derived potential demand'
    if use=='state':
        nature='model layer state'
    direction={'PRCP':'in','precipitation':'in','shortwave_radiation':'down',
               'snowfall':'in; not SWE','et0_fao_evapotranspiration':'reference loss'}.get(k,'scalar')
    rows.append(dict(variable=k,source=src,vintage=rec['utc'],sha256=rec['sha256'],
        evidence='VERIFIED_OBSERVATION' if sta else 'QUALIFIED_REANALYSIS',nature=nature,
        access='FULL_ADMITTED' if n==120 else 'SAMPLE_ACQUIRED',use=use,
        gate='PASS' if n==120 else 'PARTIAL',months=n,unit=unit(k),native=u,operator=op,
        direction=direction,level=z,footprint='070217 point' if sta else 'ERA5 0.25 degree cell',
        clock='label day' if sta else ('UTC instant' if op=='mean' else 'preceding UTC hour'),
        rights='NODD CC0' if sta else 'CC BY 4.0 noncommercial API',
        limitation='clock and exposure uncertain' if sta else 'model dependence; possible shared inputs'))

for source,names,cls,foot,reason in [
    ('SLGA','texture porosity field_capacity wilting_point conductivity','STATIC_PROXY',
     'approx 90 m grid','attribute provenance, layers, footprint and uncertainty not established'),
    ('SMAP_L3_v6','surface_moisture','REMOTE_SENSING_PROXY','9 km posting','not field profile'),
    ('OzFlux_Tumbarumba','LE H G Rn actual_ET','NOT_ADMITTED','Bago forest tower',
     'incompatible footprint; instrument heights and QC not admitted'),
    ('HRS_410033','discharge','NOT_ADMITTED','approx 1890 km2','polygon and plot mapping unavailable'),
    ('unresolved','soil_water_profile rooting_depth soil_thickness land_cover vegetation terrain snow_storage interception storage_change irrigation run_on runoff drainage lateral_in lateral_out capillary_rise incoming_LW reflected_SW outgoing_LW energy_storage advection exports intervention assignment',
     'NOT_ADMITTED','unknown','no matched verified observation'),
    ('hypothesis','land_cover_effect','HYPOTHESIS_ONLY','undefined','no identification')]:
    for name in names.split():
        r=dict.fromkeys(rows[0],'unknown')
        r.update(variable=name,source=source,evidence=cls,footprint=foot,limitation=reason,
                 gate='BLOCKED',nature='candidate',use='none',rights='not cleared for ingestion',
                 access='BLOCKED' if source in ('unresolved','hypothesis') else 'METADATA_ONLY')
        rows.append(r)
save('inventory.csv',rows)
