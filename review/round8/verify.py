"""Porovnání revizí 07 a 08. Spustit pomocí python3 verify.py."""
from pathlib import Path
import csv
import json
import xml.etree.ElementTree as ET
from collections import Counter

if not __debug__:
    raise RuntimeError("Spustit bez přepínače -O.")
here = Path(__file__).resolve().parent


def read_netlist(path):
    doc = ET.parse(path)
    items = doc.findall(".//comp")
    parts = {c.get("ref"): (c.findtext("value"), c.findtext("footprint"),
                            c.findtext("tstamps")) for c in items}
    assert len(items) == len(parts)
    symbols = {c.get("ref"): tuple(c.find("libsource").get(a) for a in ("lib", "part"))
               for c in items}
    dnp = {c.get("ref") for c in items if c.find("property[@name='dnp']") is not None}
    nets = {}
    pins = {}
    for net in doc.findall(".//net"):
        endpoints = frozenset((e.get("ref"), e.get("pin")) for e in net)
        assert len(endpoints) == len(net) and endpoints not in nets
        nets[endpoints] = net.get("name").split("/")[-1]  # cesta obsahuje přeložený název listu
        for e in net:
            key = e.get("ref"), e.get("pin")
            assert key not in pins
            pins[key] = (e.get("pinfunction"), e.get("pintype"))
    return parts, symbols, dnp, nets, pins


old, lib0, dnp0, nets0, pins0 = read_netlist(here.parent / "round7/netlist.xml")
new, lib, dnp, nets, pins = read_netlist(here / "netlist.xml")
assert lib0 == lib and pins0 == pins and nets0.keys() == nets.keys()
assert dnp == dnp0 == {"U10", "R74", "C41", "Q15", "R60", "R62", "R97"}
assert old.keys() == new.keys()
assert (len(new), len(pins), len(nets)) == (276, 771, 167)
split = set("R89 R93 R94 R25 R29 R33 C13 C14 C53 C55 R60".split())
for r, (value, footprint, uid) in old.items():
    expected = value.split()[0] if r in split else value
    assert new[r] == (expected, footprint, uid), (r, new[r])
    assert footprint or r in {"SW1", "SW2"}

doc = ET.parse(here / "netlist.xml")
pages = {c.get("ref"): c.find("sheetpath").get("names").strip("/")
         for c in doc.findall(".//comp")}
fields = {c.get("ref"): {f.get("name"): f.text for f in c.findall("./fields/field")}
          for c in doc.findall(".//comp")}

signals = []
for endpoints, name in nets.items():
    was = nets0[endpoints]
    u9 = [pin for ref, pin in endpoints if ref == "U9"]
    if not u9 or was in {"GND", "+3V3_MCU"} or was.startswith("unconnected-"):
        assert name == was and not name.startswith("MCU_")
        continue
    assert name == (was if was.startswith("MCU_") else "MCU_" + was), (was, name)
    assert len(u9) == 1
    pin = u9[0]
    func = pins["U9", pin][0].removesuffix("_" + pin)
    other = {pages[r] for r, p in endpoints} - {pages["U9"]}
    signals.append([pin, func, was, name, " / ".join(sorted(other)) or "místní na MCU"])
signals.sort(key=lambda row: int(row[0]))
assert len(signals) == len(set(row[3] for row in signals)) == 42
with (here / "signaly.csv").open(encoding="utf-8-sig") as f:
    assert list(csv.reader(f))[1:] == signals


def bom(filename):
    with (here / filename).open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    result = {row["Označení"]: row for row in rows}
    assert len(result) == len(rows)
    return result


full = bom("soucastky.csv")
fitted = bom("osazeni.csv")
assert full.keys() == new.keys() - {"TP0", "TP1", "TP2", "TP3"}
assert {r for r, row in full.items() if row["DNP"] == "DNP"} == dnp
assert fitted.keys() == full.keys() - dnp
for r, row in full.items():
    assert row["Hodnota"] == new[r][0] and row["Pouzdro"] == (new[r][1] or "")
    if r in fitted:
        assert fitted[r] == {k: v for k, v in row.items() if k != "DNP"}
    if r in split:
        key = {"R60": "Výkon"}.get(r, "Tolerance" if r.startswith("R") else "Napětí")
        assert old[r][0].split()[1] == row[key].replace(" ", "").replace(",", ".")


def check(key, column, expected):
    for ref, value in expected.items():
        assert fields[ref][key] == full[ref][column] == value, ref


check("MPN", "MPN", {"L6": "SRR1005-152K", "F0": "SF-2410FP075W-2"})
check("Tolerance", "Tolerance", {
    **{f"R{i}": "0,1 %" for i in [12, 13, 14, 15, 16, 17, 39, 40, 91, 92]},
    **{f"R{i}": "1 %" for i in [4, 5, 25, 29, 33, 89, 90, 93, 94]}})
check("Voltage", "Napětí", {
    **{f"C{i}": "100 V" for i in [0, 1, 2]},
    **{f"C{i}": "35 V" for i in range(48, 53)},
    **{f"C{i}": "50 V" for i in [46, 62, 64]},
    "C13": "16 V", "C14": "16 V", "C53": "1 kV", "C55": "10 V", "F0": "125 V DC"})
check("Tempco", "Teplotní koeficient", {"R4": "≤200 ppm/K", "R5": "≤200 ppm/K"})
check("Power", "Výkon", {"R60": "0,5 W"})
check("Isat", "Isat", {"L8": ">2,7 A"})
check("Dielectric", "Dielektrikum", {"C67": "C0G"})

erc = json.loads((here / "erc.json").read_text())
issues = [v for page in erc["sheets"] for v in page["violations"]]
assert not any(v["severity"] == "error" for v in issues)
print(f"Shoda zapojení pro {len(new)} součástek, {len(pins)} vývodů a {len(nets)} sítí.")
print(f"Ověřeno {len(signals)} signálů MCU, {len(full)} položek kusovníku a {len(fitted)} k osazení.")
print("ERC", Counter(v["type"] for v in issues))
