# Revize 08 · Rozdělení HV a názvy signálů

[Otevřít projekt v KiCadu](../../navrh/test_project_breakout_device.kicad_pro) · [Přehled a oba listy HV](hv.pdf) · [Celé schéma](schema.pdf) · [24 srovnání před a po](pred-po.pdf)

## Jak číst schéma

V přehledu postupuj zleva od vstupů a měření přes MCU k řídicím hradlům a spínačům. V horní řadě jsou zdroje, volič režimu a stabilizátory. Přehled a výkonová část mají formát A3, ostatní listy A4.

| List | Co na něm hledat |
|---|---|
| 10. Mikrokontrolér | Příkazy, zpětná vazba, převodník ADC, komunikace a dohled |
| 13. Logika HV a ochrany | Nahoře hlídání VDD, volba zdroje a západka povolení. Uprostřed řízení výstupu, dole hradla měniče, vybíjení a nabíjení. |
| 12. Výkon HV | Nahoře zleva VDD, měnič U13, nabíjení, zásobník a vybíjení. Vodič FET_VDD pokračuje do druhé řady přes SW1, propojky servisního konektoru, oba výstupní spínače a SW2 až k J5. |
| 14. Servisní rozhraní | Servis/J8, měřicí body a volitelné servisní vybití článku. Zásobník vybíjí Výkon HV/Q8 přes Výkon HV/R47. |
| 15. Stavové LED a bzučák | Samostatné výstupy pro signalizaci |

Z logiky do výkonové části vede pět povelů. **BOOST_OK** povoluje měnič, **HOLD_OK** blokuje aktivní vybíjení, **CHARGE_OK** povoluje nabíjení a **OUT1_OK** a **OUT2_OK** ovládají oba výstupní spínače. Kontrola spojitosti vede stejně jako dřív přímo mezi MCU a výkonovou částí přes `MCU_CONT` a `MCU_CONT_SENSE`.

[Tabulka 42 signálů MCU](signaly.csv) obsahuje fyzický vývod, označení pinu, původní i nový název a další listy s připojenými součástkami. Signály přímo připojené na MCU/U9 začínají `MCU_`. Společný list vstupů má port `MCU_IN`, v přehledu jsou jednotlivé sítě `MCU_IN1` až `MCU_IN3`. Napájení, zem a dva nezapojené vývody zůstávají beze změny. Globální popisky zůstaly pouze pro napájení včetně FET_VDD a země. Krátké odkazy jako Volba zdroje/U23 a Servis/TP3 označují list a součástku.

## Součástky a osazení

- [Kompletní kusovník](soucastky.csv) obsahuje 272 položek včetně sedmi DNP. [K osazení](osazeni.csv) je 265 položek. Servis/TP0 až Servis/TP3 jsou mimo kusovník.
- Požadovaná tolerance je v poli `Tolerance` u 19 rezistorů. Pole `Voltage` je u 14 kondenzátorů a pojistky Vstup/F0. Napěťové údaje vyjadřují minimální požadované jmenovité napětí. U kondenzátorů navíc platí požadavek na účinnou kapacitu při pracovním napětí, pokud ho schéma uvádí.
- Výkon HV/L6 má skryté pole `MPN` s hodnotou `SRR1005-152K`. Parametry původně spojené v jednom textu s hodnotou jsou teď v samostatných sloupcích. Při vlastním exportu BOM je zahrň do výběru polí.

## Kontrola vůči revizi 07

Spusť `python3 review/round8/verify.py` z kořene repozitáře. Skript porovná uložené [netlisty](netlist.xml) podle množin vývodů a zkontroluje názvy, součástky, pouzdra, DNP, oba kusovníky, tabulku signálů a [ERC](erc.json). Po úpravě projektu je nutné exporty obnovit.

Porovnání netlistů z KiCadu 10.0.9 potvrdilo shodu zapojení všech 276 součástek, 771 vývodů a 167 sítí s revizí `d8b3ca7`. ERC má 0 chyb a 473 varování. 436 se týká rozdílů mezi vloženými a knihovními symboly, 37 spojení s neurčeným typem pinu. Kontrola čísel vývodů proti ploškám přiřazených pouzder prošla. Pouzdra Výkon HV/SW1 a Výkon HV/SW2 zůstávají na fázi PCB.

Tato revize nemění elektrickou funkci ani kód firmwaru. Ověření vybíjení, reakce na podpětí a bezpečného zastavení na skutečném zařízení zůstává otevřené. Zákaz automatického restartu po uvolnění SW1 nebo SW2 zatím nebyl doplněn.

## Snímky před a po

Každá dvojice ukazuje stejnou část stránky ve výstupu KiCadu z revizí 07 a 08. Přesuny mezi listy jsou vidět na celých stranách 12 až 14.

| Strana PDF | Obsah | Revize 07 | Revize 08 |
|---|---|---|---|
| 1 | Přehled zapojení | [Před](PNG/01-prehled-pred.png) | [Po](PNG/01-prehled-po.png) |
| 2 | Vstup J0 | [Před](PNG/02-j0-pred.png) | [Po](PNG/02-j0-po.png) |
| 3 | Volba zdroje | [Před](PNG/03-volba-pred.png) | [Po](PNG/03-volba-po.png) |
| 4 | Napájení 3,3 V a 5 V | [Před](PNG/04-napajeni-pred.png) | [Po](PNG/04-napajeni-po.png) |
| 5 | Měření napětí a teploty | [Před](PNG/05-mereni-pred.png) | [Po](PNG/05-mereni-po.png) |
| 6 | Volič režimu | [Před](PNG/06-volic-pred.png) | [Po](PNG/06-volic-po.png) |
| 7 | Oddělený vstup 1 | [Před](PNG/07-in1-pred.png) | [Po](PNG/07-in1-po.png) |
| 8 | Oddělený vstup 2 | [Před](PNG/08-in2-pred.png) | [Po](PNG/08-in2-po.png) |
| 9 | Oddělený vstup 3 | [Před](PNG/09-in3-pred.png) | [Po](PNG/09-in3-po.png) |
| 10 | Mikrokontrolér, EEPROM a dohled | [Před](PNG/10-mcu-pred.png) | [Po](PNG/10-mcu-po.png) |
| 11 | Akcelerometr | [Před](PNG/11-akcelerometr-pred.png) | [Po](PNG/11-akcelerometr-po.png) |
| 12 | Výkon HV | [Před](PNG/12-vykon-pred.png) | [Po](PNG/12-vykon-po.png) |
| 13 | Logika HV a ochrany | [Před](PNG/13-logika-pred.png) | [Po](PNG/13-logika-po.png) |
| 14 | Servisní rozhraní | [Před](PNG/14-servis-pred.png) | [Po](PNG/14-servis-po.png) |
| 15 | Stavové LED a bzučák | [Před](PNG/15-led-pred.png) | [Po](PNG/15-led-po.png) |
| 2 | Detail vstupních ochran | [Před](PNG/16-ochrana-pred.png) | [Po](PNG/16-ochrana-po.png) |
| 2 | Detail měniče na vstupu | [Před](PNG/17-regulace-pred.png) | [Po](PNG/17-regulace-po.png) |
| 4 | Detail nastavení měniče | [Před](PNG/18-cfg-pred.png) | [Po](PNG/18-cfg-po.png) |
| 5 | Detail děličů HV | [Před](PNG/19-delice-pred.png) | [Po](PNG/19-delice-po.png) |
| 10 | Detail vývodů U9 | [Před](PNG/20-piny-pred.png) | [Po](PNG/20-piny-po.png) |
| 12 | Detail měniče U13 | [Před](PNG/21-menic-pred.png) | [Po](PNG/21-menic-po.png) |
| 12 | Detail zásobníku | [Před](PNG/22-zasobnik-pred.png) | [Po](PNG/22-zasobnik-po.png) |
| 12 | Detail vybíjení | [Před](PNG/23-vybijeni-pred.png) | [Po](PNG/23-vybijeni-po.png) |
| 14 | Detail servisní zástrčky | [Před](PNG/24-j8-pred.png) | [Po](PNG/24-j8-po.png) |
