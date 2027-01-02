"""Porovnání revizí 10 a 11. Spustit pomocí python3 verify.py."""
from pathlib import Path
import re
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
        nets[endpoints] = net.get("name").split("/")[-1]
        for e in net:
            key = e.get("ref"), e.get("pin")
            assert key not in pins
            pins[key] = (e.get("pinfunction"), e.get("pintype"))
    return parts, symbols, dnp, nets, pins


old, lib0, dnp0, nets0, pins0 = read_netlist(here.parent / "round10/netlist.xml")
new, lib, dnp, nets, pins = read_netlist(here / "netlist.xml")
assert lib0 == lib and pins0 == pins and nets0.keys() == nets.keys()
assert dnp == dnp0 == {"U10", "R74", "C41", "Q15", "R60", "R62", "R97"}
assert old == new
renamed = {
    "FET_VDD_SW": "JP_HV_SW1",
    "HV_LINK": "JP_HV_Q10",
    "OUT_SW": "MON_SW2_IN",
    "OUTPUT_P": "MON_L7_IN",
    "PULSE_OUT": "JP_OUT_L7",
    "LOAD_P": "JP_OUT_J5",
    "MCU_ADC_FET_VDD_SW_SENSE": "MCU_ADC_JP_HV_SW1_SENSE",
    "MCU_ADC_HV_LINK_SENSE": "MCU_ADC_JP_HV_Q10_SENSE"
}
assert {nets0[k]: n for k, n in nets.items() if n != nets0[k]} == renamed
assert len(set(nets.values())) == len(set(nets0.values()))
assert all(nets[k] == renamed.get(n, n) for k, n in nets0.items())
print("Ověřeno šest názvů na J8 a dva názvy ADC.")
assert (len(new), len(pins), len(nets)) == (276, 771, 167)
previous = here.parent / "round10"
for filename in ("soucastky.csv", "osazeni.csv"):
    assert (here / filename).read_bytes() == (previous / filename).read_bytes()

# Oba páry na J8 musí zůstat oddělené i po doplnění grafiky.
by_pin = {pin: name for endpoints, name in nets.items() for pin in endpoints}
contacts = {
    7: ("JP_HV_SW1", "SW1.1", "R14.1"),
    8: ("JP_HV_Q10", "Q10.2", "R16.1"),
    9: ("JP_OUT_L7", "L7.2"),
    10: ("JP_OUT_J5", "J5.1", "R83.1"),
    11: ("MON_SW2_IN", "Q12.3", "SW2.2"),
    12: ("MON_L7_IN", "R56.2", "L7.1"),
}
for pin, (name, *ends) in contacts.items():
    endpoints = next(group for group in nets if ("J8", str(pin)) in group)
    assert nets[endpoints] == name
    assert all(tuple(end.split(".")) in endpoints for end in ends)
assert by_pin["J8", "1"] == by_pin["J5", "2"] == "GND"
src = here.parents[1] / "navrh"
assert (src / "hv_stage.kicad_sch").read_text().count('(text_box "PROPOJKA"') == 2

overview = (src / "test_project_breakout_device.kicad_sch").read_text()
for pin, (name, *ends) in contacts.items():
    labels = re.findall(r'^(\t+)\((label|pin) "' + name + r'".*?^\1\)$', overview, re.M | re.S)
    assert sum(kind == "pin" for indent, kind in labels) == (3 if pin in (7, 8, 10) else 2)
    assert sum(kind == "label" for indent, kind in labels) == (2 if pin in (7, 8, 10) else 1)
    for symbol in re.finditer(r'^(\t+)\((label|pin) "' + name + r'".*?^\1\)$', overview, re.M | re.S):
        assert ("(color 179 19 89 1)" in symbol[0]) == (pin in (7, 8, 10))

palette = {"vstup": ("modrá", "0 100 199"), "výstup": ("oranžová", "201 73 0"),
           "obousměrný": ("fialová", "135 51 171")}
expected = {}
with (here / "signaly.csv").open(encoding="utf-8-sig") as f:
    for pin, port, name, direction, color, sheets in list(csv.reader(f))[1:]:
        assert by_pin["U9", pin] == name and name not in expected
        assert pins["U9", pin][0].removesuffix("_" + pin) == port
        assert color == palette[direction][0]
        expected[name] = palette[direction][1]
assert len(expected) == 42
assert set(expected) == {n for n in nets.values() if n.startswith("MCU_")}
expected["MCU_IN"] = expected["MCU_IN1"]
# Místní názvy, hierarchické porty a vývody bloků v zápisu KiCadu.
label = re.compile(r'^(\t+)\((label|hierarchical_label|pin) "(MCU_\w+)".*?^\1\)$', re.M | re.S)
seen = Counter()
for page in src.glob("*.kicad_sch"):
    for match in label.finditer(page.read_text()):
        name = match[3]
        assert f"(color {expected[name]} 1)" in match[0], (page.name, name)
        seen[name] += 1
assert set(seen) == set(expected)

erc = json.loads((here / "erc.json").read_text())
issues = [v for page in erc["sheets"] for v in page["violations"]]
assert not any(v["severity"] == "error" for v in issues)
print(f"Shoda zapojení pro {len(new)} součástek, {len(pins)} vývodů a {len(nets)} sítí.")
print(f"Ověřeno {sum(seen.values())} barevných označení a oba propojovací páry.")
print("ERC", Counter(v["type"] for v in issues))
