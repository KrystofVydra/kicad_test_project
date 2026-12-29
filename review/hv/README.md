# HV, podpětí a servisní režimy

**Stav návrhu k revizi.** V logickém modelu pokles VDD_OK zablokuje měnič, přívod energie do zásobníku i oba výkonové spínače a vyžádá vybití. Skutečné prahy, dobu vybíjení a bezpečnostní funkci zastavení je potřeba ověřit na hardwaru. Schéma dosud umožňuje opětovné sepnutí po odeznění poruchy. PCB je prázdná.

[Společný list HV](hv.pdf) · [Schéma](schema.pdf) · [Grafická revize](../style/README.md) · [Nové porovnání před a po](../style/pred-po.pdf) · [Původní změny HV](pred-po.pdf) · [Předchozí revize se zbývajícími riziky](../README.md)

## Kde začít

Otevři [projekt v navrh](../../navrh/test_project_breakout_device.kicad_pro). Na přehledu sleduj horní větev zleva doprava. U1 vybírá mezi externí větví z J0 přes U0 a článkem LS14250 na J1. Výstup VDD vede přímo do U13. Regulátory U2 a U3 jsou paralelní větev. Logika HV používá +3V3_MCU za D3.

Na stránce 12 je původní list 04 spojený s 12. Čísla ostatních bloků zůstala zachována, proto se mohou lišit od pořadí stránek. Nahoře je U13 → D10 → Q5 → R44 → C48 až C52 a vybíjení. Vodič od zásobníku pokračuje vlevo do SW1 a dál přes výstupní spínače k J5. Mezery J8 jsou úmyslné. Dole jsou U4 a povolovací hradla. Samostatný servisní obvod Q15 vybíjí primární článek, jeho aktivace nevybíjí zásobník HV.

## Co ovládá nabíjení

U4 je navržen jako TLV809EA29 s aktivně nízkým resetem. Sleduje **VDD za muxem**. Hodnota okolo 2,9 V je návrhový předpoklad. Před objednáním ověř přesný typ, pinout, toleranci prahu, hysterezi, zpoždění, chování při zániku napájení a povolené napětí na U14 a U15 i při vypnutých 3,3 V. Při kontrole nebyly dostupné všechny potřebné údaje výrobců.

| Podmínka | Očekávaná funkce |
|---|---|
| J0 platný, J1 chybí nebo je vybitá | Pokud U1 dodává platné VDD a běží logika, nabíjení lze povolit. Zapojení nevyžaduje VBAT_OK. |
| Jen J1, VDD pod prahem | U4 drží VDD_OK nízko. Měnič, nabíjení a výstup mají být vypnuté. Q9 má uvolnit aktivní vybíjení. |
| Jen J1, slabý článek s napětím naprázdno nad prahem | První pokus je možný. Při poklesu a zotavení může obvod opakovaně startovat. UVLO samo nezjistí využitelnou kapacitu. |
| Reset MCU, vstupy ve vysoké impedanci | R71, R73 a R77–R79 stahují povely. R80 stahuje EN U13. Nutno změřit také přechodové stavy. |
| SW1 nebo SW2 stisknutý | Hlavní proudová cesta k zátěži se přeruší. Napětí na zásobníku může zůstat a nabíjení není kontakty blokováno. |

U14 vytváří BOOST_OK z VDD_OK a BOOST_EN. U15 vytváří HOLD_OK z VDD_OK a DUMP_HOLD. U16 a U5 propustí CHARGE_EN pouze při BOOST_OK i HOLD_OK. U17 a U18 podmiňují OUT_EN1 a OUT_EN2 signálem HOLD_OK. C56–C60 blokují napájení přidaných hradel. Všechny nové pozice používají existující symboly a pouzdra.

**Požadavek na firmware.** Výchozí stav má všechny povely nulové. Před nabíjením musí být DUMP_HOLD aktivní a vybíjecí větev zavřená. Potom lze povolit BOOST_EN a CHARGE_EN. Samotné BOOST_EN může nabít uzel TP2 i při nízkém DUMP_HOLD. Před impulzem vypnout nabíjení, ověřit úroveň zásobníku a vyloučit sepnutí Q14. Výstup lze povolit i s vypnutým měničem. Po impulzu zakázat výstupy a měnič, zrušit DUMP_HOLD a kontrolovat pokles napětí. Logika sama nevylučuje současný povel k nabíjení a sepnutí výstupu ani kolizi s CONT. Firmware nebyl součástí změny.

## Vybíjení a zátěž

- Pětkrát 82 µF při 24 V znamená 410 µF a 118 mJ. Při HOLD_OK = 0 má Q9 vypnout, R46 přitáhnout hradlo Q7 ke zdroji a R48 otevřít Q8. Na R47 (47 Ω) vychází ideálně počátečních 0,51 A, 12,3 W a časová konstanta 19,3 ms. Ověřit impulzní křivku 2W rezistoru, opakování, VGS, VDS, oblast bezpečného provozu a ohřev tranzistorů. Při nízkém napětí může Q8 přestat vést.
- **R45 jsem zvolil 47 kΩ místo 4,7 MΩ** jako trvalou záložní cestu. Bez dalšího přívodu energie dává samotný R45 časovou konstantu 19,27 s. Z 24 V na 1 V je to nominálně 61,2 s podle t = RC ln(24/1). Hodnota 1 V slouží pro srovnání. Mez pro manipulaci musí vycházet z posouzení zařízení. Při udržování 24 V přibývá proti původnímu stavu přibližně 0,506 mA na zásobníku, tedy asi 4,2 mA z 3,6V článku při účinnosti 80 %. Zohledni to v rozpočtu výdrže.
- Vypnutí EN U13 samo neodpojí L6 a D10. Napětí TP2 může zůstat přítomné. Před manipulací odpoj zdroje, ověř **TP2 i TP3 proti GND** a zkontroluj, že napětí znovu nenarůstá. Časovač ani samotný stav MCU bezpečné vybití nedokládají.
- Pro solenoid 5–10 Ω s R56 = 22 Ω je při 24 V odporová horní mez 0,75 až 0,89 A. Skutečný proud závisí na indukčnosti a poklesu napětí. Ověřit přítah, odpad, D16, R56, zatížení kontaktů a proud do +3V3_MCU přes R57. Univerzální přítah ani dobu odpadu nelze bez měření zaručit. Proudovou rezervu LS14250, náběh měniče a opakování impulzů ověřit podle výrobce článku.

## Servis a zastavení

| Režim J8 | Zapojení a výsledek |
|---|---|
| Prázdný | Obě mezery rozpojené. J5 má stále vazbu na měření přes R57. |
| Provoz | Spojit 7–8 a 9–10. Se zavřenými NC kontakty a oběma sepnutými tranzistory je možný impulz na J5. |
| Test | Spojit 7–8, oddělit 9 od 10, připojit dimenzovanou zátěž mezi 9 a 1 a propojit 10–1. J5 je zkratován vůči společné zemi. |

Piny 11 a 12 nikdy nepropojovat. J8.6 je před SW1. J8.4 vede na primární článek. Ověř proud návratovým pinem 1, mechanické klíčování a číslování protikusu. Nepřepojovat pod napětím. Zkrat 10–1 blokuje běžný test kontinuity. Ověření optočlenů vyžaduje buzení J2–J4.

**SW1 a SW2 nelze na základě tohoto zapojení schválit jako bezpečnostní E-stop.** Každý přepíná COM z NC na uzemněný NO. Ověřit přepínání bez překryvu, mechaniku a DC zatížení. Chybí samostatná kontrola obou kontaktů, blokace opětovného startu a povinný nový povel po ručním resetu. Pro bezpečnostní použití posoudit riziko a navrhnout monitorované odpojení s vhodnými kontakty, zákazem nabíjení a vynuceným vybíjením i při poruše MCU. Potvrdit čas zastavení včetně doběhu proudu cívkou.

## Ověření

- KiCad 10.0.9, 15 stran, 13× A4 a 2× A3. [ERC](erc.json) hlásí 0 chyb a 439 varování. 383 je rozdíl symbolu proti knihovně a 56 se týká typů pinů včetně sdíleného MISO. Pravidla ERC zůstala stejná. Čísla padů odpovídají vývodům přiřazených pouzder. SW1 a SW2 nadále nemají vybrané pouzdro.
- [Netlist](netlist.xml) má 231 součástek, 144 sítí a 646 vývodů. Po zohlednění [přečíslování a otočení rezistorů](../style/README.md) oproti verzi 947343b bylo zachováno 592 původních připojení, 11 upraveno a 43 přidáno. Z původních hodnot se změnil pouze R45. Výpočet porovnává celé skupiny propojených pinů i při přesunu mezi listy.
- [Ověřovací skript](verify.py) zkontroloval [64 kombinací](logic.csv) ideálních logických vstupů a 48 kombinací poloh SW1, SW2, Q10, Q12 a tří režimů J8. Model předpokládá správnou funkci součástek, neřeší časování, svody, oblouk, poruchy ani parazitní proudy. Výsledek nenahrazuje simulaci ani test prototypu.

Z kořene repozitáře lze kontrolu zopakovat s Pythonem 3.9 nebo novějším a KiCadem 10.

```sh
kicad-cli sch erc --format json -o review/hv/erc.json navrh/test_project_breakout_device.kicad_sch
kicad-cli sch export netlist --format kicadxml -o review/hv/netlist.xml navrh/test_project_breakout_device.kicad_sch
python3 review/hv/verify.py
```

Při prvním měření použít proudově omezený zdroj místo článku a odpojenou zátěž. Ověřit J0 bez J1, samotnou bateriovou větev, přechod mezi zdroji, vypnutí SW0, zpětný proud do J1 a pokles VDD pod zátěží. Zaznamenat VDD_OK, EN, hradla Q5 a Q8, TP2 a TP3 včetně resetu a zotavení napájení. Před připojením solenoidu ověřit oba spínače a protikusy s bezpečně omezenou zkušební zátěží.
