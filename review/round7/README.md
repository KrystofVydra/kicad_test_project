# Revize 07 · České schéma a osazení EEPROM

[Projekt pro KiCad 10](../../navrh/test_project_breakout_device.kicad_pro) · [Schéma](schema.pdf) · [19 porovnání před a po](pred-po.pdf) · [Samostatné snímky](PNG)

Všech 15 listů má české názvy a poznámky. Každý z 26 integrovaných obvodů má popis funkce. Názvy sítí, signálů, hodnoty a označení součástek zůstávají stejné. Překlad názvů listů mění cesty k lokálním sítím v exportu. Při porovnání zapojení proto kontrolujeme celé skupiny propojených vývodů.

## Dohoda o napájení

- **J0 musí fungovat i s nefunkčním nebo chybějícím článkem.** D25–D27 a D29 ovládají Q1 podle polohy SW0. D28 brání zpětnému napájení MCU. U23 je spínač napájení z článku. Při platném J0 odpojí článek a vybije uzel VBAT přes QOD.
- **Možné budoucí zjednodušení** připadá v úvahu pouze po zrušení tohoto požadavku. Pak lze řídit Q1 malým N-MOSFETem z CELL_SW před U23, vynechat D25–D27 i D29 a znovu posoudit D28 a prahy ADC. Za U23 při platném J0 napětí VBAT zaniká.
- **R89, R93 a R94** omezují proud při nabíjení vstupních kondenzátorů a tlumí překmity kabelu. Tři paralelní odpory 4,7 Ω dělí energii pulzu. Náhrada jedním odporem kolem 1,5 Ω vyžaduje ověření pulzní zatížitelnosti.
- **D0 se osazuje, R97 zůstává DNP.** R97 místo D0 je zkušební varianta pro 4 V s externí ochranou polarity.

## Symboly a osazení

V [místní knihovně](../../libs/PowerRev.kicad_sym) jsou tři stejně velké značky s vnitřní diodou. P-MOSFETy Q1, Q5, Q10 a Q12 používají PMOS_GSD. Deset tranzistorů BSS138LT3G používá NMOS_GSD. Q2–Q4 jsou ochuzovací BSP149 se souvislým kanálem a pořadím vývodů G–D–S. Q15 je tyristor.

**Bez EEPROM se neosazují U10, C41 (100 nF) a R74 (47 kΩ na EEP_CS).** Při doplnění EEPROM osadit celou trojici. Původní DNP Q15, R60, R62 a R97 zůstávají. [Kusovník s DNP](soucastky.csv) obsahuje 272 položek, [kusovník k osazení](osazeni.csv) 265. Měřicí body TP0–TP3 jsou v obou exportech mimo kusovník.

## Ověření

[Kontrolu](verify.py) spustíš příkazem `python3 verify.py`. Porovnává [netlist](netlist.xml) s revizí 06 a ověřuje obě varianty kusovníku. Shoduje se 276 součástek, 771 vývodů včetně jejich typů a funkcí a 167 sítí. [ERC](erc.json) v KiCadu 10.0.9 má 0 chyb a 489 varování, z toho 452 rozdílů knihovních symbolů a 37 upozornění na typy propojených vývodů. Přiřazená pouzdra prošla kontrolou čísel plošek. SW1 a SW2 čekají na výběr pouzdra při návrhu PCB.

Elektrické limity z [revize 06](../round6/README.md) zůstávají v platnosti. Tato revize nemění výkonovou cestu ani firmware.

## Snímky z KiCadu

| List nebo detail | Před | Po |
|---|---|---|
| 1 · Přehled zapojení | [Před](PNG/01-prehled-pred.png) | [Po](PNG/01-prehled-po.png) |
| 2 · Vstupní ochrany a měnič U0 | [Před](PNG/02-j0-pred.png) | [Po](PNG/02-j0-po.png) |
| 3 · Volba zdroje | [Před](PNG/03-zdroje-pred.png) | [Po](PNG/03-zdroje-po.png) |
| 4 · Napájení logiky a periferií | [Před](PNG/04-napajeni-pred.png) | [Po](PNG/04-napajeni-po.png) |
| 5 · Měření napětí a teploty | [Před](PNG/05-mereni-pred.png) | [Po](PNG/05-mereni-po.png) |
| 6 · Volba režimu | [Před](PNG/06-volic-pred.png) | [Po](PNG/06-volic-po.png) |
| 7 · Oddělený vstup J2 | [Před](PNG/07-vstup1-pred.png) | [Po](PNG/07-vstup1-po.png) |
| 8 · Oddělený vstup J3 | [Před](PNG/08-vstup2-pred.png) | [Po](PNG/08-vstup2-po.png) |
| 9 · Oddělený vstup J4 | [Před](PNG/09-vstup3-pred.png) | [Po](PNG/09-vstup3-po.png) |
| 10 · Mikrokontrolér, EEPROM a dohled | [Před](PNG/10-mcu-pred.png) | [Po](PNG/10-mcu-po.png) |
| 11 · Akcelerometr U12 | [Před](PNG/11-akcelerometr-pred.png) | [Po](PNG/11-akcelerometr-po.png) |
| 12 · Výkonová část HV | [Před](PNG/12-hv-pred.png) | [Po](PNG/12-hv-po.png) |
| 13 · Povolení HV a servis článku | [Před](PNG/13-povoleni-pred.png) | [Po](PNG/13-povoleni-po.png) |
| 14 · Servisní rozhraní | [Před](PNG/14-servis-pred.png) | [Po](PNG/14-servis-po.png) |
| 15 · Stavové LED a bzučák | [Před](PNG/15-led-pred.png) | [Po](PNG/15-led-po.png) |
| 10 · Detail EEPROM a součástek DNP | [Před](PNG/16-eeprom-pred.png) | [Po](PNG/16-eeprom-po.png) |
| 12 · Detail výkonového spínače a jeho budiče | [Před](PNG/17-q10-q11-pred.png) | [Po](PNG/17-q10-q11-po.png) |
| 3 · Detail spínače U23 | [Před](PNG/18-u23-pred.png) | [Po](PNG/18-u23-po.png) |
| 12 · Detail povolení a ochranné logiky | [Před](PNG/19-hradla-pred.png) | [Po](PNG/19-hradla-po.png) |
