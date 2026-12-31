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

old,before=read(HERE.parent/'round4/netlist.xml')
file=Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'netlist.xml'
new,after=read(file)

assert new.keys()-old.keys()==set('K1 K2 TP40 TP41'.split())|{f'{k}{i}' for k,s,t in [('C',68,73),('D',24,32),('Q',21,24),('U',20,22),('R',98,110)] for i in range(s,t+1)}
assert not old.keys()-new.keys()
modified=set('R12 R13 R14 R15 R16 R17 C6 C7 C8 Q1 Q20 R1 R81 R95 R96 L6 R41 R42 R44 R45 R46 R48 R84 R85 R86 U13 U1 J1 SW0 U4 U14 U15 R21 R18 R19 R20 R2 R3 U0 Q15 R60 R62'.split())
stable=(old.keys() & new.keys())-modified
assert all(old[k]==new[k] for k in stable)
def partition(d):
    groups={}
    for pin,name in d.items():
        if pin.split('.')[0] in stable:
            groups.setdefault(name,set()).add(pin)
    return {frozenset(s) for s in groups.values()}
assert partition(before)==partition(after)
print(len(stable),'preserved components with equivalent connectivity')

def exact(net):
    expected=set(net.split())
    actual={p for p,v in after.items() if v==after[net.split()[0]]}
    assert expected==actual,(expected^actual,net)


for net in """J1.1 K2.12
K2.11 K1.12
K1.11 SW0.2 SW0.3 SW0.4
C7.1 J8.4 Q15.1 R1.1 R6.1 SW0.A U1.6
C4.1 C5.1 C61.1 C67.1 Q1.2 R108.1 R2.1 R81.1 R91.1 U0.12
C6.1 K1.21 R106.1 U1.3 U1.4 U1.5
C19.1 C45.1 C8.1 C9.1 J8.3 L6.2 R57.1 R8.1 R98.1 TP0.1 U1.2 U1.7 U13.2 U2.1 U2.10 U3.1 U3.10 U4.3
Q20.1 Q24.1 R2.2 R3.1 U0.5
D24.2 K1.A2 Q20.3
D24.1 K1.A1 R108.2 R109.1
K1.24 Q1.3 R109.2
D28.2 R21.1
D28.1 R18.1 R19.1 R20.1
D29.2 Q1.1 R81.2
D30.2 R99.2
D31.2 Q21.3 R101.2
D32.2 R102.2
R110.1 D32.1 Q23.3 Q24.3 R103.1
K2.A2 R101.1 TP41.1
C69.1 R110.2
R82.1 SW0.1
R83.2 SW0.5
R100.2 U21.1 U22.6
D25.2 D26.2 D27.2 D29.1 Q23.1 R104.2
Q22.1 R102.1 R107.1 U22.1 U4.2
C68.1 C70.1 D30.1 D31.1 K2.A1 R100.1 R104.1 TP40.1 U21.3
C71.1 Q21.1 Q22.3 R103.2 R105.1
U20.5 U22.3
R77.1 U15.2 U20.7 U9.25
U14.6 U19.4 U20.1
U14.1 U15.1 U22.4
U2.4 R95.1
U3.4 R96.1""".splitlines():exact(net)
for i in range(3):exact(f'D{25+i}.1 R{18+i}.2 SW0.{8-i}')
for p in 'U20.2 U20.4 U21.2 U22.2 Q20.2 Q21.2 Q22.2 Q23.2 Q24.2 C68.2 C69.2 C70.2 C71.2 R105.2 R106.2 R107.2 R98.2 R1.2 SW0.B R82.2 R95.2 R96.2'.split():assert after[p]=='GND',p
for p in 'U20.6 U20.8 U22.5'.split():assert after[p]=='+3V3_MCU'
assert after['R99.1']=='+5V'
assert new['R95'][0]==new['R96'][0]=='0R'
assert new['U13'][0]=='LT8410-1'
for r in ('K1','K2'):
 assert {p.split('.')[1] for p in after if p.startswith(r+'.')}==set('A1 A2 11 12 14 21 22 24'.split())
# Settled contacts. K2 cannot reset through a change in SW0 or PG.
for pos,ext,locked in product(range(1,5),range(2),range(2)):
 run=pos!=1
 k1=ext
 links=[('SW0.A',f'SW0.{pos}'),('K1.11','K1.14' if k1 else 'K1.12'),('K2.11','K2.14' if locked else 'K2.12')]
 nodes={after['J1.1']}
 for _ in range(4):
    for left,right in links:
        if after[left] in nodes or after[right] in nodes:nodes.update([after[left],after[right]])
 assert ('VBAT' in nodes)==bool(run and not ext and not locked)
 if 'VBAT' not in nodes: assert all(k.startswith(('K1.','K2.','SW0.','J1.')) for k,v in after.items() if v in nodes)
print('OK: 16 stable source combinations')
sources=['U4.2','U21.1','U20.5','U9.48','U9.25','U9.26','U9.27','U9.30']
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
    uv,ready,cycle,boost,hold,charge,en1,en2=bits
    ok=uv & ready & cycle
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
assert dnp=={'U10','R97','Q15','R60','R62','R109'},dnp
assert {pin for pin in after if pin.split('.')[0] in stable}=={pin for pin in before if pin.split('.')[0] in stable}
