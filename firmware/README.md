# PoE Speaker rev 7

Gebruik [poe-speaker-rev7.yaml](poe-speaker-rev7.yaml) met ESPHome 2026.11.2 voor de eigen 802.3af-print met CH390H, ESP32-S3-WROOM-1-N8R8 en TAS5805M. De configuratie gebruikt de ingebouwde ESPHome-drivers. De oudere Louder-profielen onderaan gebruiken andere hardware.

## Eén build per print

Voer vanuit de Git-root uit met de omgeving uit [requirements-dev.txt](../requirements-dev.txt).

```sh
.venv/bin/python poe-speaker/firmware/check_rev7.py
.venv/bin/python poe-speaker/firmware/build_rev7.py 1 --init
```

Gebruik `--init` alleen voor een nieuwe print. Voor print 01 zijn de sleutels lokaal al aangemaakt. Bouw die opnieuw met `build_rev7.py 1` en gebruik voor de volgende print `build_rev7.py 2 --init`. Het nummer selecteert de sleutelmap. De netwerknaam krijgt de laatste zes hexadecimale tekens van het MAC-adres. Noteer per print het nummer en de netwerknaam.

De map `private-rev7/unit-01/` bevat de configuratiekopie, `secrets.yaml`, `firmware.factory.bin` en `firmware.ota.bin`. Bewaar deze privé en maak een beveiligde reservekopie van de sleutels. De firmware bevat apparaatgebonden sleutels. Gebruik dezelfde bestanden alleen voor dezelfde print. De configuratie in de hoofdmap is de bron voor elke nieuwe build. Het script gebruikt een tijdelijke map zonder spaties voor ESP-IDF.

## Eerste ingebruikname

1. Zorg dat U2 daadwerkelijk gemonteerd is. Volg het [testprotocol](../hardware/overdracht-collega-2026-12-03.md#7-testprotocol-testrun-simon). Begin zonder luidspreker. PoE is de enige voeding. Gebruik een programmeeradapter met TP11 (D−), TP12 (D+) en J3.1 (GND_SEC). Laat USB-5V los. Via J3 kan ook een 3,3V-UART worden gebruikt.
2. Houd SW2 ingedrukt bij inschakelen of reset, laat daarna los en flash de factory-image op adres 0x0. Herstart zonder SW2. De seriële logs gebruiken USB Serial/JTAG. Kies bij latere updates de OTA-image van dezelfde print.
3. Controleer DHCP en koppel de ESPHome-integratie in Home Assistant met de API-sleutel uit de apparaatmap. OTA gebruikt dezelfde encryptiesleutel. Wegvallen van de API veroorzaakt geen periodieke herstart.
4. Start in een compatibele Sendspin-controller een koppeling met de achtcijferige code uit diezelfde map. Druk tijdens het koppelverzoek kort op SW2. D3 licht op bij het verzoek en gaat na afloop uit. ESPHome-waarschuwingen kunnen de led tijdelijk overnemen. SW2 wist geen instellingen. De knop moet bereikbaar zijn tijdens het koppelen.
5. Controleer de opstartmodus, de temperatuur en de voedingsspanning. Test muziek en daarna een aankondiging. De muziek wordt tijdens aankondigingen 18 dB gedempt. Test beide DIP-standen na een koude start. De fysieke DIP bepaalt de mix, zonder softwarematige keuzeschakelaar. De modus in Home Assistant toont de bij opstarten aangevraagde stand, geen uitlezing van de DSP.

## Meetwaarden en proefinstellingen

- GPIO1 meet de secundaire 12V-rail via 56 kΩ en 10 kΩ. Elke 100 ms worden acht ADC-metingen gecombineerd. Home Assistant krijgt een gemiddelde per vijf seconden en het minimum van elk blok van 50 waarden. Korte dips kunnen gemist worden. Vergelijk met TP1 en gebruik een oscilloscoop voor transiënten.
- GPIO7 meet TH1 via R22. Meet TP2 ten opzichte van J3.1 en vervang zo nodig de nominale `v3v3_measured` van 3,22 V vóór de build. Bij 25 °C verwacht je ongeveer de halve TP2-spanning. De NTC gebruikt 10 kΩ en B = 3380 K. Controleer met een referentiethermometer naast TH1. De sensor meet de lokale printtemperatuur. De TAS5805M meldt overtemperatuur, onderspanning en algemene fouten afzonderlijk.
- De rode led op GPIO4 is in Home Assistant ook als herkenningslicht te bedienen. SW2 op GPIO0 verschijnt als drukknopstatus. SW1 op GPIO47 kiest bij opstarten tussen stereo en de mono-mix op beide aparte BTL-kanalen. Verbind geen speakeruitgangen met elkaar of met massa.
- De eerste volumestand is 35% met een digitaal plafond van −18 dB. De speler kan later het vorige volume herstellen. Het plafond is een voorzichtige proefinstelling. Meet het werkelijke PoE-verbruik voordat je het verhoogt.
- De [controle](check_rev7.py) vergelijkt 17 GPIO-signalen, de meetnetwerken en onder meer het adres van U3 met de KiCad-netlijst. R14 van 15 kΩ naar 3V3 selecteert 0x2D volgens de [TAS5805M-datasheet](https://www.ti.com/lit/ds/symlink/tas5805m.pdf). Werking op hardware moet nog worden getest.

## Archief van de Louder met W5500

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
.venv/bin/esphome config poe-speaker/firmware/poe-speaker-dipswitch.yaml
.venv/bin/esphome compile poe-speaker/firmware/poe-speaker-dipswitch.yaml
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
