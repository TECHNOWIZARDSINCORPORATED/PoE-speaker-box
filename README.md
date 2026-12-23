# PoE Speaker Box

![Rev 10 board, KiCad render](docs/images/poe-speaker-rev10.png)

*KiCad render of rev 10. Some parts, such as the ESP32 module and the RJ45 jack, are drawn as plain blocks.*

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

Revision 10. **No boards have been built or tested yet**; a first run of 10 boards is planned. KiCad reports no design-rule or electrical-rule errors. The firmware compiles but has not run on this board, and the enclosure has only been checked in the 3D model.

**Do not build rev 7 or rev 8.** They are kept for reference and have known faults, all changed in rev 10:

- C5–C8, the TAS5805M bootstrap capacitors, are 100 nF. TI specifies 220 nF.
- The 3.3 V rail is 3.22 V nominal. With tolerances it can fall below the 3.15 V minimum of the CH390H.
- 12 V and ground copper runs on the top layer underneath the PoE module, across its cable side.
- The CPL files place the Ethernet controller (U2) and both connectors (J1 and J2) rotated by 180°. With U2 turned around, Ethernet does not work.

Rev 9 was an internal step and was never released. Rev 10 also has a new routing, with an almost unbroken second ground plane. **The speaker terminal order changed to R+ R− L− L+.**

![Rev 10 top side, KiCad render](docs/images/poe-speaker-rev10-top.png)

![Rev 10 bottom side, KiCad render](docs/images/poe-speaker-rev10-bottom.png)

## Contents

- [Schematic (PDF)](docs/poe-speaker-schematic-rev10.pdf) – redrawn for reading, same netlist as the KiCad project
- `hardware/kicad` – KiCad 10 project, symbols, footprints and the exported netlist
- [Rev 10 production files, changes and prototype checks](hardware/production/rev10/) – Gerbers, BOM, CPL and order remark
- `hardware/production/rev8`, `hardware/production/rev7` – previous revisions, for reference only
- `hardware/enclosure` – 3D-printable enclosure for rev 10 (parametric Python script and STL files)
- `firmware` – ESPHome configuration for rev 10, plus the older one for rev 7 and 8; `louder-prototype` holds the earlier configs for the Louder board

## Licence

Hardware: CERN-OHL-S-2.0. Firmware: GPL-3.0-only. Documentation: CC BY-SA 4.0. See LICENSE.md and NOTICE.md.
