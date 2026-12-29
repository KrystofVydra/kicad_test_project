# Breakout device · KiCad 10

Pro kontrolu elektrických oprav otevři **[navrh/test_project_breakout_device.kicad_pro](navrh/test_project_breakout_device.kicad_pro)** a potom editor schémat. Varianta je připravená k revizi. Před výrobou zbývá ověřit napájení, solenoid a bezpečnostní funkce.

[Projekt v kořeni](test_project_breakout_device.kicad_pro) zachovává původní zapojení po grafickém úklidu. Obě varianty sdílejí složku `libs`. Projektové tabulky očekávají soukromý repozitář `kicad_library` vedle `kicad_test_project`.

- [Elektrická revize](review/README.md) a [PDF](review/revize.pdf)
- [Srovnání před a po](review/pred-po.pdf) a [jednotlivé snímky](review/PNG)
- [Schéma návrhu v PDF](review/navrh.pdf) a [výsledky ERC](review/erc-navrh.json)
- [Všechny výstupy](review/)

Elektrické změny z patche jsou ve složce `navrh` již zapracované. Archiv v `review` je samostatný export. Pro otevření projektu po stažení z Gitu není potřeba nic rozbalovat.
