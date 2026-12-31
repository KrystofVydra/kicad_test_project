"""Reproducible engineering scenarios, not a SPICE model. Python 3.9+, SI internally."""
import csv
from math import exp, log, sqrt
from pathlib import Path
import xml.etree.ElementTree as ET

here=Path(__file__).resolve().parent
parts={e.get("ref"):e.findtext("value").split()[0] for e in ET.parse(here/"netlist.xml").findall(".//comp")}
def val(ref):
    s=parts[ref]
    if 'u' in s:
        return float(s.replace('u','.'))*1e-6
    return float(s[:-1])*dict(M=1e6,k=1e3,n=1e-9,R=1)[s[-1]]
def r(*ns):
    return sum(val('R'+str(i)) for i in ns)
def write(name,header,rows):
    with (here/(name+'.csv')).open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(header.split())
        for row in rows:
            out.writerow([round(x,7) if isinstance(x,float) else x for x in row])

C=sum(val('C'+str(i)) for i in range(48,53))
L=val('L6')
def setpoint(ref,ratio,bias,t=0):
    a,b=r(39)*(1-t),r(40)*(1+t)
    return ratio*(ref+bias*a)*b/(a+b)
target=setpoint(1.235,31.85,1.3e-9)
print('U13 output low / typ / high:',*[round(s,3) for s in
      [setpoint(1.22,31.6,0,-.001),target,setpoint(1.255,32.2,30e-9,.001)]])
# SW1/2 released, RUN plug, OUT low. D10/D23 constant drops.
gf=1/r(45)+sum(1/r(i,i+1) for i in (12,14,16))
def bank(u,leak):
    return u*gf+max(0,u-.6)/r(48)+leak
def upstream(x):
    tp=max(0,x-.6)
    return (tp/r(84)+max(tp/r(41,42), (tp-12)/r(42))+
            x*(1/r(85)+1/r(86)+1/12.8e6)+3e-6)
def limit(v,x,ilim,eff):
    pk=ilim+v*150e-9/L
    ripple=(x+1-v)*(200e-9 if eff==.7 else 240e-9)/L
    # ADI p.9 steps 1-4. Below boundary use a triangular discontinuous-current estimate.
    avg=pk-ripple/2 if ripple<=pk else pk/2*((x+1-v)/v+1)/((x+1-v)/v+ripple/pk)
    return min(.014,avg*v*eff/x)
def base(v,external,logic=.005,led=0,sound=0,hv=False):
    mcu=3.10
    ilog=logic+mcu/r(10,11)+mcu/r(19,21,72)+mcu/(r(22,23,24) if external else r(22))
    ilog+=(led+int(sound>0))*mcu/r(65)+int(hv)*6*mcu/100000
    i5=led*(5-2)/r(64)+sound
    # Coil 5 ohms, diagnostic supply is switched VDD.
    direct=v/r(8,9)+(v-.6)/(r(57)+5)
    direct+=v/r(2,3) if external else v*(1/r(1)+1/r(81)+1/r(6,7))+1.35e-6
    return (ilog*3.3+i5*5)/(.85*v)+direct
def source(j,v,i):
    # j=0 means LS14250. Fixed efficiency scenario for J0 measured before D0.
    return i if j==0 else i*v/((j-.45)*.82)
def bisect(lo,hi,positive):
    for _ in range(34):
        mid=(lo+hi)/2
        if positive(mid): hi=mid
        else: lo=mid
    return (lo+hi)/2

def charge(v,j,ilim,eff,leak,cap,steps=1100):
    # Voltage integration avoids forward Euler overshoot near equilibrium.
    def flow(u):
        def demand(x):
            return max(0,(x-.6-u)/r(44))+upstream(x)
        x=bisect(u+.6,target,lambda a:demand(a)>limit(v,a,ilim,eff))
        return x, (x-.6-u)/r(44)-bank(u,leak), demand(x)*x/(v*eff)
    end=bisect(0,target-.6,lambda u:flow(u)[1]<0)
    idle=base(v,bool(j),hv=True)
    time=q=peak=0
    trace=[]
    d=.99*end/steps
    t95=t22=None
    for i in range(steps):
        u=(i+.5)*d
        x,ic,ib=flow(u)
        assert ic>0
        dt=(cap+val('C64')*(u>.6))*d/ic
        inp=source(j,v,idle+ib)
        for mark in (.95*end,22):
            if i*d<mark<=(i+1)*d:
                t=time+dt*(mark/d-i)
                if mark==22: t22=t
                else: t95=t
        if i%10==0 or i==steps-1:
            trace.append((j,v,time+dt/2,u,x-.6,ic*1000,inp*1000))
        time+=dt
        q+=inp*dt
        peak=max(peak,inp)
    return (end,t95,t22,time,q/time*1000,peak*1000,q/0.0036,flow(0)[0]-.6,
            source(j,v,idle+flow(end)[2])*1000),trace

traces=[]
rows=[]
for j,v in [(0,3.6),(0,3.1),(5,3.3),(12,3.3),(24,3.3),(30,3.3)]:
    for name,lim,eff,leak,c in [('typ',.025,.7,0,C),('low',.020,.56,0,C*1.2),
                               ('leak',.020,.56,145e-6,C*1.2),('high',.030,.7,0,C)]:
        row,trace=charge(v,j,lim,eff,leak,c)
        if name=='typ':
            finer,_=charge(v,j,lim,eff,leak,c,2200)
            assert abs(finer[3]/row[3]-1)<.001
        rows.append((name,j,v,*row))
        traces.extend((name,*t) for t in trace)
write('charging','case J0_V_or_0_for_J1 VDD_V TP3_final_V t95_s t22_s_to_99pct t99_s mean_mA max_cycle_avg_mA source_uAh TP2_initial_loaded_V hold_total_mA',rows)
write('traces','case J0_V_or_0_for_J1 VDD_V time_s TP3_V TP2_V cap_mA source_mA',traces)
write('consumption','J0_V_or_0_for_J1 VDD_V idle1_mA idle5_mA idle15_mA LED1_mA alarm_mA',
      [(j,v,*[source(j,v,base(v,bool(j),*a))*1000 for a in
              [(.001,),(.005,),(.015,),(.005,1),(.005,3,.030)]])
       for j,v in [(0,3.6),(5,3.3),(12,3.3),(24,3.3),(30,3.3)]])
off=3.6/r(1)+1.35e-6
print('OFF uA and mAh/10y',off*1e6,off*87660*1e3)
print('VDD tau ms',r(82)*sum(val('C'+str(i)) for i in (9,19,45))*1000)
print('ROT',*[r(i,21)/r(i,21,72) for i in [20,19,18]])
data=[]
for u,c,tol in [(24,C,0),(26.4,C*1.2,.01)]:
    for z in [0,5,10]:
        rr=r(56)*(1-tol)
        peak=u/(rr+z)
        data.append((u,c*1e6,z,peak,peak**2*rr,1000*(rr+z)*c,500*u*u*c,500*u*u*c*rr/(rr+z)))
write('pulses','U_V C_uF load_ohm I_bound_A P56_W tau_ms bank_mJ R56_mJ',data)
# Constant ON resistance only while C64 maintains adequate gate voltage.
dump=[]
for u,c,rr,cc in [(24,C,1,val('C64')),(26.4,C*1.2,1.05,2.2e-6)]:
    tau=(r(47)*rr+6)*c
    td=tau*log(u)
    tu=r(45)*rr*c*log(u)
    # 12 V ideal zener, instantaneous gate equilibrium. D23 reverse-biased.
    k=r(46)/r(46,48)
    tz=r(48)*cc*log((u-.6-12)/(12/k-12))
    def gate(t):
        return 12 if t<=tz else 12*exp(-(t-tz)/(r(46,48)*cc))
    print('TP3->1V active s, gate V, fallback s',td,gate(td),tu)
    for i in range(301):
        t=i/200
        dump.append((u,t,u*exp(-t/tau) if gate(t)>=4.5 else None,gate(t),u*exp(-t/(c*r(45)*rr))))
write('dump','U_V time_s TP3_active_V Vgs_Q8_V TP3_passive_V',dump)
