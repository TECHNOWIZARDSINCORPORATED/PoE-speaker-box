# Behuizing v2: montage achter op een speaker

Parametrisch script `behuizing_v2.py` (manifold3d + trimesh). De indeling volgt print rev 10. Pas bij een nieuwe revisie `KICAD_PARTS` aan (KiCad-coördinaten); uitsparingen, ventilatie en deksel volgen vanzelf. Het script stopt als de print of een onderdeel de bak of het deksel raakt. Nog niet geprint of gepast.

- Buitenmaat 91,4 × 56,4 × 27,0 mm, plus 4 mm rails = 31 mm diep.
- **Aansluitingen:** RJ45 en speakerklem onderaan (kabels hangen naar beneden). Van voren gezien zit de speakerklem links en de RJ45 rechts. Sleuf in het deksel om de klemschroeven aan te draaien.
- **Bediening:** gaten in het deksel voor de BOOT-knop (4,5 mm, indrukken met een pen), de DIP-schakelaar en de status-led.
- **Ventilatie (schoorsteen):** in = sleuven onderwand, zijwanden laag en bodem laag; uit = volledige bovenwand, zijwanden hoog, bodem hoog en hex-rooster in het deksel over de PoE-module en de versterker; extra bodemsleuven onder de versterker, die aan de onderkant van de print zit. Sleuven 1,6 mm breed. De rails geven 4 mm luchtspleet achter het kastje als tweede schoorsteen.
- **Montage:**
  1. twee keyholes, 67,4 mm hart-op-hart, voor M3,5/M4 houtschroef (kop max. 7,5 mm, 2,5 mm laten uitsteken);
  2. VHB-tape in de verdiepte railvlakken (0,4 mm);
  3. optioneel sleuven voor een klittenband (`STRAP = True`).
- **Printen:** bak met de rails op het bed (keyhole-kanaal wordt een brug van 8,4 mm), deksel plat. PETG of ASA, geen support nodig.
- De [renders](../../../docs/images/) `voorkant-dicht`, `achterkant-montage` en `open-met-print` tonen nog de oude indeling van rev 8.

## Brandveiligheid (aanname, niet getoetst)
IEC 62368-1 noemt een circuit PS1 als de beschikbare bron na 3 s niet meer dan 15 W levert. Voor PS1-circuits is geen brandomhulling vereist. Een 802.3af-PD krijgt maximaal 12,95 W aan de ingang, dus dit kastje valt waarschijnlijk in PS1. Of dat klopt hangt af van de meting volgens 6.2.2 (ook bij fouten en bij PoE+-switches die meer kunnen leveren). Tot dat bevestigd is: PETG/ASA prima, maar V-0-materiaal (bijv. PC-FR of ASA-FR) is de veilige keuze als het kastje verkocht wordt.

## Gewijzigd in december 2026
- Indeling links-rechts gecorrigeerd: KiCad telt y omlaag, het script omhoog. De uitsparingen voor RJ45 en speakerklem zaten daardoor verwisseld.
- Kast 10 mm breder: de schroefpilaren van het deksel liepen door de hoeken van de print.
- Afstandsbussen 6 in plaats van 4 mm vanwege L5. C1 staat nu op (67,25 / 6,575) mm. De soldeervlakken blijven minstens 3,65 mm van het hart van H2 en de bus van Ø 5,5 mm kan weer volledig rond blijven.
- Hoogtes nagelopen met de datasheets van de fabrikanten. L5 is maximaal 4,5 mm hoog. De maximaal 13,85 mm hoge PoE-module U4 houdt 1,55 mm ruimte tot het deksel. Voor BR1 en BR2 rekent het model met 1,72 mm. De veerlippen van de RJ45 (maximaal 15,0 mm hoog) houden 0,4 mm ruimte tot het deksel.
- C10 staat nu op (30,6 / 7,0) mm. Bij een gecentreerde RJ45 met een veerbreedte van 19,35 mm en een elco van Ø 10,5 mm blijft in het model 0,475 mm tussen de onderdelen. Meet de werkelijke speling op de eerste print, want de plaatsingstoleranties zijn hierin niet meegerekend.
