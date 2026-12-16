# Behuizing v2: montage achter op een speaker

Parametrisch script `behuizing_v2.py` (manifold3d + trimesh). Pas `PARTS` aan zodra de printindeling vastligt; uitsparingen, ventilatie en deksel volgen vanzelf. Het script waarschuwt bij overlappende onderdelen of onderdelen op een montagegat.

- Buitenmaat 81,4 × 56,4 × 25,0 mm, plus 4 mm rails = 29 mm diep.
- **Aansluitingen:** RJ45 en speakerklem onderaan (kabels hangen naar beneden). Sleuf in het deksel om de klemschroeven aan te draaien.
- **Ventilatie (schoorsteen):** in = sleuven onderwand, zijwanden laag en bodem laag; uit = volledige bovenwand, zijwanden hoog, bodem hoog en hex-rooster in het deksel over de warme zone. Sleuven 1,6 mm breed. De rails geven 4 mm luchtspleet achter het kastje als tweede schoorsteen.
- **Montage:**
  1. twee keyholes, 57,4 mm hart-op-hart, voor M3,5/M4 houtschroef (kop max. 7,5 mm, 2,5 mm laten uitsteken);
  2. VHB-tape in de verdiepte railvlakken (0,4 mm);
  3. optioneel sleuven voor een klittenband (`STRAP = True`).
- **Printen:** bak met de rails op het bed (keyhole-kanaal wordt een brug van 8,4 mm), deksel plat. PETG of ASA, geen support nodig.
- Renders: `../../renders/v2-speakermontage/` (`maak_render_v2.py` draait in de cloud-pipeline met three.js r128).

## Brandveiligheid (aanname, niet getoetst)
IEC 62368-1 noemt een circuit PS1 als de beschikbare bron na 3 s niet meer dan 15 W levert. Voor PS1-circuits is geen brandomhulling vereist. Een 802.3af-PD krijgt maximaal 12,95 W aan de ingang, dus dit kastje valt waarschijnlijk in PS1. Of dat klopt hangt af van de meting volgens 6.2.2 (ook bij fouten en bij PoE+-switches die meer kunnen leveren). Tot dat bevestigd is: PETG/ASA prima, maar V-0-materiaal (bijv. PC-FR of ASA-FR) is de veilige keuze als het kastje verkocht wordt.
