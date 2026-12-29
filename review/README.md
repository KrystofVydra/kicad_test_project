# Elektrická revize • Breakout device

**Verdikt • Před výrobou je nutná další revize.** Prošel jsem všech 16 listů včetně tří instancí vstupu. Výchozí zapojení má chybně zapojené povolení nabíjení. Výkon solenoidu, funkci nouzového zastavení a dovolená napětí nelze potvrdit jen z ERC. PCB je prázdná. Nejsou ověřeny izolační vzdálenosti, teploty, EMC, firmware ani chování při poruše.

## Jak číst podklady

V hlavním projektu je provedený grafický úklid. Elektrická varianta je samostatný návrh v [patchi](elektricke-zmeny.patch). [Snímky před a po](pred-po.pdf) na stranách 1–10 ukazují elektrický návrh a poznámky k J8. Strany 11–26 porovnávají původní a uklizené listy. Jde o výřezy z PDF přímo z KiCadu při stejném měřítku. Níže uvedené otevřené body nemají fiktivní stav „po“.

Základ je commit a4ebaa2 a KiCad 10.0.9. Soukromá knihovna 5f339fe zůstala beze změn. Projektové tabulky hledají vedle adresáře projektu složku kicad_library. Projektový soubor libs/Project.kicad_sym obsahuje zachovaný symbol J6 z původního schématu a návrh U4. Před použitím ověřit objednací kód a pinout U4.

- Původní stav po připojení knihoven • 210 součástek, 139 sítí, 3 chyby, 1 422 varování. Před připojením knihoven bylo 1 461 varování.
- Úklid • 3 chyby, 415 varování. Všech 589 vývodů zachovalo síť, hodnoty a pouzdra součástek zůstaly stejné. Zmizelo 1 006 hlášení mimo rastr a chybějící definice J6. Rastr je 1,27 mm.
- Návrh • 217 součástek, 139 sítí, 603 vývodů, 0 chyb, 425 varování. Ze starých vývodů změnily jméno sítě U5.2, U5.4, Q7.1, R46.2 a Q9.3. U Q7 se původní síť rozdělila vložením R76. Přibylo šest rezistorů a jedna dioda.
- Zůstává 361 rozdílů knihovních symbolů a 64 hlášení typů pinů. Z toho 63 souvisí s neurčeným typem pinu, jedno se sdíleným MISO. U použitých soukromých symbolů souhlasí čísla, názvy a elektrické typy pinů s knihovnou. Rozdíly v definicích jsem hromadně nepřepisoval.
- Čísla elektrických plošek všech přiřazených pouzder odpovídají vývodům v netlistu. SW1 a SW2 nemají pouzdro, přesto jsou určené k osazení. Je nutné potvrdit mechanickou variantu D2HW, páčku, orientaci a COM/NC/NO. Pouhá shoda čísel neověřuje fyzický pinout.
- ERC používá původní pravidla. Projekt ignoruje filtr pouzder, čtyřcestné uzly, modely simulace a jednorázové globální návěští. Žádné nové výjimky nebyly přidány.

## Servisní port a nouzové zastavení • listy 12 a 14

**J5 je solenoid.** J2–J4 jsou izolované vstupy. Dvě mezery v cestě k J5 jsou záměrné. Signály zůstávají na PCB oddělené. Následující rozpis používá čísla pinů J8 na desce. Před zhotovením protikusu ověřit zrcadlení a označení pinu 1.

- PRÁZDNÝ • Obě výkonové cesty jsou přerušené. J5.1 má přes R57 vazbu na napájení MCU. Prázdný port nezaručuje vybití C48–C52.
- PROVOZ • V samostatném klíčovaném protikusu spojit pouze 7–8 a 9–10. První pár přivádí FET_VDD_SW na HV_LINK, druhý vede PULSE_OUT na LOAD_P. Piny 11 a 12 nejsou propojky. Jejich propojení by obešlo SW2 i R56.
- TEST • V jiném protikusu spojit 7–8. Piny 9 a 10 musí zůstat od sebe oddělené. Zátěž přípravku patří mezi 9 a 1. Spoj 10–1 uzemní J5.1, J5.2 už je na GND. Použít oddělené větve návratu proudu do společného uzlu a ověřit zatížitelnost pinu 1. J5 je odpojen od výkonového impulzu, nikoliv galvanicky od desky.
- Použít vzájemně nezaměnitelné funkce protikusů, mechanické klíčování proti otočení a posunu a štítek režimu. Před vložením i vyjmutím odpojit zdroje, změřit vybití zásobníku a ověřit propojky ohmmetrem. Nezkratovat napájení ani nepřepojovat pod proudem. J8.4 vede přímo na nenabíjecí článek a J8.16 může aktivovat jeho vybití. J8.6 je před SW1. Tyto piny chránit proti nechtěnému přivedení napětí.
- Test přes J8 má omezení. R57, R58, R59, C54 a Q14 jsou na straně J5, takže uzemnění pinu 10 vynutí nízké CONT_SENSE. Pro test kontinuity je nutný samostatný stav s odpojeným solenoidem, rozpojenými 7–8 i 9–10 a známou zátěží místo zkratu 10–1. J8.13–15 jsou přímo na GPIO za optočleny. Sledují logiku, neověří vstupní ochranu ani izolaci. Pro úplný test budit i J2–J4 a použít J6 nebo J7 pro komunikaci s firmwarem.

## Co udělají SW1 a SW2

Podle symbolů je 1 společný kontakt, 2 rozpínací a 3 spínací. Při uvolnění obou tlačítek je průchod možný jen se správným protikusem a sepnutými tranzistory. Stisk SW1 odpojí zásobník od FET_VDD_SW a stáhne tuto větev na zem. Stisk SW2 odpojí OUT_SW a uzemní OUTPUT_PRE před R56. Oba zásahy přeruší zamýšlený přívod výkonu. Ověřit fyzické kontakty a přepnutí bez překrytí, jinak hrozí zkrat zdroje.

**Toto nelze prohlásit za bezpečnostní E-stop.** Zapojení samo nezaručuje bezpečnost při svaření kontaktu, poruše MCU, chybě přípravku nebo obnovení povelu po uvolnění. SW2 nemá samostatnou diagnostiku stavu kontaktu. Vypnutí cívky není okamžité kvůli indukčnosti a D16. Zůstává energie v zásobníku. Kontakty nemají samy zajišťovat zákaz opětovného startu.

Před použitím jako bezpečnostní funkce je nutné posoudit riziko, zvolit odpovídající nuceně rozpínané kontakty a monitorované bezpečnostní odpojení, blokovat dobíjení a výstup a vyžadovat ruční reset a nový povel. Ověřit povolené DC induktivní zatížení kontaktů a skutečnou dobu mechanického zastavení. Dva běžné mikrospínače samy nedokládají požadovanou úroveň bezpečnosti.

## Solenoid a zásobník • list 12

**Výpočtový příklad pro 24 V, nikoli garantované parametry.** Součet 5 × 82 µF dává 410 µF a energii 0,118 J. Zpětná vazba U13 s 1,8 MΩ a 97,6 kΩ vychází při referenci 1,233 V přibližně na 23,97 V. Prověřit toleranci reference, zvlnění, proud a saturaci L6, rezervu D10 při napětí 30 V a napěťovou třídu C48–C52.

- R56 má 22 Ω. S 5 Ω vychází odporová mez proudu 0,889 A a s 10 Ω 0,750 A. Na cívce by při této hodnotě bylo jen 4,44 až 7,50 V. Proud indukčností při startu z klidu začíná od nuly. Z těchto čísel nelze vyvodit, že kotva přitáhne.
- Pro čistě odporový model bez dobíjení je časová konstanta 11,1 až 13,1 ms. Na R56 vychází počáteční výkon 17,4 až 12,4 W a energie přibližně 96 až 81 mJ. Ověřit impulzní křivku výrobce a opakovací frekvenci. Zkrat na výstupu znamená až 1,09 A a 26,2 W na R56 při 24 V. Výkonové číslo 2 W samo nestačí.
- Při plném rozdílu 24 V na 47 Ω vychází 0,51 A a 12,3 W. To je mez pro R44 při tvrdém zdroji a pro R47 na počátku vybíjení. U R47 odpovídá ideální časová konstanta 19,3 ms. Vybíjení přes Q8 závisí na VGS. R45 samotný má s bankou časovou konstantu asi 32 minut. Nepředpokládat bezpečné vybití podle času.
- D16 1N4148W je malá signální dioda. Po rozepnutí může krátce nést celý proud cívky. Zkontrolovat opakovatelný proud, tepelnou energii, dobu odpadu a účinek D15. Zvolit ochranu podle změřeného proudu a energie ½LI², nikoliv pouze podle odporu. Záporný překmit na LOAD_P ovlivňuje i Q14.
- R57 připojuje 10 kΩ na napájení MCU. Při 24 V může zpět do větve MCU téct asi 2,1 mA. D3 návratu do samotné větve MCU nebrání. Bez zátěže na napájení může napětí narůstat. Prověřit i při vypnutém MCU. Q14 nesmí sepnout proti aktivnímu výstupu. Jeho sepnutí zkratuje LOAD_P.
- Přes R57 a připojený solenoid teče při 3,3 V přibližně 0,33 mA. Na CONT_SENSE vychází přes dělič 1 MΩ / 100 kΩ jen 0,15 až 0,30 mV, pod jedním krokem 12bitového ADC při 3,3 V. Bez cívky asi 0,30 V. Rozlišit otevřeno od připojeno může být možné, zkrat od 5–10 Ω tímto spolehlivě nerozlišíme. Časová konstanta je asi 9 ms.
- Neznámá indukčnost a zdvih neumožňují slíbit univerzálnost. Pro výběr cívky změřit odpor za studena i za tepla, indukčnost v obou polohách, minimální přítahový proud, dobu přítahu, odpadu a dovolenou četnost. Ověřit i nejnižší napětí zásobníku a minimální kapacitu. Nesnižovat R56 naslepo.

## Napájení • listy 1–3 a 13

**J0 • Označení 3–60 V není platný funkční rozsah.** U0 je snižující měnič. Ze 3 V po úbytku D0 nevytvoří 5 V. SMBJ48A má pracovní napětí 48 V a při 60 V už může vést. Její maximální svorkové napětí při impulzu může být vyšší než odolnost U0. Záměna pouze za vyšší TVS neřeší přepětí na měniči.

- Pro současnou topologii bych jako první kvalifikační cíl zvolil 9–36 V DC, včetně ověření startu při plné zátěži. Není to schválený rozsah. Pro širší rozsah včetně 3 V je potřeba zvýšení i snížení napětí a pro 60 V vstup s rezervou pro špičky. Ověřit konkrétní U0, režim MODE/SYNC/RT, vývody BOOT a SW, vstupní toleranci EN a DC bias C0–C2.
- F0 používá symbol 2920L150/60GR, hodnotu PTC 1,1 A a footprint 1812. Jednoznačně vybrat součástku podle proudů, teploty, napětí a rozměrů. L0 má oba konce druhého vinutí na GND. Z hlediska netlistu je vinutí zkratované. Zkontrolovat mapu vinutí podle fyzických padů a návratovou cestu před návrhem PCB.
- U1 má dělič PR1 s poměrem 0,294. Práh vstupu je 3,4násobek prahu PR1. Změřit přechody, zpětný proud do VBAT a režim při vypnutém SW0. R22 tahá SW_GND k napětí baterie, které může být nižší než 5V_RAW. Přes D2 se proto musí ověřit úplné zavření Q0 s přítomnou, vybitou i vyjmutou baterií.
- U2 a U3 mají SEL, CFG1 a CFG2 na GND. R4 je 16,2 kΩ a R5 je 36,5 kΩ na CFG3. Ověřit dekódování všech tří CFG pro SEL = 0 podle tabulky TPS63900, zvláště omezení proudu a skutečné výstupní napětí. Popisky +3V3 a +5V samy nic negarantují. Na +3V3_MCU je navíc úbytek D3. Prověřit náběh do nejméně 314 µF za diodou i lokální blokování obou VIN.
- J1 • Jeden primární článek Saft LS14250, 3,6 V, 1,2 Ah. Kapacita v Ah neurčuje povolený proud. Ověřit držák BS-10-B2AA010 mechanicky pro 1/2 AA, polaritu a zákaz nabíjení přes J8, servisní kabel i při připojeném J0. Zohlednit pasivaci a teplotu. Při účinnosti 80 % vyžaduje samotných 118 mJ při 3,6 V asi 41 mC. Za 1 s to je průměrně 41 mA, za 0,1 s asi 410 mA, bez R44, MCU a ostatních ztrát. Nutné změřit špičky i pokles VBAT. U13 nemá v tomto schématu nastavenou regulaci vstupního proudu podle článku.
- Při uzemnění SW_GND odebírá R22 asi 36 µA, dělič R6/R7 stále 1,8 µA. Při 3,3 V a osazeném solenoidu je samotný odběr R57 přibližně 330 µA z větve MCU. Při vypnutém zařízení zkontrolovat parazitní napájení přes VBAT_SENSE a SW_GND_SENSE. Vyhodnotit zvlášť spánek, aktivní režim a nabíjení.
- Q15 je tyristor. Po zapálení může dál vybíjet článek i bez signálu z MCU. R60 omezuje proud při 3,6 V teoreticky na 53 mA před odečtením úbytku tyristoru. Zkontrolovat proud a teplotu článku, přídržný proud, dovolené konečné napětí, poruchové spuštění přes J8.16 nebo J9 a zda je tato nevratná funkce skutečně nutná. Při běžném testu ji na primárním článku neaktivovat.

## Řízení a měření • listy 4–6, 10–12 a 15

- U4 a U5 • Původní výstup hradla byl spojen s PB14, vstup 2 byl osamocený a Q6 nedostával povel. Návrh vede PB14 přes CHARGE_EN na U5.2 a U5.4 přes CHARGE_EN_G na Q6.1. TLV810E má aktivní vysoký reset, což by při dobrém napájení blokovalo AND. Návrh počítá s aktivně nízkým resetem TLV809EA29. Ověřit přesný typ, DBZ, časové chování a toleranci vstupu U5 při VDD až 5 V i při vypnutém +3V3_MCU.
- R71 a R73 • Po 100 kΩ na zem pro výchozí zákaz nabíjení a boostu během resetu. Zkontrolovat stavy pinů při startu, brownoutu a watchdogu, včetně únikových proudů. Q7 původně dostával při sepnutém Q9 téměř −24 V mezi G a S. D12 chrání Q8, ne Q7. R76 s R46 snižuje statické napětí přibližně na polovinu. D21 je doplňková ochrana. Změřit dynamické VGS, svod a vypnutí Q8. Zenerova dioda při malém proudu nemá garantovanou přesnou hodnotu 12 V. Potvrdit polaritu, VDS, VGS a oblast bezpečného provozu všech TPCA8123.
- Děliče • VBAT_SENSE je při 3,6 V asi 1,80 V. VDD_SENSE je při 5 V asi 2,27 V. R12–R17 dávají při 24 V asi 2,82 V a při 26 V už 3,06 V. VREF+ je za D3. Ověřit toleranci ADC, rezervu při poklesu napájení a proud do ochranných diod po vypnutí MCU. Pro 100 nF je časová konstanta děličů VBAT, VDD a vysokonapěťových větví přibližně 50, 55 a 8,8 ms. Rychlou špičku nebo krátký impulz tím nelze věrně rekonstruovat.
- SW0 • Při běžném statickém ADC bez interního pull-downu tři aktivní polohy končí u stejného napětí. R72 22 kΩ na zem vytvoří s R21 a R18/R19/R20 přibližně 62,3 %, 52,4 % a 35,5 % VREF. Při 3,3 V jde o 2,06 V, 1,73 V a 1,17 V. Čtvrtá poloha spojuje kontakt B se zemí a může být spojena s vypnutím. Ověřit souběh pólů, mechanické pořadí, čas ustálení a prahy firmware. Pro měření doby nabíjení C27 by byl potřeba jiný postup.
- U9 až U12 • Dva odpory 100 kΩ na NRST jsou paralelně, výsledkem je 50 kΩ bez vnitřních odporů. Ověřit časování TPS3430 při otevřených CWD a CRST, chování během SWD, LSE podle zatěžovací kapacity krystalu a multiplexování PA9/PA10 a PA11/PA12. U10 má WP na nule. Ověřit zamýšlenou ochranu stavového registru.
- R74 a R75 • 47 kΩ na +3V3_MCU drží oba výběry SPI neaktivní při resetu. To nevylučuje kolizi při současném výběru. U10.2 a U12.7 sdílejí MISO. Ověřit vysokou impedanci nevybraného výstupu, režim LIS3DH při CS = 1 a chování při odlišném napájení. Varování ERC ponecháno.
- D17–D19 • Při 5 V a 1 kΩ vychází přibližně 2–3 mA podle propustného napětí. U BZ0 ověřit druh bzučáku, rozběhový proud, rezervu U3 a sepnutí BSS138 při reálném napětí GPIO. Zkontrolovat napěťové a proudové rezervy D20.

## Izolované vstupy • listy 7–9

J2, J3 a J4 používají stejné schéma. Optočleny budí PB6, PB7 a PB8 přes RC článek. Vstupy nejsou přímým napěťovým vstupem MCU. BAT46W v sérii znamená polarizovaný DC vstup. SMBJ33CA je obousměrná přepěťová ochrana s pracovním napětím 33 V. Nedělá ze vstupu univerzální AC ani trvalý 48V vstup.

- Jako první kvalifikační cíl zvolit 5–30 V DC včetně běžných 12 a 24 V. Udělat náběžný i sestupný test, samostatně charakterizovat 3,3 V. Bez minimálního CTR při reálném proudu LED a přes teplotu nelze potvrdit dolní mez. Ověřit ztrátu BSS126 při maximálním proudu, toleranci proudu danou VGS, vliv 47 kΩ paralelně k LED a reverzní i impulzní namáhání.
- Při 3,3 V je na 100 kΩ přibližně 33 µA. Ověřit klidové svody a úrovně GPIO. Vzestup přes 110 kΩ a 100 nF má časovou konstantu asi 11 ms, pokles přes 10 kΩ přibližně 1 ms při plně sepnutém optočlenu. Krátké pulzy se mohou ztratit. Sdílený list upravovat jen jednou a ověřit všechny tři instance.

## Ověření před prvním výkonovým testem

1. Bez napájení ověřit polohu klíče a číslování J8, oba protikusy, kontinuitu NC/NO, nezávislé rozpojení obou kontaktů a nepřítomnost zkratu mezi napájecími větvemi. Prověřit držák J1 a F0.
2. Bez primární baterie, s proudově omezeným laboratorním zdrojem a zakázaným výkonovým výstupem ověřit zdroje, UVLO, reset, skutečné logické úrovně, napětí ADC, návratový proud do bateriové větve a obě pořadí náběhu zdrojů.
3. Na samostatném přípravku s omezenou energií ověřit funkci ochran, vybíjení, VGS, stav při poruše a absenci samovolného restartu při uvolnění každého stop tlačítka. Teprve poté testovat výkon do dimenzované umělé zátěže. Změřit průběh proudu, přepětí a teplotu. Před manipulací pokaždé změřit zbytkové napětí.
4. Výrobní schválení vyžaduje datasheety přesných variant, výsledky měření, ověření firmware a bezpečnostní posouzení. Přístup k PDF od TI a LCSC v tomto prostředí vracel HTTP 403. Uvedené cílové rozsahy a náhradní součástky jsou návrhy k ověření. Číselné výsledky jsou výpočty z netlistu a uvedených předpokladů, ne laboratorní měření.
