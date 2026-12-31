"""Reproducible engineering scenarios, not a SPICE model. Python 3.9+, SI internally."""
import csv
from math import exp, log, sqrt
from pathlib import Path
import xml.etree.ElementTree as ET

here=Path(__file__).resolve().parent
parts={e.get("ref"):e.findtext("value").split()[0] for e in ET.parse(here/"netlist.xml").findall(".//comp")}
def val(ref):
    s=parts[ref]
    if s.endswith('mH'):return float(s[:-2])*1e-3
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
    return min(.0025,avg*v*eff/x)

def base(v,external,logic=.005):
    # RUN mode 2, 5 ohm coil, LEDs and buzzer off, 6 active 100k pulldowns plus ARM and optionally CELL_AUTH.
    # .1 mA allowance on +5V for auxiliary circuits.
    mcu=3.10
    ilog=logic+mcu/r(10,11)+(mcu-.50)/r(19,21,72)+mcu/(r(22,23,24) if external else r(22))
    ilog+=6*mcu/100000+mcu/r(111)+(0 if external else mcu/r(113))
    i5=.0001
    direct=v/r(8,9)+(v-.6)/(r(57)+5)+v/r(98)+v/r(107)+.00002
    direct+=v/r(106) if external else v*(1/r(1)+1/r(6,7))+1.85e-6
    return (ilog*3.3+i5*5)/(.85*v)+direct
def source(j,v,i):
    if not j:return i
    # J0 external source active. Q1 gate drive and EXT divider powered ahead of mux.
    p=v*(i+(v-1)/r(81)+v/r(2,3)+v/r(91,92)+.00006)/.8
    rd=.147+1/(1/r(89)+1/r(93)+1/r(94))
    return p/((j-.55+sqrt((j-.55)**2-4*rd*p))/2)+.000016
def bisect(lo,hi,positive):
    for _ in range(34):
        mid=(lo+hi)/2
        if positive(mid): hi=mid
        else: lo=mid
    return (lo+hi)/2

def charge(v,j,ilim,eff,leak,cap,logic=.005,steps=1100):
    # Voltage integration avoids forward Euler overshoot near equilibrium.
    def flow(u):
        def demand(x):
            return max(0,(x-.6-u)/r(44))+upstream(x)
        x=bisect(u+.6,target,lambda a:demand(a)>limit(v,a,ilim,eff))
        return x, (x-.6-u)/r(44)-bank(u,leak), demand(x)*x/(v*eff)
    end=bisect(0,target-.6,lambda u:flow(u)[1]<0)
    idle=base(v,bool(j),logic)
    time=q=peak=0
    trace=[]
    d=.99*end/steps
    t95=t22=u10=None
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
        if time <= 10 < time+dt:
            u10=(i+(10-time)/dt)*d
        time+=dt
        q+=inp*dt
        peak=max(peak,inp)
    assert u10 is not None, "extend integration beyond 99% for fast cases"
    return (u10,u10/9.25,500*cap*u10**2,end,t95,t22,time,q/time*1000,peak*1000,q/0.0036,flow(0)[0]-.6,
            source(j,v,idle+flow(end)[2])*1000),trace

assert parts['U13']=='LT8410-1' and abs(L-.0015)<1e-8
rows=[]
for j,v in [(0,3.6),(0,3.1),(5,3.3),(12,3.3),(24,3.3),(48,3.3),(60,3.3)]:
    for case,ilim,eff,leak,cap in [('typ',.008,.70,0,C),('high',.010,.70,0,C),('leak50',.008,.70,50e-6,C),('slow',.006,.56,50e-6,1.2*C),('leak145',.006,.56,145e-6,1.2*C)]:
        row,tr=charge(v,j,ilim,eff,leak,cap)
        hold1=row[-1]+1000*(source(j,v,base(v,bool(j),.001))-source(j,v,base(v,bool(j))))
        rows.append((case,j,v,*row,hold1))
        if v==3.6 or (j==5 and case=='typ'):
            write(f'curve_{case}_{j}', 'J0 VDD time_s TP3_V TP2_V cap_mA source_mA',tr)

write('charging','case J0_or_0_for_J1 VDD_V TP3_10s_V PA0_10s_V energy_10s_mJ TP3_final_V t95_s t22_to99_s t99_s mean_mA max_cycle_avg_mA source_uAh TP2_initial_V hold_mA hold_1mA_logic_mA',rows)
for row in rows[:8]:print(row[0],*[round(a,3) if a else '-' for a in row[1:]])
