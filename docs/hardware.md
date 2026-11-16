# Hardware: plugged-in all-in-one build

One box holds the printer, the knob and display, and a Raspberry Pi 4. This follows the case
designer's own setup:
[Momir Basic All-In-One MTG Printer](https://www.printables.com/model/1735878-momir-basic-all-in-one-mtg-printer)
by streamie_weenie (CC BY-NC-SA 4.0). **Print their body and lid unchanged.** For assembly
notes, see [cad/README.md](../cad/README.md).

Prices, stock and links were checked on **2026-11-16**. Prices move, so recheck them when you
order.

## Design decisions

- **Two wall plugs, no internal power electronics.** The original body's back wall has exactly
  two openings that go all the way through:
  - a round 11.5 mm hole for a panel barrel jack, which takes **9 V for the printer**;
  - a 12 × 6.5 mm slot in line with the Pi 4's USB-C port, so the **official Pi power supply
    plugs straight into the Pi from outside**.

  So there is no regulator, capacitor or power splicing inside the box.
- **Raspberry Pi 4 Model B 1GB.** It is the board the case was designed around: the standoffs
  and power slot line up. The Pi Zero 2 W was the original plan, but it is sold out at every
  US retailer checked (PiShop, Adafruit, CanaKit, Digi-Key). Digi-Key expects stock on
  2027-03-22. A Pi Zero version of the body (`cad/out/body_plugin.stl`) is kept for if that
  changes.
- **Printer: Maikrt MC206H, 5–9 V.** It fits the lid cutout and is the designer's choice. It
  ships in **RS232 mode**, and the seller can't be reached to switch it to TTL, so a **MAX3232
  RS232↔TTL converter board** goes between the Pi and the printer. It turns the Pi's 3.3 V
  serial into the printer's RS232 levels. No software change is needed. If your printer turns
  out to already be in TTL mode, skip the converter and wire Pi TX straight to printer RX.
- **Display: TM1637 six-digit 7-segment.** It fits the lid window. **Input:** KY-040 rotary
  encoder; press the knob to print.

## Shopping list

### Amazon (11 items, ≈ $160)

| # | Part | Link | Price | Notes |
|---|---|---|---|---|
| 1 | Maikrt MC206H thermal printer, 5–9 V | [amazon.com/dp/B09YGVPPWV](https://www.amazon.com/dp/B09YGVPPWV) | $46.88 | Ships in RS232 mode, so it needs the converter (item 11). Box includes power cable, serial cable, USB cable and 1 roll. |
| 2 | 58 mm × 30 mm thermal paper, 10 rolls | [amazon.com/dp/B01FVPNHC6](https://www.amazon.com/dp/B01FVPNHC6) | $15.28 | 30 mm roll diameter fits the printer. 50 ft rolls are too fat. |
| 3 | TM1637 six-digit 7-segment display | [a.co/d/0i4ZHFOE](https://a.co/d/0i4ZHFOE) | $9.41 | Designer's pick; only 5 were left on 2026-11-16 |
| 4 | KY-040 rotary encoder with knob, 8-pack | [a.co/d/0fwzslud](https://a.co/d/0fwzslud) | $12.99 | Designer's pick |
| 5 | DC5521 panel-mount barrel jack, 4-pack | [a.co/d/06h4u6wR](https://a.co/d/06h4u6wR) | $8.98 | Designer's pick; fits the 11.5 mm hole |
| 6 | 9 V 3 A power adapter, 5.5 × 2.1 mm (BestCH) | [amazon.com/dp/B0C5TRR5H3](https://www.amazon.com/dp/B0C5TRR5H3) | $12.90 | The printer seller recommends 3 A. The designer's [9 V 2 A](https://a.co/d/09h011AU) ($9.99) is the minimum. Avoid guitar-pedal supplies, which are center-negative. |
| 7 | SanDisk Ultra 32 GB microSD | [amazon.com/dp/B00M55C0NS](https://www.amazon.com/dp/B00M55C0NS) | $19.65 | A normal card is fine because the Pi mostly reads; High Endurance isn't needed. 16 GB is plenty, but the [16 GB Ultra](https://www.amazon.com/dp/B073K14CVB) costs more ($21.99). |
| 8 | ELEGOO 120 pcs jumper wires (M-F, M-M, F-F) | [amazon.com/dp/B01EV70C78](https://www.amazon.com/dp/B01EV70C78) | $6.98 | |
| 9 | M2.5 heat-set inserts, 100 pcs (Ø3.5 × 4 mm) | [amazon.com/dp/B0CS6YVJYD](https://www.amazon.com/dp/B0CS6YVJYD) | $8.99 | Need 12: 4 Pi, 4 display, 4 case |
| 10 | M2.5 button-head screw kit (4–20 mm) | [amazon.com/dp/B0H4YGZJ47](https://www.amazon.com/dp/B0H4YGZJ47) | $9.99 | |
| 11 | HiLetgo MAX3232 RS232 ↔ TTL converter, 5-pack | [amazon.com/dp/B00LPK0Z9A](https://www.amazon.com/dp/B00LPK0Z9A) | $7.89 | Lets the Pi drive the printer in RS232 mode. Each board has a DB9 socket on the RS232 side; jumper pins push into it. |
| — | *Optional:* WAGO 221 lever-nut assortment, 12 pcs | [amazon.com/dp/B0CJ5QF4Z2](https://www.amazon.com/dp/B0CJ5QF4Z2) | $12.45 | Joins the jack's wires to the printer's power cable without soldering, if their plugs don't mate |

### PiShop.us (2 items, ≈ $44 + shipping)

| # | Part | Link | Price | Notes |
|---|---|---|---|---|
| 12 | Raspberry Pi 4 Model B, 1 GB | [pishop.us/product/raspberry-pi-4-model-b-1gb](https://www.pishop.us/product/raspberry-pi-4-model-b-1gb/) | $35.00 | Amazon charges $78–100. Backup: [Pi 3 B+](https://www.pishop.us/product/raspberry-pi-3-model-b-plus/) ($40) fits the same case. |
| 13 | Official Raspberry Pi 15 W USB-C power supply (US) | [pishop.us/product/raspberry-pi-15w-power-supply-us-white](https://www.pishop.us/product/raspberry-pi-15w-power-supply-us-white/) | $8.80 | Plugs into the Pi through the slot in the back wall. A Pi 3 B+ uses micro-USB instead. |

**Total ≈ $204**, plus PiShop shipping (shown at checkout) and filament (≈ 130 g; PLA is
fine).

### Tools (if you don't have them)

- **Soldering iron:** presses in the heat-set inserts, and solders wires if you skip the WAGOs.
- **Multimeter:** confirms the barrel jack's polarity before you connect the printer.

## Wiring

```
POWER (two separate supplies)
  9 V adapter ── panel jack ── printer power cable (+ / −)
  Pi USB-C supply ── Pi 4 USB-C port (through the back-wall slot)

SIGNALS (Pi 4 GPIO header)
  Printer through the MAX3232 converter (printer in RS232 mode):
    pin 4  (5 V)          ── converter VCC
    pin 6  (GND)          ── converter GND
    pin 8  (GPIO14 / TXD) ── converter TTL "TXD"   (if nothing prints, try its "RXD" pin instead)
    converter DB9 pin that idles at about −5 V (usually 2 or 3) ── printer RX
    converter DB9 pin 5 (GND)                                    ── printer GND
  Printer already in TTL mode: pin 8 ── printer RX, pin 6 ── printer GND (no converter).
  Either way, printer TX stays unconnected, and the printer and Pi must share ground.
  TM1637: CLK ─ pin 16 (GPIO23), DIO ─ pin 18 (GPIO24), VCC ─ pin 1 (3.3 V), GND ─ pin 9
  KY-040: CLK ─ pin 11 (GPIO17), DT ─ pin 13 (GPIO27), SW ─ pin 15 (GPIO22), + ─ pin 17 (3.3 V), GND ─ pin 14
```

- **Check the polarity first.** With the 9 V adapter plugged into the panel jack, use a
  multimeter to find which jack wire is +. Then connect it to the printer's + wire. Do this
  before the printer is ever connected.
- Never power the printer from the Pi's 5 V pins; it draws far more than the Pi can supply.
- These GPIO pins are the defaults the software will use in stage 3.
- Turning off: unplug both adapters. Stage 3 adds a shutdown action, and stage 5 makes the SD
  card safe to unplug without one.

## Other options (not the current plan)

- **Pi Zero 2 W, single 9 V plug.** Use `cad/out/body_plugin.stl` plus a 5 V buck regulator
  fed from the 9 V line into the Pi's GPIO 5 V pin. It is cheaper and smaller, but there is no
  stock until about March 2027.
- **Battery.** `cad/out/body_battery.stl` and `battery_clamp.stl` take a 2 × 18650 pack with a
  2S BMS, a USB-C charger board and a 16 mm power button; see [cad/README.md](../cad/README.md).
  It was set aside to keep the parts list short.
