# Revize 05 · Odpojení článku a řízení HV

[KiCad 10](../../navrh/test_project_breakout_device.kicad_pro) · [Schéma](schema.pdf) · [Změněné listy](zmeny.pdf) · [Před a po](pred-po.pdf) · [Průběhy](prubehy.pdf)

**Návrh pro zkoušky na prototypu.** Zákaz opakovaného rozběhu, odpojení zdrojů a doba vybíjení vyžadují měření. Zejména při kolapsu napětí ještě před připravením odpojovacího obvodu nelze slíbit zablokování dalšího startu celé elektroniky. Kód firmware v repozitáři není.

## Kudy teče proud

J1 je pevně připojený. Jeho kladný pól vede pouze na kontakt K2.12. Cesta dále vede přes K2, K1 a pól A přepínače SW0 na VBAT. Až za kontakty jsou C7, R1, dělič měření, servisní J8.4, volitelné vybíjení a VIN2 muxu U1. Při rozpojení kteréhokoli kontaktu není pro proud z kladného pólu článku v ideálním obvodu uzavřená cesta. Skutečné izolační svody a samovybíjení trvají.

| Stav po ustálení | Článek | Napájení zařízení |
|---|---|---|
| OFF bez J0 | Odpojen SW0.A | Vypnuto |
| OFF s platným J0 | Odpojen SW0.A i K1 | U0 a K1 zůstávají aktivní, Q1 blokuje VIN1 |
| RUN bez J0, K2 v RESET | Připojen přes dva NC kontakty a SW0 | J1 |
| RUN s platným J0 | K1 rozepne větev J1 bez ohledu na K2 | J0 přes Q1, K1 a U1 |
| RUN po zásahu K2 bez J0 | K2 mechanicky rozepnuto | Vypnuto i po návratu napětí článku |
| RUN po zásahu K2 s platným J0 | K2 zůstává rozepnuté | J0, po jeho odpojení opět vypnuto |

U1 nadále zajišťuje volbu vstupu, měkký start a ochranu proti zpětnému proudu. R82 nyní vybíjí spínané VBAT. VDD má R98 47 kΩ a připojené zátěže. **Původní rychlý pokles VDD přes 100 Ω už neplatí.** Samotný R98 a 36,8 µF dávají časovou konstantu asi 1,73 s. SW0.B v OFF stále stahuje J5.1 přes R83 1 kΩ. Externě napájené servisní piny mohou odpojení obejít. Nikdy nebudit J8.4.

### Osazení K1

- **Osadit R108 0 Ω, vynechat R109.** K1 se přitáhne už při platném PGOOD. Při otočení do RUN s ustáleným J0 je článek už oddělen. Cena je 3,3²/91 ≈ 120 mW z regulované větve i v OFF. [Odhad vstupu J0](external_off.csv) je 34,2 mA při 5 V, 13,1 mA při 12 V, 6,4 mA při 24 V, 3,2 mA při 48 V a 2,5 mA při 60 V. Účinnost 80 %, úbytek D0 0,55 V. Přeměřit i při 4,75 V a s přechody PG.
- Alternativně pouze R109 0 Ω, R108 vynechat. V OFF bude cívka bez napětí, ale při zapnutí může několik ms téct rozběhový proud z J1. Obě propojky současně by přemostily Q1.
- Při souběžném připojení zdrojů, rozběhu J0 nebo poklesu PGOOD může téct proud z J1 do přitažení relé, pokud je K2 v RESET a SW0 v RUN. Přechod může resetovat MCU. Změřit napětí VDD, proud oběma směry na J1 a zákmity kontaktů. Nízké napětí J0 bez platného PG se považuje za nedostupný externí zdroj.
- D25–D27 snímají sepnutí kteréhokoli z kontaktů 6/7/8. D28 brání napájení MCU z této větve. Přepočítat a změřit pásma ROT_ADC včetně teplotní změny úbytku D28. Při 3,1 V a 0,5 V na D28 vychází pro 6/7/8 asi 2,18 / 1,74 / 1,48 V. Staré prahy neplatí.
- R95 i R96 jsou 0 Ω, takže CFG2 obou TPS63900 je na GND bez programovaného omezení. Interní špičková ochrana zůstává. Změřit start U2/U3 s vybitými kapacitami, první testy na simulátoru zdroje. Plošky dovolují původní limity vrátit.

## Podpětí a servis

U4 hlídá VDD, výstup se jmenuje UV_RAW. Při poklesu pod 2,93 V ±2 % zanikne povolení HV bez zásahu MCU. Typická hystereze je 1,2 %, zpoždění při návratu 130–270 ms. U21 navíc hlídá rezervu C68 přes RES_OK. U22 povolí HV pouze pro **UV_RAW ∧ RES_OK ∧ CYCLE_OK**. Připojení J0 ponechává mechanickou blokaci vadného článku v platnosti.

1. Z +5 V přes R99 a D30 se připraví C68. Z 0 V na 4,2 V při asymptotě 4,6 V vychází 3,65 s. Přičíst toleranci, svody, zatížení a prodlevu U21. Ověřit, že při nejnižším +5 V a v chladu dosáhne C68 návratového prahu U21. Stav rezervy se přímo nečte v MCU.
2. Při dobrém VDD nabíjí UV_RAW přes R102 a D32 paměť C69. Q22 drží TRIP nízko. V OFF ruší zapamatování Q23, při platném externím zdroji Q24. Po ztrátě UV_RAW v bateriovém RUN nabije C69 přes R103 hradlo Q21. Q21 napájí SET z rezervy, K2 rozpojí přívod J1 a nepotřebuje přídržný proud.
3. [Citlivost časování](trip.csv) vychází z R103/C71, R105 a předem nabitého C69. Při 2,87 V na UV_RAW před poruchou, D32 0,45 V, C69 5 µF a svodu 10 µA dosahuje model hradla 1,8 V asi po 20 ms. Výpočet zanedbává R110 proti R103, reálné přechody tranzistorů a charakteristiku diody. Zkontrolovat VOH U4, svody, napětí RUN_N, skutečnou dobu sepnutí a případ falešného zásahu při přechodu OFF nebo J0.
4. Výrobce K2 požaduje alespoň 10 ms impulz a při 23 °C uvádí přitažení nejvýše při 75 % jmenovitého napětí. Při počátečních 4,116 V, 1760 µF, odporu cívky 81,9 Ω, R101 22 Ω a dalších 1 Ω dává model 3,04 V na cívce po 10 ms od plného sepnutí. Předchozí částečné sepnutí Q21, teplota, ESR a dynamika kotvy rezervu mění.
5. Ověřit s nepříznivým zdrojem také rozběh do podpětí před nabitím C68/C69, rychlé OFF → RUN, výpadek J0 a trvale držené povely. Před připravením rezervy může logika opakovaně startovat. U21 má do té doby zakázat HV. Bez zkoušky nelze zaručit přestavení K2 při každém poklesu. Pokud nesmí nastat ani opakovaný start nízkonapěťové části, jde o otevřenou podmínku pro schválení návrhu.
6. Při výrobě i repasi ověřit RESET K2, stav po přepravě a vliv okolních magnetických polí. Po bezpečném odpojení všech zdrojů a ověření vybití včetně C68 vyjmout R101. Izolovaným přípravkem resetovat cívku podle údajů výrobce, plus na TP41 proti TP40. Ověřit kontakt 11–12 a vrátit R101. Reset se provádí až při servisní výměně. Samotné zapojení nového článku kontakt neuzavře.

### Volitelné vybíjení článku

Q15, R60 a R62 jsou **DNP**. PC7, J8.16 nebo J9 mohou v osazené variantě spustit tyristor. Při 3,6 V je odporová mez proudu přes 180 Ω asi 20 mA. Tyristor se po odvolání povelu nemusí vypnout. Po rozpojení K2, K1 nebo SW0 se tato větev také oddělí. Automatické spuštění po pulzu je možné pouze jako záměrná varianta firmware a osazení s ověřeným servisním postupem. Revize ho sama nespouští. Vybíjení článku nenahrazuje blokaci podpětí.

## Zásobník a odběr

![Srovnání nabíjení](prubehy.png)

| Model s J1 | Před, 3,6 V | Nyní, 3,6 V | Nyní, 3,1 V |
|---|---:|---:|---:|
| Průměr během nabíjení | 22,81 mA | 12,15 mA | 13,36 mA |
| Nejvyšší průměr za spínací periodu | 29,39 mA | 14,17 mA | 15,03 mA |
| Udržování při 5 mA pro logiku | 13,12 mA | 8,53 mA | 9,76 mA |
| Udržování při 1 mA pro logiku | — | 4,22 mA | 4,75 mA |
| Do 22 V | 4,43 s | 12,09 s | 13,47 s |
| Do 99 % konečného napětí | 5,65 s | 16,39 s | 17,76 s |
| Odběr na nabití včetně logiky | 35,82 µAh | 55,32 µAh | 65,92 µAh |

U13 je LT8410-1 s typickým limitem spínače 8 mA. L6 je 1,5 mH, R44 6,8 kΩ. Úbytek na R44 závisí i na svodech. R41/R42, R45, R46/R48 a R84–86 snižují trvalé zatížení. Jmenovitě vychází na TP3 asi 23,13 V, energie 110 mJ. Změřit především VGS Q5 při připojení prázdné banky a svody Q8 při HOLD. R12–R17 nově vyžadují přepočet ADC × 9,25. S 100 nF je časová konstanta asi 17,8 ms. Zohlednit svody ADC, toleranci a měření po skoku.

[Model](model.py) a [scénáře](charging.csv) používají stejný postup integrace jako revize 03. Čas začíná sepnutím Q5 po přednabití, s J8 RUN, uvolněnými SW1/SW2, cívkou 5 Ω, bez aktivních vstupů, LED a bzučáku. Předpoklady zahrnují 85 % účinnost U2/U3, 70 % boost, 100 µA doplňkovou rezervu odběru na 5 V a 5 mA pro logiku při 3,10 V. Započtena je i nová přídržná větev včetně R104. Chybí měření účinnosti, ESR, DCR a skutečných svodů.

**20 mA je cíl pro provozní odběr.** Před nabíjením se zvlášť připravuje C68 a nabíjejí napájecí kapacity. Počáteční idealizovaný LC odhad pro C62 a L6 může přesáhnout 51 mA. Náběh U2/U3 může být výrazně vyšší. V běžném scénáři při 3,1 V a svodech banky navíc 50 µA už vychází držení 10,31 mA. Pro rezervu cílit ve firmware na nejvýše 2 mA pro logiku během držení, bez alarmu a LED. Při 145 µA a špatné účinnosti může konečné napětí spadnout pod 22 V. Použít časový limit a ověřit dosažené napětí. Nižší proud prodlužuje nabíjení a zvyšuje spotřebu na jeden cyklus při stejném odběru logiky.

## Pulz, R56 a vybití

R56 20 Ω je v sérii s J5. Při 23,13 V dává pro 5–10 Ω odporovou mez asi 0,93–0,77 A. Při zkratu J5 přibližně 1,16 A a 26,8 W na začátku. Zhruba 67–80 % energie se v čistě odporovém modelu ztratí na R56. Ověřit přítah konkrétního solenoidu, pracovní oblast MOSFETů a pulzní zatížitelnost. R56 nechrání zkrat na servisních uzlech před odporem.

U19 tvoří IDLE, když jsou oba OUT nízko. Při ukončení posledního OUT vznikne náběžná hrana IDLE. U20 při stále aktivním DUMP_HOLD uloží nulu na CYCLE_OK. Tím U22 zakáže boost, nabíjení, oba výstupy a držení Q9. Q8 s R47 vybíjí přímo zásobník i při chybějící cívce. U20 se znovu nastaví stažením DUMP_HOLD. Při neaktivním HOLD už vybíjení probíhá.

- Ve firmware nejdřív vypnout CHARGE_EN a BOOST_EN. Dodržet změřenou prodlevu a ověřit spojitost před každým pulzem. Po pulzu stáhnout oba OUT, vyčkat na ustálení logiky a pak zrušit HOLD. Nedržet aktivní staré povely. Měřit TP3 a při poruše další cyklus nepovolit.
- Když některý OUT zůstane trvale aktivní a MCU drží HOLD, chybí koncová hrana. Samostatný hardwarový časový limit není implementovaný. Stisk E-stopu přímo přeruší výkonovou cestu, sám neukončuje logické povely. Otevřený bod opětovného startu po uvolnění E-stopu zůstává.
- Aktivní cesta pro 24 V → 1 V při 410 µF, 330 Ω a modelových 6 Ω Q8 vychází na 0,44 s. Samotný R45 330 kΩ bez přítoku potřebuje asi **430 s**. Změřit udržení napětí na gate Q8 a C64, RC odhad C64 z 26,4 V do 1 V je až 24 s. TP3, TP2, C64, CAP, VOUT, J5 a C68 kontrolovat odděleně. Diagnostika R57 může na nezatíženém J5 ponechat napětí. Před manipulací vždy měřit.

## Kontrola a podklady

[ERC](erc.json) v KiCadu 10.0.9 má 0 chyb, 475 rozdílů knihovních symbolů a 37 upozornění na typy vývodů. [Netlist](netlist.xml) má 292 součástek. Čísla plošek odpovídají vývodům u přiřazených pouzder, chybí jen odložené SW1/SW2. K1/K2 používají značení A1/A2 pro vývody 1/8 a 12/11/14 pro 2/3/4. Zkontrolovat orientaci, geometrii a chlazení na PCB.

Spustit `python3 verify.py`, `python3 model.py` a pro graf s Matplotlib `python3 graf.py`. [Ověření](verify.py) používá XML revizí 04 a 05, graf používá také průběh revize 03. Test pokrývá 16 ustálených stavů zdrojů, [256 kombinací logiky](logic.csv), 9 posloupností ukončení pulzu a 48 kombinací spínačů a servisních propojek. Změřit analogové chování a časování včetně ztráty VDD během pulzu. Začínat na proudově omezeném simulátoru článku a s odpojenou výkonovou zátěží.

[Omron G6K a G6KU](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g6k.pdf) · [TLV803E a TLV809E](https://www.ti.com/lit/ds/symlink/tlv803e.pdf) · [SN74LVC1G74](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf) · [SN74LVC1G11](https://www.ti.com/lit/ds/symlink/sn74lvc1g11.pdf) · [AO3416](https://www.aosmd.com/sites/default/files/res/datasheets/AO3416.pdf) · [LT8410-1](https://www.analog.com/media/en/technical-documentation/data-sheets/84101fc.pdf) · [SRR1005](https://www.bourns.com/docs/product-datasheets/srr1005.pdf) · [TPS2116](https://www.ti.com/lit/ds/symlink/tps2116.pdf) · [TPS63900](https://www.ti.com/lit/ds/symlink/tps63900.pdf)

| Oblast | Před | Po |
|---|---|---|
| Zdroje a přepínač | [Před](PNG/01-system-pred.png) | [Po](PNG/01-system-po.png) |
| Řízení z J0 | [Před](PNG/02-j0-pred.png) | [Po](PNG/02-j0-po.png) |
| Fyzické oddělení článku | [Před](PNG/03-mux-pred.png) | [Po](PNG/03-mux-po.png) |
| Logika 3,3 V | [Před](PNG/04-u2-pred.png) | [Po](PNG/04-u2-po.png) |
| Periferie 5 V | [Před](PNG/05-u3-pred.png) | [Po](PNG/05-u3-po.png) |
| Měření napětí zásobníku | [Před](PNG/06-sense-pred.png) | [Po](PNG/06-sense-po.png) |
| Dva póly SW0 | [Před](PNG/07-sw0-pred.png) | [Po](PNG/07-sw0-po.png) |
| Celý list HV | [Před](PNG/08-hv-pred.png) | [Po](PNG/08-hv-po.png) |
| Nabíjení a přednabití | [Před](PNG/09-boost-pred.png) | [Po](PNG/09-boost-po.png) |
| Aktivní a záložní vybíjení | [Před](PNG/10-dump-pred.png) | [Po](PNG/10-dump-po.png) |
| Povolení HV a konec pulzu | [Před](PNG/11-logic-pred.png) | [Po](PNG/11-logic-po.png) |
| Paměť podpětí a servis článku | [Před](PNG/12-k2-pred.png) | [Po](PNG/12-k2-po.png) |
| Volitelné vybíjení článku | [Před](PNG/13-servis-pred.png) | [Po](PNG/13-servis-po.png) |
