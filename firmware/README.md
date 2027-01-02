# Řízení nabíjení pro revizi 06

Přenositelný modul C11. Repozitář neobsahuje cílovou aplikaci, linker skript ani HAL pro STM32G0B1CBT6. Před nasazením doplnit časování, GPIO, ADC, zápis Flash, obsluhu watchdogu a vazbu na povely aplikace. Tento modul žádný pulz na J5 negeneruje.

## Rozhraní desky

V revizi 08 mají signály na MCU/U9 prefix `MCU_`. [Převodní tabulka](../review/round8/signaly.csv) uvádí původní i nové názvy a čísla vývodů. Číslování pinů a kód modulu zůstávají stejné. Níže jsou názvy z revize 08, popis postupu dál používá původní zkratky.

| Pin | Směr MCU | Funkce |
|---|---|---|
| PA6 | výstup | MCU_CELL_AUTH = 1 pouze při povoleném provozu z článku (Volba zdroje/J1) |
| PD3 | výstup | MCU_HV_ARM. Náběžná hrana až po stabilizaci zdroje a zápisu PENDING pro článek (Volba zdroje/J1) |
| PD2 | vstup | MCU_UV_SENSE přes Logika HV/R112, logická 0 znamená podpětí |
| PC13 | vstup | MCU_ARM_LATCH, zpětná vazba ze západky Logika HV/U24 |
| PB1 | vstup | MCU_EXT_SENSE, 1 odpovídá VIN1 muxu. Ověřit i VDD na PA3 a stav přepínače Volič/SW0 |
| PA5 | ADC | MCU_ROT_ADC. OFF vyhodnotit rychle, povolení RUN až po odeznění zákmitů |
| PA0 | ADC | MCU_FET_VDD_SENSE. Servis/TP3 = 9,25 × napětí pinu. Kalibrovat proti VREFINT, kontrolovat rozsah a svody |
| PB13, PB9, PB14 | výstupy | MCU_DUMP_HOLD, MCU_BOOST_EN, MCU_CHARGE_EN |
| PB15, PC6, PC7 | výstupy | MCU_OUT_EN1, MCU_OUT_EN2 a MCU_DISCHARGE ponechat nízko během testu |

1. Před změnou GPIO na výstupy vynulovat datové registry. Nastavit BOR, PVD a nezávislý watchdog. Zavolat `hv_init` jednou při bootu. Funkci `drive` implementovat bez čekání. Při vypínání stáhnout nejdřív PD3 a oba OUT, potom ostatní povely včetně HOLD. Při ztrátě feedbacku okamžitě odebrat schválení pulzu i v aplikační vrstvě.
2. Vyžadovat nový příkaz ke startu. Po ustálení SW0, U1 a U4 určit zdroj. Samotné PB1 = 0 zahrnuje i vypnutý mux. Při pochybnosti použít INVALID. Běžnou zpožďovací dobu resetu U4 nepovažovat za závadu. Pokud po kvalifikovaném čekání na stabilním J1 zůstává PD2 nízko, zavolat `hv_start` se `startup_uv_timeout`. Při přechodu na J0 nechat dokončit DUMP a vyžádat nový start.
3. Konfigurace musí splnit 0 < empty_mv < min10_mv < full_mv < ceiling_mv. Určit prahy měřením na skutečné zátěži včetně tolerancí ADC a všech mezí součástek. Hodnoty z testu se nesmějí použít jako výrobní nastavení. `settle_ms` pokrývá ustálení zdroje, západky a HOLD, `boost_ms` přednabití TP2 před Q5. Ověřit na osciloskopu. `dump_timeout_ms` musí zahrnout toleranci C, Q8 a filtr měření.
4. Volat `hv_step` periodicky. Zvolit krátké `max_step_ms` podle rozlišení časovače, jitteru a rychlosti ADC. Čas se počítá od povelu CHARGE_EN. V 10 000 ms použít první platný vzorek časovaný od tohoto okamžiku v toleranci nejvýše jednoho kroku. Čas vzorku musí odpovídat skutečné akvizici. Při zastaralém údaji nebo překročení času zrušit povolení. Přerušení PD2 a PC13 zachytit i mezi kroky. U24 vynuluje povolení hardwarově.
5. READY znamená splnění testu a povoluje samostatné rozhodnutí aplikace. U13 dále analogově reguluje, `full` oznamuje dosažení prahu. Před případným pulzem musí nadřazený řadič bezpečně převzít výstupy, odstavit nabíjení, dodržet změřenou prodlevu a ověřit bezpečnostní podmínky. Nespouštět oba řadiče současně. Sekvenci pulzu a následné ukončení relace je nutné integrovat v cílové aplikaci.
6. Zastavení vyžaduje `stop`. Zpracovat co nejdříve při OFF. Pro zápis CLEAN musí být ještě platný zdroj bez podpětí a dostatek energie pro celý zápis. Při nouzovém zastavení `interlocks_ok = false` přednostně zrušit výstupy. Stav `dump_verified` potvrzuje jen nový vzorek TP3 pod prahem. Při vypršení času je nutná kontrola zbytkového napětí. Před každým startem znovu ověřit TP3 i ostatní uzly.

## Vnitřní Flash

Vyhradit oblast mimo program a aktualizace. V `io.read` a `io.append` volat journal_read a journal_append nad vlastní strukturou flash. Implementovat get a put podle [RM0444](https://www.st.com/resource/en/reference_manual/rm0444-stm32g0x1-advanced-armbased-32bit-mcus-stmicroelectronics.pdf), včetně 64bitového programování zarovnaného prázdného místa, kontrol příznaků, ECC a nezávislého přečtení. `writable` znamená ověřenou rezervu napájení pro zápis. Zachovat rezervu pro watchdog i při blokování Flash.

- Výroba nebo servis po výměně článku musí při odpojeném HV na spolehlivém zdroji připravit prázdnou oblast a vložit `journal_word(0,CLEAN)`. Neprovádět formátování při startu. J0 obsah nemění.
- Před povolením J1 se uloží a přečte PENDING. Teprve pak smí přijít hrana PD3. Po řádném zastavení se zapíše CLEAN, při podpětí UV_LOCK, při nízkém TP3 v 10 s CHARGE_LOCK. Nejasný přechod, ztráta měření nebo povolení za provozu může skončit FAULT_LOCK. Po resetu se z PENDING na J1 další pokus nepovolí. Chybný zápis, poškozený záznam nebo zaplněná oblast blokují nový pokus.
- Záznam ukládá pořadí, stav a bitový doplněk. Stránka 2048 B poskytne 256 míst, tedy 127 úplných relací po počátečním CLEAN. Při více cyklech vyhradit další prostor nebo navrhnout transakční střídání stránek. Tento modul za provozu nemaže. Vyzkoušet přerušení zápisu v každé fázi včetně chyb ECC a simulovat aktualizaci programu.
- Jestliže napětí zkolabuje dřív, než MCU vůbec může zapsat první záznam, trvalou paměť této události nelze zaručit. Bez ověřeného PENDING se z J1 nepovolí HV. Při odpojení během relace hrozí konzervativní blokace i zdravého článku. Při zablokování přejít do nízké spotřeby a čekat na J0 nebo servis. MCU má za provozu s mechanicky připojeným J1 stále napájení.

## Testy na počítači

```sh
gcc -std=c11 -Wall -Wextra -Werror -pedantic -fsanitize=undefined hv_control.c journal.c test_hv.c -o /tmp/test_hv
/tmp/test_hv
```

Test používá paměť v RAM a simulované vstupy. Zahrnuje reset s PENDING, chyby čtení i zápisu, časovou hranici, přetečení časovače, blokaci J1, samostatný chod J0, neúspěšné vybití a chyby ADC.
