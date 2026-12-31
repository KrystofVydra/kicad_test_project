"""Sensitivity checks for revision 04. SI internally. No semiconductor guarantees."""
import csv
from math import sqrt, exp, pi
from pathlib import Path
import xml.etree.ElementTree as ET

here=Path(__file__).resolve().parent
val={e.get('ref'):e.findtext('value').split()[0] for e in ET.parse(here/'netlist.xml').findall('.//comp')}
def read(name):
    t=val[name]
    if 'u' in t:
        return float(t.replace('u','.'))*1e-6
    return float(t[:-1])*dict(M=1e6,k=1e3,R=1,n=1e-9,p=1e-12)[t[-1]]
def r(i):
    return read(f'R{i}')
def c(i):
    return read(f'C{i}')
def write(name,header,rows):
    with (here/(name+'.csv')).open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(header.split())
        out.writerows([[round(x,7) if isinstance(x,float) else x for x in row] for row in rows])
assert [r(i) for i in [90,95,96]]==[8660,1150,511]
assert val['U0']=='LT8630IFE' and val['Q2']=='BSP149'
# VIN behind D0 and pulse resistors. Solve the steady, constant-power root.
series=1/sum(1/r(i) for i in [89,93,94])
cin=sum(c(i) for i in [0,1,2])
print('R, C, 60V step incl 20% C and -1% R',series,cin,60/(series*.99),.5*cin*1.2*60**2,60**2/(r(89)*.99))
print('VOUT target',.808*(1+r(91)/r(92)), 'SS ms',.808*c(66)/4.5e-6*1e3)
print('U1 soft-start mA estimate',sum(c(i) for i in [8,9,19,45])*3.3/1.3e-3*1000)
rows=[]
for j in [4,4.25,4.5,4.75,5,6,12,24,36,48,54,60]:
    for case,drop,res,eff in [('A',.55,series+.147,.80),('B',.82,series*1.01+.25,.75),('C',0.,series*1.01+.25+.02,.75)]:
        for i in [.01,.03,.08,.10,.15,.18,.20]:
            # Output load includes PG divider, mux and all selected loads.
            p=i*3.3/eff
            a=j-drop
            x=(a+sqrt(a*a-4*res*p))/2
            rows.append((j,case,1000*i,x,1000*p/x,x-3.05,x-3.30,x-3.55))
write('supply','J0_V case EXT3V3_mA VIN_U0_V J0_mA margin_to_3V05_V margin_to_3V30_V margin_to_3V55_V',rows)
# Ideal 60 V step and lossless input capacitance. First RLC peak BEFORE TVS clipping.
rows=[]
for cap in [2.2e-6,cin,cin*1.2]:
    for inductance in [.1e-6,1e-6,5e-6,10e-6,20e-6,50e-6,100e-6]:
        z=.99*series/2*sqrt(cap/inductance)
        peak=60*(1+exp(-pi*z/sqrt(1-z*z))) if z<1 else 60
        rows.append((cap*1e6,inductance*1e6,z,peak))
write('cable','Ceff_uF cable_uH damping_ratio VIN_unclamped_V',rows)
# Piecewise square-law stress scenarios calibrated to two data sheet points.
# IDSS(min) at zero gate bias and threshold test current, NOT a vendor fit.
rows=[]
for u in [3.,3.135,3.3,5.,12.,24.,36.,48.,52.8,60.]:
    for tag,vth,vd,led,rs,sh in [('weak',1.,.45,1.4,1.01*r(25),.99*r(26)),
                                 ('mid',1.4,.4,1.2,r(25),r(26)),
                                 ('strong',2.1,.3,1.1,.99*r(25),1.01*r(26))]:
        a=((sqrt(.14)-sqrt(.0004))/vth)**2
        vp=sqrt(.14/a)
        lo,hi=0,(u-vd-led)/rs
        for _ in range(60):
            i=(lo+hi)/2
            vds=u-vd-led-i*rs
            overdrive=max(0,vp-i*rs)
            ids=a*(overdrive**2-max(0,overdrive-vds)**2)
            if ids>i:lo=i
            else:hi=i
        ireq=.001+led/sh
        rows.append((u,tag,i*1e3,(i-led/sh)*1e3,vds,i*vds*1e3,i*vds*115,
                     u-vd-led-ireq*rs))
write('inputs','Jin_V case IQ_mA ILED_mA VDS_V PQ_mW delta_T_K VDS_budget_at_IF_1mA_V',rows)
print('At 3.3, 60 V',*[row for row in rows if row[0] in [3.3,60] and row[1] in ('weak','strong')])
print('LED test Vrs minimum at 1.4 V',1.01*r(25)*(.001+1.4/(.99*r(26))))
print('Pessimistic stress at VGS=-3',60/(.99*r(25))*3)
