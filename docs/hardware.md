# Hardware: plugged-in all-in-one build

One box holds the printer, the knob and display, and a Pi Zero 2 W. A single 9 V wall adapter
plugs into the back. The case is the
[Momir Basic All-In-One MTG Printer](https://www.printables.com/model/1735878-momir-basic-all-in-one-mtg-printer)
by streamie_weenie (CC BY-NC-SA 4.0), with a small remix of the body to suit a Pi Zero. For
printing and assembly, see [cad/README.md](../cad/README.md).

## Design decisions

- **Mains power, one cable.** A 9 V adapter feeds the printer directly. A small 5 V regulator
  inside powers the Pi from the same 9 V, so only one adapter is needed. This matches the case
  designer's setup, which used a 9 V supply and a panel power jack. Going battery-free cuts
  about 8 parts. The battery design is kept as a possible upgrade at the end of this doc.
- **Printer: Maikrt micro panel printer, 5–9 V, TTL.** It fits the lid cutout, and the designer
  runs it on 9 V. Maikrt also sells a 12–24 V version and RS232-only versions. Neither works
  here, so check before buying.
- **Display: TM1637 six-digit 7-segment**, in the lid as designed. It can show the mana value
  and pool size, for example `3 4533`. **Input:** KY-040 rotary encoder; press the knob to
  print.
- **Controller: Raspberry Pi Zero 2 W.** It is cheaper and smaller than the designer's Pi 4B
  and runs the same Pi OS and Python. The remixed body moves it to the front of the floor,
  where there's headroom for the GPIO wires.

## Shopping list

Prices are rough 2026 US street prices; check them when you order. Links marked *designer* are
the case designer's own picks from the Printables page.

### The printer and electronics

| # | Part | Qty | Notes | ≈ Price |
|---|---|---|---|---|
| 1 | **Maikrt micro thermal printer, 58 mm, 5–9 V, TTL** ([designer](https://a.co/d/084x9ME8)) | 1 | Choose the **TTL** option. If the listing says 12–24 V or only RS232, ask the seller for the 5–9 V TTL version ([Maikrt sells both](https://www.desertcart.ae/products/477964540-maikrt-embedded-thermal-printer-1224v-micro-thermal-receipt-printer-serial.md)). Read the label when it arrives. | $25–35 |
| 2 | 57 × 30 mm thermal paper rolls | 1 pack | BPA-free or phenol-free if you can get it | $8–12 |
| 3 | [Raspberry Pi Zero 2 W](https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/), **with soldered header** ("WH") | 1 | From an approved reseller | $15–21 |
| 4 | microSD card, 32 GB, high-endurance (SanDisk High Endurance / Samsung PRO Endurance) | 1 | Copes better with being unplugged without a shutdown | $8–12 |
| 5 | TM1637 six-digit 7-segment display ([designer](https://a.co/d/0i4ZHFOE)) | 1 | Fits the lid window | $5–8 |
| 6 | KY-040 rotary encoder module and knob ([designer](https://a.co/d/0fwzslud)) | 1 | Multi-packs are fine | $5–8 |

### Power

| # | Part | Qty | Notes | ≈ Price |
|---|---|---|---|---|
| 7 | 9 V wall adapter, **at least 2 A (3 A is better)**, 5.5 × 2.1 mm plug ([designer](https://a.co/d/09h011AU)) | 1 | The printer draws up to about 2 A while printing, plus about 0.3 A for the Pi. Check the rating on the designer's link. | $9–14 |
| 8 | Panel-mount barrel jack with leads ([designer's "JST to barrel power jack"](https://a.co/d/06h4u6wR)) | 1 | Goes in the round 11.5 mm hole in the back wall | $5–8 |
| 9 | [Pololu D24V22F5](https://www.pololu.com/product/2858) 5 V 2.5 A step-down regulator | 1 | Turns 9 V into 5 V for the Pi | $10–13 |
| 10 | 1000 µF 16 V electrolytic capacitor | 1 | Across the printer's power input to smooth print-head spikes. Cheap insurance. | $1–3 |

### Build supplies

| # | Part | Qty | Notes | ≈ Price |
|---|---|---|---|---|
| 11 | M2.5 heat-set insert and screw kit (inserts fit the case's 3.4 mm holes) | ~12 of each | 4 lid corners, 4 display, 4 Pi Zero | $10–15 |
| 12 | Female-female jumper wires and a little 22 AWG wire | — | Jumpers for signals, 22 AWG for 9 V | $8–10 |
| 13 | Filament, about 130 g (PLA is fine) | — | Body + lid | — |

### Tools (if you don't have them)

- **Soldering iron:** for the regulator's pins and the jack and printer power wires. It also
  presses the heat-set inserts in.
- **Multimeter:** check that the regulator outputs 5.0 V before connecting the Pi.

The parts come to roughly **$105–140** plus filament.

## Wiring

```
POWER
  9 V adapter ── panel jack (+) ──┬── printer VH (+)      [1000 µF cap across VH and GND]
                                  └── Pololu VIN ── Pololu 5V OUT ── Pi pin 2 (5V)
  panel jack (−) ── common ground: printer GND, Pololu GND, Pi pin 6

SIGNALS
  Pi pin 8 (GPIO14 / TXD) ── printer RX (TTL)   printer TX: leave unconnected (idles at 5 V)
  TM1637: CLK ─ pin 16 (GPIO23), DIO ─ pin 18 (GPIO24), VCC ─ pin 1 (3.3 V), GND ─ pin 9
  KY-040: CLK ─ pin 11 (GPIO17), DT ─ pin 13 (GPIO27), SW ─ pin 15 (GPIO22), + ─ pin 17 (3.3 V), GND ─ pin 14
```

- Never power the printer from the Pi's 5 V pins; it draws far more than the Pi can supply.
- Measure the Pololu output (5.0 V) before connecting the Pi. Check the printer label says 5–9 V
  before connecting the 9 V adapter.
- These GPIO pins are the defaults the software will use in stage 3.
- There is no power switch: unplug the adapter to turn it off. Stage 5 makes the Pi's SD card
  safe to unplug. Until then, use the shutdown action that stage 3 adds.

## Possible later upgrade: battery power

The case remix also includes `cad/out/body_battery.stl` and `battery_clamp.stl`. That version
adds a 2 × 18650 pocket under the printer, a USB-C charge port and a power button. On top of
this list it needs:

- 2 button-top 18650 cells
- a holder with a separate lead on each cell
- a 2S BMS (HX-2S-D20 class)
- a 1 A 2S USB-C charger board
- a 16 mm latching button
- an optional 3 A fuse

The 9 V adapter and jack then aren't needed. A 2S pack runs the 5–9 V printer directly. A
USB-C power bank was rejected: banks that fit are rare, and they shut off when idle behind a
button you can't reach. The details are in this file's git history (commit `66a9405`) and in
[cad/remix.py](../cad/remix.py).
