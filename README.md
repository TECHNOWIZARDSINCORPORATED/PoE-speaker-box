# PoE Speaker Box

![Rev 8 board, KiCad render](docs/images/poe-speaker-rev8-overzicht.png)

This project adapts the Louder-ESP32-S3 board by Sonocotta to Power over Ethernet. A single network cable supplies power and data, and the board drives a pair of passive speakers. It is controlled from Home Assistant / Music Assistant via ESPHome.

The idea is to reuse existing passive (bookshelf) speakers for music and notifications, with one cable to the speaker and local control without a cloud service.

## What is on the board

- ESP32-S3-WROOM-1 (N8R8), with the same GPIO assignment as the Louder
- TI TAS5805M class-D amplifier (as on the Louder), stereo or mono, selected with a DIP switch
- HanRun HR871150C RJ45 jack with PoE magnetics
- SDAPO DP9900M-12V module as 802.3af powered device, 12 V output
- WCH CH390H Ethernet controller (instead of the W5500 module used with the Louder)
- TPS563201 buck converter for 3.3 V
- Status LED, BOOT button, 12 V voltage measurement and an NTC temperature sensor
- 4-layer board, 75 x 50 mm, designed in KiCad 10 for assembly by JLCPCB

## Status

Revision 8. No boards have been built or tested yet; a first run of 10 boards is planned. The firmware (written for rev 7) is untested and the enclosure has not been updated for rev 7 or rev 8.

## Contents

- `hardware/kicad` – KiCad project, symbols and footprints
- `hardware/production/rev8` – Gerbers, BOM and CPL
- `hardware/production/rev7` – production files of the previous revision, including a STEP model
- `hardware/enclosure` – 3D-printable enclosure (parametric Python script and STL files)
- `firmware` – ESPHome configuration for rev 7; `louder-prototype` holds the earlier configs for the Louder board

## Licence

Hardware: CERN-OHL-S-2.0. Firmware: GPL-3.0-only. Documentation: CC BY-SA 4.0. See LICENSE.md and NOTICE.md.
