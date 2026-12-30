"""Recompute engineering scenarios from the reviewed KiCad XML. Python 3.9+.
Illustrative assumptions, not a component macromodel or guaranteed limits.
All electrical quantities are SI internally. Run from any working directory.
"""
import csv
from math import log, exp
from pathlib import Path
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
tree = ET.parse(HERE.parent / "hv/netlist.xml")
value = {e.get("ref"): e.findtext("value") for e in tree.findall(".//comp")}
net = {p.get('ref')+'.'+p.get('pin'): n.get('name').split('/')[-1]
       for n in tree.findall('.//net') for p in n}
assert tree.find(".//comp[@ref='U10']/property[@name='dnp']") is not None
assert all(net[f"C{i}.1"] == "FET_VDD" and net[f"C{i}.2"] == "GND" for i in range(48,53))
assert net['R44.2']=='FET_VDD' and net['R56.2']=='OUTPUT_P' and net['U4.3']=='VDD'
assert net['R22.1']=='VBAT' and net['R22.2']=='SW_GND'
assert all(net[f'R{i}.1']=='VBAT' for i in [6,22])
assert all(value['R'+str(i)]=='100k' for i in [41,42,43,46,48,49,71,73,76,77,78,79,80])

def val(ref):
    s = value[ref].split()[0]
    scale = {'M':1e6,'k':1e3,'R':1,'u':1e-6,'n':1e-9,'p':1e-12}
    if s[-1] in scale:
        return float(s[:-1])*scale[s[-1]]
    if 'u' in s:
        return float(s.replace('u','.'))*1e-6
    return float(s)

def r(i): return val('R'+str(i))
def chain(*ids): return sum(r(i) for i in ids)
def rowfile(name,header,rows):
    with (HERE/name).open("w", newline="", encoding="utf-8") as f:
        out=csv.writer(f,lineterminator="\n")
        out.writerow(header.split())
        for row in rows:
            out.writerow([round(x,7) if isinstance(x,float) else x for x in row])

# User-adjustable operating assumptions. Quiescent currents not explicitly
# entered here must be added from measurements. J8 RUN, SW1/SW2 released.
VB=3.6
VLOG=3.10                         # after D3
VREG=3.30                         # before D3
EFF_LOG=0.85
EFF_5V=0.85
EFF_EXT=0.85                      # fallback scenarios only (5 V)
EFF_HV=0.80
VFB=1.233
VSET=VFB*(1+r(39)/r(40))
C=sum(val('C'+str(i)) for i in range(48,53))
CBOOST=val('C46')
GD=1/r(45)+sum(1/chain(i,i+1) for i in [12,14,16])
GH=GD+1/r(48)+1/chain(46,76)      # Q7 on while HOLD is asserted
GT=1/chain(39,40)+1/chain(41,42)  # Q5 enabled
VINF=VSET/(1+GH*r(44))
PHOLD=VSET*(VINF*GH+VSET*GT)
IVBAT=VB/chain(6,7)+VB/r(22)+(VB-0.45)/r(1)
IOFF=VB/chain(6,7)+VB/chain(22,23,24)
LED_VF=2.
def dc(v,logic_ma=5,leds=0,buzzer_ma=0,inputs=0,hv='off',rot=19,coil=5):
    # logic_ma = all IC loads on +3V3_MCU excluding external resistors
    log=logic_ma/1000+VLOG/chain(10,11)+VLOG/chain(rot,21,72)
    log+=VLOG/(r(57)+coil)+inputs*VLOG/r(27)
    # EN & HOLD commands have two pull-downs each, charge two more
    log+=VLOG/100000*{'off':0,'boost':2,'charge':6,'hold':6,'isolated':2}[hv]
    five=leds*(5-LED_VF)/r(64)+buzzer_ma/1000
    log+=(leds+int(buzzer_ma>0))*VLOG/r(65)
    direct=v/chain(8,9)
    if hv in ('off','isolated'): direct+=max(0,v-.35)/chain(39,40)
    if v>=4: direct+=v/chain(2,3)+(v-.45)/r(81)
    p=log*VREG/EFF_LOG+five*5/EFF_5V+direct*v
    if hv=='hold': p+=PHOLD/EFF_HV
    return p

# Approximate 5 V red curves, TI SNVSC83C Figs 6-7 and 6-10.
# Interpolate dissipated power in W, do not extrapolate efficiency to zero.
# Below 1 mA keep estimated 1 mA losses. Other input voltages use scenarios.
def ext_ma(p,j0):
    if j0==5: return 1000*p/(j0*EFF_EXT)
    eff={12:[.06,.25,.36,.52,.74,.82,.89,.89],24:[.03,.14,.25,.40,.64,.75,.83,.86]}
    points=[(.005*i,.005*i*(1/e-1)) for i,e in zip([1,5,10,20,50,100,200,300],eff[j0])]
    previous,loss=points[0]
    for x,y in points[1:]:
        if p<=x:
            loss+=max(0,p-previous)*(y-loss)/(x-previous)
            break
        previous,loss=x,y
    assert 0<=p<=points[-1][0]
    return 1000*(p+loss)/(j0-.5)  # assumed series drop before U0

def input_ma(p,v,j0=0):
    return ext_ma(p,j0) if j0 else 1000*(p/v+IVBAT)

def charge_ma(curve,v,j0,**params):
    # Evaluate FPWM losses throughout the pulse before time averaging.
    last=q=peak=0.
    load=dc(v,hv='charge',**params)
    for t,_,iv,*_ in curve:
        i=input_ma(load+v*iv,v,j0)
        q+=i*(t-last)
        last=t
        peak=max(peak,i)
    return q/last,peak

# Quasi-static triangular DCM current envelope, instantaneous switching
# current averaged over one period. R44 and shunts solved at each bank voltage.
# C46 pre-pulse, startup, battery sag and feedback dynamics treated separately.
def point(u,v,ip,eff,toff):
    ton=val('L6')*ip/v
    def power(x):
        td=val('L6')*ip/max(1e-6,x+.35-v)
        return eff*v*(ip/2)*(ton+td)/(ton+max(td,toff))
    def demand(x):
        return x*((x-u)/r(44)+x*GT)
    lo=max(v-.35,u)
    hi=VSET
    # In the diode feed-through region, source can supply current via L6.
    if demand(lo)>power(lo):
        hi=lo
    elif demand(hi)>power(hi):
        for _ in range(24):
            mid=(lo+hi)/2
            if demand(mid)>power(mid): hi=mid
            else: lo=mid
    x=hi
    i=(x-u)/r(44)
    return i-u*GH, demand(x)/(eff*v), i, x

def charge(v,ip=.25,eff=EFF_HV,toff=.4e-6,cap=C,n=2000,delay=100e-9):
    ip+=v*delay/val('L6')   # TPS61041 typical delay per section 6.3.1
    t=q=e44=esh=0.
    du=.99*VINF/n
    curve=[]
    for j in range(n):
        u=(j+.5)*du
        ic,iv,ir,x=point(u,v,ip,eff,toff)
        assert ic>0
        dt=du*cap/ic
        q+=iv*dt
        t+=dt
        e44+=r(44)*ir**2*dt
        esh+=(u*u*GH+x*x*GT)*dt
        curve.append((t,(j+1)*du,iv,ir,x,q,e44,esh))
    assert abs(eff*v*q-e44-esh-cap*(.99*VINF)**2/2)<1e-7
    return curve

def threshold(curve,target):
    for k,item in enumerate(curve):
        if item[1]>=target:
            a=curve[k-1] if k else (0.,)*len(item)
            return a[0]+(target-a[1])/(item[1]-a[1])*(item[0]-a[0])
    return float("nan")

def main():
    print('C uF, Vset, Vinf, P_hold mW, Ioff uA, Ibat direct active uA',
          C*1e6,VSET,VINF,PHOLD*1e3,IOFF*1e6,IVBAT*1e6)
    budgets=[]
    for label,par in [('networks',dict(logic_ma=0)),('sleep_example',dict(logic_ma=.01)),
                      ('light',dict(logic_ma=1)),('normal',{}),('busy',dict(logic_ma=15)),
                      ('one_LED',dict(leds=1)),('three_inputs',dict(inputs=3)),
                      ('indicators',dict(leds=3,buzzer_ma=30)),('hold_24V',dict(hv='hold'))]:
        b=dc(VB,**par)
        e=dc(5,**par)
        budgets.append([label,input_ma(b,VB),e*1000]+[input_ma(e,5,j) for j in [12,24]])
    rowfile('consumption.csv','scenario J1_mA VDD5_power_mW J0_12V_mA J0_24V_mA',budgets)
    print('J0 OFF extrapolation 12 / 24 V, mA:',ext_ma(0,12),ext_ma(0,24))
    # Compare with an unintended active R47 path while charging.
    # This is a hypothetical equilibrium, not a transistor model.
    stall=[]
    for v in [3.1,3.6,4.,5.]:
        lo,hi=0.,VSET
        for _ in range(40):
            u=(lo+hi)/2
            ic,iv,ir,x=point(u,v,.25+v*100e-9/val('L6'),EFF_HV,.4e-6)
            if ic>u/r(47):lo=u
            else:hi=u
        stall.append([v,x,u,-u/2,-u,1000*u/r(47)])
    rowfile("overlap.csv","VDD_V TP2_V TP3_V Vgs_Q7_V Vgs_Q8_V R47_mA",stall)
    summaries=[]
    traces=[]
    for src,v in [('J1',3.6),('J1_low',3.1),('J0',5.),('J0_drop',4.)]:
        for tag,i,eff,off,c in [('nom',.25,.80,.4,C),('low_power',.215,.65,.55,C*1.2),('high_power',.285,.85,.25,C*.8)]:
            cur=charge(v,i,eff,off*1e-6,c)
            t,u,iv,ir,x,q,e44,esh=cur[-1]
            p=dc(v,hv='charge')
            power=p+v*q/t
            peak=max(h[2] for h in cur)
            summaries.append([src,tag,v,i*1e3,(i+v*100e-9/val("L6"))*1e3,eff,off,c*1e6]+[threshold(cur,s)*1e3 for s in [5,10,15,20,VINF*.90,VINF*.95]]+
                [t*1e3,1000*q/t,peak*1e3,q*1e3,v*q*1e3,e44*1e3,esh*1e3,1000*power/v,1000*(power/v+IVBAT) if src.startswith('J1') else '']+
                ([charge_ma(cur,v,j)[0] for j in [12,24]] if src.startswith('J0') else ['']*2))
            if tag=='nom':
                for k,(time,vol,ib,ic,rail,*_) in enumerate(cur):
                    if k%10==0 or k==len(cur)-1:
                        traces.append((src,time*1e3,vol,rail,ic*1e3,ib*1e3,(ib+p/v)*1e3))
    rowfile('charging.csv','source scenario VDD_V Ilimit_mA Ipeak_mA eta min_off_us C_uF t5_ms t10_ms t15_ms t20_ms t90_ms t95_ms t99_ms U13_avg_mA U13_max_cycle_avg_mA Q_mC E_U13_in_mJ E_R44_mJ E_shunts_mJ VDD_total_mA J1_total_mA J0_12V_mA J0_24V_mA',summaries)
    rowfile('traces.csv','source t_ms TP3_V TP2_V R44_mA U13_cycle_avg_mA VDD_total_mA',traces)
    faults=[]
    for case,V,c,k in [('nom',24,C,1),('stress',26.4,C*1.2,.95)]:
        for part,rs,rl in [('R56',r(56),0),('R56',r(56),5),('R56',r(56),10),('R47',r(47),0)]:
            rs*=k
            a=V/(rs+rl)
            er=.5*c*V*V*rs/(rs+rl)
            faults.append((case,part,rl,V,c*1e6,rs,a,a*a*rs,1e3*c*(rs+rl),er*1e3,er,er*10))
    rowfile('pulses.csv','case part load_ohm V C_uF R_ohm I0_A P0_W tau_ms E_mJ avg_1Hz_W avg_10Hz_W',faults)
    # Sufficient collector current for a low at 0.30 VLOG, ignoring saturation
    # and dynamic margin. Illustrative transistor setpoints, not datasheet bins.
    opto=[]
    for V in [3.3,4,4.5,5,9,12,24,30,33,36,48]:
        for iset in [.00025,.0005,.001,.0015,.002]:
            d,led,head=.5,1.2,.5
            i=min(iset,max(0,(V-d-led-head)/r(25)))
            opto.append((V,1000*iset,d+led+head+iset*r(25),i*1e3,max(i-led/r(26),0)*1e3,
                         100*.7*VLOG/r(27)/(i-led/r(26)) if i>led/r(26) else '',
                         (V-d-led-i*r(25))*i*1000,V<=33))
    rowfile('isolated.csv','Vin_V Iset_mA V_for_regulation I_mA Iled_mA required_CTR_pct Q_mW within_33V_standoff',opto)
    print("DC, charging, pulse and input scenarios generated")

def corners():
    # Nominal OFF with 5V_RAW active. Voltages stiff, D2 VF held at 0.45 V.
    # No ADC clamps, Q1 gate diode inactive and zero device leakage.
    off=[]
    for vb in [3.6,3.,2.5,2.,None]:
        g=1/chain(23,24)+1/r(81)
        j=(5-.45)/r(81)
        if vb is None:
            v=j/(g+1/chain(22,6,7))
            b=v*chain(6,7)/chain(22,6,7)
        else:
            b=vb
            v=(j+vb/r(22))/(g+1/r(22))
        assert b<v+.45 and 5>v+.45
        off.append([vb if vb else 'absent',b,v,v+.45-5,1e6*(b-v)/r(22),
                    1e6*((b-v)/r(22)+b/chain(6,7))])
    rowfile('off.csv','J1_case VBAT_V SW_GND_V Vgs_Q20_V R22_from_VBAT_uA cell_out_uA',off)
    # J0=5 V -> illustrative dropout case at 4 V post-mux, not guaranteed.
    ext=[]
    for j,v in [(5,4),(12,5),(24,5)]:
        c=charge(v)
        ext.append([j,v,input_ma(dc(v),v,j),input_ma(dc(v,hv='hold'),v,j),
                    *charge_ma(c,v,j)])
    rowfile('external.csv','J0_V assumed_VDD_V base_mA hold_mA charge_avg_mA charge_max_cycle_avg_mA',ext)
    # Same charging pulse with simultaneous worst rated buzzer and three LEDs.
    combined=[]
    for j,v in [(0,3.6),(5,4),(12,5),(24,5)]:
        avg,pk=charge_ma(charge(v),v,j,leds=3,buzzer_ma=30)
        combined.append(['J0' if j else 'J1',j or v,v,avg,pk])
    rowfile('alarm.csv','source voltage_V assumed_VDD_V avg_mA max_cycle_avg_mA',combined)
    # Full charge after each actuation, remaining time spent in the normal
    # state, no boost or dump overlap. Pulse consumes energy already stored.
    c=charge(VB)
    t=c[-1][0]
    ib=input_ma(dc(VB),VB)
    ih=input_ma(dc(VB,hv='hold'),VB)
    ic=input_ma(dc(VB,hv='charge')+c[-1][5]*VB/t,VB)
    duty=[]
    for period in (1,10,60,3600):
        for hold in (0,1,5,30):
            if t+hold>period: continue
            avg=(ic*t+ih*hold+ib*(period-t-hold))/period
            duty.append([period,hold,avg,1200/avg])
    rowfile('duty.csv','period_s hold_s J1_avg_mA ideal_hours_without_derating',duty)
    # Proposed four-element limiter. Explicit tolerance sweep.
    from itertools import product
    rows=[]
    for mult in product((.95,1.05),repeat=4):
        resistors=[5.6*x for x in mult]
        total=sum(resistors)
        peak=26.4/total
        rows.append([*resistors,peak,peak**2*max(resistors),
                     1000*.5*C*1.2*26.4**2*max(resistors)/total,1e3*C*1.2*total])
    rowfile('limiter.csv','A_ohm B_ohm C_ohm D_ohm peak_A worst_element_W worst_element_mJ tau_ms',rows)
    print("4x5.6 worst A, W, mJ, tau_ms", [max(y) for y in list(zip(*rows))[4:]])
    # Numerical consistency independent of step count.
    for v in [3.1,3.6,4.,5.]:
        c=charge(v)
        assert abs(c[-1][0]/charge(v,n=4000)[-1][0]-1)<.0001
        assert all(a[0]<b[0] and a[1]<b[1] for a,b in zip(c,c[1:]))
        assert all(x[4]<=VSET and x[3]>0 for x in c)
    print("Convergence and monotonicity checks passed")

if __name__=='__main__':
    main()
    corners()
