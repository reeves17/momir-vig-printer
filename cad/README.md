# Case remix

A remix of the
[Momir Basic All-In-One MTG Printer](https://www.printables.com/model/1735878-momir-basic-all-in-one-mtg-printer)
by **streamie_weenie**, licensed **CC BY-NC-SA 4.0**. The remix files are under the same
license: credit the original, don't sell it, share remixes alike.

## What to print (plugged-in build)

| Print | File | Notes |
|---|---|---|
| Lid | original `enclosure_lid.stl` (Printables, or `cad/vendor/` after running the script) | Unchanged. Printer cutout, TM1637 window and encoder hole. |
| Body | [`out/body_plugin.stl`](out/body_plugin.stl) | Print in the original orientation, open side up; no supports. PLA is fine. |

![Plugged-in body, cut away](out/preview_plugin_inside.png)

Changes from the original body:

- **Pi 4 bosses removed.** The floor under the printer is clear.
- **Pi 4 port cutouts filled.** That covers the USB-C, two micro-HDMI and audio holes. The
  **round 11.5 mm power-jack hole is kept** for the designer's panel barrel jack.
- **Pi Zero 2 W standoffs** (M2.5 heat-set inserts) at the front left. Mount the board with
  the **GPIO header toward the front**: there is about 45 mm of headroom there for the jumper
  wires, versus about 6 mm under the printer.
- The front-right floor is flat. Stick the Pololu regulator and the capacitor there with
  foam or VHB tape.

![Back](out/preview_plugin_back.png)

## Assembly order

1. Press heat-set inserts into the 4 Pi standoffs, the 4 lid corners and the lid's display
   posts.
2. Mount the barrel jack in the back wall. Solder the jack, the Pololu regulator, the
   capacitor and the printer power lead together, following the wiring diagram in
   [docs/hardware.md](../docs/hardware.md).
3. Plug in the adapter and check the Pololu output reads 5.0 V. Unplug it again.
4. Mount the Pi Zero and wire 5 V/GND from the regulator to pins 2 and 6, then TXD (pin 8)
   to the printer's RX.
5. Mount the display and encoder in the lid and the printer in its cutout. Wire them to the
   Pi, then close up with the four corner screws.

## Rebuilding the STLs

All dimensions are parameters at the top of [`remix.py`](remix.py). If your printer hangs
deeper than about 47 mm below the lid surface, set `PRINTER_BOTTOM_Z`; the script warns if
anything collides.

```bash
.venv/bin/pip install -e '.[cad]'
.venv/bin/python cad/remix.py      # writes cad/out/*.stl, prints any fit warnings
.venv/bin/python cad/preview.py    # re-renders the preview PNGs
```

## Battery variant (possible upgrade)

`out/body_battery.stl` and `out/battery_clamp.stl` make a battery version. It adds:

- a 2 × 18650 pocket under the printer, with a clamp bar;
- a slide-in cradle for a 2S USB-C charger board, lined up with a USB-C slot in the back wall;
- a 16 mm power-button hole in the right wall.

The parts it needs are listed at the end of [docs/hardware.md](../docs/hardware.md). Before
printing it, measure the charger board and set `CHARGER` and `USBC_ABOVE_PCB_BOTTOM`.

| Inside | Back | Right |
|---|---|---|
| ![](out/preview_battery_inside.png) | ![](out/preview_battery_back.png) | ![](out/preview_battery_right.png) |

## Not yet verified

- Neither remix has been printed. The clearances come from the original STL plus the part
  dimensions in the parameters.
- The original files were measured from the copy in
  [MoritzHayden/momir-basic-printer](https://github.com/MoritzHayden/momir-basic-printer/tree/main/stl),
  which credits this Printables model as its source.
