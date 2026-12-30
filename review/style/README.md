# Grafická revize schématu

[Otevřít projekt](../../navrh/test_project_breakout_device.kicad_pro) · [Aktuální schéma](../hv/schema.pdf) · [24 porovnání před a po](pred-po.pdf) · [Samostatné snímky](PNG) · [ERC](../hv/erc.json)

## Kontrola ručních úprav

Porovnání výchozího [netlistu e1595ee](e1595ee.xml) s [ruční úpravou 8f8d7dc](8f8d7dc.xml) nenašlo žádný přerušený spoj ani nové propojení mezi sítěmi. Změnilo se označení Q0 na Q20 a R0 na R81. U R81, R48 a R79 jsou zaměněné konce rezistoru. Tím se funkce těchto nepolarizovaných součástek nemění. Zůstalo i nové číslování z ruční úpravy.

[Finální netlist](../hv/netlist.xml) se s 8f8d7dc shoduje na všech 646 vývodech, 144 sítích, 231 hodnotách a pouzdrech součástek. [Skript](../hv/verify.py) navíc testuje 64 stavů řízení HV a 48 kombinací spínačů a servisního portu. Testy lze zopakovat příkazem `python3 review/hv/verify.py`. Jde o kontrolu spojů a ideální logiky. [Otevřené otázky elektrického návrhu](../hv/README.md) zůstávají v platnosti.

| ERC v KiCadu 10.0.9 | Ruční úprava | Po sjednocení |
|---|---:|---:|
| Chyby | 0 | 0 |
| Vývody a vodiče mimo rastr | 571 | 0 |
| Rozdíly proti knihovním symbolům | 392 | 383 |
| Kombinace elektrických typů vývodů | 64 | 56 |
| Varování celkem | 1 027 | 439 |

Pravidla ERC zůstala stejná. Vývody a vodiče jsou na rastru 1,27 mm. SW1 a SW2 nadále nemají přiřazená pouzdra. U L0 jsou podle výchozího návrhu piny 3 a 4 oba na GND. Před návrhem DPS je nutné ověřit zapojení druhého vinutí podle skutečné tlumivky. Tato grafická revize ho záměrně nemění.

## Grafika a cívky

- Označení a hodnoty používají běžné písmo KiCadu o velikosti 1,27 mm. Svislé pasivy mají menší řádkování a shodnou stranu popisků ve skupině, kde to dovolují vodiče. Na přehledu ani v podlistech není zapnuté tučné písmo.
- TP1 až TP3 přebírají orientaci a popisky TP0. Hlavní schéma a HV zůstávají na A3, ostatní strany na A4.
- L1 až L7 používají Device:L. Každé vinutí má čtyři stejné obloučky nahoru. L3, L4, L5 a L7 jsou stále feritové perly Murata BLM21PG221SN1D. Ponechána je hodnota, odkaz na výrobek i pouzdro. Nový symbol má pasivní piny místo neurčeného typu. To vysvětluje úbytek osmi varování typů vývodů.
- Dvojitá tlumivka L0 používá projektový symbol [Project:CMC_Up](../../libs/Project.kicad_sym), odvozený z KiCad Device:Filter_EMI_CommonMode. Obě vinutí mají shodnou geometrii jako Device:L. Tečky zůstaly u pinů 1 a 3. Soukromá knihovna zůstala beze změny.

## Proč jsou ve schématu VDD a PWR_FLAG

Symbol napájení s hodnotou VDD má v tomto projektu globální rozsah. Hierarchický port s názvem VDD sám o sobě globální síť nevytváří. Porty umožňují ukázat spojení přes přehled. Proto je na něm z muxu vedený skutečný vodič k regulátorům i do HV, se společnou značkou VDD. Opakované značky přímo u portů na listech muxu a regulátorů jsou pryč. Odstranění portů by vyžadovalo návrat globálních značek na příslušné vodiče v podlistech.

PWR_FLAG říká ERC, že síť má zdroj. Samotný napájecí symbol mívá typ Power input. Konektory, pasivní prvky a vývody importovaných součástek často nemají typ Power output. Po odstranění všech devíti příznaků v pracovní kopii ERC ohlásilo devět nenapájených sítí. Jde o 5V_RAW, VBAT, VDD, +3V3, +3V3_MCU, +5V, GND, +24V0 a FET_VDD. Příznaky jsou proto nyní malé kosočtverce přímo u zapojení. Skrytý je pouze text PWR_FLAG. Příznak nepotvrzuje skutečnou hodnotu ani dostupnost napětí.

## Potřebuje zařízení externí EEPROM U10?

**Aktualizace po druhém kole** • U10 je nyní [DNP](../round2/U10-porovnani.png). C41 a R74 zůstávají osazené. Následující odstavec zachycuje rozhodování při původní grafické revizi.

STM32G0B1CBT6 má 128 KiB programové Flash a nemá samostatnou datovou EEPROM. Pro několik nastavení zapisovaných občas lze použít emulaci EEPROM ve Flash. Firmware musí vyhradit prostor, rozkládat opotřebení a zvládnout přerušení zápisu při podpětí. Je třeba ověřit volnou kapacitu, dobu mazání a počet zápisů za životnost.

25AA640A poskytuje 64 kbit, tedy 8 KiB samostatné sériové EEPROM. Pro průběžné záznamy nebo časté změny je rozumné zachovat možnost osazení, dokud nebude známý objem a četnost zápisů. U10, C41 a R74 zůstaly zapojené. Pokud firmware využije pouze interní Flash, lze připravit variantu bez osazení U10 a C41 a vyhodnotit i R74 na EEP_CS. Sběrnice SPI zůstává potřebná pro akcelerometr.

K ověření před změnou kusovníku slouží [STM32G0B1CB](https://www.st.com/en/microcontrollers-microprocessors/stm32g0b1cb.html), [ST X-CUBE-EEPROM](https://www.st.com/en/embedded-software/x-cube-eeprom.html) a [Microchip 25AA640A](https://www.microchip.com/en-us/product/25aa640a). Přímé stažení datasheetu ST bylo v prostředí blokováno odpovědí HTTP 403.
