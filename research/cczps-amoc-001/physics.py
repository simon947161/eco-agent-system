"""Dimensionless experiments. No observed inputs."""
from math import sqrt, isfinite
from statistics import mean
from reuse import contours, need

DESIGN = {'base':(1,.5),'A':(.65,.8),'B':(1.3,.3),'linear':(1,None)}


def scalar(k,b,x,h=.001,T=20,tol=.01):
    def rhs(z):
        return -k*z if b is None else -k*z*(1-z/b)*(1-z/(2*b))
    hit = 0 if abs(x)<=tol else None
    for i in range(round(T/h)):
        a = rhs(x)
        c = rhs(x+h*a/2)
        d = rhs(x+h*c/2)
        e = rhs(x+h*d)
        x += h*(a+2*c+2*d+e)/6
        if hit is None and abs(x)<=tol:
            hit = (i+1)*h
    need(isfinite(x),'NONFINITE')
    return x,hit


def equilibria(p):
    # x is salinity anomaly, y thermal anomaly. f<0 is thermal.
    def residual(f):
        return 2*p/(1+6*abs(f))-1/(1+abs(f))-.2*f
    roots = []
    for lo,hi in [(-3,-.55),(-.55,0),(0,2)]:
        need(residual(lo)*residual(hi)<0,'BRACKET')
        for _ in range(60):
            m = (lo+hi)/2
            if residual(m)*residual(lo)>0:
                lo=m
            else:
                hi=m
        roots.append((p/(1+6*abs(m)),1/(1+abs(m)),m))
    return roots


def rate(x,y,f):
    s = 1 if f>0 else -1
    a,b = -1/6-abs(f)-10*s*x,5*s*x
    c,d = -10*s*y,-1-abs(f)+5*s*y
    return -(a+d+sqrt(max(0,(a-d)**2+4*b*c)))/2


def box(p,ramp,z,h,T,tol):
    target = equilibria(p)[0]
    x,y,_ = equilibria(1)[0] if ramp else target
    x += z
    hit = 0 if not ramp and abs(z)<=tol else None
    budget = 0
    def rhs(t,u,v):
        P = 1+(p-1)*min(t/ramp,1) if ramp else p
        flow = abs(2*u-v)/.2
        return (P-u)/6-flow*u,1-v-flow*v
    for i in range(round(T/h)):
        t = i*h
        a,b = rhs(t,x,y)
        c,d = rhs(t+h/2,x+h*a/2,y+h*b/2)
        e,g = rhs(t+h/2,x+h*c/2,y+h*d/2)
        j,l = rhs(t+h,x+h*e,y+h*g)
        old = x
        x += h*(a+2*c+2*e+j)/6
        y += h*(b+2*d+2*g+l)/6
        budget = max(budget,abs((x-old)/h-(a+2*c+2*e+j)/6))
        if (i+1)*h>=ramp:
            if (x-target[0])**2+(y-target[1])**2>tol**2:
                hit=None
            elif hit is None:
                hit=(i+1)*h
    need(isfinite(x+y),'NONFINITE')
    return x,y,hit,budget


def sweep(check):
    rows,metrics=[],[]
    cases = [(name,1,0) for name in DESIGN]+[
        ('box',p,r) for p in (.9,1,1.1) for r in ((0,1,5) if p!=1 else (0,))]
    for name,p,r in cases:
        for T in (4,20):
            for tol in (.01,.02):
                check()
                full=[]
                for i in range(-80,81):
                    z=i/80
                    if name=='box':
                        x,y,hit,err=box(p,r,z,.01,T,tol)
                        strong,_,weak=equilibria(p)
                        local=rate(*strong)
                        alt=(x-weak[0])**2+(y-weak[1])**2<=tol**2
                        score=2*x-y
                    else:
                        local,b=DESIGN[name]
                        x,hit=scalar(local,b,z,.01,T,tol)
                        alt=b is not None and abs(x-2*b)<=tol
                        score=x-b if b else -1
                        y=err=None
                    state='return' if hit is not None else 'alternate_near' if alt else 'unresolved'
                    full.append(dict(model=name,P=p,ramp=r,T=T,tol=tol,z=z,x=x,y=y,
                                     hit=hit,state=state,residual=err,contrast=score))
                rows.extend(full)
                for n in (40,80,160):
                    part=full[::160//n]
                    times=[v['hit'] for v in part if v['hit'] is not None]
                    missed=[abs(v['z']) for v in part if v['hit'] is None]
                    roots=contours([v['z'] for v in part],[v['contrast'] for v in part])
                    metrics.append(dict(model=name,P=p,ramp=r,T=T,tol=tol,n=n+1,
                        local=local,conditional=mean(times) if times else None,
                        returned=len(times)/len(part),censored=len(missed),
                        near_alt=sum(v['state']=='alternate_near' for v in part),
                        min_nonreturn=min(missed,default=None),resolution=2/n,
                        sign_crossings=roots['roots_m']))
    return rows,metrics

