# Revize 10 · ADC a UART

[Projekt KiCad](../../navrh/test_project_breakout_device.kicad_pro) · [Schéma](schema.pdf) · [Srovnání před a po](pred-po.pdf) · [Signály MCU](signaly.csv)

Osm analogových vstupů používá prefix `MCU_ADC_`. U teploty a voliče se označení ADC přesunulo ze závěru názvu. Servisní UART má prefix `MCU_UART_`. Směr TX a RX je vztažený k MCU/U9.

| Vývod MCU/U9 | Pin | Revize 09 | Revize 10 |
|---|---|---|---|
| 11 | PA0 | `MCU_FET_VDD_SENSE` | `MCU_ADC_FET_VDD_SENSE` |
| 12 | PA1 | `MCU_FET_VDD_SW_SENSE` | `MCU_ADC_FET_VDD_SW_SENSE` |
| 13 | PA2 | `MCU_VBAT_SENSE` | `MCU_ADC_VBAT_SENSE` |
| 14 | PA3 | `MCU_VDD_SENSE` | `MCU_ADC_VDD_SENSE` |
| 15 | PA4 | `MCU_NTC_ADC` | `MCU_ADC_NTC` |
| 16 | PA5 | `MCU_ROT_ADC` | `MCU_ADC_ROT` |
| 18 | PA7 | `MCU_CONT_SENSE` | `MCU_ADC_CONT_SENSE` |
| 19 | PB0 | `MCU_HV_LINK_SENSE` | `MCU_ADC_HV_LINK_SENSE` |
| 29 | PA9/UCPD1_DBCC1 | `MCU_TX` | `MCU_UART_TX` |
| 32 | PA10/UCPD1_DBCC2 | `MCU_RX` | `MCU_UART_RX` |

Na PA7 se měří spojitost přes dělič Výkon HV/R58 a Výkon HV/R59. Stavové vstupy `MCU_EXT_SENSE` a `MCU_UV_SENSE` jsou digitální. Jejich názvy i názvy signálů SPI a SWD zůstaly zachované.

## Kontrola

[Porovnání](verify.py) s revizí 09 (`7756be1`) potvrdilo shodu zapojení všech 771 vývodů ve 167 sítích. Změnilo se pouze deset názvů sítí. Oba kusovníky jsou identické. [ERC](erc.json) v KiCadu 10.0.9 hlásí 0 chyb, 436 varování kvůli rozdílům knihovních symbolů a 37 kvůli typům pinů. Kontrolu uložených exportů lze zopakovat příkazem `python3 review/round10/verify.py`.

[Netlist](netlist.xml) · [Kusovník včetně DNP](soucastky.csv) · [K osazení](osazeni.csv)

## Snímky před a po

| Strana | Obsah | Revize 09 | Revize 10 |
|---|---|---|---|
| 1 | Přehled zapojení | [Před](PNG/01-prehled-pred.png) | [Po](PNG/01-prehled-po.png) |
| 5 | Měření napětí a teploty | [Před](PNG/02-mereni-pred.png) | [Po](PNG/02-mereni-po.png) |
| 6 | Volič režimu | [Před](PNG/03-volic-pred.png) | [Po](PNG/03-volic-po.png) |
| 10 | Mikrokontrolér | [Před](PNG/04-mcu-pred.png) | [Po](PNG/04-mcu-po.png) |
| 12 | Výkon HV | [Před](PNG/05-vykon-pred.png) | [Po](PNG/05-vykon-po.png) |
| 14 | Servisní rozhraní | [Před](PNG/06-servis-pred.png) | [Po](PNG/06-servis-po.png) |
| 10 | Detail vývodů MCU/U9 | [Před](PNG/07-piny-pred.png) | [Po](PNG/07-piny-po.png) |
| 12 | Měření spojitosti | [Před](PNG/08-spojitost-pred.png) | [Po](PNG/08-spojitost-po.png) |
| 14 | Detail UART | [Před](PNG/09-uart-pred.png) | [Po](PNG/09-uart-po.png) |
