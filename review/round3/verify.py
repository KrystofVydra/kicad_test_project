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

old, before = read(HERE.parent/'hv/netlist.xml')
file = Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'netlist.xml'
new, after = read(file)
assert ET.parse(file).find(".//comp[@ref='U10']/property[@name='dnp']") is not None
assert new.keys()-old.keys()==set('C61 C62 C63 C64 U19 R82 R83 R84 R85 R86 R87 R88 D22 D23'.split())
assert old.keys()-new.keys()=={'D2','Q7','D21','R76'}
# Check that the entire partition of unaffected pins is unchanged, including unnamed nets.
changed = set('U0 U1 U13 U14 J0 J1 F0 L0 L6 Q1 Q20 Q8 Q9 Q14 SW0'.split())
changed |= {'R'+str(i) for i in [1,2,3,18,19,20,21,22,23,24,39,40,41,42,44,45,46,47,48,56,57,60,72,73,81]}
changed |= {'C'+str(i) for i in [*range(9),28,46,47]}
changed |= {'D'+str(i) for i in [0,1,10,12,16]}
stable=(new.keys() & old.keys()) - changed
assert all(old[k]==new[k] for k in stable), [k for k in stable if old[k]!=new[k]]
def partition(mapping):
    d={}
    for pin,name in mapping.items():
        if pin.split('.')[0] in stable:
            d.setdefault(name,set()).add(pin)
    return {frozenset(s) for s in d.values()}
assert partition(before)==partition(after),partition(before)^partition(after)
print(len(stable),'preserved components with equivalent connectivity')
for ref,part in dict(U0='TPSM365R6V3',U1='TPS2116',U13='LT8410',U14='74LVC1G11',
                     U19='74LVC1G02',Q8='BSS138LT3G',SW0='SR16 2P4T').items():
    assert new[ref][0]==part
for net in """J0.1 F0.1
F0.2 D0.2
D0.1 D1.1 C0.1 C1.1 L0.1
L0.2 C2.1 U0.2 U0.3
U0.8 C3.1
U0.4 U0.9 U1.3 U1.5 C4.1 C5.1 C6.1 C61.1 R2.1
U0.1 U1.4 R2.2 R3.1
J1.1 C7.1 U1.6 Q1.2 R81.1 R1.1
Q1.1 Q20.3 R81.2
Q1.3 R6.1 J8.4 Q15.1
Q15.3 R60.1
U1.2 U1.7 SW0.2 SW0.3 SW0.4 C8.1
SW0.1 R82.1
SW0.5 R83.2
SW0.6 R20.2
SW0.7 R19.2
SW0.8 R18.2
R18.1 R19.1 R20.1 R21.1
R21.2 R72.2 C27.1 U9.16
U1.8 R22.2 R23.1
R23.2 R24.1 C28.1 U9.20
SW0.A U2.1 U2.10 U3.1 U3.10 U4.3 U13.2 L6.2 R57.1 R8.1 C9.1 C19.1 C45.1 Q20.1 TP0.1 J8.3
L6.1 U13.4
U13.5 R85.1 C46.1 D10.2
U13.6 R86.1 C62.1
U13.7 R39.1 C47.1
U13.8 R39.2 R40.1
D10.1 Q5.2 R41.1 D11.1 TP2.1 J8.5 R84.1
Q5.3 R44.1
Q5.1 R41.2 R42.1 D11.2
R44.2 R45.1 R47.1 R12.1 C48.1 C49.1 C50.1 C51.1 C52.1 SW1.2 J8.6 TP3.1 D23.2
D23.1 C64.1 R48.1
Q8.1 Q9.3 R48.2 R46.1 D12.1
R47.2 Q8.3
SW1.1 J8.7 R14.1
J8.8 Q10.2 R16.1 R50.2 D13.1
Q10.3 Q12.2 D14.1 R53.2
Q12.3 SW2.2 J8.11
SW2.1 R56.1
R56.2 J8.12 L7.1
L7.2 J8.9
R57.2 D22.2
R87.2 Q14.3
J5.1 J8.10 R83.1 R87.1 R58.1 C53.1 D15.1 D16.1 D22.1""".splitlines():
    expected=set(net.split())
    actual={p for p,v in after.items() if v==after[net.split()[0]]}
    assert expected==actual,(expected^actual,net)
for p in """SW0.B R82.2 R1.2 J0.2 J1.2 D1.2 U0.10 U0.11 U1.1 Q20.2 U13.3 U13.9
U14.2 U19.3 U4.1 R45.2 R46.2 Q8.2 Q9.2 D12.2 C64.2 R40.2 R84.2 R85.2 R86.2 R88.2
SW1.3 SW2.3 J5.2 J8.1 D16.2 R60.2 C48.2 C49.2 C50.2 C51.2 C52.2 R80.2""".split():
    assert after[p]=='GND',p
for p in 'R22.1 R72.1 U14.5 U19.5 C63.1'.split():
    assert after[p]=='+3V3_MCU',p
for p in ['U0.5','U0.6','U0.7']:
    assert 'unconnected-' in after[p]
assert after['SW0.A']=='VDD' and after['SW0.2']=='/MUX_RAW'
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
