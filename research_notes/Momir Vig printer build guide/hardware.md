# Hardware for a Portable Momir Vig Printer

Scope: printers, paper, controllers, input/display, power, enclosures, wiring, and example BOMs. Research done November 2026. About 20 search/fetch calls were made. Several requested price points (cat printers, Phomemo, PeriPage, ESP32 boards, displays, converters) did not come up in reliable sources during this session. Those are listed under Gaps or marked "unverified estimate"; none are presented as cited fact.

---

## 1. Thermal printers: which printer, interface, power, resolution, image quality?

### Takeaway
The standard 58 mm "panel" or "mini" TTL printers (Adafruit Mini/Tiny/Nano, CSN-A2, QR204/GOOJPRT, DFRobot DFR0503, generic embedded modules) all print 384 dots per line at 203 dpi, which gives a 48 mm printable width. They need 5-9 V at about 1.5-2 A, and they print 1-bit images. Every Adafruit thermal printer is now discontinued, so the practical choice is a generic CSN-A2/QR204-class module from AliExpress or Amazon. The one documented Momir build used a QR204 with a Raspberry Pi 4. Bluetooth "cat printers" are cheaper and have their own battery, but their protocol is reverse-engineered rather than documented. Epson's portable TM-P20II is the premium off-the-shelf option, at about $340 or more.

### Cited Findings

**Adafruit family (all discontinued)**
- Adafruit lists the Mini (597, starter pack 600), Tiny (2751), Nano (2752) and "Thermal Printer Guts" (2753) as "No Longer Stocked" — [Adafruit Learn guide](https://learn.adafruit.com/mini-thermal-receipt-printer.md?view=all). DigiKey lists 597 as Obsolete, and Botland lists it as discontinued — [DigiKey](https://www.digikey.com/en/products/detail/adafruit-industries-llc/597/7942453); [Botland](https://botland.com.pl/en/fun/8443-mini-thermal-receipt-printer-adafruit-597.html)
- Mini (597): 3-pin TTL serial cable (GND, RX, TX) plus a separate power jack. 5-9 V DC, 2 A minimum. Takes a 58 mm × 15 m (50 ft) roll — [Adafruit Learn](https://learn.adafruit.com/mini-thermal-receipt-printer.md?view=all)
- Tiny (2751): TTL serial plus USB (PL2303 chip). Power comes only through a 2-pin connector, at 5-9 V and 1.5 A or more; the printer cannot be powered over USB. 9600 baud. 25-70 mm/s. 8 dots/mm, 384 dots/line. Roll is 2.25" wide, up to 33 ft (10 m), 30 mm diameter or less. Body is 58 × 82 × 44.3 mm. Last price $49.95 — [Adafruit 2751](https://www.adafruit.com/products/2751)
- Nano (2752): a single 5-pin cable carries power and serial. Takes a 5 m roll. Guts (2753): bare mechanism with a VH/GND/RX/TX/DTR header and no paper bay, so it needs an enclosure — [Adafruit Learn](https://learn.adafruit.com/mini-thermal-receipt-printer.md?view=all)
- Logic levels: Adafruit describes all of these as "3.3 V logic, 5 V tolerant." It says connecting TX/RX directly to Raspberry Pi GPIO is safe — [Adafruit Learn](https://learn.adafruit.com/mini-thermal-receipt-printer.md?view=all); [Adafruit Pi Thermal Printer](https://learn.adafruit.com/pi-thermal-printer)
- Baud rate is 19200 or 9600 depending on the unit and is printed on the self-test page. The Arduino library defaults to 19200. If the test page shows no baud rate, try 9600 — [Adafruit Learn](https://learn.adafruit.com/mini-thermal-receipt-printer.md?view=all)
- The CircuitPython driver has separate modules for firmware 2.64-2.68 and for firmware before 2.64 — [CircuitPython thermal printer docs](https://adafruit-circuitpython-thermal-printer.readthedocs.io/en/1.3.8/api.html)
- Image support: 1-bit monochrome bitmaps up to 384 px wide. Dense images can jam the paper. The fix is to lower the heat setting (`printer.begin(80)` instead of the default 120), keep dot density under about 50%, and expect streaks in large solid areas — [Adafruit Learn](https://learn.adafruit.com/mini-thermal-receipt-printer.md?view=all)
- A supply rated for more current (4 A, 10 A) gives darker prints and more assertive feeding, and so does a higher voltage up to 9 V. 12 V or more permanently damages the printer — [Adafruit Learn](https://learn.adafruit.com/mini-thermal-receipt-printer.md?view=all)
- Some firmware (2.64, 2.68) supports DTR hardware handshaking, but only after soldering to an internal pad — [Adafruit Learn](https://learn.adafruit.com/mini-thermal-receipt-printer.md?view=all)

**CSN-A2 / CSN-A2L (Cashino; the OEM behind the Adafruit Mini)**
- One listing gives 50-80 mm/s, 8 dots/mm, 384 dots/line, and a 48 mm effective print width — [A2 micro panel printer PDF](https://www.mikrocontroller.net/attachment/189076/A2_micro_panal_printer.pdf)
- The CSN-A2 user manual gives DC 5-9 V input. Another version of the spec says "DC5-9V or 12V," so the voltage range depends on the variant — [CSN-A2 User Manual (Adafruit CDN)](https://cdn-shop.adafruit.com/datasheets/CSN-A2%20User%20Manual.pdf)
- None of the manuals found give a peak current figure — same sources.

**QR204 / GOOJPRT**
- The GOOJPRT QR204 manual describes a 58 mm mini embedded printer. Its 5-pin serial port is TTL or RS232 depending on the model, and the 3-pin power port takes DC 5-9 V. No current figure was visible — [manuals.plus QR204](https://manuals.plus/ae/1005005402581719)
- A forum user says their GOOJPRT printer is specified at "5V~9V and 2A." A 9 V battery, a single 18650, the ESP32 VIN pin, and a 9 V 0.5 A adapter all failed to run it — [Arduino forum](https://forum.arduino.cc/t/powering-driving-goojprt-thermal-printer-with-esp32-cam/1329694)
- The only Momir-specific build found (oboyone/mb_thermal_printer) uses a QR204 with a Raspberry Pi 4. The author first tried an Arduino UNO but could not get the printer to print images and switched to the Pi — [GitHub oboyone/mb_thermal_printer](https://github.com/oboyone/mb_thermal_printer)

**DFRobot DFR0503 and generic embedded modules**
- DFR0503-EN (original): 5-9 V (9 V recommended), 0.8-1.5 A typical, about 2 A peak — [Core Electronics listing](https://core-electronics.com.au/embedded-thermal-printer-ttl-serial.html); [DFRobot wiki](https://wiki.dfrobot.com/Embedded%20Thermal%20Printer%20-%20TTL%20Serial%20SKU:%20DFR0503-EN)
- DFR0503 V2.0 / current wiki page: DC 9-24 V, 0.5-2.5 A working, 0.02 A standby. 70 mm/s, 203 dpi, 384 dots/line. Paper is 58 mm wide with a 30 mm roll diameter and a 48 mm print width. Interfaces are TTL, USB, RS485 and RS232. Body is 82 × 58 × 44 mm. **The voltage range changed between versions, so check which one you have.** — [DFRobot wiki V2.0](https://wiki.dfrobot.com/SKU_DFR0503_EN_Embedded_Thermal_Printer_V2.0)
- Generic 58 mm USB/RS232/TTL embedded modules: 384 dots/line, 80 mm/s, 5-9 V, about $59 retail on Fruugo — [Fruugo listing](https://www.fruugo.ca/aiebcy-embedded-thermal-receipt-printer-58mm-mini-printing-module-low-noise-with-usbrs232ttl/p-334464131). Factory pricing for a similar module is $13 at 1-199 units — [Global Sources](https://www.globalsources.com/product/panel-printer-module_1226266296f.htm)
- Some 58 mm embedded modules with an auto-cutter run on 9-24 V — [Fruugo cutter module](https://www.fruugo.ca/58mm-embedded-thermal-receipt-printer-module-9v24v-ttl-with-automatic-cutter-and-speed-printing/p-520117952)
- A SparkFun forum user reports thermal printers drawing up to 1500 mA — [SparkFun community](https://community.sparkfun.com/t/thermal-printer-degrading-over-time/39949)

**Bluetooth "cat printers" (GB01/GB02/GB03, GT01, YT01, MX05/06/08/10, MXTP)**
- They sell for about $20 on AliExpress, run on an internal battery, and print 1-bit images sent row by row over BLE, with optional run-length compression. The protocol was reverse-engineered from the closed-source iPrint app — [rbaron blog](https://rbaron-net.pages.dev/blog/2021/08/15/Reverse-engineering-the-cat-printer-bluetooth-protocol); [WerWolv blog](https://werwolv.net/blog/cat_printer)
- NaitLee/Cat-Printer supports GB01, GB02, GB03, GT01, YT01, MX05, MX06, MX08, MX10 and MXTP. It runs on Windows, Linux (needs bluez), macOS and Android, and has a web UI and a CLI. **The maintainer says they "will no longer actively maintain" it.** — [GitHub NaitLee/Cat-Printer](https://github.com/NaitLee/Cat-Printer)
- Other clients: rbaron/catprinter (Python), WerWolv/PythonCatPrinter, iordic/catprinter, piger/gattoprint (Go; its README warns that using it in place of the official client "might damage your printer"), opuu/cat-printer (TypeScript and Web Bluetooth, tested only on some models), and MaikelChan/CatPrinterBLE — [rbaron](https://www.github.com/rbaron/catprinter); [gattoprint](https://pkg.go.dev/github.com/piger/gattoprint); [opuu](https://awesome.ecosyste.ms/projects/github.com%2Fopuu%2Fcat-printer); [CatPrinterBLE](https://github.com/MaikelChan/CatPrinterBLE)
- One "MX" mini printer listing gives a 1200 mAh battery and 203 dpi — [Flipkart listing](https://www.flipkart.com/mianix-mx-mini-printer-mini-pocket-printer/p/itmeebfde337c40c)

**Phomemo M02 family**
- The Phomemo M02 Pro is marketed at 300 dpi. That figure is not clearly stated for the base M02 — [Phomemo blog](https://phomemo.com/blogs/news/what-are-the-main-features-of-the-m02-pro-mini-pocket-printer)
- phomemo-tools reverse-engineered the M02 protocol by sniffing Bluetooth traffic. It is a CUPS driver that talks over RFCOMM serial through PyBluez — [GitHub taylorjdlee/phomemo-tools](https://github.com/taylorjdlee/phomemo-tools). Other options: `phomemo_printer` on PyPI (text-oriented, tested on the M02 Pro) and theacodes/phomemo_m02s (M02S only) — [PyPI](https://pypi.org/project/phomemo-printer/1.0.2); [phomemo_m02s](https://awesome.ecosyste.ms/projects/github.com%2Ftheacodes%2Fphomemo_m02s)
- Printables has a MOLLE mount for the Phomemo T02 — [Printables 818641](https://www.printables.com/model/818641-phomemo-t02-molle-attachment)

**Epson TM-P20II (premium portable ESC/POS)**
- 58 mm, 203 dpi, up to 100 mm/s. USB-C and Bluetooth 5.0 LE, with a Wi-Fi version available. Runs on a 1240 mAh battery (OT-BY20, C32C831093) and weighs about 216-228 g. Part numbers: C31CJ99101 (BT, black), C31CJ99106 (BT, white), C31CJ99111 (Wi-Fi) — [aio.lv](https://aio.lv/en/product--epson-c31cj99106--10840873.md); [Epson AU](https://www.epson.com.au/products/receipt-printers/mobile-receipt-printers/tm-p20ii)
- US prices: CDW $338.99, SHI MSRP $553.40. UK: £229-£299.75 — [CDW](https://www.cdw.com/product/epson-mobilink-tm-p20ii-2-bluetooth-wireless-portable-receipt-printer-bl/7740161?pfm=srh); [SHI](https://www.shi.com/Product/45439670); [Epson UK](https://www.epson.co.uk/en_GB/products/retail/pos-printers/mobile-printers/epson-tm-p20ii-%28101%29%3A-receipt%2C-bluetooth%2C-usb-c%2C-black%2C-emea/p/36470)

### Inferences
- **Best fit for a self-built portable device:** a generic CSN-A2 or QR204 TTL panel printer at 9 V. It has the most community code (Adafruit libraries, python-escpos), a proven Momir build, and drops into a panel cutout. Adafruit units are worth buying only used.
- **Cheapest "it already has a battery" route:** a GB0x or MX cat printer driven over BLE by a Pi Zero 2 W or ESP32. This removes the hardest part of the build, the power design. The costs are a fragile reverse-engineered protocol, mostly unmaintained libraries, slower BLE transfers for full card images, and the risk of a new hardware revision (for example "MXW01"-style models; support was not confirmed) breaking compatibility.
- 80 mm printers (576 dots at 203 dpi, an inference from 8 dots/mm × 72 mm) would give a card-width print but are much bigger and power-hungry, which works against portability. No sources were gathered on portable 80 mm units.
- Every option in this class prints 1-bit. "Grayscale" on all of them means dithering (Floyd-Steinberg or ordered). Given Adafruit's dot-density warning, a heavily dithered full-art card should be printed at reduced heat, or the art should be converted to a lighter line-art style.

### Gaps
- No peak current figure was found for the CSN-A2 or QR204 specifically. The 2 A peak comes from the DFR0503 spec and the Adafruit guidance.
- No datasheet was found for the EM5820 or QR701. Their voltage and interface remain unconfirmed.
- No reliable 2026 US prices were found for cat printers (other than the "about $20" figure from 2021), Phomemo M02/T02, PeriPage, standalone QR204/CSN-A2 units, or GOOJPRT units on Amazon or AliExpress.
- No sources were found on PeriPage protocol support, or on whether MX10 or newer MXW01 units use a different protocol.
- No direct spec was found for cat printer print speed or battery charge current.

---

## 2. Paper: sizes, stickers, BPA-free, fading, and sleeve fit

### Takeaway
Use 57 mm × 30 mm diameter rolls; that is the roll the Tiny and DFR0503 accept. Buy BPA-free or, better, phenol-free paper (for example Blue4est). The printed image is only 48 mm wide, so a print trimmed to card length fits inside a standard card sleeve with room to spare. Expect a few years of legibility under vendor claims, and fading if prints are kept in plastic sleeves.

### Cited Findings
- Tiny printer: 2.25" (57 mm) roll, up to 33 ft, 30 mm diameter or less. Mini: 58 mm × 15 m. Nano: 5 m — [Adafruit 2751](https://www.adafruit.com/products/2751); [Adafruit Learn](https://learn.adafruit.com/mini-thermal-receipt-printer.md?view=all)
- DFR0503: 58 ± 0.5 mm paper, 30 mm roll diameter, 48 mm effective print width — [DFRobot wiki V2.0](https://wiki.dfrobot.com/SKU_DFR0503_EN_Embedded_Thermal_Printer_V2.0)
- 57 × 30 mm rolls are widely sold. One Exacompta "Safe Contact" roll is 57 × 30 mm, 9 m, 52 g/m² — [Exacompta](https://www.exacompta.com/index.php/en/product/43942E/bobine-pour-tickets-de-carte-bancaire-57x30mm-9m-1-pli-thermique-52g-m2-safe-contact-blanc)
- Phenol-free (BPA- and BPS-free) Blue4est paper is sold in 2 1/4" × 55' rolls. That roll length is too long for a 30 mm bay — [NCCO Blue4est](https://www.ncco.com/product/register-rolls-ribbons/thermal-rolls/thermal-blue4est-bpa-bps-phenol-free-register-roll-2-25/)
- Lifespan figures are vendor claims only. A pospaper.com blog says BPA-free rolls last up to 5 years if stored correctly. One supplier claims 5-7 years for BPA-free and 10-25 years or more for phenol-free. Some 57 mm phenol-free rolls are advertised at 10 years, and "longlife" rolls at up to 35 years — [pospaper.com](https://www.pospaper.com/blogs/news/how-long-do-bpa-free-thermal-paper-rolls-last); [bonrollen-service.de](https://bonrollen-service.de/en-eu/products/thermorollen-57-x-40-x-12-18m-phenolfrei); [Jarltech longlife](https://www.jarltech.com/product/1280)
- Heat, light, humidity, and contact with plastics or adhesives speed up fading — [Paper Roll Products](https://paperrollproducts.com/how-to-store-thermal-paper-rolls/)
- Cat printers and Phomemo units sell sticker and label rolls. The oboyone build and the Phomemo M02 bundles show the sticker use case — [ubbcentral M02 bundle](https://ubbcentral.com/store/item/Phomemo-M02-Pocket-Thermal-Bluetooth-Photo-Printer-3-Rolls-Sticker-Paper_145741407177.html)

### Inferences
- MTG card size is 63 × 88 mm (a widely known figure; no source was fetched in this session). A 57-58 mm wide strip with a 48 mm image fits inside a 63 mm card or a standard sleeve (about 66 × 91 mm, also unsourced). Print at about 88 mm length (about 700 dots at 8 dots/mm), trim, and slip the strip into a sleeve in front of a basic land or a proxy backer. The card-art ratio of 63:88 at 48 mm wide gives a height of about 67 mm, or about 536 dots, if the goal is a scaled card image.
- Standard 30 mm rolls hold about 9-10 m. At 90-120 mm per card that is roughly 75-110 cards per roll, or several Momir games.
- Plastic sleeves (PVC especially) may speed fading. For keepsakes, use phenol-free or "top-coated" paper.
- Sticker paper lets a player stick the creature onto a sleeved basic land, which is a nice touch. Confirm the roll's core and diameter fit the chosen printer.

### Gaps
- No source was found for 58 mm adhesive label rolls in 30 mm diameter for panel printers specifically.
- Independent fade-test data (ISO or other standards) was not found.
- MTG card and sleeve dimensions were not fetched in this session. They are standard figures, but the report writer should treat them as background knowledge.

---

## 3. Controllers and storage

### Takeaway
A Raspberry Pi is the proven path. The only Momir build found used a Pi 4 with a 32 GB microSD, a Python script started from crontab, and pre-dithered BMPs sorted into one folder per mana value. A Pi Zero 2 W ($15 list) is the logical portable choice. An ESP32 can drive the same TTL printers using ESC/POS, but storing card images needs a microSD card and careful pin planning.

### Cited Findings
- oboyone/mb_thermal_printer uses a Pi 4, a 32 GB microSD, and a Python `momir_basic.py` started from crontab. Card data comes from the MTGJSON AtomicCards.json file. Images come from the Scryfall API, are downloaded into one folder per mana value, and are converted to monochrome BMP with ImageMagick. An Arduino path would need PBM or BIN conversion and was untested by the author — [GitHub oboyone](https://github.com/oboyone/mb_thermal_printer)
- python-escpos drives serial thermal printers from a Pi 3 or Pi Zero, printing text, images and barcodes. The guide's example uses a 9 V 1 A adapter — [CircuitDigest](https://circuitdigest.com/microcontroller-projects/thermal-printer-interfacing-with-raspberry-pi-zero-to-print-text-images-and-bar-codes)
- Adafruit's Pi thermal printer guide wires TX/RX directly to the GPIO. The Tiny printer can also connect to the Pi over USB — [Adafruit Pi Thermal Printer](https://learn.adafruit.com/pi-thermal-printer)
- Pi Zero 2 W list price is $15 — [BetaNews](https://betanews.com/article/raspberry-pi-zero-2-w). Availability in 2026 is reported inconsistently. A September 2026 article says it was sold out almost everywhere for months (Raspberry Pi says its LPDDR2 supply continues for several years). A price tracker showed a low of $21.38 at Electromaker in August 2026. An April 2026 review said stock was back near MSRP — [raspberry.tips](https://raspberry.tips/en/raspberrypi-infos/raspberry-pi-zero-2-w-alternative-sold-out); [magazinmehatronika 2026 guide](https://magazinmehatronika.com/en/the-2026-raspberry-pi-pricing-and-buying-guide/)
- ESP32 plus TTL thermal printer over UART using ESC/POS, including images and QR codes, is documented — [DigiKey Maker.io / CircuitDigest](https://circuitdigest.com/microcontroller-projects/how-to-interface-thermal-printer-with-esp32). A Home Assistant forum post describes a full ESPHome build with a 58 mm TTL printer and an ESP32-S3-Zero — [HA community](https://community.home-assistant.io/t/fully-esphome-ttl-thermal-printer/904742)
- An ESP32-CAM had barely enough free pins for a TFT, buttons and the printer with its onboard microSD in use — [Arduino forum](https://forum.arduino.cc/t/powering-driving-goojprt-thermal-printer-with-esp32-cam/1329694)

### Inferences
- **Storage sizing (estimate):** there are roughly 15-17k unique creature cards. A 384 × 536 1-bit BMP is about 26 KB, so the whole pool is about 400-500 MB. That fits easily on any 8-32 GB microSD for a Pi, and fits on a 1-2 GB microSD for an ESP32. Storing PBM or packed 1-bit binaries with run-length compression would cut this further. The card count is background knowledge and was not sourced this session.
- **Boot time:** a Pi OS Lite boot on a Zero 2 W typically takes 20-40 s (unsourced, a general estimate). An ESP32 boots in under 1 s. For a "pull it out and press a button" device, ESP32-S3 plus microSD is attractive. A Pi needs either a trimmed OS (disable services, read-only root) or to be left powered on during the game.
- Using a Pi Zero 2 W with a cat printer over BLE avoids TTL wiring. Its built-in BT/Wi-Fi also allows a headless phone web UI and Scryfall updates.
- An Arduino UNO-class board does not fit this job: it has too little RAM to buffer image rows and no practical storage. The oboyone author's failure is consistent with this.

### Gaps
- No sourced figures for ESP32-S3 (PSRAM) board prices, Pi 4/5 2026 prices, or measured Pi Zero 2 W boot times.
- No source confirms the exact creature card count or image sizes. Those are estimates.

---

## 4. Input and display

### Takeaway
The documented build uses 3 push buttons and a 0.91" 128 × 32 I2C OLED (SSD1306-class), which is enough for "MV up / MV down / print." A rotary encoder with a push switch plus a small OLED is the most compact design. A headless phone web UI is possible on a Pi or ESP32 but is slower to use at the table.

### Cited Findings
- oboyone uses 3× KY-004 push buttons and one 0.91" 128 × 32 I2C OLED on a soldered breadboard with Dupont wires. The author suggests 1 kΩ resistors between 3.3 V and each button to extend button life — [GitHub oboyone](https://github.com/oboyone/mb_thermal_printer)

### Inferences
- MV range 0-16 means 17 values. Options:
  - Rotary encoder with push switch (for example EC11/KY-040) plus a 0.91" or 0.96" SSD1306 OLED: one knob, compact, and the selected number is always visible. Best match for a deck-box form factor.
  - Two arcade buttons (up/down) plus one large "Momir" button: very tactile and table-friendly, but larger.
  - 4×4 keypad: fast direct entry (type "1","2" then "#") but needs 8 GPIO pins and is bulky.
  - 2-digit 7-segment (TM1637): readable across a table and cheap, but shows numbers only.
  - E-ink: low power and readable in sunlight, but slow to refresh. Not needed here.
  - Touchscreen: adds cost and power draw, though it could show a preview of the card.
- Pricing for these parts (typically a few dollars each) was not sourced this session.

### Gaps
- No sourced prices or part numbers for encoders, arcade buttons, OLEDs, or TM1637 modules.

---

## 5. Power: battery, voltage, brownouts

### Takeaway
Power is the hardest part of the build. A TTL panel printer wants 5-9 V and needs about 2 A on peaks (more current means darker prints). A single 18650, a 9 V battery, or a weak adapter will not work, and a misadjusted boost converter has already destroyed one printer. The safest portable designs are: (a) a USB-C PD power bank with a fixed 9 V PD trigger board feeding the printer, while the controller runs from its own 5 V rail or a buck converter, or (b) a 2S Li-ion pack (7.4 V nominal, 8.4 V full) wired straight to the printer through a BMS, which stays inside the 5-9 V window, with a buck converter to 5 V for the Pi. Watch for power banks that shut off at low current, and add bulk capacitance.

### Cited Findings
- Adafruit printers need 5-9 V at 2 A minimum. A 5 V 2 A supply can sag during printing, so power the microcontroller separately. If the printer struggles mid-print, the supply is likely dipping below 5 V. Never exceed 9 V; 12 V or more causes permanent damage. Do not power the printer from USB — [Adafruit Learn](https://learn.adafruit.com/mini-thermal-receipt-printer.md?view=all); [Adafruit 2751](https://www.adafruit.com/products/2751)
- DFR0503 (original): 0.8-1.5 A typical, about 2 A instantaneous, 9 V recommended — [Core Electronics](https://core-electronics.com.au/embedded-thermal-printer-ttl-serial.html)
- A 9 V battery supplies only about 10-100 mA, while the printer can draw up to 1500 mA — [SparkFun community](https://community.sparkfun.com/t/thermal-printer-degrading-over-time/39949)
- GOOJPRT with ESP32: an 18650 alone, the ESP32 VIN pin, and a 9 V 0.5 A adapter all failed. An XL6900EL boost converter drifted to about 30 V and damaged the printer, and the ESP32 browned out with the converter attached — [Arduino forum](https://forum.arduino.cc/t/powering-driving-goojprt-thermal-printer-with-esp32-cam/1329694)
- oboyone powers the printer from a 9 V 2 A wall adapter with a 2.1 × 5.5 mm DC jack adapter. The Pi gets its own power cable. That build is not portable — [GitHub oboyone](https://github.com/oboyone/mb_thermal_printer)
- USB-C PD trigger boards negotiate a fixed voltage from a PD source, selectable from 5 to 20 V at up to 3 A on some modules. GreatScott recommends a PD trigger on a USB-C power bank for this kind of load. Not every charger or bank offers every PD voltage, so check that the bank supports 9 V — [Hackster / GreatScott](https://www.hackster.io/news/greatscott-offers-low-cost-solutions-to-a-big-usb-power-bank-problem-low-current-shut-off-f98143bec9e4); [Raspberry Pi Magazine](https://magazine.raspberrypi.com/articles/direct-from-shenzhen-usb-c-power-supply)
- Power banks commonly shut off when the draw is small. Keep-alive modules (for example The Pi Hut USB-C Power Bank KeepAlive) send periodic current pulses to prevent this, and a pulsed load is an alternative — [Hackster / GreatScott](https://www.hackster.io/news/greatscott-offers-low-cost-solutions-to-a-big-usb-power-bank-problem-low-current-shut-off-f98143bec9e4); [Core Electronics KeepAlive](https://core-electronics.com.au/usb-c-power-bank-keepalive-module-the-pi-hut.html.plain.md); [Lectronz KeepAlive](https://www.lectronz.com/products/power-bank-keep-alive-based-usb-type-c)
- JacobsParts sells fixed-9 V USB-C PD trigger cables and boards in 2-packs — [desertcart listing](https://www.desertcart.com.ar/products/270740049-jacobsparts-2-pack-9v-usb-c-type-c-pd-trigger). PPSTrigger is an open hardware PD/PPS trigger with CC/CV — [Hackaday PPSTrigger V2](https://hackaday.io/project/195130-ppstrigger-v2-usb-pd-pps-trigger-with-cc-cv)

### Inferences
- **Recommended topology:** one battery feeds two rails. The printer rail runs at 7.4-9 V directly. The logic rail is a buck converter to 5 V at 2-3 A for a Pi Zero 2 W, or 3.3/5 V for an ESP32. Do not run the Pi from a boost converter that also feeds the printer.
- **2S Li-ion (2× 18650 + 2S BMS, plus a 2S USB-C charger board):** 6.0-8.4 V range, in spec for 5-9 V printers. Higher voltage gives darker prints. One downside is that the output is unregulated. Below about 6.4 V print quality falls, so add a low-voltage cutoff.
- **Power bank + 9 V PD trigger:** the easiest and safest route, since the bank handles charging and protection. Choose a bank whose PD profile includes 9 V at 2 A or more. The controller can draw from a second USB-A port or from a buck converter off the 9 V rail. The controller's idle draw (a Pi Zero 2 W uses about 100-150 mA, unsourced) usually keeps the bank awake, but an ESP32 in deep sleep would not.
- **Do not use 1S LiPo + boost to 9 V** unless it is a fixed-output, current-rated module (for example 3-4 A input capability). Set the voltage with no printer connected and check it under load. The XL6900 failure is the cautionary tale.
- **Capacitors:** put a 1000-2200 µF low-ESR electrolytic (16 V rated) across the printer's power input to absorb head-firing spikes, and a separate 470-1000 µF on the controller's 5 V rail. A common practice; this specific value was not sourced in this session.
- Lowering the heat or density settings reduces peak current, which helps on marginal batteries.

### Gaps
- No measured peak-current trace for CSN-A2 or QR204 units.
- No sourced specs or prices for specific 2S BMS boards, buck converters (for example MP1584, LM2596), boost modules, or power banks with 9 V PD.
- No measured battery-life figures (cards printed per charge).

---

## 6. Enclosures

### Takeaway
No Momir-specific or MTG-themed enclosure was found on Printables or Thingiverse. The nearest starting points are cases for small thermal label printers (Phomemo T02, Niimbot B1). A panel-mount printer such as the CSN-A2, QR204 or DFR0503 (about 82 × 58 × 44 mm) needs a custom box with a front-panel cutout, plus room for the battery, controller, encoder and OLED.

### Cited Findings
- Search of Printables found a Phomemo T02 MOLLE attachment and a Niimbot B1 thermal label printer box, but nothing Momir- or MTG-specific — [Printables 818641](https://www.printables.com/model/818641-phomemo-t02-molle-attachment); [Printables 1565947](https://www.printables.com/model/1565947-niimbot-b1-thermal-label-printer-box)
- Panel printer footprints: Tiny 58 × 82 × 44.3 mm; DFR0503 V2.0 82 × 58 × 44 mm, with a 77 × 53 × 42 mm install depth — [Adafruit 2751](https://www.adafruit.com/products/2751); [DFRobot wiki V2.0](https://wiki.dfrobot.com/SKU_DFR0503_EN_Embedded_Thermal_Printer_V2.0)

### Inferences
- A "double deck box" form factor of about 100 × 90 × 75 mm (estimate) would hold a panel printer, 2× 18650 in a holder, a Pi Zero 2 W or ESP32-S3, a buck converter, an encoder and a 0.96" OLED. Using a cat printer instead lets the device be a small "remote" (controller, OLED and knob) beside a stock cat printer, or a sleeve that holds both.
- Theming ideas: Momir Vig's Simic green/blue colors, mana-symbol knob caps, an embossed "X" or Momir art on the lid, and a slot to store spare paper rolls.
- Printables or Thingiverse should be searched directly for "Momir" before designing from scratch. The search engine used here may not index those sites well.

### Gaps
- No existing Momir or MTG printer case was confirmed on Printables, Thingiverse or MakerWorld.

---

## 7. Wiring gotchas

### Takeaway
Adafruit and CSN-class TTL printers accept 3.3 V logic and tolerate 5 V, so a Pi or ESP32 can connect directly. Wire TX to RX and RX to TX, and always share a common ground. Read the baud rate (9600 or 19200) from the self-test page. Feed power through a separate heavy-gauge connection, never through the controller.

### Cited Findings
- 3.3 V logic, 5 V tolerant, so a direct GPIO connection to a Pi is safe. Wire colors on the Mini: black is GND, yellow is data into the printer, green is data out — [Adafruit Learn](https://learn.adafruit.com/mini-thermal-receipt-printer.md?view=all)
- Printer RX goes to Pi TX and printer TX goes to Pi RX — [CircuitDigest](https://circuitdigest.com/microcontroller-projects/thermal-printer-interfacing-with-raspberry-pi-zero-to-print-text-images-and-bar-codes)
- Baud rate is 9600 or 19200 and is printed on the self-test page. Mini and Tiny: hold the button while applying power. Nano and Guts: apply power, then tap the button — [Adafruit Learn](https://learn.adafruit.com/mini-thermal-receipt-printer.md?view=all)
- Some QR204 variants have RS232 rather than TTL on the 5-pin port, so pick the TTL version — [manuals.plus QR204](https://manuals.plus/ae/1005005402581719)
- A DTR hardware handshake exists on some firmware but needs internal soldering — [Adafruit Learn](https://learn.adafruit.com/mini-thermal-receipt-printer.md?view=all)

### Inferences
- **Never connect an RS232 printer port to GPIO.** RS232 uses ±12 V levels and will destroy the GPIO pin. Buy the TTL model, or add a MAX3232 level shifter.
- On a Pi Zero 2 W, enable the PL011 UART on GPIO14/15 and disable the serial console. Without flow control, pace image data at 9600 or 19200 baud, which takes about 0.5-1 s per 26 KB image at 19200 (calculation). Alternatively, use the printer's USB port if it has one (Tiny, DFR0503), which avoids UART pacing.
- Because the printer itself is the bottleneck at 25-80 mm/s, an 88 mm card takes about 1-3.5 s to print.

### Gaps
- No source confirms the logic level for generic QR204 or EM5820 units. Measure the printer's TX idle voltage before connecting it to a 3.3 V-only ESP32 pin.

---

## 8. Example bills of materials (approximate USD, late 2026)

Prices with a citation come from the sources above. Prices marked "est." are **unverified estimates** from general market knowledge and should be checked before publishing.

### Budget (about $45-60): Bluetooth cat printer + Pi Zero 2 W "remote"
| Part | Example | Price |
|---|---|---|
| Printer | GB01/GB03/MX10 cat printer (BLE, internal battery, 384 dots) | about $20 ([rbaron](https://rbaron-net.pages.dev/blog/2021/08/15/Reverse-engineering-the-cat-printer-bluetooth-protocol), 2021 figure) |
| Controller | Raspberry Pi Zero 2 W | $15 list, about $21 street ([BetaNews](https://betanews.com/article/raspberry-pi-zero-2-w); [raspberry.tips](https://raspberry.tips/en/raspberrypi-infos/raspberry-pi-zero-2-w-alternative-sold-out)) |
| Storage | 16-32 GB microSD | est. $6-8 |
| Input/display | KY-040 rotary encoder + 0.91" SSD1306 OLED | est. $5 |
| Power | Small USB power bank (or 1S LiPo + charger/boost for the Pi only) | est. $10 |
| Paper | 57 × 30 mm rolls, or cat-printer sticker rolls | est. $8-10 |
| Case | 3D printed | filament cost |
Trade-off: no high-current wiring at all, but it depends on an unmaintained, reverse-engineered BLE stack ([NaitLee](https://github.com/NaitLee/Cat-Printer)), and pairing reliability is unknown.

### Mid (about $70-100): TTL panel printer + Pi Zero 2 W + 2S Li-ion
| Part | Example | Price |
|---|---|---|
| Printer | CSN-A2 / QR204 TTL (5-9 V), or a generic 58 mm TTL/USB embedded module | about $59 retail generic ([Fruugo](https://www.fruugo.ca/aiebcy-embedded-thermal-receipt-printer-58mm-mini-printing-module-low-noise-with-usbrs232ttl/p-334464131)); AliExpress est. $20-35 |
| Controller | Pi Zero 2 W (headers) | $15-21 |
| Storage | 32 GB microSD | est. $8 |
| Battery | 2× 18650 (good brand) + 2S holder + 2S BMS + 2S USB-C charge board | est. $20-25 |
| Logic rail | 5 V 3 A buck converter (for example MP1584/LM2596-class) | est. $3 |
| Bulk caps | 2200 µF/16 V on the printer, 1000 µF on 5 V | est. $2 |
| Input/display | EC11 encoder + 0.96" SSD1306 OLED + one arcade "Momir" button | est. $8 |
| Paper | BPA/phenol-free 57 × 30 mm, 10-pack | est. $10-15 |
| Case | 3D printed deck-box-style enclosure (custom) | filament cost |
Trade-off: the proven printer type (as in [oboyone](https://github.com/oboyone/mb_thermal_printer)) at an in-spec 7.4-8.4 V, which prints dark. Requires careful battery and BMS work.

### Premium (about $380-420): Epson TM-P20II + ESP32-S3 or Pi controller
| Part | Example | Price |
|---|---|---|
| Printer | Epson TM-P20II BT (C31CJ99101), 58 mm, 203 dpi, 100 mm/s, own 1240 mAh battery | $338.99 at CDW ([CDW](https://www.cdw.com/product/epson-mobilink-tm-p20ii-2-bluetooth-wireless-portable-receipt-printer-bl/7740161?pfm=srh)) |
| Controller | Pi Zero 2 W (BT ESC/POS), or a phone web app | $15-21 |
| UI | Encoder + OLED, or a 2" color TFT showing card previews | est. $10-20 |
| Power | Small power bank for the controller | est. $15 |
| Paper | Epson-approved or phenol-free 58 mm rolls | est. $15 |
Trade-off: commercial-grade reliability, a documented ESC/POS protocol and a built-in battery, at roughly 5-8× the cost of a DIY printer.

### Alternative mid option: ESP32-S3 instead of a Pi
Replace the Pi with an ESP32-S3 (8 MB PSRAM) board and a microSD breakout (est. $10-15 total). The benefit is boot in under 1 s and lower idle power. The cost is a pre-processed 1-bit image library on SD and more firmware work. See the [HA ESP32-S3 TTL printer build](https://community.home-assistant.io/t/fully-esphome-ttl-thermal-printer/904742) and the [DigiKey ESP32 ESC/POS guide](https://circuitdigest.com/microcontroller-projects/how-to-interface-thermal-printer-with-esp32).
