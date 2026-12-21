"""DESF P1: reuse pinned public kernels; construct synthetic inputs only."""
import hashlib
import importlib.abc
import importlib.machinery
import json
import math
import sys
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMPORTED = {}

def require(ok, detail):
    if not ok:
        raise AssertionError(detail)

def load_runtime(root):
    root = Path(root).resolve()
    expected = json.loads((HERE/"runtime_sources.json").read_text(encoding="utf-8"))["git_blobs"]
    class Loader(importlib.machinery.SourceFileLoader):
        def get_code(self, fullname):
            path = Path(self.path)
            name = path.relative_to(root).as_posix()
            raw = path.read_bytes().replace(b"\r\n", b"\n")
            blob = hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
            require(expected.get(name) == blob, "PINNED_SOURCE_MISMATCH:"+name)
            IMPORTED[name] = {"git_blob": blob, "sha256": hashlib.sha256(raw).hexdigest()}
            return compile(raw, str(path), "exec")
    class Finder(importlib.abc.MetaPathFinder):
        def find_spec(self, fullname, path=None, target=None):
            if fullname != "cczps_lite" and not fullname.startswith("cczps_lite."):
                return None
            spec = importlib.machinery.PathFinder.find_spec(fullname, path)
            require(spec is not None, "MISSING_RUNTIME_MODULE:"+fullname)
            if spec.origin and spec.origin.endswith(".py"):
                require(Path(spec.origin).resolve().is_relative_to(root), "MODULE_OUTSIDE_PINNED_ROOT")
                spec.loader = Loader(fullname, spec.origin)
            return spec
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(root))
    sys.meta_path.insert(0, Finder())
    from cczps_lite.integration.earth_system_coupling import models as m
    from cczps_lite.integration.earth_system_coupling import state as st
    from cczps_lite.integration.earth_relations.coupling import CoupledPorts
    from cczps_lite.integration.earth_relations.graph import sandbox_graph
    def denied(*args, **kwargs):
        raise AssertionError("REAL_DATA_INITIALIZER_FORBIDDEN")
    for name in ("initial_state", "context_state", "context_snapshot", "public_baseline"):
        setattr(m, name, denied)
    return m, st, CoupledPorts, sandbox_graph

def contours(x, values, eps=1e-10):
    require(len(x) == len(values) >= 2, "CONTOUR_SHAPE")
    require(all(math.isfinite(v) for v in x), "CONTOUR_COORDINATE")
    require(all(b > a for a,b in zip(x,x[1:])), "CONTOUR_ORDER")
    require(all(v is not None and math.isfinite(v) for v in values), "CONTOUR_MISSING_OR_NONFINITE")
    signs = [0 if abs(v) <= eps else (1 if v > 0 else -1) for v in values]
    roots = [a for a,s in zip(x,signs) if s == 0]
    plateaus = []
    for i in range(len(x)-1):
        if signs[i] == signs[i+1] == 0:
            plateaus.append([x[i],x[i+1]])
        elif signs[i]*signs[i+1] < 0:
            roots.append(x[i]-values[i]*(x[i+1]-x[i])/(values[i+1]-values[i]))
    if all(s == 0 for s in signs):
        roots = []
        plateaus = [[x[0],x[-1]]]
        status = "FLAT_ON_LEVEL"
    else:
        status = "ROOTS_OR_PLATEAUS" if roots or plateaus else "EMPTY_NO_CROSSING"
    unique = []
    for r in sorted(roots):
        if not unique or abs(r-unique[-1]) > 1e-7:
            unique.append(r)
    components = sum(s == 1 and (i == 0 or signs[i-1] != 1) for i,s in enumerate(signs))
    return {"roots_m": unique, "plateaus_m": plateaus, "status": status,
            "positive_components": components, "support_m": [x[0],x[-1]],
            "outside_centre_support": "UNKNOWN_NOT_EXTRAPOLATED"}

def contour_speed(temporal_derivative, gradient):
    if abs(gradient) <= 1e-12:
        return {"status": "NOT_IDENTIFIABLE", "m_s": None}
    return {"status": "LOCAL_DIAGNOSTIC", "m_s": -temporal_derivative/gradient}

def configuration(m, sid, n):
    c = m.default_config()
    c.update(grid_n=n,length_m=400.,steps=n*n//4,dt_s=100/(n*n//4),
             ta_k=298.,ts_offset_k=0.,water_kg_m2=50.,wind_m_s=0.,
             rain_kg_m2_s=0.,radiation_w_m2=0.,diffusivity_m2_s=0.)
    if sid=="S02":c.update(rain_kg_m2_s=.002,radiation_w_m2=100.)
    if sid=="S03":c.update(water_kg_m2=149.5,rain_kg_m2_s=.01)
    if sid=="S04":c.update(diffusivity_m2_s=1.,surface_heat_capacity=10000.)
    if sid=="S05":c.update(rain_kg_m2_s=.01)
    if sid in ("S06","S07","S08"):
        c["surface_heat_capacity"]=10000.
        c["radiation_w_m2"]={"S06":-60.,"S07":60.,"S08":-40.}[sid]
    if sid in ("S10","S11"):
        c.update(wind_m_s=3.,rain_kg_m2_s=2e-5,radiation_w_m2=100.,diffusivity_m2_s=0.)
    m.validate_config(c)
    return c

def make_state(m, st, c, sid):
    n=c["grid_n"];dx=400/n;x=[(i+.5)*dx for i in range(n)]
    grid=st.Grid.strip(n,400.);ts=[298.]*n;water=[c["water_kg_m2"]]*n
    sinc=math.sin(math.pi/(2*n))/(math.pi/(2*n))
    if sid=="S04":ts=[298+4*sinc*math.cos(math.pi*z/400) for z in x]
    if sid=="S05":water=[40+.1*z for z in x]
    if sid in ("S06","S07"):
        a=.1 if sid=="S06" else -.5
        ts=[298+((z-200)/100)**2+dx*dx/120000+a for z in x]
    if sid=="S08":ts=[298.2]*n
    if sid in ("S10","S11"):ts=[300+sinc*math.cos(math.pi*z/400) for z in x]
    vals={"ta":[298.]*n,"ts":ts,"q":[.009]*n,"water":water,"pressure":[100000.]*n,
          "u":[c["wind_m_s"]]*n,"v":[0.]*n,"rain":[c["rain_kg_m2_s"]]*n,
          "rn":[c["radiation_w_m2"]]*n,"evap":[0.]*n,"runoff":[0.]*n}
    h=st.digest({"config":c,"scenario":sid,"values":vals,"protocol":"DESF-P1-1"})
    state=st.State(m.field(k,v,grid,m.time_window(0,c["dt_s"]),h) for k,v in vals.items())
    return state,x

def values(s):
    return {k:list(f.values) for k,f in s.fields.items()}

def independent_ledger(m,c,old,state,ports,info):
    new=values(state);n=c["grid_n"];dt=c["dt_s"];dx=400/n
    M=c["pressure_pa"]/(m.RD*c["ta_k"])*c["mixing_height_m"];Ca=M*m.CP;Cs=c["surface_heat_capacity"]
    wr=[];er=[];diffs=[];Bs=[];Vs=[]
    for i in range(n):
        E=ports.last_exchange["evap"][i];H=ports.last_exchange["sensible"][i]
        ta_mid=old["ta"][i]+(H/Ca-(old["ta"][i]-298)/c["relaxation_time_s"])*dt/2
        q_mid=old["q"][i]+(E/M-(old["q"][i]-.009)/c["relaxation_time_s"])*dt/2
        B=-Ca*((old["ta"][i]-298)+(ta_mid-298))*dt/(2*c["relaxation_time_s"])
        V=M*((old["q"][i]-.009)+(q_mid-.009))*dt/(2*c["relaxation_time_s"])
        lap=(old["ts"][max(0,i-1)]-2*old["ts"][i]+old["ts"][min(n-1,i+1)])/dx**2
        D=Cs*c["diffusivity_m2_s"]*lap
        deltaW=new["water"][i]-old["water"][i]+M*(new["q"][i]-old["q"][i])
        deltaU=Cs*(new["ts"][i]-old["ts"][i])+Ca*(new["ta"][i]-old["ta"][i])+m.LV*M*(new["q"][i]-old["q"][i])
        wr.append(deltaW-((old["rain"][i]-new["runoff"][i])*dt-V))
        er.append(deltaU-((old["rn"][i]+D)*dt+B-m.LV*V))
        diffs.append(D);Bs.append(B);Vs.append(V)
    require(max(map(abs,wr))<1e-8,"INDEPENDENT_WATER_CONSERVATION")
    require(max(map(abs,er))<1e-5,"INDEPENDENT_ENERGY_CONSERVATION")
    require(max(abs(a-b) for a,b in zip(Bs,info["boundary_heat_j_m2"]))<1e-7,"BOUNDARY_HEAT_RECONSTRUCTION")
    require(max(abs(a-b) for a,b in zip(Vs,info["vented_water_kg_m2"]))<1e-12,"VENTILATION_RECONSTRUCTION")
    pairs=info["exchange_ledger"]
    for a,b in [("surface_water_out_kg_m2","air_water_in_kg_m2"),
                ("surface_sensible_out_j_m2","air_sensible_in_j_m2"),
                ("surface_latent_out_j_m2","air_latent_in_j_m2")]:
        require(pairs[a]==pairs[b],"UNPAIRED_EXCHANGE")
    return {"water_signed_kg_m2":wr,"energy_signed_J_m2":er,
            "water_area_mean_kg_m2":math.fsum(wr)/n,"energy_area_mean_J_m2":math.fsum(er)/n,
            "lateral_area_mean_W_m2":math.fsum(diffs)/n}

def diagnostic(sid,s):
    v=values(s)
    if sid=="S05":return [(w-60)/20 for w in v["water"]]
    return [t-(298.5 if sid=="S04" else 298.) for t in v["ts"]]

def run_physical(m,st,CoupledPorts,graph,c,sid,n):
    state,x=make_state(m,st,c,sid);initial=values(state);ports=CoupledPorts(state,c)
    plan=graph.plan(("water","heat"))
    require(plan["order"].count("coupled")==1,"DUPLICATED_PHYSICAL_FACTOR")
    trace=[];cumw=[];cume=[];runoff=[0.]*n
    first=contours(x,diagnostic(sid,state))
    for j in range(c["steps"]):
        cp=state.checkpoint();clocks=(ports.air.current_time,ports.land.current_time);old=values(state)
        try:
            info=ports.step()
            require(info["water_residual_kg_m2"]<1e-8 and info["energy_residual_j_m2"]<1e-5,"NATIVE_CONSERVATION")
            ledger=independent_ledger(m,c,old,state,ports,info)
            require(info["port_clocks_s"]==[(j+1)*c["dt_s"]]*2,"PORT_CLOCK_DRIFT")
            cumw.append(ledger["water_area_mean_kg_m2"]);cume.append(ledger["energy_area_mean_J_m2"])
            require(abs(math.fsum(cumw))<1e-7 and abs(math.fsum(cume))<1e-3,"CUMULATIVE_CONSERVATION")
            for i,r in enumerate(state.fields["runoff"].values):runoff[i]+=r*c["dt_s"]
            contour=contours(x,diagnostic(sid,state))
            trace.append({"step":j+1,"time_s":(j+1)*c["dt_s"],"iterations":info["iterations"],
                          "native_water_residual_kg_m2":info["water_residual_kg_m2"],
                          "native_energy_residual_J_m2":info["energy_residual_j_m2"],
                          "independent":ledger,"contour":contour})
            for k,f in list(state.fields.items()):
                if k not in ("evap","runoff"):
                    state.put(replace(f,time=m.time_window((j+1)*c["dt_s"],c["dt_s"])))
        except Exception:
            state.reset(cp);ports.air.kernel.reset(clocks[0]);ports.land.kernel.reset(clocks[1]);ports.last_exchange=None
            raise
    final=values(state);last=trace[-1]["contour"];checks={};comparisons={}
    if sid in ("S01","S02","S03"):
        exactw=min(150,initial["water"][0]+c["rain_kg_m2_s"]*100)
        exactt=initial["ts"][0]+c["radiation_w_m2"]*100/c["surface_heat_capacity"]
        ew=max(abs(w-exactw) for w in final["water"]);et=max(abs(t-exactt) for t in final["ts"])
        require(ew<1e-9 and et<1e-9,"ANALYTIC_UNIFORM_BALANCE")
        checks.update(water_Linf_kg_m2=ew,temperature_Linf_K=et)
        comparisons={"point_balance_water_error_kg_m2":0.,"point_balance_temperature_error_K":0.,
                     "persistence_water_error_kg_m2":abs(exactw-initial["water"][0]),
                     "persistence_temperature_error_K":abs(exactt-initial["ts"][0])}
        if sid=="S03":
            error=max(abs(q-.5) for q in runoff);require(error<1e-9,"ANALYTIC_RUNOFF")
            checks["runoff_Linf_kg_m2"]=error
    if sid=="S04":
        exact=[298+(t-298)*math.exp(-(math.pi/400)**2*100) for t in initial["ts"]]
        error=max(abs(a-b) for a,b in zip(final["ts"],exact))
        cap={4:.002,8:.0006,16:.00016}[n];require(error<cap,"DIFFUSION_ANALYTIC_LIMIT")
        checks["temperature_Linf_K"]=error
        comparisons["no_transport_point_balance_Linf_K"]=max(abs(a-b) for a,b in zip(initial["ts"],exact))
        comparisons["analytic_cell_average_K"]=exact
    if sid=="S05":
        require(len(last["roots_m"])==1,"LINEAR_ROOT_COUNT")
        error=abs(last["roots_m"][0]-190.);require(error<1e-7,"LINEAR_ROOT")
        gradient=(diagnostic(sid,state)[1]-diagnostic(sid,state)[0])/(x[1]-x[0])
        speed=contour_speed(.01/20,gradient);require(abs(speed["m_s"]+.1)<1e-10,"LINEAR_SPEED")
        low=contours(x,[(w-60-.2)/20 for w in final["water"]])["roots_m"][0]
        high=contours(x,[(w-60+.2)/20 for w in final["water"]])["roots_m"][0]
        band=sorted([low,high]);require(max(abs(a-b) for a,b in zip(band,[188.,192.]))<1e-7,"BOUND_UNCERTAINTY")
        checks.update(root_error_m=error,speed=speed,bounded_root_interval_m=band)
        comparisons={"point_balance_exact_root_m":190.,"persistence_root_error_m":10.,
                     "contour_increment_over_exact_point_balance":"NONE"}
    if sid in ("S06","S07"):
        expected=(1,2) if sid=="S06" else (2,1)
        require((first["positive_components"],last["positive_components"])==expected,"SPLIT_MERGE_COMPONENTS")
        reference=[200-100*math.sqrt(.5),200+100*math.sqrt(.5)]
        roots=last["roots_m"] if sid=="S06" else first["roots_m"]
        require(len(roots)==2,"QUADRATIC_ROOT_COUNT")
        err=max(abs(a-b) for a,b in zip(roots,reference))
        require(err<=400/n/2,"QUADRATIC_ROOT_RESOLUTION")
        checks.update(components_start_end=list(expected),analytic_roots_m=reference,root_Linf_m=err)
    if sid=="S08":
        require(first["positive_components"]==1 and last["positive_components"]==0 and not last["roots_m"],"EMPTY_EVENT")
        require(any(t["contour"]["status"]=="FLAT_ON_LEVEL" for t in trace),"MISSING_FLAT_TRANSITION")
        checks["positive_components_start_end"]=[1,0]
    if sid=="S09":
        speed=contour_speed(0.,0.)
        require(first["status"]==last["status"]=="FLAT_ON_LEVEL" and speed["m_s"] is None,"FLAT_SPEED")
        checks["speed"]=speed
    return {"config":c,"initial_values":initial,"final_values":final,"initial_contour":first,
            "trace":trace,"checks":checks,"baseline_comparison":comparisons,"physical_steps":c["steps"],
            "native_port_calls":ports.calls,"graph_plan":plan,
            "cumulative_water_signed_kg_m2":math.fsum(cumw),"cumulative_energy_signed_J_m2":math.fsum(cume)}

def guards(m,st,CoupledPorts,graph,c,n):
    records=[];physical_attempts=0;port_calls=0
    def rejection(label,call,code):
        try:call()
        except st.Rejection as e:
            require(e.code==code,label+":"+e.code)
            records.append({"check":label,"expected":code,"actual":e.code,"status":"PASS"})
        else:raise AssertionError("CONTROL_ACCEPTED:"+label)
    s,x=make_state(m,st,c,"S11");f=s.fields["rain"]
    rejection("unit",lambda:replace(f,unit="mm/month").validate(),"UNIT_MISMATCH")
    rejection("observation_provenance",lambda:replace(f,kind="OBSERVED_STATE").validate(),"SYNTHETIC_AS_OBSERVATION")
    rejection("time",lambda:st.State([replace(f,time=m.time_window(1,c["dt_s"]))]).require(("rain",),time=f.time),"TIME_MISMATCH")
    rejection("support",lambda:st.State([replace(f,grid=replace(f.grid,id="different"))]).require(("rain",),grid=f.grid),"SPATIAL_MISMATCH")
    ports=CoupledPorts(s,c);before=s.hash()
    rejection("port_dt",lambda:ports.air.step(c["dt_s"]+1),"LOCAL_CLOCK_MISMATCH")
    require(s.hash()==before and ports.air.current_time==0.,"CLOCK_REJECTION_ROLLBACK")
    for fault in ("nonconvergence","late_air_exception","after_commit_exception"):
        state,_=make_state(m,st,c,"S11");cfg=dict(c)
        if fault=="nonconvergence":cfg["max_iterations"]=1
        p=CoupledPorts(state,cfg);cp=state.checkpoint();before=state.inspect();h=state.hash()
        clocks=(p.air.current_time,p.land.current_time);expected="NON_CONVERGENCE" if fault=="nonconvergence" else "INJECTED_"+fault
        # Scope includes forcing synchronization, before the kernel proposal.
        state.put(replace(state.fields["rain"],values=(.003,)*n,lineage=("SYNTHETIC_FAULT_PULSE",)))
        forcing_hash=state.hash()
        if fault=="late_air_exception":
            original=p.air.step
            def injected(dt):
                original(dt)
                raise RuntimeError(expected)
            p.air.step=injected
        caught=None
        try:
            physical_attempts+=1
            p.step()
            if fault=="after_commit_exception":raise RuntimeError(expected)
        except Exception as e:
            caught=e.code if isinstance(e,st.Rejection) else str(e)
            if fault!="after_commit_exception":
                require(state.hash()==forcing_hash and (p.air.current_time,p.land.current_time)==clocks,"NATIVE_PORT_ROLLBACK_FAILED")
            state.reset(cp);p.air.kernel.reset(clocks[0]);p.land.kernel.reset(clocks[1]);p.last_exchange=None
        require(caught==expected,"UNEXPECTED_ROLLBACK_EXCEPTION:"+str(caught))
        require(state.inspect()==before and state.hash()==h and (p.air.current_time,p.land.current_time)==clocks,"ROLLBACK_FAILED")
        port_calls+=p.calls
        records.append({"check":fault,"expected":expected,"actual":caught,"state_hash_before":h,
                        "state_hash_after":state.hash(),"full_state_equal":state.inspect()==before,
                        "native_rollback_checked":fault!="after_commit_exception",
                        "port_clocks_before":clocks,"port_clocks_after":[p.air.current_time,p.land.current_time],
                        "status":"PASS"})
    return {"controls":records,"physical_attempts":physical_attempts,"physical_steps":0,
            "committed_steps_before_intentional_rollback":1,
            "native_port_calls":port_calls,"note":"Three intentional physical fault attempts; after_commit completes one step then restores it."}

def uncertainty(m,st,graph,c,n):
    state,x=make_state(m,st,c,"S12");f=state.fields["water"];target=st.Grid.strip(n//2,400.)
    diag=st.remap(replace(f,uncertainty=(1.,)*n),target)
    full=st.remap(replace(f,uncertainty=(1.,)*n,covariance=tuple((1.,)*n for _ in range(n))),target)
    unknown=st.remap(f,target)
    d=max(abs(u-math.sqrt(.5)) for u in diag.uncertainty)
    r=max(abs(u-1) for u in full.uncertainty)
    require(d<1e-10 and r<1e-10 and all(u is None for u in unknown.uncertainty),"UNCERTAINTY_PROPAGATION")
    controls=[];e=graph.edges["water_hot"]
    variants=[("unit",replace(e,source_unit="mm/month"),"UNIT_CONVERSION_UNSUPPORTED"),
              ("clock",replace(e,clock="annual"),"TIME_SUPPORT_MISMATCH"),
              ("support",replace(e,source_scope="point"),"SPATIAL_MISMATCH"),
              ("association",graph.edges["enso_rain_claim"],"UNSUPPORTED_NUMERIC_LINK"),
              ("promotion",replace(graph.edges["enso_rain_claim"],relation="DECLARED_PROCESS_DEPENDENCY"),"CONTEXT_CANNOT_FORCE")]
    for label,edge,expected in variants:
        actual=graph.admission(edge);require(actual==expected,"GRAPH_CONTROL:"+label)
        controls.append({"check":label,"actual":actual,"status":"PASS"})
    broken=graph.with_edge(replace(graph.edges["evap_exchange"],revoked=True))
    try:broken.plan(("water",))
    except st.Rejection as e:require(e.code=="PHYSICAL_CLOSURE_REQUIRED","LEDGER_REJECTION");controls.append({"check":"missing_ledger","actual":e.code,"status":"PASS"})
    else:raise AssertionError("INCOMPLETE_LEDGER_ACCEPTED")
    for label,xx,v in [("missing",x,[None]+[1.]*(n-1)),("nonfinite",x,[float("nan")]+[1.]*(n-1)),("unordered",list(reversed(x)),[1.]*n)]:
        try:contours(xx,v)
        except AssertionError as e:controls.append({"check":label,"actual":str(e),"status":"PASS"})
        else:raise AssertionError("BAD_CONTOUR_ACCEPTED:"+label)
    return {"uncertainty":{"independent_sigma":list(diag.uncertainty),"correlated_sigma":list(full.uncertainty),
                           "unknown_sigma":list(unknown.uncertainty),"max_error":max(d,r)},
            "controls":controls,"physical_steps":0,"native_port_calls":0}

def execute(root,sid,n):
    m,st,CoupledPorts,sandbox_graph=load_runtime(root)
    c=configuration(m,sid,n);graph=sandbox_graph(extra=0)
    if sid=="S11":out=guards(m,st,CoupledPorts,graph,c,n)
    elif sid=="S12":out=uncertainty(m,st,graph,c,n)
    else:out=run_physical(m,st,CoupledPorts,graph,c,sid,n)
    return {"case":sid+"_n"+str(n),"scenario":sid,"cells":n,"status":"PASS",
            "science":"PENDING","real_data_admitted":False,"forecast_skill":None,
            "imported_sources":IMPORTED,**out}
