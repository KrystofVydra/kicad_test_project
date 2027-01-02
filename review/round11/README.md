# Revize 11 · propojky servisního konektoru J8

[Detail J8 a související listy](j8.pdf) · [Schéma](schema.pdf) · [Před a po](pred-po.pdf) · [Signály MCU](signaly.csv)

Oba rámečky ukazují, co propojit v provozní zástrčce. Bez zástrčky zůstanou obě dvojice rozpojené. Název začíná jménem propojky a končí označením součástky na příslušné straně. Předpona `MON` označuje samostatný měřicí bod.

| Servis/J8 | Původní síť | Nová síť | Místo na listu 12 | Další list |
|---|---|---|---|---|
| 7 | FET_VDD_SW | JP_HV_SW1 | za Výkon HV/SW1 | 5 · Měření/R14 |
| 8 | HV_LINK | JP_HV_Q10 | před Výkon HV/Q10 | 5 · Měření/R16 |
| 9 | PULSE_OUT | JP_OUT_L7 | za Výkon HV/L7 | — |
| 10 | LOAD_P | JP_OUT_J5 | Výkon HV/J5.1 | 6 · Volič/R83 |
| 11 | OUT_SW | MON_SW2_IN | mezi Výkon HV/Q12 a Výkon HV/SW2 | — |
| 12 | OUTPUT_P | MON_L7_IN | mezi Výkon HV/R56 a Výkon HV/L7 | — |

V přehledu mají popisek všechny tyto vodiče. Tmavě růžová označuje navíc odbočku na další list. Na listech Měření a Volič se připojuje pomocí stejného názvu na přehledovém listu. Odstranění těchto tří dvojic názvů by přerušilo spojení. Barvy signálů MCU zůstávají stejné. Napětí na obou stranách JP_HV měří MCU/U9 přes `MCU_ADC_JP_HV_SW1_SENSE` a `MCU_ADC_JP_HV_Q10_SENSE`.

## Zapojení zástrčky

- **Provoz** vyžaduje JP_HV (7–8) a JP_OUT (9–10).
- **Test** vyžaduje JP_HV (7–8). Nechat 9–10 rozpojené. Zkušební zátěž připojit mezi 9 a 1 (GND). Pro uzemnění Výkon HV/J5.1 spojit 10 s 1. V poloze OFF vede pin 10 na zem také přes Volič/R83 (1 kΩ).
- **Nikdy nepropojovat 11 a 12.** Propojení by přemostilo Výkon HV/SW2 a Výkon HV/R56.
- Před výměnou zástrčky vypnout napájení a ověřit vybití zásobníku.

## Kontrola

KiCad 10.0.9 hlásí [0 chyb ERC a 473 varování](erc.json). Z toho je 436 rozdílů knihovních symbolů a 37 upozornění na typy vývodů. Porovnání [netlistu](netlist.xml) s revizí 10 (`3a1a65c`) potvrdilo shodu všech 276 součástek, 771 vývodů a 167 sítí podle vývodů. [Kusovník](soucastky.csv) a [osazení](osazeni.csv) se nezměnily. Kontrolu lze zopakovat příkazem `python3 review/round11/verify.py` z kořene repozitáře. Jde o kontrolu schématu, funkce skutečné zástrčky vyžaduje ověření na hardwaru.

## Snímky ze schématu

| Strana | Obsah | Revize 10 | Revize 11 |
|---|---|---|---|
| 1 | Přehled zapojení | [Před](PNG/01-prehled-pred.png) | [Po](PNG/01-prehled-po.png) |
| 5 | Měření napětí a teploty | [Před](PNG/02-mereni-pred.png) | [Po](PNG/02-mereni-po.png) |
| 6 | Volič režimu | [Před](PNG/03-volic-pred.png) | [Po](PNG/03-volic-po.png) |
| 10 | Mikrokontrolér | [Před](PNG/04-mcu-pred.png) | [Po](PNG/04-mcu-po.png) |
| 12 | Výkon HV | [Před](PNG/05-vykon-pred.png) | [Po](PNG/05-vykon-po.png) |
| 14 | Servisní rozhraní | [Před](PNG/06-servis-pred.png) | [Po](PNG/06-servis-po.png) |
| 1 | Propojky a odbočky | [Před](PNG/07-j8-pred.png) | [Po](PNG/07-j8-po.png) |
| 12 | JP_HV   /   Servis/J8.7–8 | [Před](PNG/08-jp-hv-pred.png) | [Po](PNG/08-jp-hv-po.png) |
| 12 | JP_OUT   /   Servis/J8.9–10 | [Před](PNG/09-jp-out-pred.png) | [Po](PNG/09-jp-out-po.png) |
| 14 | Servis/J8   /   zapojení zástrčky | [Před](PNG/10-zastrcka-pred.png) | [Po](PNG/10-zastrcka-po.png) |
| 5 | Měření obou stran JP_HV | [Před](PNG/11-delice-pred.png) | [Po](PNG/11-delice-po.png) |
