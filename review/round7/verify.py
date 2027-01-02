"""Porovnání revizí 06 a 07. Spustit pomocí python3 verify.py."""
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


old, lib0, dnp0, nets0, pins0 = read_netlist(here.parent / "round6/netlist.xml")
new, lib, dnp, nets, pins = read_netlist(here / "netlist.xml")
assert old == new
assert nets0 == nets
assert pins0 == pins
assert dnp == dnp0 | {"R74", "C41"} and dnp - dnp0 == {"R74", "C41"}
assert dnp == {"U10", "R74", "C41", "Q15", "R60", "R62", "R97"}

mos = {"Q" + str(i): name for name, ids in (
    ("PMOS_GSD", (1, 5, 10, 12)),
    ("NMOS_GSD", (6, 8, 9, 11, 13, 14, 16, 17, 18, 19)),
    ("NMOS_Depletion_GDS", (2, 3, 4))
) for i in ids}
assert {ref for ref in lib if lib[ref] != lib0[ref]} == mos.keys()
for ref, name in mos.items():
    assert lib[ref] == ("PowerRev", name)
    for pin, fn in enumerate(name.split("_")[-1], 1):
        assert pins[ref, str(pin)][0] == f"{fn}_{pin}"

with (here / "soucastky.csv").open(encoding="utf-8-sig") as f:
    full = {row["Označení"]: row["DNP"] for row in csv.DictReader(f)}
with (here / "osazeni.csv").open(encoding="utf-8-sig") as f:
    fitted = {row["Označení"] for row in csv.DictReader(f)}
assert {ref for ref, flag in full.items() if flag == "DNP"} == dnp
assert fitted == full.keys() - dnp
erc = json.loads((here / "erc.json").read_text())
issues = [v for page in erc["sheets"] for v in page["violations"]]
assert not any(v["severity"] == "error" for v in issues)
print(f"Shoda zapojení: {len(new)} součástek, {len(pins)} vývodů, {len(nets)} sítí.")
print(f"Sjednocené MOSFETy: {len(mos)}. DNP: {', '.join(sorted(dnp))}.")
print(f"Kusovník: {len(full)} položek, z toho {len(fitted)} k osazení.")
print("Mimo kusovník:", sorted(new.keys() - full.keys()))
print("ERC:", Counter(v["type"] for v in issues))
