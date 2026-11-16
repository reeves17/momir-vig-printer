# Case remix: battery version

A remix of the
[Momir Basic All-In-One MTG Printer](https://www.printables.com/model/1735878-momir-basic-all-in-one-mtg-printer)
by **streamie_weenie**, licensed **CC BY-NC-SA 4.0**. The remix files are under the same
license: credit the original, don't sell it, share remixes alike.

| Print | File | Notes |
|---|---|---|
| Lid | original `enclosure_lid.stl` (Printables, or `cad/vendor/` after running the script) | Unchanged. Printer cutout, TM1637 window and encoder hole. |
| Body | [`out/body_battery.stl`](out/body_battery.stl) | Remixed. Print it in the original orientation, open side up; no supports. |
| Battery clamp | [`out/battery_clamp.stl`](out/battery_clamp.stl) | Print as exported, flat face down. |

PETG or ABS/ASA is preferable because a battery lives inside; PLA is acceptable for a box kept
at room temperature.

## What changed in the body

![Cut-away](out/preview_inside.png)

- **Pi 4 bosses removed.** The floor under the printer is now free.
- **Pi 4 port cutouts in the back wall filled.**
- **Battery pocket** under the printer, 79 × 43 mm inside and 8 mm tall, with wire notches at
  both ends. Two posts (M2.5 heat-set inserts) hold the **battery clamp** across the cells.
  Fit a thin foam pad under the clamp if your holder is shorter than 21.5 mm.
- **Pi Zero 2 W standoffs** (M2.5 inserts) at the front left. Mount the board with the **GPIO
  header toward the front**: there is ~45 mm of headroom there, versus ~6 mm under the printer.
- **Charger cradle** at the back right. Two rails with lips hold the 2S USB-C charger board.
  Slide it in from inside until its USB-C port sits in the new slot in the back wall. A plug
  recess on the outside lets a USB-C cable seat fully through the 3 mm wall.
- **16 mm power-button hole** in the right wall, toward the front.
- The front-right floor is left flat for the BMS, the Pololu regulator and the capacitor. Fix
  them with VHB/foam tape.

| Back (USB-C) | Right (power button) | Top (layout) |
|---|---|---|
| ![](out/preview_back.png) | ![](out/preview_right.png) | ![](out/preview_top.png) |

## Before you print: measure two things

All dimensions are parameters at the top of [`remix.py`](remix.py).

1. **Charger board.** Board length, width and thickness go in `CHARGER`. Set
   `USBC_ABOVE_PCB_BOTTOM` to the height of the USB-C port's centre above the board's underside.
   The default, 2.85 mm, suits a port soldered on top of a 1.2 mm board.
2. **Printer depth** below the lid surface goes in `PRINTER_BOTTOM_Z`, which is 76 minus the
   depth. The default assumes 44 mm. The clamp's top sits at z = 28, so the printer must be no
   deeper than ~47 mm. The script warns if anything collides.

Then rebuild:

```bash
.venv/bin/pip install -e '.[cad]'
.venv/bin/python cad/remix.py      # writes cad/out/*.stl, prints any fit warnings
.venv/bin/python cad/preview.py    # re-renders the preview PNGs
```

## Assembly order

1. Press heat-set inserts into the Pi standoffs, the two clamp posts, the four lid corners and
   the lid's display posts.
2. Wire the battery side on the bench first (see the wiring diagram in
   [docs/hardware.md](../docs/hardware.md)): cells → BMS (B−, BM, B+) → P+/P−, then the charger to
   P+/P−. Charge the pack and check that it reads 8.4 V.
3. Fit the holder into the pocket and screw the clamp down over it.
4. Slide in the charger board. Fix the BMS, regulator and capacitor on the front-right floor
   with tape.
5. Mount the switch in the right wall. Run P+ → switch → fuse → printer and regulator.
6. Mount the Pi Zero. Connect the regulator's 5 V to pin 2 and GND to pin 6. Connect TXD
   (pin 8) to printer RX.
7. Mount the display and encoder in the lid and the printer in its cutout. Wire them to the
   Pi, then close up with the four corner screws.

## Not yet verified

- The remix has not been printed. The clearances come from the original STL plus the part
  dimensions in the parameters.
- The original files were measured from the copy in
  [MoritzHayden/momir-basic-printer](https://github.com/MoritzHayden/momir-basic-printer/tree/main/stl),
  which credits this Printables model as its source.
