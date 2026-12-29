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


old, before = read(HERE.parent / "netlist-navrh.xml")
new, after = read(sys.argv[1] if len(sys.argv) > 1 else HERE / "netlist.xml")
# The manual edit reannotated Q0/R0 and reversed three nonpolar resistors.
# Compare the original pins using the new reference numbers.
def manual_pin(pin):
    ref, number = pin.split(".")
    ref = {"Q0": "Q20", "R0": "R81"}.get(ref, ref)
    if ref in {"R81", "R48", "R79"}:
        number = {"1": "2", "2": "1"}[number]
    return ref + "." + number


style = HERE.parent / "style"
previous, nets = read(style / "e1595ee.xml")
manual, pins = read(style / "8f8d7dc.xml")
assert {manual_pin(k): v.replace("Net-(Q0-G)", "Net-(Q20-G)") for k, v in nets.items()} == pins
assert {manual_pin(k + ".1").split(".")[0]: v for k, v in previous.items()} == manual
assert pins == after, "The new drawing must preserve every manually edited connection"
assert manual["L0"][2] == "Filter_EMI_CommonMode"
manual["L0"] = (*manual["L0"][:2], "CMC_Up")
beads = ["L3", "L4", "L5", "L7"]
for ref in beads:
    assert manual[ref][2] == "BLM21PG221SN1D"
    manual[ref] = (*manual[ref][:2], "L")
    old[ref] = (*old[ref][:2], "L")
assert manual == new, "Only the specified inductor symbols may change"
print(f"OK: both revisions checked, all {len(pins)} pin connections preserved in redraw")
old["Q20"] = old.pop("Q0")
old["R81"] = old.pop("R0")
old["L0"] = (*old["L0"][:2], "CMC_Up")
before = {manual_pin(k): v.replace("Net-(Q0-G)", "Net-(Q20-G)") for k, v in before.items()}

extra = {**{f"U{i}": "74LVC1G08" for i in range(14, 19)},
         **{f"C{i}": "100n" for i in range(56, 61)},
         **{f"R{i}": "100k" for i in range(77, 81)}}
assert new.keys() == old.keys() | extra.keys()
for ref, spec in old.items():
    expected = ("47k", *spec[1:]) if ref == "R45" else spec
    assert new[ref] == expected, (ref, spec, new[ref])
for ref, value in extra.items():
    assert new[ref][0] == value and new[ref][1], ref

# Compare full net partitions, independent of changes to hierarchical paths.
changes = {"Q6.1": "CHARGE_OK", "R43.1": "CHARGE_OK", "U5.4": "CHARGE_OK",
           "U5.1": "ARM_OK", "U13.4": "BOOST_OK", "Q9.1": "HOLD_OK",
           "R49.1": "HOLD_OK", "Q11.1": "OUT1_OK", "R52.1": "OUT1_OK",
           "Q13.1": "OUT2_OK", "R55.1": "OUT2_OK"}
assert before.keys() <= after.keys()
unchanged = before.keys() - changes.keys()
for pin in unchanged:
    assert {q for q in unchanged if before[q] == before[pin]} == {
        q for q in unchanged if after[q] == after[pin]}, pin
    assert before[pin].split("/")[-1] == after[pin].split("/")[-1], pin

gates = {"U14": ("VDD_OK", "BOOST_EN", "BOOST_OK"),
         "U15": ("VDD_OK", "DUMP_HOLD", "HOLD_OK"),
         "U16": ("BOOST_OK", "HOLD_OK", "ARM_OK"),
         "U5": ("ARM_OK", "CHARGE_EN", "CHARGE_OK"),
         "U17": ("HOLD_OK", "OUT_EN1", "OUT1_OK"),
         "U18": ("HOLD_OK", "OUT_EN2", "OUT2_OK")}
check = changes.copy()
for ref, (a, b, out) in gates.items():
    assert new[ref][0] == "74LVC1G08"
    for i, label in enumerate([a, b, "GND", out, "+3V3_MCU"], 1):
        check[f"{ref}.{i}"] = label
for i in range(56, 61):
    check[f"C{i}.1"], check[f"C{i}.2"] = "+3V3_MCU", "GND"
for i, signal in enumerate(["DUMP_HOLD", "OUT_EN1", "OUT_EN2", "BOOST_OK"], 77):
    check[manual_pin(f"R{i}.1")], check[manual_pin(f"R{i}.2")] = signal, "GND"
assert after.keys() == before.keys() | check.keys()
for name, pins in {
    "VDD": "U1.7 U4.3 U13.5 L6.2", "GND": "U4.1 U13.2 R47.2 R45.2 SW1.3 SW2.3 J5.2 J8.1",
    "VDD_OK": "U4.2", "BOOST_EN": "U9.48 R73.1", "DUMP_HOLD": "U9.25",
    "CHARGE_EN": "U9.26 R71.1", "OUT_EN1": "U9.27", "OUT_EN2": "U9.30",
    "FET_VDD": "C48.1 C49.1 C50.1 C51.1 C52.1 R45.1 Q8.2 SW1.2 TP3.1 J8.6",
    "DUMP_MID": "Q8.3 R47.1", "FET_VDD_SW": "SW1.1 J8.7", "HV_LINK": "J8.8 Q10.2",
    "HV_MID": "Q10.3 Q12.2", "OUT_SW": "Q12.3 SW2.2 J8.11",
    "OUTPUT_PRE": "SW2.1 R56.1", "OUTPUT_P": "R56.2 L7.1 J8.12",
    "PULSE_OUT": "L7.2 J8.9", "LOAD_P": "J8.10 J5.1"}.items():
    for pin in pins.split():
        check[pin] = name
for pin, name in check.items():
    matches = {n for n in after.values() if n.split("/")[-1] == name}
    assert matches == {after[pin]}, (pin, name, matches, after[pin])

# Drive the actual signal nets, then evaluate AND gates in dependency order.
sources = ["U4.2", "U9.48", "U9.25", "U9.26", "U9.27", "U9.30"]
loads = ["U13.4", "Q9.1", "Q6.1", "Q11.1", "Q13.1"]
rows = []
for bits in product((0, 1), repeat=6):
    state = {after[p]: v for p, v in zip(sources, bits)}
    for ref in gates:
        state[after[ref+".4"]] = state[after[ref+".1"]] & state[after[ref+".2"]]
    result = tuple(state[after[p]] for p in loads)
    ok, boost, hold, charge, en1, en2 = bits
    assert result == (ok & boost, ok & hold, ok & hold & boost & charge,
                      ok & hold & en1, ok & hold & en2), (bits, result)
    rows.append(bits + result)
with (HERE / "logic.csv").open("w", newline="") as f:
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow([check[p] for p in sources + loads])
    writer.writerows(rows)
print(f"OK: {len(new)} parts, {len(set(after.values()))} nets, {len(after)} pins, "
      f"{len(unchanged)} preserved, {len(changes)} rerouted, {len(after)-len(before)} added, "
      f"{len(rows)} logic cases")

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
