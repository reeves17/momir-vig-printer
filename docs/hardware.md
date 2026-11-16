# Hardware: battery-powered all-in-one build

One box holds the printer, the knob and display, a Pi Zero 2 W and a rechargeable battery. It
charges over USB-C and has a power button on the side. The case is a remix of the
[Momir Basic All-In-One MTG Printer](https://www.printables.com/model/1735878-momir-basic-all-in-one-mtg-printer)
by streamie_weenie (CC BY-NC-SA 4.0). To print and assemble it, see [cad/README.md](../cad/README.md).

## Design decisions

- **Case.** Use the original lid unchanged. The remixed body adds a battery pocket under the
  printer, Pi Zero standoffs, a USB-C charge port, a power-button hole and fills the old Pi 4
  port holes. Measured from the STL, the inside is 117 × 88 mm. The floor is at 3 mm, and
  about 29 mm of height is clear under the printer.
- **Battery: 2 × 18650 in series (2S, 6.0–8.4 V), not a power bank.** A power bank was the
  first plan, but it fails inside a closed box for three reasons:
  - Banks that fit 117 mm are rare.
  - Most banks switch off after idling and need a button press, which isn't reachable inside
    the box.
  - Many banks can't charge and supply power through the same port.

  A 2S pack fits under the printer. It powers the printer directly, as the 9 V supply does in
  the original build, and charges from the USB-C port in the back wall. The same layout is
  proven in [calvin-young/momir-machine](https://github.com/calvin-young/momir-machine/blob/main/docs/HARDWARE.md).
- **Printer: Maikrt micro panel printer, 5–9 V, TTL.** It fits the lid cutout, and the case
  designer runs it on 9 V. Maikrt also sells a 12–24 V version of the same body, and some
  listings default to RS232. Neither works here, so check both before buying (see the
  shopping list).
- **Display: TM1637 six-digit 7-segment** in the lid as designed. It can show the mana value
  and pool size, for example `3 4533`. **Input:** KY-040 rotary encoder; press the knob to print.
- **Controller: Raspberry Pi Zero 2 W.** It is small and low-power, with the same Pi OS and
  Python as everything built so far.

## Shopping list

Prices are rough 2026 US street prices; check them when you order. Links marked *designer* are
the case designer's own choices from the Printables page.

### Core

| # | Part | Qty | Notes | ≈ Price |
|---|---|---|---|---|
| 1 | **Maikrt micro thermal printer, 58 mm, 5–9 V, TTL** ([designer](https://a.co/d/084x9ME8)) | 1 | Choose the **TTL** option. If the listing says 12–24 V or only RS232, ask the seller for the 5–9 V TTL version ([Maikrt listings offer both](https://www.desertcart.ae/products/477964540-maikrt-embedded-thermal-printer-1224v-micro-thermal-receipt-printer-serial.md)). Read the label when it arrives. | $25–35 |
| 2 | 57 × 30 mm thermal paper rolls | 1 pack | BPA-free or phenol-free if you can get it | $8–12 |
| 3 | [Raspberry Pi Zero 2 W](https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/), **with soldered header** ("WH") | 1 | From an approved reseller | $15–21 |
| 4 | microSD card, 32 GB, high-endurance (SanDisk High Endurance / Samsung PRO Endurance) | 1 | Copes better with power cuts | $8–12 |
| 5 | TM1637 six-digit 7-segment display module ([designer](https://a.co/d/0i4ZHFOE)) | 1 | Fits the lid window | $5–8 |
| 6 | KY-040 rotary encoder module ([designer](https://a.co/d/0fwzslud)) + knob | 1 | Multi-packs are fine | $5–8 |

### Power

| # | Part | Qty | Notes | ≈ Price |
|---|---|---|---|---|
| 7 | 18650 Li-ion cells, **button top**, reputable brand (Molicel P28A, Samsung 30Q, LG HG2) | 2 | Buy matched cells from a reputable battery shop (18650BatteryStore, IMR Batteries, NKON in the EU), not a marketplace no-name. Spring holders contact button tops reliably. | $10–16 |
| 8 | 18650 holder: **2-slot with a separate lead on each cell**, or two single-cell holders | 1 (or 2) | The protection board needs the midpoint between the cells. A plain "2 × 18650 series" holder with only two wires has no midpoint. The pocket fits 78 × 42 × 21.5 mm. | $3–6 |
| 9 | 2S BMS protection board, 7.4 V, 10–20 A (e.g. HX-2S-D20 / HX-2S-JH20) | 1 | Over-charge, over-discharge and short protection. Get 2–3; they're cheap. | $2–5 |
| 10 | 2S (8.4 V) USB-C boost charger module, **1 A** version (IP2326-class) | 1 | At 1 A it charges from a normal 5 V phone charger. The cradle defaults to a 25 × 18 mm board; measure yours and adjust. | $3–6 |
| 11 | [Pololu D24V22F5](https://www.pololu.com/product/2858) 5 V 2.5 A step-down regulator | 1 | Powers the Pi from the pack. Input 5.3–36 V, so it still works on a near-empty pack (6 V). | $10–13 |
| 12 | 16 mm latching metal push button, ≥ 3 A, no LED (or a 6 V LED version) | 1 | Main power switch, right wall | $4–8 |
| 13 | 1000 µF 16 V low-ESR electrolytic capacitor (≈ 10 × 20 mm) | 1–2 | Across the printer's power input | $1–3 |
| 14 | Optional: inline mini blade fuse holder + 3 A fuse | 1 | Extra protection after the switch | $3–5 |

### Build supplies

| # | Part | Qty | Notes | ≈ Price |
|---|---|---|---|---|
| 15 | M2.5 heat-set inserts (fit the case's 3.4 mm holes) | 14 | 4 lid, 4 display, 4 Pi Zero, 2 clamp | $6–10 (kit) |
| 16 | M2.5 screws, 6–10 mm, button head | ~16 | Kits are easiest | $6–10 (kit) |
| 17 | 22 AWG silicone wire (red/black) + female-female jumper wires + heat-shrink | — | Power runs in 22 AWG; signals on jumpers | $10–15 |
| 18 | Double-sided foam/VHB tape, small zip ties | — | Holds the BMS, charger rail stop and regulator | $5 |
| 19 | 3D-printing filament (PETG or ABS/ASA preferred near a battery; PLA works) | ~150 g | Body + lid + clamp | — |

### For bench testing (stage 2) and tools

| # | Part | Notes |
|---|---|---|
| 20 | 9 V 2 A barrel power supply ([designer](https://a.co/d/09h011AU)) + barrel-to-JST lead ([designer](https://a.co/d/06h4u6wR)) | Run the printer from mains while getting it to print, before the battery is built. Still useful later as a bench supply. |
| 21 | Multimeter, soldering iron (a heat-set insert tip helps) | Check voltages and polarity before connecting the printer or the Pi. |

The core, power and supplies come to roughly **$130–180**, plus tools and filament.

## Wiring

```
CELLS → BMS
  cell 1 (−) ─────────────── BMS B−
  cell 1 (+) ── cell 2 (−) ── BMS BM   (midpoint)
  cell 2 (+) ─────────────── BMS B+

CHARGING (works with the power switch off)
  USB-C charger OUT+ ── BMS P+
  USB-C charger OUT− ── BMS P−

POWER
  BMS P+ ── 16 mm switch ── 3 A fuse ──┬── printer VH (+)    [1000 µF cap across VH and GND]
                                       └── Pololu VIN ── Pololu 5V OUT ── Pi pin 2 (5V)
  BMS P− ── common ground: printer GND, Pololu GND, Pi pin 6

SIGNALS
  Pi pin 8 (GPIO14 / TXD) ── printer RX (TTL)   printer TX: leave unconnected (idles at 5 V)
  TM1637: CLK ─ pin 16 (GPIO23), DIO ─ pin 18 (GPIO24), VCC ─ pin 1 (3.3 V), GND ─ pin 9
  KY-040: CLK ─ pin 11 (GPIO17), DT ─ pin 13 (GPIO27), SW ─ pin 15 (GPIO22), + ─ pin 17 (3.3 V), GND ─ pin 14
```

- The charger connects to the BMS's P+/P−, so charging works with the switch off and the BMS
  still guards against over-charging.
- Check every voltage with the multimeter before plugging in the Pi or the printer: the Pololu
  output should read 5.0 V, and the printer rail should read 6–8.4 V.
- These GPIO pins are the defaults the software will use in stage 3.

## Battery life (estimate, not measured)

Two 2800–3000 mAh cells hold about 21–22 Wh. The Pi Zero 2 W idles at roughly 0.5–0.75 W. A
slip takes at most about 0.1 Wh (≈ 2 A at 7.4 V for up to 30 s). That works out to roughly
**5+ hours on and 100+ slips per charge**. Recharging at 1 A takes about 3–4 hours.

## Alternatives considered

- **USB-C PD power bank + PD trigger.** It is fine for an open, tabletop build, but the button
  and port problems above rule it out inside this case.
- **12–24 V printer.** If you end up with one, a 2S pack is too low. You would need a 4S pack or
  a boost converter fixed at 12 V. Avoid this; get the 5–9 V version.
