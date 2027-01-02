# Revize 09 · Propojky J8, logika HV a směry signálů

[Projekt pro KiCad 10](../../navrh/test_project_breakout_device.kicad_pro) · [Výkon, logika, přehled a MCU](hv.pdf) · [Celé schéma](schema.pdf) · [19 porovnání před a po](pred-po.pdf)

## Výkon HV a propojky

Oba rámečky **PROPOJKA** označují propojení v zástrčce Servis/J8. Sítě na desce zůstávají oddělené. Zástrčku měň jen při vypnutém napájení a po ověření vybití zásobníku.

| Piny Servis/J8 | Sítě | Provoz | Test |
|---|---|---|---|
| 7–8 | FET_VDD_SW ↔ HV_LINK | Spojit | Spojit |
| 9–10 | PULSE_OUT ↔ LOAD_P | Spojit | Nepropojovat |

Při testu se zátěž připojuje mezi Servis/J8.9 a Servis/J8.1. Spojením Servis/J8.10 s Servis/J8.1 se uzemní Výkon HV/J5.1. Zapojení je rozepsané na listu 14.

## Jak číst logiku HV

List 13 má formát A3. Nad každým obvodem je typ a úloha, pod nadpisem dva krátké řádky s podmínkami. Označení součástek zůstalo přímo u symbolů.

1. **Horní řada ověřuje zdroj a napětí.** Logika HV/U26 je AND. Povolí CLEAR_N, když je VDD v pořádku a zvolený zdroj odpovídá očekávání. Klopný obvod D Logika HV/U24 pak na náběžnou hranu MCU_HV_ARM uloží povolení. Nula na CLEAR_N ho okamžitě zruší. Samotný návrat platného napájení povolení neobnoví.
2. **Prostřední řada řídí pulz.** NOR vyhodnotí klid obou povelů. Klopný obvod sleduje ukončení cyklu. Hradlo SAFE vyžaduje současně MCU_HV_ARM, MCU_ARM_LATCH a CYCLE_OK. Další dvě hradla propustí povely k výstupním spínačům pouze při HOLD_OK.
3. **Dolní řada ovládá měnič, vybíjení a nabíjení.** Povel k pulzu nastaví IDLE na nulu a zablokuje měnič i nabíjení. Ztráta HOLD_OK uvolní aktivní vybíjení.

## Barvy signálů MCU

Barva je vztažená k MCU/U9 na všech listech. Stejnou barvu mají vodiče, popisky i hierarchické porty daného signálu. Sítě za hradly si ponechávají běžnou barvu.

| Barva | Směr z pohledu MCU/U9 | Počet sítí |
|---|---|---|
| Modrá | Vstup do MCU | 20 |
| Oranžová | Výstup z MCU | 20 |
| Fialová | Obousměrný signál | 2 |

U SWDIO a NRST je vyznačená obousměrná funkce. Pro NRST se předpokládá výchozí režim resetovacího pinu. Směry odpovídají zamýšlenému použití ve schématu. Skutečné nastavení GPIO a voleb resetu ověř při integraci firmwaru. [Přehled všech vývodů a barev](signaly.csv)

## Ověření

Porovnání s revizí 08 (`33963d3`) potvrdilo shodu 276 součástek, 771 vývodů, 167 sítí, jejich názvů i obou kusovníků. Propojky jsou jen grafické značky. KiCad 10.0.9 hlásí 0 chyb a 473 varování. 436 se týká rozdílů knihovních symbolů a 37 typů pinů. Pouzdra Výkon HV/SW1 a Výkon HV/SW2 zůstávají na fázi PCB. Revize mění grafiku a popisy. Ověření na skutečném zařízení zůstává otevřené.

[Kontrolní skript](verify.py) spusť z kořene pomocí `python3 review/round9/verify.py`. Kontroluje uložené exporty a barvy popisků ve zdrojových souborech. Po další úpravě schématu obnov exporty.

[ERC](erc.json) · [Netlist](netlist.xml) · [Kusovník včetně DNP](soucastky.csv) · [K osazení](osazeni.csv)

## Snímky před a po

| Strana PDF | Obsah | Revize 08 | Revize 09 |
|---|---|---|---|
| 1 | Přehled zapojení | [Před](PNG/01-prehled-pred.png) | [Po](PNG/01-prehled-po.png) |
| 5 | Měření napětí a teploty | [Před](PNG/02-mereni-pred.png) | [Po](PNG/02-mereni-po.png) |
| 6 | Volič režimu | [Před](PNG/03-volic-pred.png) | [Po](PNG/03-volic-po.png) |
| 7 | Oddělený vstup 1 | [Před](PNG/04-in1-pred.png) | [Po](PNG/04-in1-po.png) |
| 8 | Oddělený vstup 2 | [Před](PNG/05-in2-pred.png) | [Po](PNG/05-in2-po.png) |
| 9 | Oddělený vstup 3 | [Před](PNG/06-in3-pred.png) | [Po](PNG/06-in3-po.png) |
| 10 | Mikrokontrolér, EEPROM a dohled | [Před](PNG/07-mcu-pred.png) | [Po](PNG/07-mcu-po.png) |
| 11 | Akcelerometr | [Před](PNG/08-akcelerometr-pred.png) | [Po](PNG/08-akcelerometr-po.png) |
| 12 | Výkon HV | [Před](PNG/09-vykon-pred.png) | [Po](PNG/09-vykon-po.png) |
| 13 | Logika HV a ochrany | [Před](PNG/10-logika-pred.png) | [Po](PNG/10-logika-po.png) |
| 14 | Servisní rozhraní | [Před](PNG/11-servis-pred.png) | [Po](PNG/11-servis-po.png) |
| 15 | Stavové LED a bzučák | [Před](PNG/12-led-pred.png) | [Po](PNG/12-led-po.png) |
| 12 | Propojka na pinech 7 a 8 | [Před](PNG/13-j8-7-8-pred.png) | [Po](PNG/13-j8-7-8-po.png) |
| 12 | Propojka na pinech 9 a 10 | [Před](PNG/14-j8-9-10-pred.png) | [Po](PNG/14-j8-9-10-po.png) |
| 13 | Kontrola napájení a uložení povolení | [Před](PNG/15-zdroj-pred.png) | [Po](PNG/15-zdroj-po.png) |
| 13 | Řízení výstupního pulzu | [Před](PNG/16-pulz-pred.png) | [Po](PNG/16-pulz-po.png) |
| 13 | Řízení měniče, vybíjení a nabíjení | [Před](PNG/17-nabijeni-pred.png) | [Po](PNG/17-nabijeni-po.png) |
| 1 | Signály mezi MCU a logikou HV | [Před](PNG/18-smery-pred.png) | [Po](PNG/18-smery-po.png) |
| 10 | Detail vývodů MCU/U9 | [Před](PNG/19-piny-pred.png) | [Po](PNG/19-piny-po.png) |
