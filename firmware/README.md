# PoE Speaker rev 10

Gebruik [poe-speaker-rev10.yaml](poe-speaker-rev10.yaml) met ESPHome 2026.11.2 voor de 802.3af-print met CH390H, ESP32-S3-WROOM-1-N8R8 en TAS5805M. **Controleer vóór het flashen de terugkoppeling en de meetdelers.** Rev 10 heeft R16 van 33 kΩ en R17 van 10 kΩ voor een nominale voeding van 3,30 V. Controleer ook R21 en R22. Deze firmware verwacht respectievelijk 4,7 kΩ en 56 kΩ. De [firmware voor rev 7 en 8](poe-speaker-rev7.yaml) verwacht tweemaal 10 kΩ en geeft op rev 10 verkeerde meetwaarden.

## Eén build per print

Voer vanuit de Git-root uit met de omgeving uit [requirements-dev.txt](../requirements-dev.txt).

```sh
.venv/bin/python firmware/check_rev10.py
.venv/bin/python firmware/build_rev10.py 1 --init
```

De controle gebruikt standaard `hardware/kicad/controle.xml` ten opzichte van de projectmap. Als alternatief accepteert het script een pad naar een andere KiCad-XML-export van rev 10. De controle heeft geen sleutels nodig.

Gebruik `--init` alleen voor een nieuwe print. Bouw die daarna opnieuw met `build_rev10.py 1` en gebruik voor de volgende print `build_rev10.py 2 --init`. Het nummer selecteert de sleutelmap. De netwerknaam krijgt de laatste zes hexadecimale tekens van het MAC-adres. Noteer per print het nummer en de netwerknaam.

De map `private-rev10/unit-01/` bevat de configuratiekopie, `secrets.yaml`, `firmware.factory.bin` en `firmware.ota.bin`. Bewaar deze privé en maak een beveiligde reservekopie van de sleutels. De firmware bevat apparaatgebonden sleutels. Gebruik dezelfde bestanden alleen voor dezelfde print. Het script bouwt telkens vanuit het YAML-bestand in de firmwaremap en gebruikt een tijdelijke map zonder spaties voor ESP-IDF. De [build voor rev 7 en 8](build_rev7.py) gebruikt de afzonderlijke sleutelmap `private-rev7/`.

## Eerste ingebruikname

1. Zorg dat U2 daadwerkelijk gemonteerd is. Volg het [testprotocol](../hardware/production/rev10/README.md#prototype-checks). Begin zonder luidspreker. PoE is de enige voeding. Gebruik een programmeeradapter met TP11 (D−), TP12 (D+) en J3.1 (GND_SEC). Laat USB-5V los. Via J3 kan ook een 3,3V-UART worden gebruikt.
2. Houd SW2 ingedrukt bij inschakelen of reset, laat daarna los en flash de factory-image op adres 0x0. Herstart zonder SW2. De seriële logs gebruiken USB Serial/JTAG. Kies bij latere updates de OTA-image van dezelfde print.
3. Controleer DHCP en koppel de ESPHome-integratie in Home Assistant met de API-sleutel uit de apparaatmap. OTA gebruikt dezelfde encryptiesleutel. Wegvallen van de API veroorzaakt geen periodieke herstart.
4. Start in een compatibele Sendspin-controller een koppeling met de achtcijferige code uit diezelfde map. Druk tijdens het koppelverzoek kort op SW2. D3 licht op bij het verzoek en gaat na afloop uit. ESPHome-waarschuwingen kunnen de led tijdelijk overnemen. SW2 wist geen instellingen. De knop moet bereikbaar zijn tijdens het koppelen.
5. Controleer de opstartmodus, de temperatuur en de voedingsspanning. Test muziek en daarna een aankondiging. De muziek wordt tijdens aankondigingen 18 dB gedempt. Test beide DIP-standen na een koude start. De fysieke DIP bepaalt de mix, zonder softwarematige keuzeschakelaar. De modus in Home Assistant toont de bij opstarten aangevraagde stand, geen uitlezing van de DSP.

## Handmatig herstel in Home Assistant

**Versterker actief** schakelt U3 tussen weergave en diepe slaap. Na een herstart staat hij standaard aan. Deze schakelaar kan ook aan staan terwijl de uitgang na een overstroom- of DC-fout is geblokkeerd. Controleer daarom **Versterkerstoring** en de log.

1. Stop de weergave en verlaag het volume. Schakel de versterker uit. Maak de print spanningsloos voordat je bedrading of belasting aanraakt.
2. Zoek en verhelp de oorzaak. Laat PoE los als de oorzaak onbekend is. Maak geen automatische herstartlus.
3. Als de print onder spanning kon blijven, zet je **Versterker actief** na het verhelpen van de oorzaak weer aan. Dat wist de vergrendelde fout. Controleer de status en test op laag volume. Komt de storing terug, verbreek dan de PoE-voeding en onderzoek de print.

**Herstarten** herstart de ESP32 en initialiseert U3 opnieuw. De PoE-voeding blijft aanwezig. Gebruik de knop alleen als het veilig is dat de versterker weer actief wordt.

## Opstarten en herstellen

De N8R8 gebruikt octaal PSRAM met foutcorrectie (ECC). Hierdoor blijft 7,5 MiB van de 8 MiB bruikbaar. Espressif geeft voor deze module met ECC maximaal 85 °C omgeving op. Voor de hele print geldt een lagere grens, onder meer door J1 (70 °C). Meet de lucht dicht bij de onderdelen afzonderlijk.

Bij een normale start maakt de firmware GPIO5 gedurende 2 ms laag en wacht na het vrijgeven nog 10 ms. De GPIO-uitgang heeft prioriteit 800, de reset 700 en Ethernet 250. De CH390H-driver krijgt zelf geen resetpin. Controleer de puls en de tijd tot de eerste SPI-toegang op de proefprint. De [CH390H-handleiding](https://jlcpcb.com/partdetail/C7498452) vraagt minimaal 1 ms laag en adviseert 4 ms wachttijd na vrijgave.

**Test netwerkherstel vóór installatie.** ESPHome 2026.11.2 registreert Ethernet en OTA vóór de beslissing over de herstelmodus. Bij die modus slaat het de gewone opstartactie met de resetpuls over. Controleer daarom of de print ook dan via Ethernet bereikbaar is. Houd de factory-image en sleutels van de juiste print bij de hand voor lokaal herstel via USB of UART. Een geslaagde compilatie zegt hier niets over.

De testconfiguratie blijft zonder Home Assistant aan staan. De standaardcontrole van een update na 60 seconden eist geen netwerkverbinding. Test de automatische herstart na netwerkverlies en de koppeling tussen updatebevestiging en werkend Ethernet pas na de voedingsproeven.

## Meetwaarden en proefinstellingen

- GPIO1 meet de secundaire 12V-rail via R20 van 56 kΩ en R21 van 4,7 kΩ. De vermenigvuldigingsfactor is 1 + 56/4,7 ≈ 12,9149. Bij 12 V hoort 0,929 V op C52. Elke 100 ms worden acht ADC-metingen gecombineerd. Home Assistant krijgt een gemiddelde per vijf seconden en het minimum van elk blok van 50 waarden. Korte dips kunnen gemist worden. Vergelijk met TP1 en gebruik een oscilloscoop voor transiënten.
- GPIO7 meet TH1 via R22 van 56 kΩ. Meet TP2 ten opzichte van J3.1 en vervang zo nodig de nominale `v3v3_measured` van 3,30 V vóór de build. TH1 blijft een NTC van 10 kΩ bij 25 °C met B = 3380 K. Bij 3,30 V voorspelt het bètamodel op C53 ongeveer 1,106 V bij 0 °C, 0,500 V bij 25 °C en 0,128 V bij 70 °C. Controleer de lokale printtemperatuur met een referentiethermometer naast TH1. Bij 70 °C kan 10 mV meetafwijking al circa 3 °C schelen. De TAS5805M meldt overtemperatuur, onderspanning en algemene fouten afzonderlijk.
- Beide ADC-kanalen gebruiken 6 dB verzwakking voor het meetbereik tot 1,6 V. Controleer bij koude inschakeling én een reset via EN met een oscilloscoop of beide ingangen maximaal 1,4 V blijven gedurende de eerste 5 ms nadat EN 75% van de voedingsspanning bereikt. Zie de [ADC-richtlijn van Espressif](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html#adc). De rekencontrole voor 0–70 °C neemt 12,4 V op TP1 en 3,6 V op TP2 als bovengrenzen en rekent met 1% tolerantie op de weerstanden, de weerstand van TH1 bij 25 °C en de bètawaarde. De werkelijke NTC-curve en het inschakelgedrag moeten op de print worden gemeten.
- De rode led op GPIO4 is in Home Assistant ook als herkenningslicht te bedienen. SW2 op GPIO0 verschijnt als drukknopstatus. SW1 op GPIO47 kiest bij opstarten tussen stereo en de mono-mix op beide aparte BTL-kanalen. Verbind geen speakeruitgangen met elkaar of met massa. Op rev 10 is de volgorde op klem J2 vanaf pin 1 **R+ R− L− L+**, in rev 7 en 8 was dat L+ L− R+ R−. De letters staan op de print.
- De eerste volumestand is 35%. De speler kan later het vorige volume herstellen. U3 gebruikt −6,5 dB analoge versterking en een digitaal bereik van −53,5 tot −11,5 dB. De gecombineerde volumecurve blijft −60 tot −18 dB. Meet de ruisvloer en het PoE-verbruik op de proefprint. Het volumeplafond begrenst het opgenomen vermogen niet actief.
- De [controle](check_rev10.py) vergelijkt 17 GPIO-signalen, de meetnetwerken, de terugkoppeling van U5, de bootstrapcondensatoren en het adres van U3 met de KiCad-netlijst. Het script controleert ook ECC, de resetvolgorde, de volumecurve en de bediening voor foutherstel. R14 van 15 kΩ naar 3V3 selecteert 0x2D volgens de [TAS5805M-datasheet](https://www.ti.com/lit/ds/symlink/tas5805m.pdf). Werking op hardware moet nog worden getest.

### Vergelijkingen na de eerste proef

- Houd voor de eerste tests het digitale maximum op −11,5 dB voor alle luidsprekers. De berekende alternatieven van −9,5 dB bij 6 Ω en −8 dB bij 8 Ω zijn nog onbeproefd. Beoordeel beide kanalen samen met de werkelijke belasting, vervorming en opgenomen voeding voordat je het maximum verhoogt.
- Vergelijk per proef één instelling met de huidige build. Meet vertraging en uitval met en zonder `network.enable_high_performance`. Controleer aparte builds met `execute_from_psram` en een nieuwere ESPHome-versie op geheugengebruik, OTA en audio. Sendspin ondersteunt nu FLAC, Opus en PCM. Test ook met alleen FLAC en PCM.
- Controleer Ethernet na korte voedingsdips. ESP-IDF 5.5.6 gebruikt op de ESP32-S3 standaard circa 2,44 V als resetdrempel. Beoordeel 2,84 V pas na meting. Ook die drempel ligt lager dan de maximale resetdrempel van de CH390H.
- Probeer in Music Assistant bij een geschikte luidspreker een hoogdoorlaatfilter van 50–60 Hz. Vergelijk geluidskwaliteit, conusuitslag en de rimpel op TP1 bij gelijk volume.

## Archief van de Louder met W5500

De oude bestanden staan in [louder-prototype](louder-prototype/).

### Varianten

| Bestand | Uitgangen | Gebruik |
| --- | --- | --- |
| `poe-speaker-dipswitch.yaml` | BTL, stereo of mono-mix bij opstarten | Voorkeursrichting voor het product |
| `poe-speaker-stereo.yaml` | BTL, stereo | Afzonderlijke referentietest |
| `poe-speaker-mono.yaml` | PBTL, mono | Alleen met overeenkomstige bordbedrading |

### DIP-switch

SW1 verbindt de gekozen GPIO met de secundaire logicamassa. De GPIO gebruikt
een interne pull-up. Voor de eigen print een externe pull-up voorzien.
De huidige GPIO47 is de ongebruikte display-CS van de S3-configuratie; OLED
blijft uit. Controleer op de echte bordrevisie waar dit signaal bereikbaar is.

| SW1 bij inschakelen | Audio | Speakerklemmen |
| --- | --- | --- |
| OFF / open | Links en rechts gescheiden | Speaker 1 op L+/L−, speaker 2 op R+/R− |
| ON / gesloten | (L+R)/2 op beide kanalen | Eén speaker op L+/L−; eventueel tweede op R+/R− |

Stand wijzigen met uitgeschakelde voeding. De uitgangen blijven elektrisch
BTL; de DIP-switch verbindt geen vermogenssignalen. Verbind de negatieve
speakerklemmen niet met massa of met elkaar. Deze stand verhoogt het
vermogen van één speaker niet ten opzichte van één stereokanaal.

De prototypeconfig laat de upstream softwaremixer beschikbaar voor tests.
Een softwarewijziging kan de stand na opstarten veranderen. De sensor
`Audio Mode` toont de ingestelde mixerstand; een herstart past de DIP opnieuw
toe. Het blokkeren van die softwarematige wijziging is nog productwerk.

### Configureren en bouwen

Kopieer `secrets.yaml.example` naar `secrets.yaml` en vul eigen gegevens in.
Vanuit de projectroot met de lokale ontwikkelomgeving:

```sh
.venv/bin/esphome config firmware/louder-prototype/poe-speaker-dipswitch.yaml
.venv/bin/esphome compile firmware/louder-prototype/poe-speaker-dipswitch.yaml
```

De twee referentieconfiguraties gebruiken dezelfde werkwijze. Hoofdpakket,
geneste Sonocotta-pakketten, TAS58xx-driver en opstartaudio zijn vastgezet
op commits. Bij een dependency-update beide Sonocotta-refs gelijk houden
en driverref plus audio-URL samen bijwerken; daarna opnieuw controleren.
De toolchain en overige transitieve dependencies zijn hiermee nog niet
volledig hermetisch vastgezet.

### Hardwaretest voor de DIP-variant

1. Controleer de bordrevisie, GPIO-aansluiting en BTL-speakerbedrading.
2. Start met SW1 open, laag volume en een links/rechts-testbestand. Alleen
   links moet op de linkerspeaker klinken; alleen rechts op de rechter.
3. Schakel uit, sluit SW1 en start opnieuw. Op één speaker aan links moeten
   zowel de linkse als rechtse testpassages hoorbaar zijn.
4. Herhaal met rechts om te bevestigen dat beide uitgangen de mono-mix krijgen.
5. Zet via de testinterface een andere mixerstand, herstart en controleer dat
   de fysieke DIP-stand weer wordt toegepast.
6. Test een melding uit Home Assistant tijdens muziek uit Music Assistant;
   controleer terugkeer naar de eerdere muziek en het eerdere volume.
7. Meet daarna voeding en temperatuur onder belasting volgens het ontwikkelplan.

Configuratievalidatie bewijst geen compilatie, en compilatie bewijst geen
correcte werking op het fysieke bord. Testbuilds in `/tmp/poe-speaker-validation`
gebruiken fictieve Wi-Fi- en OTA-gegevens; die zijn geen installatiebestanden.
