# Revize 03 · napájení, OFF a zásobník

**Stav k ověření na prototypu.** SW0 zůstává dvoupólový. V ustáleném OFF odpojuje oba běžné zdroje od VDD. J5.1 má cestu přes 1 kΩ do země. Nabité kondenzátory ale po otočení přepínače stále obsahují energii. Nulové napětí v okamžiku přepnutí, chování při jednotlivé poruše ani odolnost proti zkratu zatím nejsou prokázané.

[Projekt KiCad 10](../../navrh/test_project_breakout_device.kicad_pro) · [Schéma](schema.pdf) · [List HV](hv.pdf) · [12 porovnání před a po](pred-po.pdf) · [Snímky PNG](PNG) · [Grafy](prubehy.pdf) · [ERC](erc.json) · [Netlist](netlist.xml)

## Co se změnilo

| List | Před úpravou | Po úpravě |
|---|---|---|
| 1 | [Systém](PNG/01-system-pred.png) · [porty](PNG/02-porty-pred.png) | [Systém](PNG/01-system-po.png) · [porty](PNG/02-porty-po.png) |
| 2 | [J0, ochrana a U0](PNG/03-j0-pred.png) | [Vstup s pevným výstupem 3,3 V](PNG/03-j0-po.png) |
| 3 | [U1 a oba zdroje](PNG/04-mux-pred.png) | [Priorita J0 a měření článku](PNG/04-mux-po.png) |
| 6 | [Přepínač](PNG/05-sw0-pred.png) | [Odpojení a vybíjení](PNG/05-sw0-po.png) |
| 10 | [Signál na PB1](PNG/06-mcu-pred.png) | [EXT_SENSE](PNG/06-mcu-po.png) |
| 12 | [Celý list](PNG/07-hv-pred.png) · [nabíjení](PNG/08-boost-pred.png) · [vybíjení](PNG/09-dump-pred.png) | [Celý list](PNG/07-hv-po.png) · [nabíjení](PNG/08-boost-po.png) · [vybíjení](PNG/09-dump-po.png) |
| 12 | [Výstup](PNG/10-j5-pred.png) · [povely](PNG/11-logic-pred.png) | [Výstup](PNG/10-j5-po.png) · [povely](PNG/11-logic-po.png) |
| 13 | [Vybíjení článku](PNG/12-j1-pred.png) | [Zvýšený R60](PNG/12-j1-po.png) |

Snímky jsou výřezy z exportů KiCadu. Výchozí stav je commit c873ad4. Soubory ve složkách hv a round2 zachycují dřívější zapojení. Pouzdra SW1 a SW2 zůstávají na fázi PCB. EEPROM U10 je DNP. Nové symboly a pracovní pouzdro odporu jsou v [libs](../../libs). Soukromá knihovna zůstala beze změn.

## Co se děje po vypnutí

1. SW0.A opustí MUX_RAW. Kontakt A–1 vybíjí VDD přes R82 100 Ω. Z C9, C19 a C45 vychází 26,8 µF, časová konstanta 2,68 ms a počáteční proud 36 mA při 3,6 V. Při ideálním RC poklesu na 2,871 V to trvá asi 0,61 ms od sepnutí A–1. Přičíst přechod kontaktu, případné napájení přes jiné cesty, odezvu U4 a dobu zavření MOSFETů.
2. U4 měří vybraný zdroj až za SW0. Pokles VDD_OK blokuje U13, Q5 a obě výstupní větve i při běžícím MCU. Q9 přestává potlačovat vybíjení. Při vypnuté logice pomáhají odpory na hradlech. Zásobník zůstává připojený k SW1 a J8.6. Sériové spínače jsou polovodičové.
3. B–5 spojuje J5.1 přes R83 se zemí i bez protikusu J8. C53 samotný má s R83 časovou konstantu 10 µs. Při 26,4 V by teklo 26,4 mA a ztráta dosáhla 0,70 W. Osadit 2512 s odpovídající zatížitelností při skutečné teplotě. Přímý zkrat kontaktem by při překryvu povelů mohl vést přes 1 A. Diagnostika R57 nyní bere proud ze spínaného VDD přes D22. V RUN proto může mít otevřený J5 měřitelné napětí i bez pulzu.
4. Q8 odvádí energii přes R47. D23 odděluje C64, aby napětí hradla nezmizelo spolu s TP3. Při HOLD drží Q9 hradlo nízko už od nulového napětí zásobníku. R46 a R48 omezí napětí hradla i bez přesného sevření D12 při malém proudu. Při 26,4 V vychází z poměru 330/510 nejvýše asi 17,1 V pro jmenovité odpory před účinkem D12. Při částečném nabití nebo svodech může být aktivní vybíjení slabší.
5. R45 je nezávislá pasivní cesta přímo na TP3. R84–R86 vybíjejí další uzly. D10 omezuje návrat energie do U13. Přes vnitřní diodu Q5 může TP3 zpětně živit TP2. C64 má svou vlastní dobu vybití, při jmenovitých 4,7 µF a 510 kΩ až přibližně 7,9 s z 26,4 V na 1 V bez dalšího přítoku.

| Výpočet TP3 do 1 V | 24 V, 410 µF | 26,4 V, 492 µF, odpory vybíjení +5 % |
|---|---:|---:|
| Q8 sepnutý, model 6 Ω a R47 330 Ω | 0,44 s | 0,57 s |
| Napětí hradla v tomto okamžiku, model D12 12 V a C64 4,7 / 2,2 µF | 12 V | 9,41 V |
| Jen R45 68 kΩ, bez dalšího přítoku | 88,6 s | 115 s |

Výpočet používá t = RC ln(U₀/U). Hranice 1 V je srovnávací bod. **Před manipulací měřit** J5, TP2, TP3, C64, CAP a VOUT měniče. Samotné čekání ani údaj MCU bezpečný stav nepotvrzuje. Už při prvních zkouškách změřit také napětí řídicí logiky s vypnutým VDD. Nabitý zásobník může přes děliče a ochrany ADC přispět k jejímu napájení.

**Meze OFF.** J8.3 vede přímo na VDD, J8.5 a J8.6 na HV, J8.4 na spínanou větev článku. Připojení cizího napětí sem, do logiky, SWD nebo na J5 může obejít odpojení. Odpor 1 kΩ neudrží nulu proti aktivně buzenému výstupu. Zkontrolovat párování A–1/B–5, rozpojení před sepnutím, proudové a napěťové meze SR16 a odskok kontaktů. Pro požadavek na bezpečné odpojení i při poruše bude třeba samostatný nezávislý odpojovací prvek a ověření beznapěťového stavu.

## Článek a spotřeba v OFF

- J1 je primární Saft LS14250. Přímá cesta z externí větve přes D2 zmizela. TPS2116 blokuje zpětný proud, R1 2,2 MΩ zatěžuje článek a Q1 spíná jen měření, servis a Q15. Při 3,6 V a vypnutém J0 vychází R1 na 1,64 µA a U1 typicky na 1,35 µA. Celkem **2,99 µA**, asi 26,2 mAh ročně, 262 mAh za deset let. Při 3,7 µA pro U1 do 85 °C by součet dosáhl 5,34 µA, asi 468 mAh za deset let. Oba výpočty vynechávají další svody a samovybíjení.
- Pro deset let a plných 1 200 mAh je absolutní průměrný rozpočet 13,7 µA. Skutečná použitelná kapacita do UVLO bude nižší. Chybí požadovaná životnost, teplotní profil, stav po pasivaci a počet cyklů. Změřit obě polarity proudu J1 se simulátorem při vybitém i čerstvém článku, s J0 i bez něj. R1 při 2 V odvádí jen 0,91 µA. Údaj o zpětném svodu U1 v jednom pracovním bodu nedokazuje ochranu ve všech stavech. Primární článek se nesmí nabíjet.
- V OFF s J0 běží U0 v Auto. R2 + R3 odebírají 30 µA z 3,3 V. Při 13,5 V přímo na VIN udává TI typicky 6,5 µA naprázdno v PFM. Pro dodatečných asi 31 µA na výstupu a předpokládanou přírůstkovou účinnost 50–80 % vychází asi 16–22 µA na vstupu modulu. Přičíst svody TVS a desky. Ověřit i při 5 V a 30 V.
- R60 v servisní vybíjecí větvi jsem zvýšil na 180 Ω. Při 3,6 V je odporová mez 20 mA bez úbytku Q15. Prověřit přídržný proud tyristoru a zhasnutí po vypnutí. Zakázat současné servisní vybíjení článku a nabíjení HV, ověřit i vnější povel J9. Součet proudů zatím není omezen společným omezovačem.

## J0 a volba zdroje

**Cíl 5–30 V DC přímo na J0.** U0 je pevná verze TPSM365R6V3, 3,3 V, MODE na zemi, BIAS na výstupu. U2 a U3 dál vytvářejí napájení logiky a 5 V pro periferie. PGOOD přes R2/R3 povolí přednost J0 na PR1 při platném výstupu, logická jednička asi 3,0 V proti maximu prahu 1,08 V. ST je nízko, když VIN1 není vybrán. Článek k běhu z J0 není potřeba.

TI uvádí horní mez rozběhového prahu 3,6 V. Na J0 při 5 V zbývá 1,4 V na všechny úbytky do VIN. ST uvádí pro D0 při 1 A a 25 °C nejvýše 0,57 V. Zbývá 0,83 V na F0, L0 a další ztráty v této ilustraci. Při 4,5 V je to 0,33 V. **4,5 V je zkušební bod**, 4 V neslibovat. Při dolní odchylce U0 −1,5 % je výstup 3,2505 V. Před muxem a SW0 je tak přibližně 217 mV rezervy proti uvažovanému hornímu prahu návratu U4 3,034 V. Prověřit pomalý náběh J0, měkký start U1, zátěž U2/U3, toleranci prahů a přepnutí za chodu. U4 hlídá napětí pod zatížením. Vybitý článek s napětím naprázdno nad prahem může vyvolat opakované pokusy o start.

C2 požaduje alespoň 2,2 µF efektivně, C4/C5/C61 dohromady alespoň 40 µF při pracovním napětí. U všech ověřit předpětí, toleranci a teplotu. F0 potřebuje DC vypínací schopnost pro daný zdroj. SMBJ33A má pracovní napětí 33 V a příklad sevření 53,3 V při 11,8 A pro 10/1000 µs. To neověřuje rychlejší rázy, indukčnost vedení ani energii zdroje. Překontrolovat limity U0, C0–C2, D0 i při přepólování nabitého vstupu. Bez kvalifikace přepětí neuvádět 36–60 V.

Izolované J2–J4 se nezměnily. Platí [výpočet druhé revize](../round2/README.md) a [tabulka vstupů](../round2/isolated.csv). Cíl 5–30 V DC vyžaduje ověřit CTR, proud LED, svody vypnutého výstupu, teplotu a toleranci BSS126. J5 je výstup solenoidu.

## Nabíjení zásobníku

![Výpočet nabíjení a vybíjení](prubehy.png)

Pracovní scénář předpokládá logiku 5 mA na 3,10 V, R19, NTC 100 kΩ, uvolněné spínače, J8 RUN, cívku 5 Ω, bez světel, zvuku a aktivních vstupů. Pro U2 a U3 předpokládám 85 %, pro U0 82 % za D0 s úbytkem 0,45 V. Zvláště při malých výkonech se účinnost výrazně mění. Začátek času je sepnutí Q5 po přednabití měniče. Přičíst rozběh, čekání na U4, start MCU i přednabití. Časy t99 končí na 99 % vypočteného ustáleného napětí, typicky **22,72 V z konečných 22,94 V**.

| Zdroj | RUN bez HV | Průměr do t99 | Nejvyšší průměr za periodu | Udržování HV | Do 22 V | t99 |
|---|---:|---:|---:|---:|---:|---:|
| J1 3,6 V | 5,83 mA | 22,81 mA | 29,39 mA | 13,12 mA | 4,43 s | 5,65 s |
| J0 5 V | 5,57 mA | 20,91 mA | 26,32 mA | 12,60 mA | 4,79 s | 6,02 s |
| J0 12 V | 2,19 mA | 8,24 mA | 10,37 mA | 4,96 mA | 4,79 s | 6,02 s |
| J0 24 V | 1,08 mA | 4,04 mA | 5,09 mA | 2,43 mA | 4,79 s | 6,02 s |
| J0 30 V | 0,86 mA | 3,22 mA | 4,05 mA | 1,94 mA | 4,79 s | 6,02 s |

- U13 je LT8410 ve verzi s limitem spínače typicky 25 mA. R39/R40 121/205 kΩ nastavují VOUT přibližně na 24,74 V. Pro rozptyl reference, převodu, proudu FBP a odpory 0,1 % vychází 24,23 až 25,50 V. Počítám 0,6 V na D10. Dále se odečítá úbytek na R44 2,2 kΩ kvůli trvalým odběrům. Změřené napětí na TP3 musí být podmínkou startu. **Čekání na 24 V na TP3 může trvat neomezeně.** V t99 má zásobník asi 106 mJ. Ověřit přítah skutečného solenoidu.
- Model podle ADI str. 9–10 počítá špičku jako I_lim + VDD × 150 ns / L a zvlnění jako (VOUT + 1 V − VDD) × 200 ns / L. V nespojitém režimu používá trojúhelník s prodlevou. Z dostupného výkonu a zátěže hledá rovnováhu napětí měniče, integruje proud do banky i C64 a samostatně počítá svody. Napájení je ideální. Neřeší dynamiku smyček, ESR, parazitní kapacity, spínací ztráty nad rámec účinnosti, proměnný úbytek diod ani přechody do UVLO. Pro typický scénář se doba t99 při zdvojení počtu kroků mění o méně než 0,1 %.
- Na začátku nabíjení klesá TP2 po připojení prázdné banky v modelu na 11,01 V při J1 3,6 V. Dělič R41/R42 dává přibližně 7,87 V mezi source a gate Q5, v pomalém scénáři při VDD 3,1 V jen 5,76 V. Toshiba udává odpor až od 6 V. Model sepnutého Q5 je zde optimistický. Ověřit rozběh z nuly, částečného nabití i při opakovaném zapnutí. Při prvním připojení C46 k bance je mez proudu přes R44 asi 12 mA při 26,4 V.
- Scénář low používá limit 20 mA, účinnost 56 % místo 70 %, čas vypnutí 240 ns podle tabulky ADI a kapacitu +20 %. Scénář leak přidává 145 µA za pět kondenzátorů jako citlivostní zkoušku. Při J1 3,6 V pak t99 vychází 18,47 s. Při 3,1 V model dosáhne jen 21,38 V. Při J0 a stejných svodech vychází 22,13 V. Prázdné t22 v CSV znamená, že se na 22 V nedostalo do ukončení výpočtu při 99 %. Zvolit kondenzátory podle doloženého svodu a zkontrolovat C64 při předpětí.
- Pro J1 3,6 V typicky vychází 35,82 µAh na nabití včetně logiky. Při horním limitu spínače U13 30 mA vychází u J1 až 33,91 mA za spínací periodu, u 3,1 V až 34,64 mA. **Celkových 30 mA z článku není hardwarově vynuceno.** Rozběh C7–C9, měničů, logiky a náběh CAP jsou mimo tabulku. Pro samotné CAP při skoku 3,67 V a 264 nF / 176 µH dává ideální LC odhad 142 mA. Ověřit proud L6 proti 0,3 A podle ADI, saturaci a DCR. Při 3,1 V naprázdno a 34,64 mA zbývá proti prahu 2,989 V jen 3,2 Ω na celý zdroj a cestu.
- Saft uvádí 30 mA jako doporučený trvalý odběr a 100 mA jako příklad 100ms pulzu jednou za 120 s za specifických podmínek. Z toho nelze odvodit přípustnost několikasekundové zátěže. Kombinace tří LED a bzučáku 30 mA vychází i bez HV na 69,7 mA z J1. Pro test nepouštět současně alarm a nabíjení. Ověřit pasivovaný a studený článek, minimální napětí a proud po celou dobu cyklu. Pokud bude nutná pevná mez, doplnit samostatné omezení celkového proudu článku a ověřit, že pokles napětí nevyvolá restart.

[Spotřeba](consumption.csv) · [Časy a mezní případy](charging.csv) · [Průběhy](traces.csv) · [Vybití](dump.csv) · [Výpočet](model.py)

## Zkrat a solenoid

Cílem je přežít jedno vybití do zkratu a připustit odstavení zařízení. Při libovolném OUT_EN blokuje U19 spolu s U14 další činnost U13 a přes U16 a U5 také Q5. Statická logika nevytváří zaručenou časovou prodlevu mezi spínači. Při držení povelu má energie zůstat omezená zásobníkem. Firmware musí po zjištění závady zakázat opakované nabíjení. Trvalé opakované pulzy ani nezávislou ochranu při selhání řízení návrh nepokrývá.

| Zatížení při 24 V | Horní odporová mez proudu | Počáteční výkon R56 | Energie R56 při čistě odporovém vybití |
|---|---:|---:|---:|
| Zkrat | 1,20 A | 28,8 W | 118,1 mJ |
| 5 Ω | 0,96 A | 18,4 W | 94,5 mJ |
| 10 Ω | 0,80 A | 12,8 W | 78,7 mJ |

Mezní zkouška při 26,4 V, 492 µF a R56 19,8 Ω dává **1,33 A, 35,2 W a 171,5 mJ**. Za pět časových konstant 48,7 ms má obdélník s plným špičkovým výkonem 1,72 J. Křivka PWR263S-35 na str. 3 je v tomto bodě nad 5 J. Ověřit i podmínky chlazení, přetížení a teplotu. Z 35 W a 19,8 Ω vychází 1,5 × √(P·R) asi 39,5 V. Trvalých 35 W na běžné desce neplatí. R47 při vybití 26,4 V vede nejvýš přibližně 84 mA při −5 % odporu, počáteční výkon do 2,23 W. U obou odporů zkontrolovat měď a šablonu. Projektové pouzdro má nečíslovanou chladicí plochu a rozdělenou pastu. Ověřit se skutečným dílem před výrobou.

D16 STPS2H100A je cesta doběhu proudu cívky. R87 omezuje proud Q14 při souběhu diagnostiky a pulzu, R88 stahuje hradlo. Úbytek D22 a nový odpor mění práh diagnostiky. R56 omezuje proud na J5, **nechrání zkrat na J8.6, J8.7, J8.8 ani J8.11**. Přechodová ztráta jednoho lineárně spínajícího MOSFETu do zkratu může dosáhnout U²/(4R) = 8,8 W. Ověřit SOA při skutečné délce přechodu, teplotě a opakování. U SW1 a SW2 ověřit **DC** proud, spínání při zátěži a rozpojení před sepnutím. Bez indukčnosti, mechanické zátěže a času přítahu nelze potvrdit funkci libovolné cívky.

[Meze pro zkrat a odporové zátěže](pulses.csv)

## Dopady na firmware a servis

- SW0 A–2/B–6, A–3/B–7 a A–4/B–8 mají na ROT_ADC přibližně 0,645 / 0,476 / 0,377 násobku +3V3_MCU. Změnit hranice, toleranci a filtr kontaktů. Mezipoloha může krátce odpojit VDD. PB1 je EXT_SENSE, v klidu vysoko při vybraném J0, nízko při J1. Při vysoké úrovni vychází z R22–R24 asi 90 % napájení logiky. Počítat s ustálením C28.
- Po resetu držet povely nízko. Ověřit zdroj, čekat na U4, nejdřív aktivovat HOLD, potom BOOST. Dobu přednabití TP2 určit měřením, MCU neměří TP2 přímo. Teprve poté CHARGE_EN. Hlídat růst TP3, napětí VDD a časový limit. Při poruše zrušit nabíjení i HOLD. Před pulzem deaktivovat nabíjení a BOOST, dodržet změřenou prodlevu a ověřit diagnostiku. Po pulzu zrušit oba OUT a HOLD. Firmware není součástí tohoto repozitáře.
- RUN má propojky J8.7–8 a 9–10. TEST používá 7–8, zkušební zátěž na 9–1 a propojení 10–1, piny 9 a 10 musí zůstat navzájem oddělené. Prázdný J8 přerušuje obě cesty. J2–J4 se testují na polní straně. J8.13–15 jsou logické signály za izolací.
- Každý stisk SW1 nebo SW2 přeruší hlavní cestu. Stisk sám nevybíjí banku. **Blokování opětovného startu po uvolnění zůstává otevřené.** Při trvajícím povelu může po uvolnění znovu téct proud. Nejde o kvalifikovanou bezpečnostní funkci.

## Ověření a pořadí měření

KiCad 10.0.9 hlásí **0 chyb, 441 varování**. Celkem 404 rozdílů knihovních symbolů, 36 kombinací s neurčeným typem pinu a jeden společný MISO u U10.2 a U12.7. U10 je DNP. Při osazení ověřit vysokou impedanci a oddělené CS. Bez potlačení pravidel. Kontrola čísel plošek proti pinům našla jen odložená pouzdra SW1 a SW2. Geometrii, orientaci a tepelné podmínky je nutné ověřit při PCB.

[Kontrola zapojení](verify.py) porovnává spojení 170 nezměněných součástek proti předchozí revizi a kontroluje změněné sítě. Export obsahuje 241 součástek, 670 pinů a 147 sítí. Prošlo všech [64 kombinací povelů](logic.csv) a 48 kombinací ideálních kontaktů a protikusů. Test nezahrnuje zákmity, přechodové děje nebo poruchy součástek. V adresáři revize spusť `python3 verify.py` a `python3 model.py`. Pro kontrolu nového exportu použij `python3 verify.py cesta/k/netlist.xml`. Model čte místní netlist.xml. V CSV je desetinná tečka.

1. Před napájením proměřit přepínač a oba protikusy. Začít bez solenoidu, s proudovým omezením a simulátorem článku schopným měřit zpětný proud. Ověřit OFF pro J0, J1 i oba zdroje, s prázdným J8, RUN a TEST. Jakýkoli čistý nabíjecí proud do J1 je důvod k zastavení.
2. Vyzkoušet J0 bez článku při 5 V včetně pomalého náběhu, opakovaného zapnutí a maximální zátěže. Pak 4,5 / 12 / 24 / 30 V, obě pořadí připojení a výpadky J0. Sledovat VIN U0, EXT_3V3, PG, VDD, VDD_OK a proud J1.
3. Na simulátoru s nastavitelným odporem změřit start z prázdné banky, VGS Q5, Q8, proud L6 a závislost na teplotě. U4 má vypínat okolo 2,93 V ±2 %, návrat trvá podle TI 130–270 ms. Zkoušet opakované poklesy i trvající povely. Při ztrátě VDD_OK musí zmizet BOOST, HOLD i oba OUT.
4. Zaznamenat OFF během nabíjení, při plné bance i během omezeného zkušebního pulzu. Měřit J5, TP2, TP3, C64, VDD, VDD_OK a hradla. Ověřit i případ nefunkční aktivní větve a pasivní vybití. Neodpojovat zátěž ani protikus pod napětím.
5. Ověřit SW1 a SW2 jednotlivě i společně a oba protikusy. Začít s omezenou energií do odporové zátěže, teprve po kontrole proudů, teplot, SOA a odpojení nabíjení přejít na instrumentovanou zkoušku zkratu J5. Po jednom pulzu zkontrolovat svody, funkci i kontakty. Nakonec změřit skutečný solenoid.

## Podklady výrobců

- [TI TPSM365R6](https://www.ti.com/lit/ds/symlink/tpsm365r6.pdf), tabulky 4, 6.3–6.6 a 7-1 · [TPS2116](https://www.ti.com/lit/ds/symlink/tps2116.pdf), oddíly 6.5 a 7.3 · [TLV809E](https://www.ti.com/lit/ds/symlink/tlv803e.pdf) · [Saft LS14250](https://www.pilaweb.com/wp-content/uploads/2020/10/LS14250_EN_31072_2_1020.pdf)
- [ADI LT8410](https://www.analog.com/media/en/technical-documentation/data-sheets/84101fc.pdf), strany 2–3 a 8–10 · [TI SN74LVC1G11](https://www.ti.com/lit/ds/symlink/sn74lvc1g11.pdf) · [TI SN74LVC1G02](https://www.ti.com/lit/ds/symlink/sn74lvc1g02.pdf)
- [ST STPS1L60](https://www.st.com/resource/en/datasheet/stps1l60.pdf) · [ST SMBJ](https://www.st.com/resource/en/datasheet/smbj5.0a.pdf) · [ST STPS2H100](https://www.st.com/resource/en/datasheet/stps2h100.pdf) · [Bourns PWR263S-35](https://www.bourns.com/docs/product-datasheets/pwr263s-35.pdf), strany 1–3 · [další použité podklady](../round2/README.md#použité-katalogové-listy)
