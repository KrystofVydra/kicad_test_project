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

old,before=read(HERE.parent/'round3/netlist.xml')
file=Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'netlist.xml'
new,after=read(file)
assert ET.parse(file).find(".//comp[@ref='U10']/property[@name='dnp']") is not None
assert new.keys()-old.keys()==set('R89 R90 R91 R92 R93 R94 R95 R96 R97 C65 C66 C67 L8'.split())
assert old.keys()-new.keys()=={'L0'}
modified=set('U0 C1 C2 C3 C4 C5 C61 J0 D0 D1 F0 U2 U3'.split())
for i in range(3):
    modified.update([f'Q{i+2}', f'U{i+6}', f'D{5+i*2}', f'R{25+i*4}', f'R{26+i*4}'])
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

for net in """J0.1 F0.1
F0.2 D0.2 R97.1
D0.1 R89.1 R93.1 R94.1 R97.2
R89.2 R93.2 R94.2 D1.1 C0.1 C1.1 C2.1 U0.1 U0.3
U0.16 C3.1
U0.18 C65.1
U0.20 C65.2 L8.2
L8.1 U0.14
U0.8 R90.1
U0.10 C66.1
U0.12 U1.3 U1.5 C4.1 C5.1 C6.1 C61.1 R2.1 C67.1 R91.1
U0.11 R91.2 R92.1 C67.2
U0.5 U1.4 R2.2 R3.1
U2.4 R95.1
U3.4 R96.1
U2.5 R4.1
U3.5 R5.1""".splitlines():
    exact(net)
for pin in 'J0.2 D1.2 C0.2 C1.2 C2.2 C3.2 C4.2 C5.2 C61.2 C66.2 U0.21 R90.2 R92.2 R3.2 R95.2 R96.2 U2.2 U3.2 U2.3 U3.3 R4.2 R5.2'.split():
    assert after[pin]=='GND',pin
for ref in ['U2','U3']:
    for pin in ('1','10','6','7','9'):
        k=ref+'.'+pin
        assert after[k]==before[k]
for pin in (6,7,9,13,15):
    assert 'unconnected-' in after['U0.'+str(pin)]
assert new['U0'][0]=='LT8630IFE'
assert new['U0'][1]=='PowerRev:LT_FE20-16'
for i in range(3):
    j,q,u,r,d,l=2+i,2+i,6+i,25+i*4,4+i*2,3+i
    for name,value in [(f'Q{q}','BSP149'),(f'U{u}','TLP293-GB'),(f'R{r}','510R 1%'),
                       (f'R{r+1}','10k'),(f'D{d}','BAT46W'),(f'D{d+1}','SMBJ60CA')]:
        assert new[name][0]==value
    assert new[f'Q{q}'][1].endswith('SOT-223-3_TabPin2')
    assert new[f'U{u}'][1]=='PowerRev:TLP293_SO4'
    exact(f'J{j}.1 L{l}.1')
    exact(f'J{j}.2 D{d+1}.2 R{r+1}.2 U{u}.2')
    exact(f'L{l}.2 D{d+1}.1 D{d}.1')
    exact(f'D{d}.2 Q{q}.2')
    exact(f'Q{q}.3 R{r}.1')
    exact(f'Q{q}.1 R{r}.2 R{r+1}.1 U{u}.1')
    exact(f'U{u}.4 R{r+2}.2 R{r+3}.1')
    exact(f'R{r+3}.2 C{29+i}.1 U9.{45+i} J8.{13+i}')
    assert after[f'U{u}.3']=='GND' and after[f'R{r+2}.1']=='+3V3_MCU'
    assert after[f'C{29+i}.2']=='GND'
for name,padset in [('TLP293_SO4',{1,2,3,4}),('LT_FE20-16',set(range(1,22))-{2,4,17,19}),('SF-2410FP-W',{1,2})]:
    import re
    mod=(HERE.parents[1]/'libs/PowerRev.pretty'/(name+'.kicad_mod')).read_text()
    assert {int(x) for x in re.findall(r'\(pad "(\d+)"',mod)}==padset
    ref={'TLP293_SO4':'U6','LT_FE20-16':'U0','SF-2410FP-W':'F0'}[name]
    assert {int(p.split('.')[1]) for p in after if p.startswith(ref+'.')}==padset
print('OK: regulator, current limits, 3 channels and 3 local footprints')
sources=['U4.2','U9.48','U9.25','U9.26','U9.27','U9.30']
loads=['U13.1','Q9.1','Q6.1','Q11.1','Q13.1']
rows=[]
for bits in product((0,1), repeat=6):
    state={after[p]:v for p,v in zip(sources,bits)}
    for ref,ins in [('U19','12'),('U14','136'),('U15','12'),('U16','12'),('U5','12'),('U17','12'),('U18','12')]:
        inputs=[state[after[ref+'.'+n]] for n in ins]
        if ref not in ('U19','U14'):
            assert new[ref][0]=='74LVC1G08'
        state[after[ref+'.4']]=int(not any(inputs) if ref=='U19' else all(inputs))
    result=tuple(state[after[p]] for p in loads)
    ok,boost,hold,charge,en1,en2=bits
    b=ok & boost & int(not (en1 or en2))
    assert result==(b,ok&hold,b&hold&charge,ok&hold&en1,ok&hold&en2)
    rows.append(bits+result)
with (HERE/'logic.csv').open('w',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow([after[p].split('/')[-1] for p in sources+loads])
    writer.writerows(rows)
print(len(new),'components,',len(after),'pins,',len(set(after.values())),'nets,',len(rows),'logic cases')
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
assert dnp=={'U10','R97'},dnp
assert {pin for pin in after if pin.split('.')[0] in stable}=={pin for pin in before if pin.split('.')[0] in stable}
