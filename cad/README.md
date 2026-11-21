# Case

The case is the
[Momir Basic All-In-One MTG Printer](https://www.printables.com/model/1735878-momir-basic-all-in-one-mtg-printer)
by **streamie_weenie**, licensed **CC BY-NC-SA 4.0**. The remixes in this folder are under the
same license: credit the original, don't sell it, share remixes alike.

## What to print (current build: Pi 4, two wall plugs)

Print the **original body and lid, unchanged**. Download them from the Printables page, or run
`.venv/bin/python cad/remix.py` once, which saves them in `cad/vendor/`. Both print as
oriented without supports, and PLA is fine.

The original body already fits this build:

- Four standoffs for a Pi 4 (58 × 49 mm hole pattern). The Pi sits under the printer, with
  its GPIO header facing up.
- A 12 × 6.5 mm slot in the back wall, in line with the Pi 4's USB-C port. The official
  power supply plugs in from outside.
- A round 11.5 mm hole in the back wall for the DC5521 panel barrel jack, which brings in
  9 V for the printer.
- Three blind pockets on the inside of the back wall, clearing the Pi 4's micro-HDMI and
  audio ports. They don't go through, so they can't be seen from outside.

## Assembly order

1. Press M2.5 heat-set inserts into:
   - the 4 Pi standoffs
   - the 4 corner posts that take the lid screws
   - the lid's 4 display posts
2. Mount the panel jack in the round hole. Plug in the 9 V adapter and use a multimeter to
   find the + wire. Unplug it, then connect the jack to the printer's power cable (+ to +).
   Use the WAGOs, solder, or the plugs if they mate.
3. Screw the Pi 4 onto the standoffs, with the USB-C port toward the back-wall slot.
4. Wire the Pi to the printer:
   - Pi pin 8 (TXD) → printer RX, Pi pin 6 (GND) → printer GND; the printer's TX stays
     unconnected. This is for a TTL-mode printer; an RS232 one needs the MAX3232 converter
     from docs/hardware.md.

   Then wire the TM1637 display and the KY-040 knob, as in the wiring section of
   [docs/hardware.md](../docs/hardware.md).
5. Mount the display and knob in the lid, and the printer in its cutout. Close up with the
   four corner screws.
6. Plug in both adapters: 9 V into the jack, and the Pi supply into the USB-C slot.

## Remixes kept for other builds

`remix.py` rebuilds these from the original body. All dimensions are parameters at the top of
the file, and the script warns about collisions.

```bash
.venv/bin/pip install -e '.[cad]'
.venv/bin/python cad/remix.py      # writes cad/out/*.stl and prints fit warnings
.venv/bin/python cad/preview.py    # re-renders the preview PNGs
```

### `out/body_plugin.stl`: Pi Zero 2 W, one 9 V plug

This version is for when the Pi Zero 2 W is back in stock (expected around March 2027).

- The Pi 4 bosses are removed, and the Pi 4 port openings are filled.
- The 11.5 mm jack hole is kept.
- Pi Zero standoffs are added at the front, where there's room for the jumper wires.
- It needs a 5 V buck regulator fed from the 9 V line into the Pi's GPIO 5 V pin.

![Pi Zero body](out/preview_plugin_inside.png)

### `out/body_battery.stl` + `out/battery_clamp.stl`: battery power

- A 2 × 18650 pocket under the printer, with a clamp bar.
- A slide-in cradle for a 2S USB-C charger board, lined up with a new USB-C slot.
- A 16 mm power-button hole in the right wall.

The parts it needs are:

- 2 button-top 18650 cells
- a holder with a separate lead on each cell
- a 2S BMS
- a 1 A 2S USB-C charger
- a 5 V regulator for the Pi
- a 16 mm latching button

Measure the charger board before printing, and set `CHARGER` and `USBC_ABOVE_PCB_BOTTOM`
to match.

| Inside | Back | Right |
|---|---|---|
| ![](out/preview_battery_inside.png) | ![](out/preview_battery_back.png) | ![](out/preview_battery_right.png) |

## Not yet verified

- Neither remix has been printed. Their clearances come from the original STL plus the part
  dimensions in the parameters.
- The original files were measured from the copy in
  [MoritzHayden/momir-basic-printer](https://github.com/MoritzHayden/momir-basic-printer/tree/main/stl),
  which credits this Printables model as its source.
