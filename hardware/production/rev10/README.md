# PoE Speaker Box · 802.3af rev 10

Use the [Gerber and drill files](poe-speaker-rev10-gerbers.zip), [BOM](BOM.csv) and [CPL](CPL.csv) together. Review them before fabrication. **No physical testing has been performed yet.**

## Changes from rev 8

Rev 9 was an internal step and was never released. Its changes are included here.

**The order of the speaker terminal J2 is now R+ R− L− L+, starting at pin 1.** On rev 7 and rev 8 it was L+ L− R+ R−. The letters are printed on both sides of the board.

Layout:

- The board has been routed again. The second inner layer is now almost all ground: 41 mm of track on 2 nets, down from 611 mm on 20 nets.
- The speaker tracks run from the filters to J2 without vias. The new terminal order makes that possible.
- J3 is next to the ESP32 and the test points sit close to the pins they belong to.
- The 48 V tracks stay at least 1.92 mm away from the shield pins of the RJ45 jack, up from 1.13 mm. On the top layer, no 48 V track or via runs under the edge of the metal shell of the jack; the 48 V tracks cross that edge on the bottom layer. A design rule and a rule area check this.

[![Routing of rev 8 and rev 10 compared](../../../docs/images/routing-rev8-vs-rev10.png)](../../../docs/images/routing-rev8-vs-rev10.png)

Circuit and placement:

- The footprint of J2 showed the wire openings on the wrong side. It now shows them at the board edge. The holes did not move.
- C5–C8 (TAS5805M bootstrap) are 220 nF, 50 V, X7R.
- R16 is 33 kΩ and R17 is 10 kΩ, for a nominal 3.30 V rail. The calculated range is 3.17–3.44 V, inside the 3.15–3.45 V the CH390H requires.
- C46, next to CH390H pin 29, is 1 µF.
- No 12 V or secondary ground copper remains on the top layer under the cable side of the PoE module (U4). Rule areas enforce this.
- R21 is 4.7 kΩ and R22 is 56 kΩ, both 1%, for the 12 V and temperature measurements. TH1 is still 10 kΩ at 25 °C. Use the [rev 10 firmware](../../../firmware/poe-speaker-rev10.yaml).
- C30 sits close to the ESP32 EN pin. C36 sits opposite TAS5805M pin 2.
- C1 is clear of mounting hole H2, and C10 is 1.1 mm further from the RJ45 jack.
- R18 and R19 (jack LEDs) moved to the bottom, so 3.3 V no longer runs around the jack.
- More ground vias at the buck converter and the decoupling capacitors. Six paste openings under U3 instead of one.
- Test points and J3 have readable names. An 8 × 8 mm white area on the bottom leaves room for a QR code.
- Optional positions, not fitted: R24 (load across 12 V), C51 (PD_NEG to GND_SEC) and C55 (jack shield to GND_SEC).

## Fabrication

75 × 50 mm, four layers, 1.6 mm, green, ENIG, epoxy filled and capped vias, Standard PCBA on both sides. Confirm the inner copper weight and stack-up with the fabricator.

Order remark:

JLCPCB has two remark fields, limited to 200 and 500 characters.

PCB remark:

> Fill and cap ALL 0.30 mm vias (tool T1), incl. thermal vias under U1, U2, U3. Leave T2 and larger holes open. Keep V-cuts, tabs and mouse bites away from U1, L1, C10, J1, J2.

Assembly remark:

> SAC305 solder on both sides. Reflow bottom first, top last: U1 must see one reflow only. U1 and U3 are MSL 3. J1 and J2: hand solder only, no wave or selective soldering. The cable opening of J1 and the wire openings of J2 face the same board edge (top edge in top view). U2 pin 1 is at the lower right in bottom view with that edge up (triangle mark). R24, C51 and C55 are DNP. Do not substitute J1. Please confirm placement and the soldering method for J1 and J2 before production.

The BOM has 30 rows for 74 placements. The CPL contains rotation and position corrections for JLCPCB (J1, J2, U1, U2, U3, D2 and Y1). **The rev 7 and rev 8 CPL files place U2, J1 and J2 rotated by 180°; do not reuse them.** The rev 10 placement was checked in the JLCPCB preview on 23 December 2026: every part sits on its pads with the right rotation. No order has been placed yet, so check the preview again when you order. Y1 is not selected automatically after an upload; tick it by hand. For another assembler, start from the KiCad position export instead.

## Prototype checks

The KiCad 10.0.8 [DRC](controle-pcb.json) found no errors, unconnected pads or schematic mismatches. Four known clearance warnings remain at J1 pads 5 and 7, where the jack itself sets the distance (1.24 mm outside and 1.65 mm inside, against a 2 mm rule). The [ERC](controle-schema.json) is clean. The [firmware build and checks](firmware-build.json) passed with test credentials, under the internal name rev 9; only a comment line and the file names changed since. Measured in the Gerbers, copper on the cable side is at least 2.00 mm from the safe side everywhere except at J1 pads 5 and 7. None of this proves isolation compliance or correct operation.

1. **Before power:** check the bridges JP1 and JP2 for continuity, the 12 V and 3.3 V rails for shorts, and all J2 pins against each other and against ground. Check that the shield springs of J1 do not touch C10. The drawing of J1 does not give the gap between its metal shell and the board, so check that the shell does not touch the two Ethernet receive tracks that pass under its right-hand edge, seen from the top with J1 at the top left.
2. **Isolation:** U4 is rated 1500 V DC. Do not test the assembled board at 1500 V AC or at the 2250 V DC rating of the jack. Ask the module manufacturer or a test laboratory for evidence before selling anything.
3. **First power-up:** no speakers, PoE only. Expect about 12 V on TP1 and about 3.30 V on TP2, relative to J3.1. Do not connect USB 5 V.
4. **Minimum load:** U4 needs at least 40 mA on its 12 V output. If the switch drops the port, test with a temporary 270 Ω, 1 W resistor between TP1 and TP3 before fitting R24.
5. **Start-up:** check TP1 with an oscilloscope over 10–20 cold starts on more than one switch.
6. **ADC inputs:** expect 0.929 V on C52.1 at 12 V, and 0.500 V on C53.1 at 25 °C. Both must stay below 1.4 V during the first 5 ms after EN rises.
7. **Ethernet:** check the 2 ms reset pulse on GPIO5 and count missing links over 100 warm restarts.
8. **Audio:** use a separate load per channel, 8 Ω first and then 4 Ω. The right channel is on J2.1 (R+) and J2.2 (R−), the left on J2.4 (L+) and J2.3 (L−). Start at low volume and watch TP1 and the power reported by the switch. Never connect speaker outputs to each other or to ground, in mono mode either. The volume ceiling does not actively limit PoE power; the calculated budget for the whole board is about 10.4–10.8 W at 12 V.
9. **Temperature:** run one hour in the closed, upright enclosure. The limits are 70 °C ambient for J1, and 85 °C for the ESP32 module with PSRAM ECC enabled (65 °C without).
