# Revize 04 · Externí napájení a izolované vstupy

[KiCad 10](../../navrh/test_project_breakout_device.kicad_pro) · [Pět měněných listů](vstupy.pdf) · [Celé schéma](schema.pdf) · [Devět srovnání před a po](pred-po.pdf)

**Pro první prototyp doporučuji osadit D0 a vynechat R97.** Prioritou je spolehlivý start z 5 V včetně poklesu na 4,75 V. Druhá varianta s R97 dovolí ověřit 4 V za cenu ztráty ochrany proti přepólování. Rozsahy v tabulce jsou návrhové cíle pro DC na svorkách. Schéma a výpočty zatím neprošly měřením na desce.

| Vstup | Návrhový rozsah | Podmínka |
|---|---|---|
| J0 s D0 | 5–60 V | 4,75 V prověřit v zátěži, 4,5 V zatím jen experimentálně |
| J0 s R97 místo D0 | 4–60 V | Polaritu musí zajistit zdroj a kabeláž. Změřit rozběh při 4 V. Ani tento rozsah nepokrývá celé vybíjení jednoho Li-ion článku. |
| J2, J3, J4 | 3,3–60 V | Správná polarita, zdroj udrží napětí při odběru několika mA. Ověřit dolní mez i teplotu při 60 V. |

Na všech konektorech platí pin 1 kladný a pin 2 návrat. Každý IN má vlastní izolovaný návrat. **60 V je horní mez včetně tolerance zdroje a zvlnění**, tedy např. 48 V +25 %. Pro jmenovitých 60 V s kladnou tolerancí by se ochrana musela přehodnotit.

## Napájení J0

Původní 65V modul neměl prostor pro sevření 60V TVS. Nový [LT8630IFE](https://www.analog.com/media/en/technical-documentation/data-sheets/lt8630.pdf) snese na VIN a EN nejvýše 100 V. Zůstává F0, ochrana proti přepólování D0 i přepěťová ochrana D1. R89, R93 a R94 tlumí zákmit po připojení kabelu. R97 je osazovací alternativa paralelně k D0. **Osadit jen jednu cestu.** Při osazení R97 musí jít o pulzně dimenzovanou propojku 2512. Nepřipojovat opačnou polaritu.

U0 má referenci 0,808 V. R91 a R92 dávají 0,808 × (1 + 1000/324) = **3,302 V** před chybou reference, rezistorů a proudu FB. C66 vychází na přibližně 18 ms měkkého startu. PGOOD dál řídí přednost J0 přes R2 a R3 na PR1. Při návrhu PCB připojit zemní plošku 21, nechat volný pin 7, vést FB mimo SW a zkrátit smyčku vstupní keramiky. L8 je [SRP1050WA-220M](https://www.bourns.com/docs/product-datasheets/srp1050wa.pdf), 22 µH. Při −20 % vychází 17,6 µH proti požadovaným 15 µH. Ověřit i pokles s proudem a teplotou. C0–C2 mají mít dohromady alespoň 2,2 µF efektivně při 60 V, C3 alespoň 2,2 µF a C4/C5/C61 alespoň 47 µF při pracovním napětí.

### Kolik napětí zbude za ochranou

Při odběru **150 mA na EXT_3V3** vychází následující napětí přímo na VIN měniče. V každém scénáři platí U = UJ0 − UD0 − R × (3,3 V × Iout)/(η × U). Výpočet předpokládá ustálenou regulaci. Pokud vyjde méně než požadovaný výstup, předpoklad už neplatí.

| J0 | A · s D0 | B · větší ztráty s D0 | C · R97 místo D0 |
|---:|---:|---:|---:|
| 4,00 V | 3,109 V | 2,738 V | 3,667 V |
| 4,50 V | 3,660 V | 3,315 V | 4,210 V |
| 4,75 V | 3,930 V | 3,593 V | 4,477 V |
| 5,00 V | 4,197 V | 3,867 V | 4,742 V |

- A počítá s D0 0,55 V, F0 147 mΩ, předřadným odporem 1,567 Ω a účinností 80 %.
- B používá 0,82 V, 250 mΩ, +1 % na odporech a 75 %. Pro [STPS2150A](https://www.st.com/resource/en/datasheet/stps2150.pdf) je 0,82 V mez při 2 A a 25 °C. Jde o zátěžový scénář, nikoli garantovaný mezní úbytek v chladu. C vychází z B s odporem propojky 20 mΩ.
- Při 5 V v B vychází odběr z J0 asi 171 mA. Při 4,75 V zbývá nad pomocným kritériem 3,55 V jen 43 mV. Kritérium zahrnuje zvolenou rezervu 250 mV na úbytky měniče. Výrobce uvádí UVLO nejvýše 3,05 V a pro referenční zapojení 3,3 V při plných 600 mA na str. 18 rozsah od **4,3 V přímo na U0**. Samotné překročení UVLO nedokazuje regulaci. Na dolním konci nepředpokládat 600 mA. [Další zátěže 10–200 mA](supply.csv)

### Zapnutí a odběr za provozu

Na [TPS63900](https://www.ti.com/lit/ds/symlink/tps63900.pdf) nastavují R95 1,15 kΩ a R96 511 Ω přes CFG2 typický průměrný vstupní limit U2 na 50 mA a U3 na 100 mA. SEL je nízko, takže napětí dál volí CFG3 podle tabulky 7-3. **Omezení platí i po rozběhu** a pro oba zdroje. Při VDD 3,3 V a odhadu účinnosti 85 % zbývá na výstupech asi 42,5 mA pro 3,3 V a 56 mA pro 5 V. Ověřit rozběh MCU a kombinaci tří LED a bzučáku, odhadem 39 mA na 5 V. Při překročení rozpočtu může výstup poklesnout.

Limity tlumí současné nabíjení kapacit za U2 a U3. Neomezují celkový odběr z J0, krátké špičky ani samostatnou HV větev. Jen nabití C8/C9/C19/C45 na 3,3 V za předpokládaných 1,3 ms by odpovídalo průměru asi 93 mA. Časový souběh s rozběhem U2/U3 je nutné změřit. Další zátěže včetně HV povolit až po ustálení napájení.

### Připojení za chodu a přepětí

- [F0 SF-2410FP075W-2](https://www.bourns.com/docs/product-datasheets/sf-2410fp-w.pdf) má 0,75 A a vypínací schopnost 50 A při 125 V DC. Ověřit dostupný zkratový proud zdroje. D0 je 150V dioda. Při přepólování po nabití může být na D0 téměř dvojnásobek napájecího napětí.
- Tři [CRS2512](https://www.bourns.com/docs/product-datasheets/crs.pdf) po 4,7 Ω paralelně dávají 1,57 Ω. Ideální skok 60 V při −1 % R a +20 % C z 9,5 µF dává na začátku 38,7 A a asi 774 W na odpor s rychlým exponenciálním poklesem. Energie přibližně 6,84 mJ na odpor. Pro RC vychází I²t asi 0,013 A²s proti typickým 0,232 A²s pojistky. Ověřit pulzní křivky, četnost zapnutí, toleranci a oteplení. Výpočet nezahrnuje proud při zásahu TVS.
- [SMCJ60A](https://www.bourns.com/docs/product-datasheets/smcj.pdf) začíná prorážet při 66,7–73,7 V při 1 mA. Při 15,5 A a 10/1000 µs může sevřít až na 96,8 V. Proti 100 V zbývá jen 3,2 V. Při 77,5 A a 8/20 µs výrobce uvádí 125,8 V, což limit překračuje. **Silné rázy nejsou pokryté.** Na dlouhé vedení s definovanými průmyslovými rázy může být nutný další omezovač před J0.
- [Model přívodu bez zásahu TVS](cable.csv) dává při 60 V a 2,2 µF první vrchol asi 77,6 V pro 10 µH a 101,7 V pro 100 µH. Skutečný vrchol závisí na zdroji, vedení, TVS a rozložení PCB. D1 umístit těsně k chráněnému uzlu.

## Izolované vstupy IN1 až IN3

Počet součástek na kanál se nezměnil. Q2–Q4 omezují **proud** LED. Při růstu napětí zůstává většina rozdílu na tranzistoru, takže roste jeho ztrátový výkon. Vstupy zůstávají aktivní v logické nule na straně MCU.

- [BSP149](https://www.infineon.com/assets/row/public/documents/24/49/infineon-bsp149-datasheet-en.pdf) je 200V MOSFET s vodivým kanálem při nulovém předpětí. SOT-223 má gate 1, drain 2 včetně chladicí plochy a source 3. Měď pro chlazení patří výhradně ke konkrétnímu izolovanému vstupu. R25/R29/R33 jsou 510 Ω a R26/R30/R34 po 10 kΩ odvádějí svod mimo LED.
- Osadit **[TLP293 ve třídě GB](https://toshiba.semicon-storage.com/info/docget.jsp?did=14419&prodName=TLP293)**. Pro IF = 1 mA, IC = 0,2 mA a 25 °C výrobce uvádí VCEsat nejvýše 0,3 V. Pull-up 100 kΩ z 3,3 V vyžaduje v ustáleném stavu nejvýše asi 33 µA bez dalších svodů. Ověřit i rychlost přechodu přes RC a úroveň HIGH při neaktivním vstupu.
- Při 3,3 V s úbytkem 0,45 V na [BAT46W](https://www.st.com/resource/en/datasheet/bat46.pdf) a 1,4 V na LED potřebuje 1 mA do LED spolu s proudem do 9,9 kΩ úbytek 0,588 V na 515,1 Ω. Na Q zbývá **0,862 V**. Při 3,0 V zbývá 0,562 V. Prahové napětí tranzistoru se měří při jiném pracovním bodu. Samotný tento rozpočet nedokazuje proud 1 mA v celém rozsahu teplot.
- [Orientační výpočet](inputs.csv) používá jednoduchý kvadratický model nastavený podle IDSS a tří hodnot prahu. Při 3,3 V odhaduje 1,82–3,46 mA ze zdroje, z toho 1,68–3,35 mA LED. Při 60 V vychází 1,82–3,68 mA na kanál, 104–209 mW na tranzistor a nárůst až 24 °C při 115 K/W. Pro samostatný zátěžový scénář s |VGS| = 3 V vychází 5,94 mA a při započtení celých 60 V přibližně 357 mW a 41 °C navíc. Tyto scénáře nejsou garantované výrobní meze. Ověřit stejnosměrnou pracovní oblast a ohřev všech kanálů současně.
- [SMBJ60CA](https://www.bourns.com/docs/product-datasheets/smbj.pdf) na D5/D7/D9 je obousměrná. Při 6,2 A a 10/1000 µs činí maximální sevření 96,8 V, při 31 A a 8/20 µs až 125,8 V. Záporný ráz pak může překročit 100 V závěrného napětí D4/D6/D8. Vstup je určen pro DC správné polarity. Izolační vzdálenosti musí zajistit PCB a konektory.

## Co ověřit na prototypu

1. Začít s omezením proudu, odpojeným solenoidem, zakázaným HV a pouze J0. S D0 vyzkoušet rychlé i pomalé zapnutí nejdřív na 5 V. Sledovat VIN U0, EXT_3V3, PGOOD/PR1, VDD, 3,3 V, 5 V a reset MCU. Opakovat s vybitými kapacitami, při 4,75 V, při poklesu 5 → 4,75 → 5 V a pak zkusit 4,5 V. Vyžadovat start bez cyklování, stabilní napětí podle specifikací zátěží a žádný reset.
2. Zopakovat s LED, bzučákem a po ustálení i s nabíjením zásobníku. Kontrolovat UVLO, proud a případné opakované přepínání zdroje. Samostatně vyzkoušet propojku R97 bez D0 od 4 V na polarizovaném přívodu. Ověřit krajní provozní teploty a více kusů.
3. Postupovat přes 12, 24 a 48 V k 60 V. Nejdříve použít řízený náběh. Před zkouškou připojení pod napětím posoudit zdroj a kabel. Měřit špičky u U0 vhodnou sondou s krátkou smyčkou, s rezervou pod limity U0 a C0–C2. Prověřit zahřívání i opakované zapínání. Při nedostatečné rezervě snížit povolené maximum nebo doplnit ochranu.
4. Na každém IN vyzkoušet odpojeno, 0 V, 3,0 V, 3,135 V, 3,3 V, 5 V, 24 V, 48 V a 60 V. Měřit napětí přímo na konektoru při zatížení i na pinu MCU. Pro IN1 platí IF = U(R25)/R25 − U(LED)/R26. Cíl je alespoň 1 mA při 3,3 V a současně spolehlivá logická nula. Ověřit rozepnutí, svody, skutečné VOH budicího zařízení a mezní teploty. Nepropojit země izolovaných kanálů měřicí technikou. Při 60 V nechat zahřát všechny kanály současně a zkontrolovat teploty.
5. Před PCB zkontrolovat izolační vzdálenosti, parametry konektorů, efektivní kapacity, pulzní zatížitelnost a nové plošky podle výrobních výkresů. Udržet odstup SW od FB. Před změnou osazení vždy odpojit zdroje a změřit vybití zásobníku.

## Kontrola projektu

[ERC](erc.json) v KiCadu 10.0.9 hlásí **0 chyb a 455 varování**. Z toho 418 rozdílů knihovních symbolů, 36 případů neurčených typů pinů a konflikt třístavového výstupu s výstupem U10/U12. U10 zůstává DNP, stejně jako R97 ve výchozí variantě. Varování nebyla v rámci revize potlačena. ERC neověřuje analogové mezní stavy.

[Kontrolní skript](verify.py) porovnává [netlist](netlist.xml) s revizí 03. U 212 zachovaných součástek zůstaly vzájemné vazby beze změny. Skript navíc ověřuje zapojení měniče, konfiguraci limitů, vstupní kanály, trojici nových pouzder, [64 stavů logiky](logic.csv) a 48 kombinací spínačů a servisního konektoru. Pro opakování spustit v této složce `python3 verify.py` a `python3 model.py`. [Model](model.py) pracuje s uloženým netlistem. Po změně schématu znovu exportovat XML.

| Změna | Před · 6f6c304 | Po · revize 04 |
|---|---|---|
| J0 celý list napájecí cesty | [Před](PNG/01-j0-pred.png) | [Po](PNG/01-j0-po.png) |
| Ochrany a R97 | [Před](PNG/02-ochrana-pred.png) | [Po](PNG/02-ochrana-po.png) |
| Měnič U0 a zpětná vazba | [Před](PNG/03-u0-pred.png) | [Po](PNG/03-u0-po.png) |
| Regulátory U2 a U3 | [Před](PNG/04-reg-pred.png) | [Po](PNG/04-reg-po.png) |
| Nastavení U2 | [Před](PNG/05-u2-pred.png) | [Po](PNG/05-u2-po.png) |
| Nastavení U3 | [Před](PNG/06-u3-pred.png) | [Po](PNG/06-u3-po.png) |
| IN1 na J2 | [Před](PNG/07-in1-pred.png) | [Po](PNG/07-in1-po.png) |
| IN2 na J3 | [Před](PNG/08-in2-pred.png) | [Po](PNG/08-in2-po.png) |
| IN3 na J4 | [Před](PNG/09-in3-pred.png) | [Po](PNG/09-in3-po.png) |
