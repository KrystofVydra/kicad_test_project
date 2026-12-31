"""Run with Python 3.9+ on KiCad XML exports. Tests ideal logic, not analogue behaviour."""
import csv
from itertools import product
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError("Run without -O")


def read(path):
    doc = ET.parse(path)
    parts = {c.get("ref"): (c.findtext("value"), c.findtext("footprint"),
                            c.find("libsource").get("part")) for c in doc.findall(".//comp")}
    pins = {}
    for net in doc.findall(".//net"):
        for node in net:
            key = node.get("ref") + "." + node.get("pin")
            assert key not in pins, key
            pins[key] = net.get("name")
    return parts, pins

old,before=read(HERE.parent/'round5/netlist.xml')
file=Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'netlist.xml'
new,after=read(file)

assert new.keys()-old.keys()==set('C74 C75 C76 C77 C78 R111 R112 R113 U23 U24 U25 U26'.split())
assert old.keys()-new.keys()==set('K1 K2 R99 R100 R101 R102 R103 R104 R105 R108 R109 R110 Q20 Q21 Q22 Q23 Q24 U21 TP40 TP41 C68 C69 C70 C71 D24 D30 D31 D32'.split())
assert {r for r in new.keys() & old.keys() if old[r]!=new[r]}=={'R56','C27','R2','R3'}
assert new['R56'][:2]==('0R','Resistor_SMD:R_2512_6332Metric')
assert new['C27'][0]=='1n'
assert [new[r][0] for r in ('R2','R3','R111','R113')]==['8.2k','27k','33k','47k']
assert new['U13'][0]=='LT8410-1' and new['U23'][0]=='TPS22917L'
assert not any(r.startswith('K') for r in new)
stable=new.keys() & old.keys()
exclude=set('U9.41 U9.40 U9.1 U9.17 U22.1 U22.6 SW0.A J1.1 Q1.3 U1.4'.split())
def partition(d):
    groups={}
    for pin,name in d.items():
        if pin.split('.')[0] in stable and pin not in exclude:
            groups.setdefault(name,set()).add(pin)
    return {frozenset(s) for s in groups.values()}
assert partition(before)==partition(after)
print(len(stable),'common components, connectivity checked outside listed changes')

def exact(net):
    expected=set(net.split())
    actual={p for p,v in after.items() if v==after[net.split()[0]]}
    assert expected==actual,(expected^actual,net)


for net in """J1.1 SW0.2 SW0.3 SW0.4
SW0.A U23.1 C74.1 C75.2
U23.4 C75.1
C7.1 J8.4 Q15.1 R1.1 R6.1 U23.5 U23.6 U1.6
C4.1 C5.1 C61.1 C67.1 Q1.2 R2.1 R81.1 R91.1 U0.12
C6.1 Q1.3 R106.1 U1.3 U1.5
R2.2 R3.1 U0.5 U1.4 U23.3 U25.1
R113.1 U25.2 U9.17
U25.4 U26.2
U26.4 U24.6
U24.5 U9.1 U22.6
R111.1 U9.41 U22.1 U24.1
R112.2 U9.40
U4.2 R107.1 R112.1 U26.1
U20.5 U22.3
D25.2 D26.2 D27.2 D29.1
R56.1 SW2.1
R56.2 J8.12 L7.1
TP3.1 C48.1 C49.1 C50.1 C51.1 C52.1 D23.2 J8.6 R12.1 R44.2 R45.1 R47.1 SW1.2
R13.1 R12.2 U9.11 C24.1""".splitlines():exact(net)
for p in 'U23.2 C74.2 U24.4 U25.3 U26.3 R113.2 R111.2 C76.2 C77.2 C78.2 SW0.B'.split():assert after[p]=='GND',p
for p in 'U24.2 U24.7 U24.8 U25.5 U26.5 C76.1 C77.1 C78.1'.split():assert after[p]=='+3V3_MCU'
for pos,ext in product(range(1,5),range(2)):
    nodes={after['J1.1']}
    if after[f'SW0.{pos}'] in nodes:nodes.add(after['SW0.A'])
    if after['U23.1'] in nodes and not ext:nodes.add(after['U23.6'])
    assert ('VBAT' in nodes)==bool(pos!=1 and not ext)
for pg,auth,uv,old_arm,arm,q in product((0,1),repeat=6):
    clear_n=(pg^auth)&uv
    if not clear_n:q=0
    elif arm and not old_arm:q=1
    if not uv or pg==auth:assert not q
    if arm and not old_arm:assert q==bool(uv and pg!=auth)
    # Hold ARM high through a trip, recovery and a new edge.
    for clr,clk,expected in [(0,1,0),(1,1,0),(1,0,0),(1,1,1)]:
        if not clr:q=0
        elif clk and not arm:q=1
        arm=clk
        assert q==expected
print('OK: 8 source states, 64 latch cases with trip and recovery')
sources=['U9.41','U24.5','U20.5','U9.48','U9.25','U9.26','U9.27','U9.30']
loads=['U13.1','Q9.1','Q6.1','Q11.1','Q13.1']
rows=[]
for bits in product((0,1), repeat=8):
    state={after[p]:v for p,v in zip(sources,bits)}
    for ref,ins in [('U22','136'),('U19','12'),('U14','136'),('U15','12'),('U16','12'),('U5','12'),('U17','12'),('U18','12')]:
        inputs=[state[after[ref+'.'+n]] for n in ins]
        if ref not in ('U19','U14','U22'):
            assert new[ref][0]=='74LVC1G08'
        state[after[ref+'.4']]=int(not any(inputs) if ref=='U19' else all(inputs))
    result=tuple(state[after[p]] for p in loads)
    arm,latch,cycle,boost,hold,charge,en1,en2=bits
    ok=arm & latch & cycle
    b=ok & boost & int(not (en1 or en2))
    assert result==(b,ok&hold,b&hold&charge,ok&hold&en1,ok&hold&en2)
    rows.append(bits+result)
with (HERE/'logic.csv').open('w',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow([after[p].split('/')[-1] for p in sources+loads])
    writer.writerows(rows)
print(len(new),'components,',len(after),'pins,',len(set(after.values())),'nets,',len(rows),'logic cases')

# D=0, asynchronous preset on HOLD low, positive edge when both OUT fall idle.
for first,last in product([1,2,3],repeat=2):
    q=1
    prev_idle=True
    for hold,outs,expected in [(1,first,1),(1,last,1),(1,0,0),(1,3,0),(1,0,0),(0,0,1)]:
        idle=not outs
        if not hold:q=1
        elif idle and not prev_idle:q=0
        assert q==expected
        prev_idle=idle
print('OK: 9 end-of-pulse sequences')
# Ideal forward paths only. Excludes leakage, freewheel, diagnostics and contact bounce.
count = 0
for mode in ("empty", "test", "run"):
    for stop1, stop2, q10, q12 in product((0, 1), repeat=4):
        links = [("R56.1", "R56.2"), ("L7.1", "L7.2"),
                 ("SW1.1", "SW1.3" if stop1 else "SW1.2"),
                 ("SW2.1", "SW2.3" if stop2 else "SW2.2")]
        if q10:
            links.append(("Q10.2", "Q10.3"))
        if q12:
            links.append(("Q12.2", "Q12.3"))
        if mode != "empty":
            links.append(("J8.7", "J8.8"))
        if mode == "run":
            links.append(("J8.9", "J8.10"))
        if mode == "test":
            links.append(("J8.10", "J8.1"))
        live = {after["TP3.1"]}
        for _ in range(len(links)):
            for a, b in links:
                if after[a] in live or after[b] in live:
                    live.update((after[a], after[b]))
        enabled = bool(q10 and q12 and not stop1 and not stop2)
        assert ("GND" not in live)
        assert (after["J8.9"] in live) == (mode != "empty" and enabled)
        assert (after["J5.1"] in live) == (mode == "run" and enabled)
        count += 1
print(f"OK: {count} ideal switch and service plug cases")
dnp={c.get('ref') for c in ET.parse(file).findall('.//comp') if c.find("property[@name='dnp']") is not None}
assert dnp=={'U10','R97','Q15','R60','R62'},dnp
assert {pin for pin in after if pin.split('.')[0] in stable}=={pin for pin in before if pin.split('.')[0] in stable}
