# Breakout device · KiCad 10

**Aktuální elektrický návrh** otevři přes [navrh/test_project_breakout_device.kicad_pro](navrh/test_project_breakout_device.kicad_pro). Přehled a oba listy HV mají formát A3, zbývajících 12 stran má formát A4. Jde o návrh k ověření. Bezpečné zastavení a časy vybíjení na skutečném zařízení ještě nejsou potvrzené.

- [Revize 11 · propojky a měřicí body J8](review/round11/README.md)
- [Detail J8](review/round11/j8.pdf) · [Celé schéma](review/round11/schema.pdf) · [11 srovnání před a po](review/round11/pred-po.pdf) · [Snímky](review/round11/PNG)
- [Signály MCU](review/round11/signaly.csv) · [Kusovník s DNP](review/round11/soucastky.csv) · [K osazení](review/round11/osazeni.csv) · [ERC](review/round11/erc.json) · [Netlist](review/round11/netlist.xml)

## Archiv výsledků

- [Revize 10 · názvy signálů ADC a UART](review/round10/README.md)
- [Celé schéma](review/round10/schema.pdf) · [9 srovnání před a po](review/round10/pred-po.pdf) · [Snímky](review/round10/PNG)
- [Signály MCU](review/round10/signaly.csv) · [Kusovník s DNP](review/round10/soucastky.csv) · [K osazení](review/round10/osazeni.csv) · [ERC](review/round10/erc.json) · [Netlist](review/round10/netlist.xml)

- [Revize 09 · propojky J8, logika HV a směry signálů](review/round9/README.md)
- [Výkon, logika, přehled a MCU](review/round9/hv.pdf) · [Celé schéma](review/round9/schema.pdf) · [19 srovnání před a po](review/round9/pred-po.pdf) · [Snímky](review/round9/PNG)
- [Směry signálů MCU](review/round9/signaly.csv) · [Kusovník s DNP](review/round9/soucastky.csv) · [K osazení](review/round9/osazeni.csv) · [ERC](review/round9/erc.json) · [Netlist](review/round9/netlist.xml)

- [Revize 08 · rozdělení HV, signály MCU a parametry součástek](review/round8/README.md)
- [Přehled a oba listy HV](review/round8/hv.pdf) · [Celé schéma](review/round8/schema.pdf) · [24 srovnání před a po](review/round8/pred-po.pdf) · [Snímky](review/round8/PNG)
- [Signály MCU](review/round8/signaly.csv) · [Kusovník s DNP](review/round8/soucastky.csv) · [K osazení](review/round8/osazeni.csv) · [ERC](review/round8/erc.json) · [Netlist](review/round8/netlist.xml)

- [Revize 07 · české poznámky, sjednocené MOSFETy a osazení EEPROM](review/round7/README.md)
- [Schéma](review/round7/schema.pdf) · [19 porovnání před a po](review/round7/pred-po.pdf) · [Snímky](review/round7/PNG)
- [Kusovník s DNP](review/round7/soucastky.csv) · [K osazení](review/round7/osazeni.csv) · [ERC](review/round7/erc.json) · [Netlist](review/round7/netlist.xml)

- [Revize 06 · polovodičové přepínání, paměť podpětí a kontrola po 10 s](review/round6/README.md)
- [Schéma](review/round6/schema.pdf) · [Změněné listy](review/round6/zmeny.pdf) · [9 srovnání před a po](review/round6/pred-po.pdf)
- [Průběhy](review/round6/prubehy.pdf) · [ERC](review/round6/erc.json) · [Netlist](review/round6/netlist.xml) · [Modul C a testy](firmware/README.md)

- [Revize 05 · odpojení J1, paměť podpětí, odběr HV a vybití po pulzu](review/round5/README.md)
- [Schéma](review/round5/schema.pdf) · [Změněné listy](review/round5/zmeny.pdf) · [13 srovnání před a po](review/round5/pred-po.pdf)
- [Průběhy nabíjení](review/round5/prubehy.pdf) · [ERC](review/round5/erc.json) · [Netlist](review/round5/netlist.xml) · [Logika](review/round5/logic.csv)

- [Revize 04 · J0 a tři izolované vstupy](review/round4/README.md) · [9 porovnání před a po](review/round4/pred-po.pdf)
- [Celé schéma](review/round4/schema.pdf) · [Pět upravených listů](review/round4/vstupy.pdf)
- [ERC](review/round4/erc.json) · [Netlist](review/round4/netlist.xml) · [Kontrola logiky](review/round4/logic.csv)

- [Revize 03 · napájení, OFF a zásobník](review/round3/README.md) · [12 porovnání před a po](review/round3/pred-po.pdf)
- [Schéma](review/round3/schema.pdf) · [List HV](review/round3/hv.pdf) · [Průběhy](review/round3/prubehy.pdf)
- [ERC](review/round3/erc.json) · [Netlist](review/round3/netlist.xml) · [Kontrola logiky](review/round3/logic.csv)

- [Druhá elektrická revize](review/round2/README.md) · [PDF s výpočty a průběhy](review/round2/revize.pdf) · [U10 je DNP](review/round2/U10-porovnani.png)
- [Kontrola HV, UVLO a servisního portu](review/hv/README.md)
- [List HV](review/hv/hv.pdf) · [Celé schéma](review/hv/schema.pdf)
- [Sjednocení kresby, VDD a EEPROM](review/style/README.md) · [24 porovnání před a po](review/style/pred-po.pdf) · [Snímky](review/style/PNG)
- [Předchozí elektrická úprava HV v e1595ee](review/hv/pred-po.pdf)
- [ERC](review/hv/erc.json) · [Netlist](review/hv/netlist.xml) · [Kontrola logiky](review/hv/logic.csv)

Soukromou knihovnu KiCad ulož do adresáře `kicad_library` vedle `kicad_test_project`. Projektové symboly a pouzdra jsou v `libs`. V archivu zachovej vzájemnou polohu složek.

## Předchozí revize

[Projekt v kořeni](test_project_breakout_device.kicad_pro) zachovává původní zapojení po grafickém úklidu. [Předchozí revize](review/README.md) obsahuje i nadále důležitá omezení napájení, vstupů a solenoidu. Exporty, patch a archivy přímo v `review/` zachycují stav před přepracováním HV v commitu 947343b. Aktuální výstupy jsou v `review/round7/`. Starý patch znovu neaplikuj.
