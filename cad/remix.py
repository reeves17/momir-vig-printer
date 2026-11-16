"""Battery remix of the "Momir Basic All-In-One MTG Printer" case.

Original: https://www.printables.com/model/1735878-momir-basic-all-in-one-mtg-printer
by streamie_weenie, CC BY-NC-SA 4.0. This remix and its STLs are released under
the same license (non-commercial, share-alike, credit the original).

The current build (Pi 4, two wall plugs) prints the ORIGINAL body and lid unchanged.
This script generates two alternative bodies (the lid is used unmodified for both):
  * body_plugin: Pi Zero 2 W on one 9 V plug through the designer's power-jack
    hole. Pi 4 bosses removed, Pi 4 port cutouts filled, Pi Zero standoffs at
    the front.
  * body_battery: Pi 4 bosses removed; old Pi 4 port cutouts in the back wall filled;
    battery pocket for a 2x18650 holder under the printer, with two posts for a
    clamp bar; Pi Zero 2 W standoffs at front-left; a slide-in cradle for a 2S
    USB-C charger board whose port lines up with a new slot in the back wall;
    a 16 mm power-button hole in the right wall.
  * battery_clamp: bar that screws onto the two posts and holds the holder down.

Run:  .venv/bin/python cad/remix.py        (needs: pip install -e '.[cad]')
Outputs go to cad/out/. The originals are downloaded into cad/vendor/ once.

All dimensions are mm in the original body's coordinate frame:
  x = left/right (+x is the right side seen from the front),
  y = front (display side, small y) to back (large y),
  z = up; the floor's top surface is z = 3.
Change the parameters below to match the parts you actually bought.
"""

from __future__ import annotations

import struct
import sys
import urllib.request
from pathlib import Path

import manifold3d as m3
import numpy as np

HERE = Path(__file__).resolve().parent
VENDOR = HERE / "vendor"
OUT = HERE / "out"
SOURCES = {
    "enclosure_body.stl": "https://raw.githubusercontent.com/MoritzHayden/momir-basic-printer/main/stl/enclosure_body.stl",
    "enclosure_lid.stl": "https://raw.githubusercontent.com/MoritzHayden/momir-basic-printer/main/stl/enclosure_lid.stl",
}

# --------------------------------------------------------------------------- measured from the original body
FLOOR = 3.0                              # top of floor
IN_X0, IN_X1 = -56.4, 60.6               # inner faces of left / right walls (side walls are 6 mm thick)
IN_Y0, IN_Y1 = 5.1, 93.1                 # inner faces of front / back walls (3 mm thick)
OUT_X1, OUT_Y1 = 66.6, 96.1              # outer faces of right wall / back wall
PRINTER_XY = (-36.9, 32.9, 41.1, 86.9)   # lid's printer cutout projected into the body
PRINTER_BOTTOM_Z = 32.0                  # lid top (z 76) minus a 44 mm deep printer; CHECK yours

# --------------------------------------------------------------------------- parts you buy (edit to match)
# 2x18650 cells side by side. The BMS needs the midpoint between the cells, so use a 2-slot holder
# with a separate lead on each cell (e.g. NKON 77.5 x 40.5 x 21.5) or two single-cell holders (~21 wide each).
HOLDER = (78.0, 42.0, 21.5)              # length (x), width (y), height (z)
HOLDER_CLEARANCE = 0.6
HOLDER_CENTER = (-3.0, 65.4)             # pocket centre (x, y), under the printer

# Raspberry Pi Zero 2 W: 65 x 30 board, M2.5 holes 58 x 23, 3.5 mm in from the edges
PI_ORIGIN = (-50.0, 6.0)                 # board's front-left corner (x, y); put the GPIO header toward the front
PI_STANDOFF_H = 4.0

# 2S USB-C boost charger board (e.g. 2S 8.4V 1A "Type-C" module, IP2326-class). Measure yours.
CHARGER = (25.0, 18.0, 1.2)              # board length (y, toward the wall), width (x), PCB thickness
CHARGER_X = 50.5                         # centre line of the board / USB-C port
CHARGER_SEAT = 2.0                       # board bottom sits this far above the floor
USBC_ABOVE_PCB_BOTTOM = 2.85             # port centre above the PCB's bottom face (top-mount receptacle)
USBC_SLOT = (9.6, 3.9)                   # through-slot for the receptacle
USBC_PLUG_RECESS = (12.8, 6.8, 2.5)      # outer recess for the plug overmold (w, h, depth)

# 16 mm latching metal push button through the right wall
SWITCH_HOLE_D = 16.3
SWITCH_YZ = (20.0, 30.0)

M25_INSERT_HOLE = 3.4                    # same as the original's heat-set insert holes
SEG = 64                                 # circle resolution


# --------------------------------------------------------------------------- helpers
def box(x0, y0, z0, x1, y1, z1) -> m3.Manifold:
    return m3.Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def cyl_z(x, y, z0, h, d) -> m3.Manifold:
    return m3.Manifold.cylinder(h, d / 2, d / 2, SEG).translate((x, y, z0))


def cyl_x(x0, length, y, z, d) -> m3.Manifold:
    return m3.Manifold.cylinder(length, d / 2, d / 2, SEG).rotate((0, 90, 0)).translate((x0, y, z))


def stadium_y(xc, zc, w, h, y0, y1) -> m3.Manifold:
    """Rounded slot in the x-z plane, extruded along y from y0 to y1."""
    r = h / 2
    ends = [m3.Manifold.cylinder(y1 - y0, r, r, SEG).rotate((-90, 0, 0)).translate((xc + dx, y0, zc))
            for dx in (-(w / 2 - r), w / 2 - r)]
    return m3.Manifold.batch_hull(ends)


def fetch_originals() -> None:
    VENDOR.mkdir(exist_ok=True)
    for name, url in SOURCES.items():
        p = VENDOR / name
        if not p.exists():
            print(f"downloading {name}")
            req = urllib.request.Request(url, headers={"User-Agent": "momir-vig-printer-cad"})
            p.write_bytes(urllib.request.urlopen(req, timeout=60).read())


def load_stl(path: Path) -> m3.Manifold:
    b = path.read_bytes()
    n = struct.unpack("<I", b[80:84])[0]
    rec = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    v = np.frombuffer(b, dtype=rec, count=n, offset=84)["v"].reshape(-1, 3).astype(np.float64)
    uniq, inv = np.unique(np.round(v, 4), axis=0, return_inverse=True)
    mesh = m3.Mesh(vert_properties=uniq.astype(np.float32), tri_verts=inv.reshape(-1, 3).astype(np.uint32))
    solid = m3.Manifold(mesh)
    if solid.status() != m3.Error.NoError:
        raise ValueError(f"{path.name} is not a closed solid: {solid.status()}")
    return solid


def save_stl(solid: m3.Manifold, path: Path) -> None:
    mesh = solid.to_mesh()
    verts = np.asarray(mesh.vert_properties)[:, :3]
    tris = np.asarray(mesh.tri_verts)
    p = verts[tris]
    normals = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-12)
    rec = np.zeros(len(tris), dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))
    rec["n"], rec["v"] = normals, p
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"Momir printer battery remix (CC BY-NC-SA 4.0)".ljust(80, b" "))
        f.write(struct.pack("<I", len(tris)))
        f.write(rec.tobytes())


# --------------------------------------------------------------------------- features
POST_D = 6.0


def clamp_post_positions():
    """Posts sit just outside the holder on its long sides, merged into the pocket walls."""
    cx, cy = HOLDER_CENTER
    off = HOLDER[1] / 2 + HOLDER_CLEARANCE + POST_D / 2
    return [(cx, cy - off), (cx, cy + off)]


def clamp_top_z() -> float:
    return FLOOR + HOLDER[2] + 0.5          # underside of the clamp bar


def battery_pocket() -> m3.Manifold:
    cx, cy = HOLDER_CENTER
    L, W, _ = HOLDER
    c = HOLDER_CLEARANCE
    ix0, ix1 = cx - L / 2 - c, cx + L / 2 + c
    iy0, iy1 = cy - W / 2 - c, cy + W / 2 + c
    t, h = 2.0, 8.0
    walls = box(ix0 - t, iy0 - t, FLOOR, ix1 + t, iy1 + t, FLOOR + h) - box(ix0, iy0, FLOOR - 1, ix1, iy1, FLOOR + h + 1)
    # wire exits in both end walls
    for x in (ix0 - t - 1, ix1 - 1):
        walls -= box(x, cy - 7, FLOOR + 1.5, x + t + 2, cy + 7, FLOOR + h + 1)
    posts = m3.Manifold()
    for (px, py) in clamp_post_positions():
        posts += cyl_z(px, py, FLOOR, clamp_top_z() - FLOOR, POST_D)
    solid = walls + posts
    for (px, py) in clamp_post_positions():
        solid -= cyl_z(px, py, clamp_top_z() - 6.0, 6.5, M25_INSERT_HOLE)
    # keep everything inside the box (the rear post may touch the back wall)
    return solid ^ box(IN_X0, IN_Y0, FLOOR - 0.01, IN_X1, IN_Y1 + 0.01, 60)


def pi_standoffs() -> m3.Manifold:
    x0, y0 = PI_ORIGIN
    s = m3.Manifold()
    holes = m3.Manifold()
    for dx in (3.5, 61.5):
        for dy in (3.5, 26.5):
            s += cyl_z(x0 + dx, y0 + dy, FLOOR, PI_STANDOFF_H, 6.0)
            holes += cyl_z(x0 + dx, y0 + dy, FLOOR + 0.8, PI_STANDOFF_H, M25_INSERT_HOLE)
    return s - holes


def charger_cradle():
    """Two rails with lips; the board slides toward the back wall until its port enters the slot."""
    L, W, T = CHARGER
    x0, x1 = CHARGER_X - W / 2 - 0.3, CHARGER_X + W / 2 + 0.3
    y0, y1 = IN_Y1 - L - 1.0, IN_Y1
    z_seat = FLOOR + CHARGER_SEAT
    rail_w, lip = 2.0, 1.0
    solid = m3.Manifold()
    for side in (-1, 1):
        xo = x0 - rail_w if side < 0 else x1
        xi = x0 if side < 0 else x1 - lip
        solid += box(xo, y0, FLOOR, xo + rail_w, y1, z_seat + T + 0.3 + 1.2)        # rail wall
        solid += box(min(xi, xi + lip), y0, FLOOR, max(xi, xi + lip), y1, z_seat)    # seat ledge
        solid += box(min(xi, xi + lip), y0, z_seat + T + 0.3, max(xi, xi + lip), y1, z_seat + T + 0.3 + 1.2)  # lip
    cut = m3.Manifold()
    zc = z_seat + USBC_ABOVE_PCB_BOTTOM
    cut += stadium_y(CHARGER_X, zc, *USBC_SLOT, IN_Y1 - 0.5, OUT_Y1 + 0.5)
    rw, rh, rd = USBC_PLUG_RECESS
    cut += stadium_y(CHARGER_X, zc, rw, rh, OUT_Y1 - rd, OUT_Y1 + 0.5)
    return solid, cut


def switch_hole() -> m3.Manifold:
    y, z = SWITCH_YZ
    return cyl_x(IN_X1 - 1, OUT_X1 - IN_X1 + 2, y, z, SWITCH_HOLE_D)


def build_body(body: m3.Manifold) -> m3.Manifold:
    # 1. remove the Pi 4 bosses (they are only ~2.5 mm tall and sit under the printer)
    body -= box(-40, 30, FLOOR, 40, IN_Y1 - 0.5, FLOOR + 6)
    # 2. fill the Pi 4 port cutouts in the back wall
    body += box(-30, IN_Y1, FLOOR, 56, OUT_Y1, 18)
    # 3. new features
    cradle, usb_cut = charger_cradle()
    body += battery_pocket() + pi_standoffs() + cradle
    body -= usb_cut + switch_hole()
    return body


JACK_HOLE_X = (40.5, 52.0)   # the designer's power-jack opening in the back wall (kept in the plugged-in body)


def build_body_plugin(body: m3.Manifold) -> m3.Manifold:
    """Plugged-in variant: the original body with a Pi Zero 2 W instead of a Pi 4.

    Keeps the designer's power-jack hole; removes the Pi 4 bosses; fills the Pi 4
    port cutouts (USB-C, 2x micro-HDMI, audio); adds Pi Zero standoffs at the front.
    """
    body -= box(-40, 30, FLOOR, 40, IN_Y1 - 0.5, FLOOR + 6)
    body += box(-30, IN_Y1, FLOOR, JACK_HOLE_X[0] - 4.0, OUT_Y1, 18)
    return body + pi_standoffs()


def build_clamp() -> m3.Manifold:
    (ax, ay), (bx, by) = clamp_post_positions()
    span = by - ay
    bar = box(-6, -5, 0, 6, span + 5, 3.0)
    bar += box(-6, 6, -1.0, 6, span - 6, 0.01)      # pressure rib under the bar
    for y in (0, span):
        bar -= cyl_z(0, y, -2, 6, 2.8)
        bar -= cyl_z(0, y, 1.6, 2, 5.0)              # countersink-ish head recess
    # flip so the flat top lies on the print bed and the rib points up
    return bar.rotate((180, 0, 0)).translate((0, span, 3.0))


def check_fit() -> list:
    """Clearance checks between the new parts and the printer / walls. Returns warnings."""
    warn = []
    clamp_top = clamp_top_z() + 3.0
    if clamp_top > PRINTER_BOTTOM_Z - 1.0:
        warn.append(f"clamp bar top z={clamp_top:.1f} is within 1 mm of the printer bottom z={PRINTER_BOTTOM_Z}")
    cx, cy = HOLDER_CENTER
    if cx - HOLDER[0] / 2 - 3 < IN_X0 or cx + HOLDER[0] / 2 + 3 > CHARGER_X - CHARGER[1] / 2 - 2.5:
        warn.append("battery pocket collides with a side wall or the charger cradle")
    px, py = PI_ORIGIN
    front_post_y = clamp_post_positions()[0][1] - POST_D / 2
    if py + 30 > front_post_y - 0.5 and px + 65 > cx - POST_D / 2:
        warn.append("Pi Zero overlaps the front clamp post")
    back_post_y = clamp_post_positions()[1][1] + POST_D / 2
    if back_post_y > IN_Y1 + 0.01:
        warn.append(f"rear clamp post (to y={back_post_y:.1f}) runs into the back wall (y={IN_Y1})")
    if px < IN_X0 + 2:
        warn.append("Pi Zero too close to the left wall for the SD card")
    return warn


def main() -> int:
    fetch_originals()
    body = load_stl(VENDOR / "enclosure_body.stl")
    parts = (
        ("body_plugin.stl", build_body_plugin(body)),
        ("body_battery.stl", build_body(body)),
        ("battery_clamp.stl", build_clamp()),
    )
    for name, solid in parts:
        if solid.status() != m3.Error.NoError:
            print(f"{name}: {solid.status()}", file=sys.stderr)
            return 1
        save_stl(solid, OUT / name)
        print(f"{OUT / name}  volume {solid.volume() / 1000:.1f} cm3, bbox {[round(v, 1) for v in solid.bounding_box()]}")
    for w in check_fit():
        print("WARNING:", w)
    return 0


if __name__ == "__main__":
    sys.exit(main())
