"""Render PNG previews of the remixed body with stand-in boxes for the parts inside.

    .venv/bin/python cad/preview.py      -> cad/out/preview_*.png

A tiny flat-shaded painter's-algorithm renderer (Pillow + numpy); good enough to
eyeball fit, not a CAD viewer.
"""

from __future__ import annotations

import sys
from pathlib import Path

import manifold3d as m3
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import remix as R  # noqa: E402

OUT = R.OUT


def tris_of(solid: m3.Manifold):
    mesh = solid.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3].astype(np.float64)
    return v[np.asarray(mesh.tri_verts)]


def view_matrix(az: float, el: float) -> np.ndarray:
    a, e = np.radians(az), np.radians(el)
    rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    rx = np.array([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]])
    return rx @ rz


def render(items, az, el, path: Path, size=900, title=""):
    """items: list of (triangles[n,3,3], rgb). Orthographic z-buffer render.

    az: camera azimuth in degrees (0 = from the front, 90 = from the right, 180 = from the back);
    el: camera elevation in degrees above the horizon.
    """
    M = view_matrix(-az, 0)
    e = np.radians(el)
    tilt = np.array([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]])
    M = tilt @ M
    allp = np.concatenate([t.reshape(-1, 3) for t, _ in items]) @ M.T
    lo, hi = allp[:, [0, 2]].min(0), allp[:, [0, 2]].max(0)
    scale = (size - 60) / max(hi - lo)
    light = np.array([0.4, -0.6, 0.7]); light /= np.linalg.norm(light)
    img = np.full((size, size, 3), 248, np.uint8)
    zbuf = np.full((size, size), np.inf)
    for tris, rgb in items:
        p = tris @ M.T
        n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        shade = 0.4 + 0.6 * np.abs(n @ light)
        sx = 30 + (p[:, :, 0] - lo[0]) * scale
        sy = size - 30 - (p[:, :, 2] - lo[1]) * scale
        dz = p[:, :, 1]
        for k in range(len(p)):
            x0, x1 = int(max(0, np.floor(sx[k].min()))), int(min(size - 1, np.ceil(sx[k].max())))
            y0, y1 = int(max(0, np.floor(sy[k].min()))), int(min(size - 1, np.ceil(sy[k].max())))
            if x1 < x0 or y1 < y0:
                continue
            xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            (ax, bx, cx), (ay, by, cy) = sx[k], sy[k]
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-9:
                continue
            w0 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den
            w1 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / den
            w2 = 1 - w0 - w1
            inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not inside.any():
                continue
            z = w0 * dz[k, 0] + w1 * dz[k, 1] + w2 * dz[k, 2]
            sub = zbuf[y0:y1 + 1, x0:x1 + 1]
            win = inside & (z < sub)
            sub[win] = z[win]
            img[y0:y1 + 1, x0:x1 + 1][win] = [int(c * shade[k]) for c in rgb]
    im = Image.fromarray(img)
    if title:
        ImageDraw.Draw(im).text((12, 10), title, fill=(30, 30, 30))
    im.save(path)
    print(path)


def phantoms():
    b = R.box
    cx, cy = R.HOLDER_CENTER
    L, W, H = R.HOLDER
    px, py = R.PI_ORIGIN
    x0, y0, x1, y1 = R.PRINTER_XY
    cl, cw, ct = R.CHARGER
    clamp = R.build_clamp().rotate((180, 0, 0))   # back to "rib down"
    (ax, ay), _ = R.clamp_post_positions()
    bb = clamp.bounding_box()
    clamp = clamp.translate((ax - 0, ay - bb[1] - 5 + 0, R.clamp_top_z() - bb[2] + 0 - 1.0))
    return [
        (b(cx - L / 2, cy - W / 2, R.FLOOR, cx + L / 2, cy + W / 2, R.FLOOR + H), (70, 120, 200)),          # 2x18650 holder
        (b(px, py, R.FLOOR + R.PI_STANDOFF_H, px + 65, py + 30, R.FLOOR + R.PI_STANDOFF_H + 1.4), (40, 150, 70)),  # Pi Zero 2 W
        (b(px + 7, py + 1, R.FLOOR + R.PI_STANDOFF_H + 1.4, px + 58, py + 6, R.FLOOR + R.PI_STANDOFF_H + 10), (20, 20, 20)),  # header
        (b(R.CHARGER_X - cw / 2, R.IN_Y1 - cl, R.FLOOR + R.CHARGER_SEAT, R.CHARGER_X + cw / 2, R.IN_Y1,
           R.FLOOR + R.CHARGER_SEAT + ct), (200, 60, 60)),                                                     # charger board
        (b(x0, y0, R.PRINTER_BOTTOM_Z, x1, y1, 76.0), (235, 175, 60)),                                       # printer
        (clamp, (120, 120, 130)),
    ]


def cutaway(body):
    """Drop the front and right walls above the floor so the inside is visible."""
    return (body - R.box(-80, -10, R.FLOOR + 0.01, 90, R.IN_Y0 + 0.01, 90)
            - R.box(R.IN_X1 - 0.01, -10, R.FLOOR + 0.01, 90, 110, 90))


def main():
    grey = (205, 205, 210)
    ph = [(tris_of(s), c) for s, c in phantoms()]
    holder, pi, header, charger, printer, clamp = ph

    # plugged-in variant (current build)
    plug = R.load_stl(R.OUT / "body_plugin.stl")
    reg = (tris_of(R.box(25, 10, R.FLOOR, 43, 30, R.FLOOR + 4)), (150, 60, 160))   # Pololu regulator (taped)
    render([(tris_of(cutaway(plug)), grey), pi, header, printer, reg], 40, 28, OUT / "preview_plugin_inside.png",
           title="plugged-in: Pi Zero (green), 5 V regulator (purple), printer (orange); jack hole in back wall")
    render([(tris_of(plug), grey)], 180, 10, OUT / "preview_plugin_back.png",
           title="plugged-in back: original 11.5 mm power-jack hole, Pi 4 port holes filled")

    # battery variant (possible upgrade)
    body = R.load_stl(R.OUT / "body_battery.stl")
    body_t = tris_of(body)
    render([(body_t, grey), holder, pi, header, charger, clamp], 0, 89.9, OUT / "preview_battery_top.png",
           title="battery top (front at bottom): holder (blue), Pi Zero (green), charger (red), clamp (grey)")
    render([(tris_of(cutaway(body)), grey)] + ph, 40, 28, OUT / "preview_battery_inside.png",
           title="battery cut-away from front-right; printer (orange) hangs from the lid")
    render([(body_t, grey)], 180, 10, OUT / "preview_battery_back.png", title="battery back: USB-C charge port")
    render([(body_t, grey)], 90, 10, OUT / "preview_battery_right.png", title="battery right side: 16 mm power button")
    render([(tris_of(R.build_clamp()), (120, 120, 130))], 30, 35, OUT / "preview_battery_clamp.png", size=500,
           title="battery clamp (print as shown)")


if __name__ == "__main__":
    main()
