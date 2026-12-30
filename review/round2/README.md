# Druhá elektrická revize

**Před PCB prověřit tři rizika.** OFF může s připojeným J0 ponechat zařízení napájené a přivést proud do primárního článku. Nabíjení výrazně překračuje příklad pulzního odběru Saft. Na začátku nabíjení může současně vést vybíjecí tranzistor Q8. První zkoušky proto provést s proudovým omezením a simulátorem článku. Odolnost proti zkratu zatím není prokázaná.

Výchozí zapojení je v commitu 7a048f5, větev rework/hv, projekt navrh. Jediná změna ve schématu je U10 jako DNP. Spotřebu jsem neoptimalizoval. Návrhy změn níže slouží k rozhodnutí. Výběr objednacích kódů a pouzder SW1 a SW2 zůstává na později.

| Otázka | Výsledek | Co údaj znamená |
|---|---|---|
| Otočný přepínač OFF, pouze J1 | 3,51 µA | Dvě odporové cesty při 3,6 V, bez svodů a injekce |
| OFF, J0 12 nebo 24 V | Řádově 7 mA i bez zátěže | Hrubá extrapolace z křivek FPWM, ověřit Q20 |
| Běžný provoz, pouze J1 | 5,87 mA | Příklad s 5 mA pro logiku, bez světel a zvuku |
| Aktivní udržování 24 V | 15,10 mA | Celkem z J1 při stejném provozu |
| Nabíjení z J1 | 0,39 s a 128 mA | Do 23,69 V, ideální zdroj 3,6 V bez propadu |
| Nabíjení z J0 při 12 V | 0,28 s a 66 mA | VDD regulované na 5 V, proud na J0 |
| Zkrat J5 při 24 V | 1,09 A a 118 mJ | Jedno vybití přes R56, bez dobíjení |
| Napájení J0 | Cíl 4,5–36 V DC | Současné označení 3–60 V neplatí jako specifikace |
| Vstupy J2 až J4 | Cíl 5–30 V DC | Nutno ověřit proud LED, CTR, svody a teplotu |

## Jak číst výsledky

**Zjištěno** označuje topologii netlistu, hodnoty a výsledky KiCadu. **Výpočet** platí pro uvedené předpoklady. **Model** používá odhady účinností, chování měničů a logiky. **Cíl** označuje navrženou kvalifikační zkoušku. Fyzický prototyp, firmware ani měření nebyly k dispozici. Údaje z listů výrobců jsou přiřazeny k typům ze schématu. Odkazy a podmínky výpočtu jsou na konci. Z výsledků nelze vystavit garantované mezní hodnoty.

**Podklady** • [Aktuální schéma](../hv/schema.pdf) · [PDF revize](revize.pdf) · [Model](model.py) · [ERC](../hv/erc.json) · [Netlist](../hv/netlist.xml)

# Vypnutý otočný přepínač

**SW0 v OFF neodpojí galvanicky článek ani J0.** Výpočet předpokládá, že společný kontakt A je na volném pinu 1 a B na uzemněném pinu 5. Skutečné přiřazení poloh ověřit ohmmetrem. Servisní kabely jsou odpojené, tyristor Q15 je zhasnutý a napětí se ustálila.

## Jen článek J1, 3,6 V

| Cesta | Výpočet | Proud |
|---|---|---|
| VBAT → R6 → R7 → GND | 3,6 V / 2 MΩ | 1,800 µA |
| VBAT → R22 → R23 → R24 → GND | 3,6 V / 2,1 MΩ | 1,714 µA |
| Součet | 0,003514 mA | 3,514 µA |

Za rok to odpovídá 30,8 mAh, tedy 2,57 % jmenovitých 1 200 mAh. Multimetr na rozsahu mA může ukazovat 0,00. V modelu mají VBAT_SENSE a SW_GND_SENSE přibližně 1,80 a 1,71 V i při vypnutém MCU. Jestliže by se oba vstupy přes ochrany sevřely na 0,3 V, z článku by teklo asi 3,3 + 3,0 = 6,3 µA. Je to příklad, chování skutečných pinů při VDD = 0 je nutné ověřit. Přičíst svody Q1, Q15, D2 a desky. Je-li Q15 zapálený, R60 tvoří samostatnou vybíjecí cestu i v OFF.

## Přítomné J0, SW0 v OFF

U0 má EN na VIN před Q20. Pin 11 na VCC u pevné verze V5 volí FPWM na 1 MHz. Hodnoty IQ pro vypnutý modul nebo režim Auto zde neplatí. Z křivek TI při 1 mA na výstupu vychází účinnost kolem 6 % při 12 V a 3 % při 24 V. Při extrapolaci stejných ztrát k nule vychází asi 6,8 a 6,9 mA z J0. Jde jen o řádový odhad, křivky nejsou u nuly přesné. Připočíst zatížení za Q20, svod D1 a kondenzátorů.

**Riziko nabíjení primárního článku** • Při 5V_RAW = 5 V a modelovém úbytku D2 0,45 V vede cesta R81 → D2 → SW_GND → R22. Pro přítomný článek vychází SW_GND = (4,55 + 10 × VBAT) / 11,5. Kladné znaménko proudu znamená vybíjení. Výpočet zanedbává svody, vstupní ochrany, zpětný proud muxu a skutečnou charakteristiku D2.

| J1 | SW_GND | VGS Q20 | Z článku celkem |
|---|---|---|---|
| 3,6 V | 3,526 V | −1,024 V | +2,54 µA |
| 2,5 V | 2,570 V | −1,980 V | +0,55 µA |
| 2,0 V | 2,135 V | −2,415 V | −0,35 µA |
| Bez J1 | 2,302 V | −2,248 V | Na prázdném J1 může být 2,19 V |

AOSS21115C má při 25 °C práh −0,15 až −0,95 V a při −1,8 V udává až 72 mΩ. Při 5 V na 5V_RAW nelze Q20 považovat za vypnutý ani s čerstvou baterií. Bez J1 může napájet celou desku. Přesný proud závisí i na D2 a svodech hradel. Pro primární článek požadovat blokování zpětného toku včetně ovládacích cest, samostatně ověřit obě pořadí připojení. Zkoušet čtyřkvadrantovým simulátorem. LS14250 se nesmí nabíjet.

# Spotřeba při provozu

**Předpoklady** • RUN, SW1 a SW2 uvolněné, solenoid 5 Ω, poloha R19, NTC 100 kΩ, tři neaktivní vstupy, U10 DNP. Očekávané 3,30 V před D3 a 3,10 V za ní, 5 V na U3. Pro výpočet platí 85 % pro každou napájecí větev U2 a U3, křivky FPWM pro J0 při 12 a 24 V a 80 % pro HV. Uvedené proudy jsou vstupní proudy zdrojů. U1, U4, svody, vlastní odběry mimo model účinností a rozběh je třeba doplnit měřením.

| Režim | J1 3,6 V | J0 12 V | J0 24 V |
|---|---|---|---|
| Odporové sítě a převod, logika 0 mA | 0,475 mA | 6,96 mA | 6,95 mA |
| Logika 1 mA | 1,55 mA | 7,29 mA | 7,11 mA |
| Logika 5 mA, základ pro další řádky | 5,87 mA | 8,41 mA | 7,50 mA |
| Logika 15 mA místo 5 mA | 16,65 mA | 13,00 mA | 8,93 mA |
| Základ a 1 LED | 10,80 mA | 10,57 mA | 8,10 mA |
| Základ a 3 aktivní vstupy | 5,97 mA | 8,44 mA | 7,51 mA |
| Základ, 3 LED a bzučák 30 mA | 69,73 mA | 29,47 mA | 16,67 mA |
| Základ a aktivní udržování HV | 15,10 mA | 12,48 mA | 8,69 mA |

Hodnota logiky představuje součet MCU, senzoru, watchdogu a hradel na +3V3_MCU bez samostatně počítaných odporů. STM32G0B1 v tabulce 28 při běhu z Flash v Range 1 a 25 °C typicky bere 2,3 / 4,6 / 8,6 mA při 16 / 32 / 64 MHz. Skutečný firmware, periferie a spánek nejsou zadány. Příklad LED počítá s VF = 2 V a 1 kΩ. Aktivní HNB09A05 má při 5 V odběr do 30 mA. Samotné indikátory se základní logikou tak mohou překročit trvalé doporučení pro článek. LIS3DH při 50 Hz v normálním režimu přidává typicky 11 µA, započtené v rozpočtu logiky. Vstupní proud optočlenů dodává zdroj na J2 až J4, v tabulce je pouze strana MCU.

## Kontrola rozpočtu

- Na J1 zůstává při zapnutém SW0 i s platným J0 asi 40,95 µA přes R22, R6/R7 a R1 s D2 při úbytku 0,45 V. Připočíst svod a vstupní proud U1. Při ztrátě priority J0 se může připojit celá zátěž.
- R57 do připojené cívky odebírá přibližně 310 µA. Bez zátěže přes R57, R58 a R59 asi 2,79 µA. Dělič NTC bere 15,5 µA. Volič podle polohy bere 87,8 / 73,8 / 50,0 µA. Každý sepnutý optočlen přidá asi 31 µA na větvi logiky.
- VDD_SENSE při 3,6 V bere 1,64 µA. R2/R3 při externím napájení 5 V berou 14,7 µA. U13 při EN = 0 může přes L6, D10 a R39/R40 odebírat asi 1,7 µA z 3,6 V i po vybití zásobníku.
- Energie pro start nabíjení napájecích kondenzátorů je samostatná. Na +3V3_MCU je nominálně asi 319 µF. Jen jejich nabití na 3,1 V vyžaduje přibližně 0,99 mC, při náběhu za 10 ms téměř 99 mA na této větvi. Kdyby U2 dodržel typickou rampu 2,375 ms, jen tyto kapacity by vyžadovaly 416 mA. Ve skutečnosti může být start delší. U3 navíc nabíjí 44 µF na 5 V. Ověřit start bez HV.

# Nabíjení zásobníku

**Zásobník** • C48 až C52 mají celkem 410 µF. Při 24 V uloží 118,08 mJ a 9,84 mC. U13 má při uvažované referenci 1,233 V a děliči 1,8 MΩ / 97,6 kΩ cíl 23,973 V na TP2. Se zatížením zásobníku přes R44 je očekávaná ustálená hodnota TP3 asi 23,928 V. Časy níže začínají sepnutím Q5, ne otočením voliče. Čekání UVLO, boot a přednabití C46 je nutné přičíst.

![Průběh napětí a odběru při nabíjení](nabijeni.png)

| Podmínka | 5 V na TP3 | 15 V | 20 V | 95 % | 99 % |
|---|---|---|---|---|---|
| J1, VDD 3,6 V | 29 ms | 156 ms | 272 ms | 353 ms | 391 ms |
| J1, VDD 3,1 V | 33 ms | 181 ms | 317 ms | 411 ms | 452 ms |
| J0, VDD 5,0 V | 23 ms | 113 ms | 194 ms | 251 ms | 283 ms |
| J0, VDD 4,0 V | 27 ms | 141 ms | 245 ms | 317 ms | 352 ms |

Hranice 95 a 99 % znamenají 22,73 a 23,69 V. Při 95 % napětí obsahuje zásobník jen 90,25 % konečné energie. Kritérium připravenosti musí vycházet z měření TP3 a potřebné energie solenoidu. Přesných 24 V se v modelu nedosáhne.

## Co musí dodat článek

Při 3,6 V odebere U13 do 99 % asi 171,0 mJ. V bance je 115,0 mJ, v R44 se ztratí 16,7 mJ, v odporových větvích 5,0 mJ a v měniči 34,2 mJ. U13 odebere 47,5 mC. Celé zařízení včetně základní logiky bere za cyklus asi 49,9 mC, tedy 13,9 µAh. Proud je v průměru 128 mA, nejvyšší průměr za spínací periodu asi 149 mA. Špička v L6 je asi 286 mA. Průběh na svorkách J1 závisí na kapacitách a impedanci.

Při přednabití TP2 na 24 V se z C46 přes 47 Ω krátce objeví až 0,51 A, časová konstanta asi 103 µs a energie přibližně 0,63 mJ. Úvodní výkon v R44 může být 12,3 W. Kromě tohoto pulzu je nutné posoudit i rozloženou ztrátu během zbytku nabíjení. Graf tuto špičku nezobrazuje. Samotné RC zásobníku s R44 by při tvrdých 24 V dalo 99 % za 89 ms. U13 takový zdroj není.

# Meze nabíjení a výdrž

## Model měniče

Pro L6 = 10 µH předpokládám trojúhelníkový proud s prahem 250 mA a přeběhem VDD × 100 ns / L podle TI §6.3.1, minimální dobou vypnutí 0,4 µs a VF D10 = 0,35 V. Jde o výpočet na úrovni průměrů pro ilustraci nespojitého proudu. Účinnost zahrnuje ztráty, úbytek diody určuje sklon proudu. Model používá přibližný vztah ton = L × Ipk / VDD, td = L × Ipk / (TP2 + VF − VDD) a Iavg = Ipk / 2 × (ton + td) / (ton + max(td, toff_min)).

V každém kroku se řeší rovnováha výkonu na TP2 a proud přes R44 včetně děličů. Následuje integrace proudu do C48 až C52. Přepočet s dvojnásobným počtem kroků ověřuje numerickou shodu. Model předpokládá plně sepnutý Q5, zavřený Q8 a zdroj bez propadu. Neřeší chování smyčky, ESR, saturaci, zbytkový proud při krátké době vypnutí, rozběh tranzistorů ani restart UVLO.

| Scénář | ILIM / účinnost / toff | Kapacita | 3,6 V do 99 % | 5 V do 99 % |
|---|---|---|---|---|
| Nižší výkon | 215 mA / 65 % / 0,55 µs | 492 µF | 0,749 s | 0,529 s |
| Střední odhad | 250 mA / 80 % / 0,40 µs | 410 µF | 0,391 s | 0,283 s |
| Vyšší výkon | 285 mA / 85 % / 0,25 µs | 328 µF | 0,241 s | 0,179 s |

Časy ukazují citlivost, skutečný obvod může zůstat nenabitý. Přeběh je započten ve všech třech případech. Při 5 V dosahuje vrchol typicky 300 mA. Doba zapnutí při 3,6 V asi 0,79 µs je kratší než mez 4–7,5 µs. Po náběhu EN má U13 prvních 256 cyklů čtvrtinový limit a dalších 256 poloviční. Model začíná až po tomto rozběhu, s přednabitým C46.

## LS14250 a UVLO

Saft v listu 31072-2 z října 2020 doporučuje nejvýše 30 mA trvale. Příklad 100 mA platí pro 0,1 s každých 120 s po dobu 24 h při +20 °C, základním proudu 10 µA a nevybitém článku. Typicky po ustálení zůstane nad 3 V. Jmenovitá kapacita je pro 1 mA do 2 V. Model dává téměř pětinásobný náboj na pulz při výrazně vyšším základním odběru. Nelze očekávat spolehlivou funkci podle kapacity samotné.

Pro 149 mA a nejvyšší vypínací práh 2,989 V vychází z 3,6 V nejvýše 4,10 Ω včetně článku, držáku, Q1 a muxu. Při 3,1 V naprázdno jen 0,75 Ω. Článek je nelineární, zásadní jsou teplota, pasivace a historie. Po poklesu a zotavení může UVLO s trvajícím povelem cyklovat.

Při rozpočtu 30 mA, z toho 6 mA pro zařízení, vyžaduje samotných 118 mJ při 80 % a 3,6 V alespoň 1,71 s. Při 25 mA alespoň 2,16 s. Skutečné časy budou delší. Současný obvod takový limit z článku nevynucuje.

# Riziko při náběhu HV

**Bez ověření startu nejsou časy nabití zaručené.** Zvlášť kritická je první část nabíjení z úplně prázdných C48–C52. Q7 musí zablokovat Q8, i když ještě nemá dostatečné vlastní napájecí napětí.

## Co se děje na hradlech

- Při HOLD_OK = 1 vede Q9. R46 a R76 jsou oba 100 kΩ, tedy VGS Q7 je zhruba −TP3/2. Na začátku má Q7 nulové buzení. R48 současně táhne hradlo Q8 dolů a VGS Q8 může dosáhnout −TP3.
- Toshiba TPCA8123 má při 1 mA práh −2 až −3 V. Zaručený odpor v sepnutí je uveden až pro −6 V a −10 V. Q8 tedy může začít odebírat proud dříve, než Q7 zvedne jeho hradlo. Q5 má obdobné buzení z TP2 přes R41 a R42. Při TP2 = 4 V zbývají jen −2 V.
- Pokud Q8 vede a Q7 ještě ne, jsou v cestě přibližně dva odpory 47 Ω. Pro kontrolu jsem do modelu dosadil plně vodivý Q8 a hledal rovnováhu mezi proudem R44 a R47. Jde o krajní případ, který lokalizuje oblast měření. Skutečné proudy určí charakteristiky tranzistorů.

| VDD | TP2 | TP3 | VGS Q7 | Proud R47 |
|---|---|---|---|---|
| 3,1 V | 5,72 V | 2,86 V | −1,43 V | 61 mA |
| 3,6 V | 6,22 V | 3,11 V | −1,55 V | 66 mA |
| 4,0 V | 6,60 V | 3,30 V | −1,65 V | 70 mA |
| 5,0 V | 7,50 V | 3,75 V | −1,87 V | 80 mA |

Při 3,6 V leží rovnováha blízko okamžiku sepnutí Q8. Pokud se zde napětí ustálí, zatěžuje zdroj trvale. Měřit TP2, TP3, napětí na R47 a rozdíly G–S vůči vlastním zdrojům Q5, Q7 a Q8. Začít s omezením energie a časovým vypnutím při neúspěšném startu. Opakovat s prázdnou i částečně nabitou bankou.

## Návrh k ověření

Zajistit uzavření Q8 před připojením R44 nezávisle na napětí prázdné banky. Ovládání lze odvodit z již přednabité větve s vhodným převodem úrovní. Při ztrátě řízení musí aktivní vybíjení přejít do výchozího stavu a nesmí vzniknout zpětné napájení. Zachovat R45. Do schématu jsem zásah nezanesl.

# Po nabití a při externím napájení

## Zátěž na svorkách J0

Pro 12 a 24 V používám odečet křivek FPWM na 5 V. Pro 5 V na J0 křivka v režimu dropout chybí, zde je pouze podmíněný přepočet s 85 % celkem a VDD = 4 V. Tabulka nezahrnuje náběh napájení a špičky při připojení. Maximum je přepočet nejvyššího průměru za periodu U13. Logika odebírá 5 mA.

| J0 | VDD | Provoz | Držení HV | Nabíjení průměr | Maximum modelu |
|---|---|---|---|---|---|
| 5 V, scénář | 4 V | 4,95 mA | 12,77 mA | 120,22 mA | 141,59 mA |
| 12 V | 5 V | 8,41 mA | 12,48 mA | 65,79 mA | 77,31 mA |
| 24 V | 5 V | 7,50 mA | 8,69 mA | 34,93 mA | 40,82 mA |

Přesnost tabulky slouží ke kontrole výpočtu. U0 má při malé zátěži velké relativní ztráty. Používám lineární interpolaci ztrátového výkonu mezi body křivek TI, včetně 0,5 V před U0. Při 5 V na J0 počítat s největší nejistotou při nízkém odběru.

Při současném nabíjení, třech LED a bzučáku 30 mA vychází průměrně 192 mA z J1, případně 174 / 86 / 45 mA z J0 při 5 / 12 / 24 V. Maximální průměry za periodu uvádí [alarm.csv](alarm.csv).

Pro první funkční zkoušky počítat se zdrojem 5 V s rezervou alespoň 0,5 A a nastavitelným omezením. To je volba laboratorního vybavení, nikoli odvozená minimální specifikace zdroje. Proudový limit zvyšovat postupně při sledování napětí. Do výběru zdroje zahrnout současnou signalizaci, skutečný bzučák a úbytek kabelu.

## Udržování energie

Při aktivním HOLD a sepnutém Q5 bez výstupu protéká přes R45 asi 0,509 mA. Přes R48 při otevřeném Q7 dalších 0,239 mA, R46/R76 asi 0,120 mA a přes tři děliče zhruba 0,084 mA. R41/R42 a R39/R40 odebírají na TP2 dalších 0,132 mA. Celkem je to asi 26 mW na HV. Připočítat svody pěti elektrolytů, tranzistorů a Zenerových diod. Každých dalších 100 µA na 24 V představuje při 80 % asi 0,83 mA z baterie 3,6 V.

Když se po nabití vypne měnič a Q5, ale HOLD zůstane aktivní, odhadovaná časová konstanta přes uvedené cesty zásobníku je 10,30 s. Z 23,93 V klesne na 22,8 V přibližně za 0,50 s a na 20 V za 1,85 s. Zpětný proud přes tělovou diodu Q5 může průběh změnit. HOLD aktivní sám napětí neudržuje.

## Příklady cyklů

Při jednom plném nabití za 60 s s držením po dobu 5 s a základním odběrem po zbytek času vychází z J1 asi 7,43 mA. Při jednom nabití za 10 s a držení 5 s asi 15,24 mA. Podíl 1 200 mAh / 7,43 mA dává přibližně 162 h jako čistě kapacitní odhad. Neprokazuje, že článek vůbec zvládne první pulz. Další příklady jsou v [duty.csv](duty.csv).

# J0 a spodní mez 5 V

**U0 může při 5 V na J0 pracovat s nižším výstupem.** TI u TPSM365R6V5 udává VIN_R nejvýše 3,6 V a doporučený provoz 3,6 až 65 V na čipu. Přesnost výstupu 5 V ±1,5 % v režimu FPWM uvádí při VIN od 5,5 V. Při ztrátě 0,55 V před U0 tedy pro regulovaných 5 V počítat od 6,05 V na J0. V oblasti pod touto mezí je rozhodující skutečný průběh startu a výstupu v režimu dropout. EN je připojen přímo na vstup. Samotný poklesový práh VIN_F do 3 V nestačí k určení minimálního provozního napětí.

## Rozpočet napětí

Příklad při celkovém úbytku 0,8 V od J0 po VDD, z toho 0,45 V na D0, 0,10 V ve vstupní cestě, 0,20 V v U0 při maximální střídě a 0,05 V na Q20 a U1. Jde o předpoklady pro výpočet rezervy. Při vyšších ztrátách nebo UVLO U0 se výsledek zhorší.

| J0 | VDD v příkladu | PR1 při 5V_SW ≈ VDD + 0,05 V | Rezerva nad 2,99 V |
|---|---|---|---|
| 4,0 V | 3,20 V | 0,956 V | 0,21 V |
| 4,5 V | 3,70 V | 1,103 V | 0,71 V |
| 5,0 V | 4,20 V | 1,250 V | 1,21 V |
| 6,0 V | přibližně 4,95 V | 1,471 V | 1,96 V |

U1 má MODE na VIN1, tedy prioritní režim. R2/R3 přivádějí na PR1 0,2941 × 5V_SW. VREF = 0,92 až 1,08 V, odporům přidávám ±1 % a svodu PR1 až ±0,1 µA. Přepočet VREF × (1 + R2/R3) ± IPR1 × R2 dává 3,06 až 3,75 V, typicky 3,40 V. Pod prahem se vybírá druhý vstup, na provoz bez J1 se tam nespoléhat. Přechod krátce odpojí oba zdroje.

Pro zaručenou prioritu je tedy při 5,0 V na J0 k dispozici asi 1,25 V ztrát po 5V_SW, při 4,5 V jen 0,75 V a při 4,0 V jen 0,25 V. V příkladu začíná oblast funkce okolo 4,50 V bez rezervy. Při 5 V zbývá 0,50 V. Prokázat zkouškou s J1 vyjmutou a pak s emulovaným J1. Měřit i při výpadku J0 za nabíjení.

## Horní mez a vstupní ochrana

Podle referenční tabulky ST má SMBJ48A pracovní mez 48 V, průraz od 53,3 V a při 8,1 A v pulzu 10/1000 µs omezuje na 77,4 V. To překračuje absolutní mez VIN i EN modulu U0 70 V. U trvalých 60 V hrozí zničení TVS. Bez specifikace přepětí a hodnot napěťové odolnosti C0–C2 nelze potvrdit ani 48 V pro celé zařízení. F0 má rozdílné označení symbolu, proudu a pouzdra.

**L0** má vývody 3 a 4 na stejné GND. Z pohledu sítě je druhé vinutí zkratované. Ověřit číslování proti tlumivce. Pro skutečný souhlasný filtr potřebuje vstupní návrat oddělený od GND desky a vedený druhým vinutím, bez obchozího spoje. Jednodušší možnost je jedno sériové filtrační vinutí s ověřením EMC.

# Varianty napájení a ověření startu

**Doporučený cíl je 4,5–36 V DC na svorkách J0.** Přijetí je podmíněno spolehlivým startem při 5,0 V bez J1 ve všech provozních stavech. Rozmezí 9–36 V je vhodný první laboratorní úsek současného řešení. Nedeklaroval bych jej zákazníkovi bez zkoušek. Jestli má být zdrojem USB, měřit minimum až na desce po kabelu.

## A • Nejméně změn

Ponechat U0 a vyzkoušet jeho chování při nízkém vstupu. Ověřit studený start, pokles za chodu a zotavení. BIAS je správně na výstupu, SW a BOOT jsou u modulu volné, C3 na VCC má 1 µF. Podle TI §7.3.3 a tabulky 7-1 musí být přímo u vstupu keramických 2,2 µF a na výstupu alespoň 25 µF účinných. C2 má nominálně 2,2 µF, C4 a C5 dohromady 44 µF. Ověřit po předpětí, toleranci a teplotě. D0 případně nahradit ochranou s nižším úbytkem. U řešení s MOSFETem zajistit omezení VGS a správnou polaritu i při maximálním napětí.

Ponechat dostatečnou prioritu J0 i při poklesu. Při změně R2 a R3 musí nejnižší vyhovující 5V_SW bezpečně překročit nejvyšší práh PR1. Zároveň se vadný zdroj musí odpojit dřív, než klesne VDD pod mez spolehlivého chodu. U1 musí fungovat i s chybějícím VIN2. Snížit R2 bez propočtu dolní meze není vhodné. Už nyní je spodní extrém 3,06 V jen asi 70 mV nad horním vypínacím prahem U4, před ztrátami na U1. Prověřit ochranu proti zpětnému toku v OFF.

## B • Malý zásah při nevyhovujícím startu

Použít vstupní buck s výstupem přibližně 3,6–3,8 V, nízkým vlastním startovacím prahem a provozem při vysoké střídě. V přívodu z J0 není před U2 a U3 zátěž, která by sama vyžadovala přesných 5 V. Přepočítat PR1 a přejmenovat větev. Při výstupu 3,8 V zbývá z 4,5 V celkem 0,7 V na všechny úbytky po výstup bucku. Ověřit prioritu i vůči čerstvému článku. Simulovat odpojení J0 při nabíjení HV.

## C • Požadavek na 4,0 V nebo garantovaných vnitřních 5 V

Při nedostatku rezervy použít širokorozsahový buck-boost, případně oddělenou nízkonapěťovou cestu s blokováním zpětného toku. Vyšší počet součástek, složitější EMC a ověřování. Trvalých 60 V vyžaduje samostatnou koordinaci vstupních ochran, kondenzátorů a měniče s vyšší rezervou. Pouhé zvýšení napětí TVS nestačí.

## Společné podmínky

- Koordinovat D1 s cílovým maximem. Provozní napětí TVS musí pokrýt nejvyšší trvalý vstup včetně tolerance. Napětí při skutečném svorkovém proudu plus překmit vedení musí zůstat pod mezí všech chráněných dílů.
- Podle TI TPS63900, tabulky 7-2 a 7-3, SEL = 0 vybírá VO(1). R4 = 16,2 kΩ dává 3,3 V a R5 = 36,5 kΩ dává 5 V. TI požaduje ±1 % nebo lepší, do ±200 ppm na °C a doporučuje celkovou chybu pod 3 %. CFG1 a CFG2 na GND neomezují průměrný vstupní proud. Ochrana měniče nechrání článek před pulzem a U13 má samostatný přívod.
- TI u U2/U3 neomezuje kapacitu shora, větší kapacita prodlouží start. Ověřit lokálně alespoň 5 µF na vstupu a 10 µF na výstupu při podmínkách §6.3. U1 a U2/U3 mají horní pracovní mez 5,5 V, sledovat i překmit.

# Izolované vstupy J2 až J4

Všechny tři kanály mají samostatný návrat IN−. Sepnutý optočlen vytváří na PB6 až PB8 nízkou úroveň. Vstupy počítají s polarizovaným DC. D4, D6, D8 mají podle ST BAT46W závěrnou mez 100 V a při 10 mA a 25 °C úbytek do 0,45 V. TVS SMBJ33CA má pracovní mez 33 V a sama nezaručuje ani trvalý provoz těsně pod touto mezí, ani izolační parametry PCB.

## Příklad na J2

Q2 je ochuzovací MOSFET BSS126. R25 = 1,5 kΩ nastavuje záporné VGS = −I × R25. Vstupní proud určuje průsečík této přímky a převodní charakteristiky Q2. R26 = 47 kΩ je paralelně k LED a při 1,2 V odvádí asi 25,5 µA. Proud LED je o tuto část menší. Typické napěťové úbytky v modelu jsou 0,5 V na D4, 1,2 V na LED a 0,5 V rezerva VDS. Skutečný MOSFET může pro regulaci potřebovat vyšší VDS.

| Proud Q2 | Pro regulaci alespoň | Proud LED | Min. CTR pro LOW | Ztráta Q2 při 30 V |
|---|---|---|---|---|
| 0,25 mA | 2,58 V | 0,224 mA | 9,7 % | 7,0 mW |
| 0,50 mA | 2,95 V | 0,474 mA | 4,6 % | 13,8 mW |
| 1,00 mA | 3,70 V | 0,974 mA | 2,23 % | 26,8 mW |
| 1,50 mA | 4,45 V | 1,474 mA | 1,47 % | 39,1 mW |
| 2,00 mA | 5,20 V | 1,974 mA | 1,10 % | 50,6 mW |

Při 3,1 V a VIL pro PB6–PB8 0,3 × VDD musí kolektor stáhnout nejméně 21,7 µA přes 100 kΩ. Pro nízkou úroveň s rezervou počítat alespoň s 31 µA plus svody. Při VIH = 0,7 × VDD stačí k vyčerpání rezervy HIGH asi 9,3 µA svodu na kolektoru. Pro svod až za 10 kΩ je to 8,45 µA. Interní pull-upy ponechat vypnuté. Ověřit i vliv J8.

**BSS126 a VOS618AT.** Infineon uvádí VGS(th) od −2,7 do −1,6 V při 8 µA. Dělit tuto hodnotu odporem pro určení pracovního proudu je chybné. Z typické křivky na obr. 7 při VDS = 3 V a 25 °C odhaduji průsečík kolem 0,9 mA. Na LED zbude asi 0,87 mA. Při 5 V bude VDS asi 1,95 V, tedy mimo podmínky tohoto grafu. Vishay udává základní CTR 50–600 % při 1 mA a VCE = 5 V. Při IF = 1 mA a IC = 250 µA je VCEsat do 0,4 V, temný proud při 10 V do 100 nA při 25 °C. Rezerva v typickém kusu vypadá dobře, pod 1 mA chybí garance tohoto testu.

**Závěr** • Při 5 V zbývá v příkladu prostor pro 1,87 mA přes R25, při 3,3 V asi pro 0,73 mA. To jsou meze napěťové rezervy, ne zaručený proud tranzistoru. 5–30 V je rozumný cíl včetně 24 V ±20 %. Pro 3,3 V zatím chybí důkaz. 36 V a 48 V nepatří do této specifikace. Pro jednoznačný práh logické nuly a jedničky je nutné také stanovit dovolený svod vypnutého polního výstupu. Už malý proud může stačit k sepnutí.

R28 a C29 dávají při silném sepnutí asi 1 ms, při rozepnutí přes R27 a R28 asi 11 ms. Ideální čas na 30 % je 1,20 ms a na 70 % při uvolnění 13,24 ms. Při slabém CTR bude přechod pomalejší. Zkoušet 1, 5, 10 a 20 ms i trvalé buzení všech vstupů. Další kombinace jsou v [isolated.csv](isolated.csv).

# Solenoid a zkrat na J5

**Zadání pro dimenzování** • J5 může být zkratován už před povelem i během impulzu. Posuzuji zvlášť energii jediného nabití, opakované pokusy a trvalé buzení. Pro jeden impulz předpokládám rozpojené dobíjení a počáteční napětí 24 V. Pro zkrat používám konzervativní nulový odpor vedení, ESR, kontaktů a tranzistorů. Pro cívku je tabulka odporová mez, skutečný proud začíná od nuly.

![Zkrat ze zásobníku bez dobíjení](zkrat.png)

| Zátěž | Proudová mez | Výkon R56 na začátku | Energie R56 | Čas RC |
|---|---|---|---|---|
| 0 Ω | 1,091 A | 26,18 W | 118,1 mJ | 9,02 ms |
| 5 Ω | 0,889 A | 17,38 W | 96,2 mJ | 11,07 ms |
| 10 Ω | 0,750 A | 12,38 W | 81,2 mJ | 13,12 ms |
| Zkrat, zátěžový scénář | 1,263 A | 33,35 W | 171,5 mJ | 10,28 ms |

Zátěžový scénář používá 26,4 V, 492 µF a R56 = 20,9 Ω. Hodnoty +10 %, +20 % a −5 % jsou zvolené rezervy. Skutečné maximum při poruše regulace omezí až ochrana. Pro vybíjení platí I(t) = U/R × exp(−t/RC). Výkon rezistoru klesá dvakrát rychleji v exponentu. Průměrná ztráta při plných zkratech je E × četnost. V horším scénáři 0,171 W při 1 Hz, 1,71 W při 10 Hz. Druhá hodnota je kontrola namáhání, současný měnič tak rychle plně nenabíjí. Přímý zkrat již nabitého C53 (10 nF) na J5 může navíc způsobit velmi krátký proudový ráz mimo R56. Při 24 V jde o 2,88 µJ, špička závisí na parazitních prvcích.

## Co z toho plyne pro cívku

Na odporové složce 5Ω cívky vychází nejvýše asi 4,44 V v odporovém dělení, na 10Ω asi 7,50 V. Na indukční složce může být na začátku téměř celé napětí banky. V čistě odporovém modelu by do cívky připadlo 21,9 až 36,9 mJ. Přítah nelze odvodit z odporu. Změřit proud, indukčnost v obou polohách, dobu přítahu, dobu odpadu a energii při vypnutí. Při zkratu vzniklém za chodu zohlednit i energii již protékajícího proudu a kabelu.

# Jak dimenzovat ochranu výstupu

## Jednorázový impulz

Doporučuji zachovat přibližně 22 Ω. Lze použít jeden impulzně dimenzovaný odpor nebo čtyři sériové 5,6 Ω, každý se samostatně ověřenou impulzní křivkou. Celkem 22,4 Ω sníží odporovou mez proudu pro 5Ω cívku asi o 1,5 %. Tato varianta je návrh, dosavadní R56 zůstává na místě.

| Veličina při 26,4 V a 492 µF | 1 × 22 Ω | 4 × 5,6 Ω |
|---|---|---|
| Špičkový proud větve při −5 % | 1,263 A | 1,241 A |
| Nejvyšší výkon na jednom prvku | 33,35 W | 8,59 W |
| Nejvyšší energie na jednom prvku | 171,5 mJ | 46,2 mJ |
| Cíl s rezervou 2× na jeden prvek | 0,343 J | 0,093 J |

Výpočet čtyř prvků zahrnuje všech 16 krajních kombinací tolerancí ±5 %. Maxima nemusí nastat současně. Kontrolovat celou křivku výkonu, opakovatelnost, teplotu a napětí na odporu. Samotné označení 2 W ani energie v joulech k výběru nestačí. U série posoudit i poruchu jednoho odporu do zkratu.

## Trvalý zkrat a souběh povelů

- Trvalých 26,4 V z tvrdého zdroje přímo před R56 by na jednom odporu znamenalo až 33,35 W trvale. Při zachované cestě přes R44 a R56 by i ideální tvrdý zdroj 24 V na TP2 dodal 0,348 A, asi 5,69 W na R44 a 2,66 W na R56. U13 bude typicky omezen výkonem, přípravek ale může přivést cizí napětí přes J8.
- Pro trvale zkratovaný konektor doporučuji povolit nejvýše jeden energeticky omezený pokus. Hardwarově vyloučit dobíjení při povelu na výstup, omezit délku sepnutí nezávisle na MCU a rozpoznat trvající zkrat před dalším nabitím. Při pokračujícím přívodu energie dimenzovat ochranu i na poruchu řídicí logiky. Tato podmínka se týká zkratu, rozhodnutí o resetu E-stopu je samostatné.
- R57 a R58/R59 při 3,1 V dávají u 5 až 10 Ω jen asi 0,14 až 0,28 mV na ADC. Jeden krok 12bitového ADC je 0,76 mV. Dnešní měření spolehlivě nerozliší zkrat od dobré cívky. Pro test před impulzem zvážit měřený zkušební proud a citlivější snímání nebo proudovou ochranu. Časové konstanty děličů HV jsou asi 8,8 ms.
- Q14 může uzemnit LOAD_P a nemá ve schématu vlastní externí pull-down. BSS138LT3G má podle onsemi pulzní limit 0,8 A do 10 ms. Vypočtených 1,09 až 1,26 A je nad ním. Odpor Q14 skutečný proud sníží za cenu vlastního ohřevu. Prověřit výchozí stav a vyloučit souběh s výkonem. Při externě vnucených 24 V na LOAD_P může R57 tlačit asi 2,09 mA do logiky za D3. Prověřit i vypnutý MCU.
- Ověřit SOA a VGS Q10 a Q12, DC zatížení obou kontaktů, pinů J8 a L7. D16 může po rozepnutí převzít proud cívky. Referenční 1N4148W od Diodes má trvale 300 mA. Jednorázové IFSM neprokazuje opakovaný přechod 0,75–0,89 A. Vybrat podle skutečné energie ½LI² a opakování. D15 má pracovní mez 26 V, při zátěžovém scénáři se už nelze spoléhat na nulové vedení. U ST SMBJ26CA dosahuje 42,1 V při 14,9 A a 53,5 V při 75 A v kratším impulzu. Q14 má limit 50 V. Ověřit skutečný průběh a indukčnost vedení.

# Vybíjení, SW1 a SW2 a servis

## Aktivní a pasivní vybíjení

Při ztrátě HOLD_OK má Q9 vypnout, Q7 přestat přidržovat hradlo Q8 a R48 má Q8 otevřít. Při ideálním sepnutí je na 47Ω R47 počátečních 0,511 A a 12,26 W. Časová konstanta je 19,27 ms a čistě exponenciální pokles z 24 V na 1 V by trval 61,2 ms. S poklesem napětí Q8 ztrácí buzení, takže tento čas není bezpečná lhůta. Pro 26,4 V, +20 % C a −5 % R47 jde až o 0,591 A, 15,61 W a 171,5 mJ. Ověřit impulzní křivku R47 i Q8.

R45 samotný má 47 kΩ a časovou konstantu 19,27 s. Pokles z 24 na 1 V vychází na 61,2 s. Při 26,4 V, C +20 % a R45 +5 % asi 79,5 s. Časy platí bez dalšího přívodu energie. Děliče mohou pomoci, porucha měniče nebo externí napájení výsledek mění. Mez 1 V slouží jen pro srovnání.

**TP2 a TP3 jsou různá místa.** I po vypnutí EN může být TP2 napájen z VDD přes L6 a D10. Dále může být napájen zpětně přes tělovou diodu Q5 z banky. Před manipulací odpojit zdroje včetně přípravku a samostatně změřit obě napětí proti GND i případný opětovný nárůst.

## E-stop • rozhodnutí zůstává otevřené

SW1 nebo SW2 přeruší zamýšlený přívod výkonu k J5. Podle symbolů se COM přepne z NC na uzemněný NO. Ověřit skutečnou mechaniku, přepnutí bez překryvu, vhodnost pro DC a chování při svaření. Kontakty samy nezakazují další nabíjení. Uvolnění při zachovaném povelu může umožnit nový impulz.

Blokování restartu by znamenalo, že uvolnění kontaktu samo neobnoví starý povel. Případný reset by jen povolil nový start. Zda a jak to realizovat, zůstává na rozhodnutí zadavatele. V této revizi jsem neupravil kontakty, logiku ani požadavky na reset. Z výsledku nelze odvodit certifikovanou bezpečnostní funkci.

## J8 a servis baterie

- RUN propojuje 7–8 a 9–10. Prázdný konektor nezajišťuje vybití banky.
- TEST propojuje 7–8, piny 9 a 10 musí být oddělené. Zátěž přípravku je mezi 9 a 1. Spojení 10–1 uzemní J5 a znehodnotí test kontinuity. Ověřit návratový proud pinem 1. Nepropojovat 11–12, obchází SW2 a R56. Přípravky měnit jen bez napětí.
- J8.4 vede na primární článek, J8.6 je před SW1. J8.16 a J9 mohou spustit Q15. Při 3,6 V a 68 Ω je odporová mez proudu 52,9 mA před úbytkem SCR. Tyristor může zůstat aktivní i po vypnutí SW0. Tuto funkci zkoušet pouze se simulátorem článku.

# Firmware, měření a osazení

## U10 je DNP

Pouze U10 má v KiCadu příznak Do Not Populate. C41 i R74 zůstaly osazené. Při exportu kusovníku s vynecháním DNP vypadla právě U10. Firmware nesmí čekat na odpověď EEPROM. Při případném návratu součástky ověřit vysokou impedanci MISO, vzájemně výlučný výběr CS a chování při resetu. Záznamy ve Flash vyžadují rozhodnutí podle četnosti zápisu a odolnosti při výpadku napájení.

![Porovnání U10 před a po](U10-porovnani.png)

[Snímek před změnou](U10-pred.png) · [Snímek po změně](U10-po.png) · [Schéma v KiCadu](../../navrh/test_project_breakout_device.kicad_pro)

## Rozhraní, která ověřit před výrobou

- Při 24 V je na děličích 750 kΩ / 100 kΩ asi 2,824 V. Při 26,4 V je to 3,106 V, s horním odporem −1 % a dolním +1 % asi 3,16 V. To už může překročit měřicí rozsah VREF+ za D3. Ověřit i proud do vstupů při výpadku VDD. Časová konstanta měření TP3 je 8,82 ms, na 99 % je potřeba asi 41 ms po skoku. Výsledek při prudkém vybíjení bude zpožděný.
- VBAT_SENSE má časovou konstantu asi 50 ms a VDD_SENSE asi 55 ms. Ověřit vzorkovací čas ADC pro vysokou výstupní impedanci, přepínání kanálů a poklesy kratší než filtr. Tyto děliče nenahradí rychlou proudovou ochranu.
- U4 měří VDD až za muxem. TLV809EA29 je aktivní v nule, push-pull. Vypíná při 2,93 V ±2 % (2,871–2,989 V), hystereze 0,9–1,5 %. Horní mez zapnutí je asi 3,034 V. Po obnovení čeká 130–270 ms, při poklesu je podle podmínek TI zpoždění až 50 µs. Při platném J0 je tedy provoz bez J1 možný. Dohled hlídá napětí, nikoli stav nabití. U14/U15 podle SN74LVC1G08 snesou na vstupu 5,5 V a podporují Ioff. Ověřit konkrétní variantu a brownout.
- U11 má otevřené CWD a CRST a obě SET na logice 1. TI TPS3430 §6.6 dává společné okno pro sestupnou hranu WDI mezi 920 a 1 360 ms, reset 170–230 ms. Příklad periody s rezervou je 1,1 s. Ověřit první okno a ladění. R37 a R38 dávají dohromady 50 kΩ. Ověřit Y0 a mapování PA9/10 a PA11/12 kvůli CONT vedle UART.

- Kapacita banky je jmenovitá. Před výběrem součástek ověřit napětí, svod, ESR, teplotu a opakovaný proud C48–C52. Dělič R39/R40 s ±1 % a VFB 1,208–1,258 V dává 23,05–24,93 V před chybou IFB a zvlněním. Už 1 µA přes 1,8 MΩ znamená posun 1,8 V. C47 = 22 pF je zapojen. Prověřit rezervu D10 i SW U13 (oba 30 V), saturaci L6 a mez VDS, VGS všech výkonových tranzistorů. U D11 až D14 a D21 nepočítat s přesnými 12 V při malém proudu.

# Ověření a pořadí měření

**KiCad 10.0.9** • 0 chyb, 439 varování. 383 rozdílů knihovních symbolů, z toho 117 GND, 73 rezistorů, 56 VCC a 51 kondenzátorů. Z 56 hlášení typů pinů je 55 u neurčených pinů a jedno mezi U10.2 a U12.7. U10 je DNP, přesto je ve schématu. Pravidla ERC a existující výjimky se neměnily.

Výsledek kontroly připojení je 231 pozic v netlistu, 144 sítí a beze změny všech 646 vývodů. [Kontrola](../hv/verify.py) prošla pro 64 kombinací povelů a 48 kombinací kontaktů a přípravků. Zkoušky na stole zůstávají otevřené.

## Zkušební plán

| Krok | Co ověřit | Podmínka pokračování |
|---|---|---|
| 1. Bez zdrojů | L0, J1, SW0, SW1/2, polarita a protikus J8 | Kontakty a pinout odpovídají výkresu |
| 2. OFF | Bez HV, simulátor J1 v rozsahu 2–3,7 V, J0 vypnuté i aktivní | Žádné nepřípustné nabíjení J1 ani napájení MCU |
| 3. Start J0 | Bez J1, proudové omezení, TP0, TP1, 5V_RAW, PR1, VDD_OK | Opakovaně funkční při 5 V včetně zátěže |
| 4. Rozsah | Studený a teplý start, pomalý i rychlý náběh, 4 / 4,5 / 5 / 9 / 12 / 24 / 36 V | Vyšší napětí až po ověření ochran a jmenovitých napětí |
| 5. Přechody | Vložit simulátor, měnit jeho sériový odpor a přerušit J0 | Bez oscilací, přepětí a zpětného toku |
| 6. Vstupy | J2–J4 zvlášť i současně, měřit IF a úroveň GPIO | Spolehlivé LOW a HIGH při mezním svodu a teplotě |
| 7. HV | Bez cívky, měřit proud zdroje, TP2, TP3, R44 a R47, VGS | Meze článku a prvků dodrženy, správná reakce UVLO |
| 8. Výstup | Náhradní zátěž, ověření limitů, zkrat až po dimenzování a s omezenou energií | SOA, teploty, energie a chování při trvajícím zkratu |
| 9. Skutečná cívka | Proud, přítah, odpad, oba spínače a přípravek | Vyhovující funkce a samostatné posouzení bezpečnosti |

Při měření OFF oddělit přívody J6 až J9, ověřit vstupní odpor voltmetru a úbytek ampérmetru. Pro pulzy použít rychlé měření s malým sériovým odporem. U článku zachytit také první pulz po dlouhé nečinnosti a chování při nejnižší očekávané teplotě. Nezkoušet zkrat přes přípravek s neomezeně napájenými piny J8.5 a J8.6.

# Podklady a hranice ověření

## Co lze zopakovat bez prototypu

V kořeni repozitáře spusť příkazy níže. Model používá pouze standardní knihovnu Pythonu 3.9 nebo novějšího. Po změně hodnot ve schématu nejdřív znovu exportuj netlist. CSV a kontroly jsou přepočitatelné, text revize a grafy zachycují konkrétní stav této revize.

```sh
kicad-cli sch export netlist --format kicadxml -o review/hv/netlist.xml navrh/test_project_breakout_device.kicad_sch
kicad-cli sch erc --format json -o review/hv/erc.json navrh/test_project_breakout_device.kicad_sch
python3 review/hv/verify.py
python3 review/round2/model.py
```

- [Spotřeba](consumption.csv) · [Vypnutý stav](off.csv) · [Externí napájení](external.csv) · [Doby a četnost](duty.csv)
- [Časy a energie](charging.csv) · [Průběhy](traces.csv) · [Zkrat](pulses.csv) · [Tolerance odporů](limiter.csv) · [Vstupy](isolated.csv)

- [Možný souběh nabíjení a vybíjení](overlap.csv)

## Reprodukovatelnost předpokladů

Pro vstup J0 při 12 a 24 V jsem odečetl přibližné účinnosti z červených křivek pro výstup 5 V na obrázcích 6-7 a 6-10 v listu TI SNVSC83C. Pro přepočet na svorky před D0 jsem použil úbytek 0,5 V. Mezi vzorky se interpoluje ztrátový výkon Pout × (1/η − 1). Při nabíjení se počítá pro každý krok a průměruje podle času. Pod 1 mA držím stejnou ztrátu jako při 1 mA. Hodnoty pod 10 mA výstupního proudu jsou zvlášť citlivé na nepřesnost odečtu.

| Výstup U0 | 1 mA | 5 mA | 10 mA | 20 mA | 50 mA | 100 mA | 200 mA | 300 mA |
|---|---|---|---|---|---|---|---|---|
| 12 V na vstupu | 6 % | 25 % | 36 % | 52 % | 74 % | 82 % | 89 % | 89 % |
| 24 V na vstupu | 3 % | 14 % | 25 % | 40 % | 64 % | 75 % | 83 % | 86 % |

Hodnoty z grafů jsou typické při laboratorních podmínkách. Vlastní ztráty D3 jsou obsaženy v rozpočtu z 3,3 V. Napětí MCU 3,10 V je pracovní předpoklad, při změně proudu a teploty se mění. Nepřičítat podruhé IQ již zahrnuté v účinnosti.

# Použité katalogové listy

Podklady níže jsem otevřel a kontroloval přímo proti schématu. U obecných označení je výrobce referenční. Při výběru konkrétního dílu znovu ověřit limity, pinout, pouzdro a revizi. Dokumentaci výrobců ponechávám na původních odkazech.

## Zdroje, dohled a měniče

- [Saft LS 14250](https://www.pilaweb.com/wp-content/uploads/2020/10/LS14250_EN_31072_2_1020.pdf) • list Saft u distributora, 10/2020, strana 1 včetně poznámek 1 a 2 k vybíjení.
- [TI TPSM365R6](https://www.ti.com/lit/ds/symlink/tpsm365r6.pdf) • V5, tabulky 4, 6.1 až 6.6, obr. 6-7 a 6-10, tabulky 7-1 a 7-4. [TPS2116](https://www.ti.com/lit/ds/symlink/tps2116.pdf) • VREF, IPR1, tabulka §7.3.1 a §7.6.1.
- [TI TPS63900](https://www.ti.com/lit/ds/symlink/tps63900.pdf) • §6.3, tabulky 7-1 až 7-3 a výběr kapacit. [TPS61040/41](https://www.ti.com/lit/ds/symlink/tps61040.pdf) • elektrické vlastnosti, §6.3.1–3, §7.2.2.2.
- [TI TLV809E](https://www.ti.com/lit/ds/symlink/tlv803e.pdf) • kód A29 a časování. [SN74LVC1G08](https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf) • meze vstupů a Ioff. [TPS3430](https://www.ti.com/lit/ds/symlink/tps3430.pdf) • tabulka časování §6.6.

## MCU a izolované kanály

- [ST STM32G0B1](https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf) • DS13560, tabulka 28 a charakteristiky GPIO. [ST LIS3DH](https://www.st.com/resource/en/datasheet/lis3dh.pdf) • napájení a rozhraní. [HNB09A05](https://datasheet.lcsc.com/datasheet/pdf/a36d1a979b28d593dd69ebdb99139ab7.pdf) • provozní proud aktivního bzučáku, údaj 4.
- [Infineon BSS126](https://www.infineon.com/assets/row/public/documents/24/49/infineon-bss126-datasheet-en.pdf) • VGS a obr. 7. [Vishay VOS618A](https://www.vishay.com/docs/83465/vos618a.pdf) • CTR, VCEsat a ICEO. [ST BAT46W](https://www.st.com/resource/en/datasheet/bat46.pdf) • VF a VRRM.

## Spínání a ochrany

- [AOS AOSS21115C](https://www.aosmd.com/sites/default/files/res/data_sheets/AOSS21115C.pdf) • VGS(th) a RDS(on). [Diodes BAV70](https://www.diodes.com/assets/Datasheets/BAV70.pdf) • dvojitá dioda. [ST STPS3H100](https://www.st.com/resource/en/datasheet/stps3h100.pdf) a [onsemi MBR120VLSF](https://www.onsemi.com/pdf/datasheet/mbr120vlsft1-d.pdf) • křivky VF.
- [Toshiba TPCA8123](https://toshiba.semicon-storage.com/info/docget.jsp?did=14330&prodName=TPCA8123) • japonský list, Vth, VGS a odpor kanálu. [onsemi BSS138](https://www.onsemi.com/pdf/datasheet/bss138lt1-d.pdf) • ID a IDM.
- [ST SMBJ](https://www.st.com/resource/en/datasheet/smbj5.0a.pdf) • řádky 26, 33 a 48 V. [onsemi MBR0530](https://www.onsemi.com/pdf/datasheet/mbr0530t1-d.pdf) • VRRM. [Diodes 1N4148W](https://www.diodes.com/assets/Datasheets/ds30086.pdf) • IFM a IFSM.

**Co zůstává otevřené** • Konkrétní impulzní křivky odporů R44, R47, R56, průběh indukčnosti a přítahu cívky, kondenzátory po předpětí, podmínky přepětí, teplota, délka kabelu a firmware. Blokování restartu E-stopu zůstává k rozhodnutí. Pouzdra SW1 a SW2 přijdou na řadu s PCB.
