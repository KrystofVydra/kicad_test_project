# Revize 06 · Bez relé a s kontrolou po 10 sekundách

[Projekt KiCad](../../navrh/test_project_breakout_device.kicad_pro) · [Schéma](schema.pdf) · [Změněné listy](zmeny.pdf) · [Snímky před a po](pred-po.pdf) · [Grafy](prubehy.pdf) · [Řízení v C](../../firmware/README.md)

**Stav návrhu pro prototyp.** Relé K1 i K2 jsou odstraněna. SW0 a oba bezpečnostní kontakty zůstávají mechanické. R56 má 0 Ω. Před připojením výkonové zátěže je nutné ověřit proudové meze kontaktů, servisních propojek a ochranu při zkratu. Modul řízení byl vyzkoušen na počítači, integrace na cílovém MCU zbývá.

## Zdroj a blokace

| Stav po ustálení | Článek | HV |
|---|---|---|
| OFF | Kladný pól J1 končí na otevřeném SW0.A, bez záměrného odběru | Q1 zavřený, SW0.B připojí J5.1 přes R83 k zemi. Zbytkový náboj musí odtéct |
| RUN z J1 | U23 sepnutý, U1 napájí VDD z VIN2 | Vyžaduje ověřený zápis PENDING |
| RUN z platného J0 | U23 rozepnutý, QOD vybíjí VBAT. J1 zůstává na VIN U23 | Samostatný start z VIN1 i s blokací J1 |
| RUN z blokovaného J1 | Napájení logiky trvá, je potřebný úsporný režim | Další nabíjení zakázáno do servisní výměny nebo použití J0 |

[U23 TPS22917LDBVR](https://www.ti.com/lit/ds/symlink/tps22917.pdf) má aktivní nízkou úroveň. Ve vypnutém stavu při VOUT = GND je odběr z VIN typicky 175 nA, nejvýše 300 nA do 85 °C a 400 nA do 105 °C. Při nepřetržitém RUN z J0 jde typicky o 1,53 mAh za rok, při 300 nA o 2,63 mAh. To jsou údaje samotného spínače. Přičíst skutečné svody desky a C74. Při OFF bez externího zpětného napájení odpojuje článek SW0 fyzicky. Při J0 zůstává aktivní U0. Zmizel odběr cívky K1 asi 36 mA z 3,3 V.

- J1 vede výhradně na SW0.2–4. V RUN následuje CELL_SW, U23, VBAT a [U1 TPS2116](https://www.ti.com/lit/ds/symlink/tps2116.pdf). Nevnucovat napětí na J8.4. C75 je mezi CT a VIN. QOD je připojen na VOUT. Zkontrolovat zapnutí do vybité kapacity i možný zpětný proud při přechodu zdrojů. Blokování zpětného proudu U23 samo negarantuje bezpečnost primárního článku.
- [U0 LT8630](https://www.analog.com/media/en/technical-documentation/data-sheets/lt8630.pdf) hlásí regulaci výstupu pomocí PG. Dělič R2 8,2 kΩ a R3 27 kΩ dává z 3,3 V asi 2,53 V. Při nepřítomnosti J0 i při modelovém svodu 10 µA vychází na R3 0,27 V proti meznímu VIL U23 0,35 V. Ověřit PG při náběhu, vypnutí, podpětí a mezích teplot. V OFF je MODE nízko a platné PG žádá vypnutí U1. PG samo nepotvrzuje schopnost zdroje dodat proud.
- [U25 XOR](https://www.ti.com/lit/ds/symlink/sn74lvc1g86.pdf) vyžaduje PG = 1 pro PA6 = 0 nebo PG = 0 pro PA6 = 1. [U26 AND](https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf) přidává UV_RAW z U4 sledujícího VDD kolem 2,93 V. Při chybě asynchronně nuluje [U24](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf). Návrat napětí se stále vysokým PD3 západku nenastaví. Je nutná nová hrana. U22 vyžaduje současně PD3, výstup U24 a CYCLE_OK z U20. Ověřit minimální šířku impulzu na CLR, časování hrany PD3 a pokles napájení logiky.
- C27 má 1 nF. S R72 vychází po odpojení voliče časová konstanta asi 22 µs místo 2,2 ms. Ověřit toleranci jednotlivých poloh, zákmit, pořadí rozpojení pólů a vliv rušení. Náběh RUN filtrovat ve FW. Změřit, zda při OFF vydrží napájení do konce zápisu CLEAN. Nedokončený pokus se po resetu **zablokuje i u zdravého článku**. Zápis za běhu neřeší úplný výpadek před startem MCU. Interní Flash eviduje stav, fyzicky neodpojuje zdroj.
- Ztráta povolení uvolní HOLD. Q8 a R47 vybíjejí zásobník i bez cívky. Pro 24 V → 1 V, 410 µF a celkem 336 Ω vychází asi 0,44 s. Přes samotný R45 bez dalšího přítoku asi 430 s. Měřit TP2, TP3, C64, CAP, VOUT a J5 zvlášť. Ověřit funkci při ztrátě VDD, bez MCU a po konci pulzu. Q15, R60 a R62 zůstávají DNP, PC7 nízko. Článek se při poruše úmyslně nevybíjí.

## Rozhodnutí po 10 sekundách

Čas běží od CHARGE_EN po přednabití. PA0 měří TP3 přes R12 a R13 s násobkem 9,25. Filtr s C24 má časovou konstantu asi 17,8 ms. Při skoku čekat na ustálení a proměřit chybu i při plynulém růstu. Použít časově označené vzorky. Platné měření alespoň na prahu min10_mv znamená READY. U13 pokračuje do regulačního bodu. Podpětí, ztráta zpětné vazby či ztráta dostatečného napětí připravenost ruší. Při neúspěchu se žádá vybití zásobníku a při provozu z J1 se uloží blokace. Selhání testu na J0 nezneplatní článek. J0 uloženou blokaci nemaže.

| Scénář | TP3 v 10 s | PA0 | Energie v 10 s | Čas na 99 % | Nejvyšší odběr¹ | Udržování¹ |
|---|---:|---:|---:|---:|---:|---:|
| J1, VDD 3,6 V | 20,67 V | 2,235 V | 87,6 mJ | 16,39 s | 14,27 mA | 8,64 mA |
| J1, VDD 3,1 V | 19,29 V | 2,086 V | 76,3 mJ | 17,76 s | 15,15 mA | 9,88 mA |
| J1, 3,6 V, pomalý | 13,76 V | 1,487 V | 46,6 mJ | 32,58 s | 12,35 mA | 9,75 mA |
| J0, 5 V | 19,90 V | 2,151 V | 81,1 mJ | 17,14 s | 14,13 mA | 9,06 mA |

¹ Proud z aktivního zdroje, průměr za spínací periodu. [Model](model.py) a [35 scénářů](charging.csv) používají pevné VDD, 5 mA pro logiku, vypnutou signalizaci, 85 % pro U2/U3, 70 % pro U13 a 80 % pro U0. Pomalá varianta používá 6 mA limit spínače, účinnost 56 %, kapacitu +20 % a přídavný svod 50 µA. Průběhy ukazují, co by se stalo při pokračování nabíjení. Nezahrnují zapínací špičky, pasivaci článku, ESR ani reálné zákmity zdrojů. Při 3,1 V a svodu 50 µA je udržování 10,43 mA. Cíl 10 mA tedy není zaručený. Pomalé nabíjení může mít více příčin. Prah pro výrobu určit až podle potřebné energie cívky, teploty, svodů a chyb měření.

## R56 a J5

R56 je osaditelná propojka 0 Ω v pouzdře 2512. Původní 35W odpor na toto pouzdro nepasuje. R44 6,8 kΩ zůstává v nabíjecí větvi. Při 23,13 V a odporu 5 až 10 Ω vychází odporová mez 4,63 až 2,31 A. Při 26,4 V a 5 Ω je to 5,28 A. Reálný průběh určuje indukčnost, odpor celé cesty a pokles napětí na 410 µF. Energie plně nabitého zásobníku je nominálně asi 110 mJ.

**Zkrat na J5 může poškodit obvod i při jediném pulzu.** Odpojení zdroje nezastaví proud z již nabitého zásobníku. [Omron D2HW](https://omronfs.omron.com/en_US/ecb/products/pdf/en-d2hw.pdf) uvádí 1 A při 24 V DC pro odporovou zátěž. Pro tuto indukční zátěž a rozpojení pod proudem chybí potvrzení. [D16 STPS2H100A](https://www.st.com/resource/en/datasheet/stps2h100.pdf) má 2 A střední proud a 75 A pro jeden půlsinus 10 ms. Ověřit skutečný doběh, opakování, SOA Q10/Q12, L7, spoje, J8, J5, propojku a meze kontaktů. Doporučuji před PCB přesunout přerušení výkonového proudu na dimenzované polovodiče se samostatným hardwarovým blokováním oběma kontakty. Mechanická bezpečnostní cesta dosud zůstává v sérii. Blokace restartu po E-stopu zůstává otevřená.

## Kontroly

KiCad 10.0.9, [ERC](erc.json) bez chyb. Ze 503 varování tvoří 466 rozdíly knihovních symbolů a 37 typy propojených pinů. Pouzdra SW1/SW2 odložena do návrhu PCB. Ostatní přiřazená pouzdra prošla porovnáním čísel plošek s vývody. Nové symboly jsou v [lokální knihovně](../../libs/PowerRev.kicad_sym).

Spustit `python3 verify.py`, `python3 model.py` a pro graf s Matplotlib `python3 graf.py`. Porovnání XML s revizí 05 ověřuje i [logiku](logic.csv), zdroje, zrušení povolení a servisní port. [Testy C](../../firmware/README.md) používají simulované GPIO a paměť. Prototyp nejprve ověřit bez zátěže na proudově omezeném zdroji. Vynutit výpadek J0 se zablokovaným J1, podržet PD3, simulovat pokles VDD, přerušení zápisu, odpojení cívky a selhání vybíjení. Po návratu napětí se nesmí obnovit starý povel.

## Snímky jednotlivých změn

| Oblast | Před | Po |
|---|---|---|
| Přehled | [Před](PNG/01-system-pred.png) | [Po](PNG/01-system-po.png) |
| PGOOD | [Před](PNG/02-j0-pred.png) | [Po](PNG/02-j0-po.png) |
| U23 a U1 | [Před](PNG/03-mux-pred.png) | [Po](PNG/03-mux-po.png) |
| SW0 a C27 | [Před](PNG/04-sw0-pred.png) | [Po](PNG/04-sw0-po.png) |
| MCU | [Před](PNG/05-mcu-pred.png) | [Po](PNG/05-mcu-po.png) |
| Celý list HV | [Před](PNG/06-hv-pred.png) | [Po](PNG/06-hv-po.png) |
| R56 | [Před](PNG/07-r56-pred.png) | [Po](PNG/07-r56-po.png) |
| U22 | [Před](PNG/08-logic-pred.png) | [Po](PNG/08-logic-po.png) |
| U24 až U26 | [Před](PNG/09-arm-pred.png) | [Po](PNG/09-arm-po.png) |
