"""
Enclosure v2 for the PoE speaker: mounted upright on the BACK of a speaker.

Orientation when mounted
  - The floor (z = 0) faces the speaker cabinet. Two vertical rails under the
    floor keep a 4 mm air gap and carry the keyholes / VHB tape.
  - +y is UP. The RJ45 (J1) and the speaker terminal (J2) sit on the bottom
    edge (y = 0), so both cables hang down and water cannot run into them.
  - Heat sources (DP9900M PoE module, TAS5805M) sit near the top edge.

Ventilation (chimney effect)
  - Inlets: slots in the bottom wall between the connectors and low in both
    side walls, plus a row of floor slots low (air from the gap behind).
  - Outlets: slots across the full top wall, high in both side walls, a row of
    floor slots high, and a hex grid in the lid over the hot zone.
  - All slots 1.6 mm wide (keeps fingers, screws and most insects out).

Mounting (any one is enough)
  1. Two keyholes (one per rail) for M3.5/M4 wood screws, head max 7.5 mm;
     leave the head 2.5 mm proud of the cabinet.
  2. VHB tape on the recessed rail faces (recess 0.4 mm, so 1.1 mm tape still
     presses on).
  3. Optional strap slots through both rails (STRAP = True) for a Velcro strap.

The board layout follows PCB rev 10 (23 December 2026). KICAD_PARTS holds the
KiCad coordinates; x is flipped below, because KiCad's y axis points down and
the enclosure's y axis points up. Cut-outs, vents and the lid follow.

Outputs: v2_bak.stl, v2_deksel.stl, v2_parts.json (for renders)
Units: mm. Board origin = bottom-left corner of the PCB, z = PCB top surface.
"""
import json
import numpy as np
import trimesh
from manifold3d import Manifold, OpType

# ---------------- options ----------------
STRAP = False              # strap slots through the rails
STRAP_W, STRAP_H = 26.0, 2.2

# ---------------- board ----------------
PCB_X, PCB_Y, PCB_T = 75.0, 50.0, 1.6
HOLES = [(3.5, 3.5), (71.5, 3.5), (3.5, 46.5), (71.5, 46.5)]   # M2.5 (watch J1/J2 clash; see notes)

# KiCad coordinates of rev 10: x0, y0 = smallest x and y of the body on the board.
# wall: 'bottom' (y = 0, cable side). side 'B' = underside of the PCB.
# Use component envelopes for the mechanical fit checks. Dimensions in mm.
KICAD_PARTS = [
    dict(n="RJ45 PoE magjack HR871150C", c="#c3c6cb", x=7.2,  y=0.0,  w=16.0, d=21.2, h=13.3, wall="bottom", metal=0.9),
    dict(n="Speakerklem DB126V-5.0-4P",  c="#2f8f4e", x=47.0, y=0.5,  w=20.0, d=7.7,  h=10.5, wall="bottom"),
    dict(n="SDAPO DP9900M-12V",          c="#2a5d8f", x=4.855, y=27.8, w=21.29, d=11.4, h=13.85, hot=1),
    dict(n="Elco 470 uF",                c="#2f3b4d", x=25.35, y=1.75, w=10.5, d=10.5, h=10.5, cyl=True),
    dict(n="ESP32-S3-WROOM-1-N8R8",      c="#c9ccd1", x=34.3, y=24.05, w=18.0, d=25.5, h=3.1, metal=0.9),
    dict(n="BOOT-knop SW2",              c="#222222", x=66.25, y=9.95, w=6.5, d=5.1,  h=1.5),
    dict(n="DIP mono/stereo SW1",        c="#c23b3b", x=61.96, y=32.0, w=4.1, d=6.0,  h=3.6),
    dict(n="Status-led D3",              c="#f2f2f2", x=69.0, y=37.1, w=1.6, d=0.8,  h=0.8),
    dict(n="TAS5805M U3",    c="#101114", x=56.15, y=21.8, w=9.7, d=4.4, h=1.2, side="B", hot=1),
    dict(n="Spoel 10 uH L1", c="#2a2a2a", x=67.55, y=8.4, w=6.9, d=7.4, h=3.0, side="B"),
    dict(n="Spoel 10 uH L2", c="#2a2a2a", x=60.15, y=8.4, w=6.9, d=7.4, h=3.0, side="B"),
    dict(n="Spoel 10 uH L4", c="#2a2a2a", x=52.75, y=8.4, w=6.9, d=7.4, h=3.0, side="B"),
    dict(n="Spoel 10 uH L3", c="#2a2a2a", x=45.35, y=8.4, w=6.9, d=7.4, h=3.0, side="B"),
    dict(n="Spoel 3,3 uH L5", c="#2a2a2a", x=18.0, y=35.0, w=6.0, d=6.0, h=4.5, side="B"),
    # C1 at (67.25, 6.575), rotated 180°. Bound both 1 × 1.45 pads at ±0.95 mm.
    dict(n="Condensator C1", c="#b08d57", x=65.8, y=5.85, w=2.9, d=1.45, h=1.45, side="B"),
    dict(n="Gelijkrichter BR1", c="#141414", x=3.7, y=21.35, w=4.6, d=5.3, h=1.72, side="B"),
    dict(n="Gelijkrichter BR2", c="#141414", x=12.7, y=23.35, w=4.6, d=5.3, h=1.72, side="B"),
    dict(n="Veiligheidscondensator C51 (DNP)", c="#b08d57", x=4.4, y=33.4, w=3.2, d=4.5, h=2.8, side="B"),
]
# Shield springs of J1 (18.35 +/- 1.00 wide, 14.50 +/- 0.50 high): fit check only,
# they sit behind the wall and do not go through the cut-out.
SPRINGS = dict(x=PCB_X - 15.2 - 19.35 / 2, y=1.0, w=19.35, d=6.5, h=15.0)
# Seen from the lid with the connectors down, KiCad's x runs from right to left.
PARTS = [dict(p, x=round(PCB_X - p["x"] - p["w"], 3)) for p in KICAD_PARTS]


def part(name):
    return next(p for p in PARTS if name in p["n"])


# ---------------- enclosure ----------------
WALL, FLOOR, LID = 2.2, 2.0, 2.0
GAP = 1.0                  # around the PCB at the cable side and the top
GAP_X = 6.0                # left and right: room for the lid screw bosses beside the PCB
STANDOFF_H = 6.0           # L5 is 4.5 mm high
TOP_CLEAR = 1.55           # existing lid height minus U4 at 13.35 + 0.50 mm
CUT_CLEAR = 0.6
PART_CLEAR = 0.5           # room around parts next to a standoff
BTN_D, LED_D = 4.5, 3.0    # lid holes over SW2 (push with a pen) and D3
SLOT_W, SLOT_PITCH = 1.6, 4.0
CORNER_R = 5.0

# rails / keyholes
RAIL_W, RAIL_H = 10.0, 4.0
RAIL_INSET = 7.0           # outer edge of box to outer edge of rail
KH_ENTRY, KH_SHAFT, KH_HEAD_CH = 8.0, 4.2, 8.4
KH_FACE = 1.5              # rail-face layer the shaft slides in
KH_TRAVEL = 8.0            # entry centre to slot end
VHB_DEPTH = 0.4

IX, IY = PCB_X + 2 * GAP_X, PCB_Y + 2 * GAP
TALLEST = max(p["h"] for p in PARTS if p.get("side") != "B")
INNER_H = STANDOFF_H + PCB_T + TALLEST + TOP_CLEAR
OX, OY, OZ = IX + 2 * WALL, IY + 2 * WALL, FLOOR + INNER_H
PX, PY, PZ = WALL + GAP_X, WALL + GAP, FLOOR + STANDOFF_H + PCB_T
RAIL_X = [RAIL_INSET, OX - RAIL_INSET - RAIL_W]
KH_Y = OY - 9.0 - KH_TRAVEL          # entry centre; slot ends 9 mm below the top


def box(x, y, z, at=(0, 0, 0)):
    return Manifold.cube([x, y, z]).translate(list(at))


def cyl(d, h, at=(0, 0, 0), seg=40):
    return Manifold.cylinder(h, d / 2, d / 2, seg).translate(list(at))


def rbox(x, y, z, r, at=(0, 0, 0)):
    r = max(r, 0.3)
    cs = [Manifold.cylinder(z, r, r, 48).translate([cx, cy, 0])
          for cx in (r, x - r) for cy in (r, y - r)]
    return Manifold.batch_hull(cs).translate(list(at))


def stadium(w, length, h, at):
    """Slot of width w running length along +y (centre-to-centre), height h in z."""
    x, y, z = at
    a = cyl(w, h, (x, y, z), 32)
    b = cyl(w, h, (x, y + length, z), 32)
    return Manifold.batch_hull([a, b])


def slots_x(x0, x1, z0, h, y0, depth):
    """Vertical slots along a wall that runs in x (bottom/top wall)."""
    out, x = [], x0
    while x + SLOT_W <= x1:
        out.append(box(SLOT_W, depth, h, (x, y0, z0)))
        x += SLOT_PITCH
    return out


def slots_y(y0, y1, z0, h, x0, depth):
    out, y = [], y0
    while y + SLOT_W <= y1:
        out.append(box(depth, SLOT_W, h, (x0, y, z0)))
        y += SLOT_PITCH
    return out


def free_spans(x0, x1, blocked):
    """Parts of [x0, x1] not covered by the blocked intervals."""
    spans, cur = [], x0
    for a, b in sorted(blocked):
        if a > cur:
            spans.append((cur, min(a, x1)))
        cur = max(cur, b)
    if cur < x1:
        spans.append((cur, x1))
    return [s for s in spans if s[1] - s[0] > 3]


def base():
    b = rbox(OX, OY, OZ, CORNER_R) - rbox(IX, IY, OZ, CORNER_R - WALL, (WALL, WALL, FLOOR))
    cuts = []
    # PCB standoffs
    for hx, hy in HOLES:
        x, y = PX + hx, PY + hy
        b = b + cyl(5.5, STANDOFF_H, (x, y, FLOOR))
        cuts.append(cyl(2.2, STANDOFF_H + 1, (x, y, FLOOR)))
    # Recess a standoff only when the underside envelope needs it.
    for p in PARTS:
        if p.get("side") == "B":
            z = PZ - PCB_T - p["h"] - PART_CLEAR
            cuts.append(box(p["w"] + 2 * PART_CLEAR, p["d"] + 2 * PART_CLEAR, p["h"] + PART_CLEAR + 0.01,
                            (PX + p["x"] - PART_CLEAR, PY + p["y"] - PART_CLEAR, z)))
    # lid screw bosses (corners)
    for x, y in ((WALL, WALL), (OX - WALL - 5, WALL), (WALL, OY - WALL - 5), (OX - WALL - 5, OY - WALL - 5)):
        b = b + box(5, 5, INNER_H, (x, y, FLOOR))
        cuts.append(cyl(2.0, 8.0, (x + 2.5, y + 2.5, OZ - 7.9)))

    # connector cut-outs in the bottom wall
    blocked = [(0, WALL + 6), (OX - WALL - 6, OX)]          # corner bosses
    for p in PARTS:
        if p.get("wall") != "bottom":
            continue
        x0 = PX + p["x"] - CUT_CLEAR
        cuts.append(box(p["w"] + 2 * CUT_CLEAR, WALL + 4, p["h"] + 2 * CUT_CLEAR, (x0, -2, PZ - CUT_CLEAR)))
        blocked.append((x0 - 2, x0 + p["w"] + 2 * CUT_CLEAR + 2))

    slot_z0, slot_h = FLOOR + 1.5, INNER_H - 4.0
    # inlets: bottom wall between connectors
    for a, c in free_spans(0, OX, blocked):
        cuts += slots_x(a + 1, c - 1, slot_z0, slot_h, -1, WALL + 2)
    # outlets: full top wall
    cuts += slots_x(WALL + 7, OX - WALL - 7, slot_z0, slot_h, OY - WALL - 1, WALL + 2)
    # side walls: low third in, high third out
    for xw in (-1, OX - WALL - 1):
        cuts += slots_y(WALL + 7, WALL + 7 + IY * 0.3, slot_z0, slot_h, xw, WALL + 2)
        cuts += slots_y(OY - WALL - 7 - IY * 0.3, OY - WALL - 7, slot_z0, slot_h, xw, WALL + 2)
    # floor slots between the rails: low, under the amplifier (U3 is on the
    # underside of the PCB) and high (air gap behind = second chimney)
    fx0, fx1 = RAIL_X[0] + RAIL_W + 2, RAIL_X[1] - 2
    for yy in (WALL + 3, PY + 19, OY - WALL - 3 - 10):
        x = fx0
        while x + SLOT_W <= fx1:
            # skip the standoffs
            if all(abs(x - (PX + hx)) > 4 or abs(yy + 5 - (PY + hy)) > 9 for hx, hy in HOLES):
                cuts.append(box(SLOT_W, 10, FLOOR + 2, (x, yy, -1)))
            x += SLOT_PITCH

    b = b - Manifold.batch_boolean(cuts, OpType.Add)

    # rails under the floor (z = -RAIL_H .. 0)
    rails, rcuts = [], []
    for rx in RAIL_X:
        rails.append(box(RAIL_W, OY - 2 * 3.0, RAIL_H, (rx, 3.0, -RAIL_H)))
        cx = rx + RAIL_W / 2
        z_face = -RAIL_H
        # keyhole: entry through the whole rail, shaft slot in the face layer,
        # head channel behind it (does not cut into the floor)
        rcuts.append(cyl(KH_ENTRY, RAIL_H + 0.01, (cx, KH_Y, z_face - 0.01)))
        rcuts.append(stadium(KH_SHAFT, KH_TRAVEL, KH_FACE + 0.2, (cx, KH_Y, z_face - 0.1)))
        rcuts.append(stadium(KH_HEAD_CH, KH_TRAVEL, RAIL_H - KH_FACE, (cx, KH_Y, z_face + KH_FACE)))
        # VHB recess on the rail face below the keyhole
        rcuts.append(box(RAIL_W - 2, KH_Y - KH_ENTRY / 2 - 3 - 6, VHB_DEPTH + 0.1, (rx + 1, 6, z_face - 0.1)))
        if STRAP:
            rcuts.append(box(RAIL_W + 2, STRAP_W, STRAP_H, (rx - 1, OY * 0.35 - STRAP_W / 2, z_face + 0.9)))
    r = Manifold.batch_boolean(rails, OpType.Add) - Manifold.batch_boolean(rcuts, OpType.Add)
    return b + r


def hexgrid(x0, y0, w, d, keepout=(), hole=2.6, pitch=3.6):
    """keepout: (x, y, radius) circles that stay closed."""
    holes, row, y = [], 0, y0 + hole / 2
    while y + hole / 2 <= y0 + d:
        x = x0 + hole / 2 + (pitch / 2 if row % 2 else 0)
        while x + hole / 2 <= x0 + w:
            if all((x - kx) ** 2 + (y - ky) ** 2 > (kr + hole / 2 + 0.8) ** 2 for kx, ky, kr in keepout):
                holes.append(Manifold.cylinder(LID + 2, hole / 2, hole / 2, 6).translate([x, y, -1]))
            x += pitch
        y += pitch * 0.866
        row += 1
    return holes


def lid(assembled=False):
    l = rbox(OX, OY, LID, CORNER_R)
    cuts = []
    for x, y in ((WALL, WALL), (OX - WALL - 5, WALL), (WALL, OY - WALL - 5), (OX - WALL - 5, OY - WALL - 5)):
        cuts.append(cyl(2.6, LID + 2, (x + 2.5, y + 2.5, -1)))
    # openings over the BOOT button, the DIP switch and the status LED
    mid = lambda p: (PX + p["x"] + p["w"] / 2, PY + p["y"] + p["d"] / 2)
    sw2, sw1, led = mid(part("SW2")), mid(part("SW1")), mid(part("D3"))
    cuts.append(cyl(BTN_D, LID + 2, (*sw2, -1)))
    cuts.append(cyl(LED_D, LID + 2, (*led, -1)))
    cuts.append(box(5.0, 7.0, LID + 2, (sw1[0] - 2.5, sw1[1] - 3.5, -1)))
    # hex outlet over the hot parts (PoE module, amplifier)
    hot = [p for p in PARTS if p.get("hot")]
    y0 = PY + min(p["y"] for p in hot) - 1
    y1 = PY + max(p["y"] + p["d"] for p in hot) + 4
    cuts += hexgrid(WALL + 8, y0, OX - 2 * WALL - 16, y1 - y0,
                    keepout=[(*sw1, 4.3), (*led, LED_D / 2)])
    # screwdriver slot over the speaker-terminal screws
    j2 = part("Speakerklem")
    cuts.append(box(j2["w"] - 1, 4.0, LID + 2, (PX + j2["x"] + 0.5, PY + j2["y"] + 2.0, -1)))
    l = l - Manifold.batch_boolean(cuts, OpType.Add)
    return l.translate([0, 0, OZ]) if assembled else l


def tm(m):
    mm = m.to_mesh()
    return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts))


def check_layout():
    """Flag overlapping parts and parts outside the board."""
    msgs = []
    for i, a in enumerate(PARTS):
        if a["x"] < -0.5 or a["x"] + a["w"] > PCB_X + 0.5 or a["y"] < -1 or a["y"] + a["d"] > PCB_Y + 0.5:
            msgs.append(f"buiten print: {a['n']}")
        for b in PARTS[i + 1:]:
            if a.get("side") == b.get("side") and a["x"] < b["x"] + b["w"] and b["x"] < a["x"] + a["w"] and a["y"] < b["y"] + b["d"] and b["y"] < a["y"] + a["d"]:
                msgs.append(f"overlap: {a['n']} / {b['n']}")
    for hx, hy in HOLES:
        for p in PARTS:
            if p.get("side") != "B" and p["x"] - 2.75 < hx < p["x"] + p["w"] + 2.75 and p["y"] - 2.75 < hy < p["y"] + p["d"] + 2.75:
                msgs.append(f"montagegat ({hx},{hy}) onder {p['n']}")
    # Compare the full width of the centred J1 springs with the C10 envelope.
    c10 = part("Elco")
    if (c10["x"] + c10["w"] >= SPRINGS["x"] and c10["x"] <= SPRINGS["x"] + SPRINGS["w"]
            and c10["y"] + c10["d"] >= SPRINGS["y"] and c10["y"] <= SPRINGS["y"] + SPRINGS["d"]):
        msgs.append("overlap: veerlippen RJ45 / C10")
    return msgs


def check_fit():
    """The PCB and every part must be free of the box and the lid."""
    b, l = base(), lid(True)
    solids = [("print", box(PCB_X, PCB_Y, PCB_T, (PX, PY, PZ - PCB_T + 0.01)))]
    for p in PARTS:
        z = PZ - PCB_T - p["h"] if p.get("side") == "B" else PZ
        solids.append((p["n"], box(p["w"], p["d"], p["h"], (PX + p["x"], PY + p["y"], z))))
    s = SPRINGS
    solids.append(("veerlippen RJ45", box(s["w"], s["d"], s["h"], (PX + s["x"], PY + s["y"], PZ))))
    return [f"botsing: {n} / {m}" for n, s in solids for m, e in (("bak", b), ("deksel", l))
            if (s ^ e).volume() > 1e-3]


if __name__ == "__main__":
    problems = check_layout()
    assert not problems, problems
    botsingen = check_fit()
    assert not botsingen, botsingen
    print(f"Buitenmaat: {OX:.1f} x {OY:.1f} x {OZ + LID + RAIL_H:.1f} mm incl. rails "
          f"(kast {OZ + LID:.1f}, binnenhoogte {INNER_H:.1f})")
    print(f"Keyholes: hart-op-hart {RAIL_X[1] - RAIL_X[0]:.1f} mm, schroefpositie {OY - 9:.1f} mm boven onderkant")
    bt, lt = tm(base()), tm(lid())
    assert bt.is_watertight and lt.is_watertight, "mesh niet waterdicht"
    bt.export("v2_bak.stl"); lt.export("v2_deksel.stl")
    tm(lid(True)).export("/tmp/v2_deksel_assembled.stl")
    parts = [dict(p, X=PX + p["x"], Y=PY + p["y"], Z=PZ - PCB_T - p["h"] if p.get("side") == "B" else PZ) for p in PARTS]
    json.dump(dict(size=[OX, OY, OZ], pcb=[PX, PY, PZ, PCB_X, PCB_Y, PCB_T], parts=parts), open("v2_parts.json", "w"), indent=1)
    print("volume bak/deksel cm3:", round(bt.volume / 1000, 1), round(lt.volume / 1000, 1))
