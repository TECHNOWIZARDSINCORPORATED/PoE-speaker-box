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

The board layout below is an ASSUMPTION that follows layoutregels-v1 §3
(connectors on one long edge). Update PARTS once the PCB is laid out; cut-outs,
vents and the lid follow automatically.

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

# wall: 'bottom' (y = 0, cable side). Parts without wall are internal.
PARTS = [
    dict(n="RJ45 PoE magjack HR871150C", c="#c3c6cb", x=7,  y=-0.2, w=16, d=21.2, h=13.3, wall="bottom", metal=0.9, hot=0),
    dict(n="Speakerklem DB126V-5.0-4P",  c="#2f8f4e", x=47, y=-0.5, w=20, d=7.7, h=10.5, wall="bottom"),
    dict(n="Bruggelijkrichters + TVS",   c="#141414", x=7,  y=23, w=10, d=8, h=2.4),
    dict(n="SDAPO DP9900M-12V",          c="#2a5d8f", x=7,  y=33, w=21.2, d=14, h=13.4, hot=1),
    dict(n="Elco 470 uF",                c="#2f3b4d", x=30, y=37, w=10, d=10, h=10.5, cyl=True),
    dict(n="Buck 3,3 V",                 c="#101114", x=42, y=42, w=5, d=4, h=1.6),
    dict(n="Spoel 68 uH",                c="#2a2a2a", x=42, y=35, w=5, d=5, h=4.0),
    dict(n="ESP32-S3-WROOM-1-N8R8",      c="#c9ccd1", x=26, y=1,  w=18, d=25.5, h=3.1, metal=0.9),
    dict(n="W5500",                      c="#101114", x=33, y=27, w=7, d=7, h=1.6),
    dict(n="DIP mono/stereo",            c="#c23b3b", x=44, y=27, w=4, d=7, h=2.5),
    dict(n="TAS5805M",                   c="#101114", x=55, y=38, w=9.7, d=6.4, h=1.2, hot=1),
    dict(n="Spoel 10 uH", c="#2a2a2a", x=52,   y=10, w=7.1, d=6.6, h=3.0),
    dict(n="Spoel 10 uH", c="#2a2a2a", x=59.5, y=10, w=7.1, d=6.6, h=3.0),
    dict(n="Spoel 10 uH", c="#2a2a2a", x=52,   y=18, w=7.1, d=6.6, h=3.0),
    dict(n="Spoel 10 uH", c="#2a2a2a", x=59.5, y=18, w=7.1, d=6.6, h=3.0),
    dict(n="Serviceheader UART (J3)",    c="#101114", x=56, y=28, w=12.7, d=2.5, h=8.5),
]

# ---------------- enclosure ----------------
WALL, FLOOR, LID = 2.2, 2.0, 2.0
GAP = 1.0
STANDOFF_H = 4.0
TOP_CLEAR = 2.0
CUT_CLEAR = 0.6
SLOT_W, SLOT_PITCH = 1.6, 4.0
CORNER_R = 5.0

# rails / keyholes
RAIL_W, RAIL_H = 10.0, 4.0
RAIL_INSET = 7.0           # outer edge of box to outer edge of rail
KH_ENTRY, KH_SHAFT, KH_HEAD_CH = 8.0, 4.2, 8.4
KH_FACE = 1.5              # rail-face layer the shaft slides in
KH_TRAVEL = 8.0            # entry centre to slot end
VHB_DEPTH = 0.4

IX, IY = PCB_X + 2 * GAP, PCB_Y + 2 * GAP
TALLEST = max(p["h"] for p in PARTS)
INNER_H = STANDOFF_H + PCB_T + TALLEST + TOP_CLEAR
OX, OY, OZ = IX + 2 * WALL, IY + 2 * WALL, FLOOR + INNER_H
PX, PY, PZ = WALL + GAP, WALL + GAP, FLOOR + STANDOFF_H + PCB_T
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
    # floor slots between the rails, low and high (air gap behind = second chimney)
    fx0, fx1 = RAIL_X[0] + RAIL_W + 2, RAIL_X[1] - 2
    for yy in (WALL + 3, OY - WALL - 3 - 10):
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


def hexgrid(x0, y0, w, d, hole=2.6, pitch=3.6):
    holes, row, y = [], 0, y0 + hole / 2
    while y + hole / 2 <= y0 + d:
        x = x0 + hole / 2 + (pitch / 2 if row % 2 else 0)
        while x + hole / 2 <= x0 + w:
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
    # hex outlet over the hot zone (top band of the board)
    cuts += hexgrid(WALL + 8, OY - WALL - 17, OX - 2 * WALL - 16, 14)
    # screwdriver slot over the speaker-terminal screws
    j2 = next(p for p in PARTS if p["n"].startswith("Speakerklem"))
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
            if a["x"] < b["x"] + b["w"] and b["x"] < a["x"] + a["w"] and a["y"] < b["y"] + b["d"] and b["y"] < a["y"] + a["d"]:
                msgs.append(f"overlap: {a['n']} / {b['n']}")
    for hx, hy in HOLES:
        for p in PARTS:
            if p["x"] - 2.75 < hx < p["x"] + p["w"] + 2.75 and p["y"] - 2.75 < hy < p["y"] + p["d"] + 2.75:
                msgs.append(f"montagegat ({hx},{hy}) onder {p['n']}")
    return msgs


if __name__ == "__main__":
    for m in check_layout():
        print("LET OP:", m)
    print(f"Buitenmaat: {OX:.1f} x {OY:.1f} x {OZ + LID + RAIL_H:.1f} mm incl. rails "
          f"(kast {OZ + LID:.1f}, binnenhoogte {INNER_H:.1f})")
    print(f"Keyholes: hart-op-hart {RAIL_X[1] - RAIL_X[0]:.1f} mm, schroefpositie {OY - 9:.1f} mm boven onderkant")
    bt, lt = tm(base()), tm(lid())
    assert bt.is_watertight and lt.is_watertight, "mesh niet waterdicht"
    bt.export("v2_bak.stl"); lt.export("v2_deksel.stl")
    tm(lid(True)).export("/tmp/v2_deksel_assembled.stl")
    parts = [dict(p, X=PX + p["x"], Y=PY + p["y"], Z=PZ) for p in PARTS]
    json.dump(dict(size=[OX, OY, OZ], pcb=[PX, PY, PZ, PCB_X, PCB_Y, PCB_T], parts=parts), open("v2_parts.json", "w"), indent=1)
    print("volume bak/deksel cm3:", round(bt.volume / 1000, 1), round(lt.volume / 1000, 1))
