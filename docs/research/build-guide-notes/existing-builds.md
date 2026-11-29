# Existing Momir Vig / Momir Basic Printer Builds (catalogue, as of 2026-11-16)

Method note: GitHub was searched through the `gh` CLI (queries "momir", "momir printer", "momir vig", "momir basic", "mtg thermal printer"), and about 65 READMEs plus selected docs and code files were read. Web searches covered Reddit, Printables, Hackaday, YouTube, Etsy/Tindie and X. Reddit pages and the Printables model page refused automated fetching (blocked / HTTP 403), so Reddit-only builds are known only second-hand. "Created" dates are GitHub repository creation dates from the GitHub API, not necessarily the build date. The user's own repo (reeves17/momir-vig-printer) is excluded.

## What projects exist, and what are their concrete details?

### Takeaway
There are at least 45 distinct public Momir printer projects, and most of them appeared in 2026. The dominant pattern is a Raspberry Pi (Zero 2 W/3/4/5) running Python, a 58 mm ESC/POS thermal printer over TTL serial or USB, a KY-040 rotary encoder or three buttons, and an SSD1306 OLED or TM1637 7-segment display. Card data is pre-built offline from Scryfall bulk data or MTGJSON AtomicCards, and the printout is dithered art plus text. Notable outliers include ESP32-S3 firmware (MoritzHayden esp32 branch, 1nfinia, kaopectate), browser and phone apps driving Bluetooth printers (momir.io, Android apps), a Sunmi V2 POS handheld, and a battery-powered Pi Zero W with thumbwheel dials (calvin-young, $75.48 BOM).

### Cited Findings

#### A. Raspberry Pi + thermal printer appliances (most mature / most-starred first)

- **oboyone/mb_thermal_printer**: the most-starred repo (54 stars, 6 forks), created 2024-02-12. Hardware is a Raspberry Pi 4, a QR204 thermal printer, 3x KY-004 push buttons (+/- CMC, print), a 0.91" 128x32 I2C OLED, a 9V 2A adapter for the printer, a soldering breadboard and a 32 GB SD card. The pipeline uses MTGJSON AtomicCards.json to get Scryfall IDs, looks up image URLs through the Scryfall API, downloads images into one folder per CMC, and converts them with ImageMagick to monochrome BMP (and to headerless PBM binaries). momir_basic.py starts from crontab. It prints full card images — [oboyone/mb_thermal_printer](https://github.com/oboyone/mb_thermal_printer)
  - Fork **Navis62/mb_thermal_printer** adds Pi Zero 2 W compatibility (same pinout). It moves to Scryfall bulk data (one card per Oracle ID), wires the printer to /dev/serial0 at 9600 baud with only Pi TX to printer RX needed, and powers the printer's VH from a separate 9 V supply, with an optional single-supply step-down. Its v1.0.0 release adds settings-driven config, delta downloads, parallel processing and a systemd service — [Navis62 README](https://github.com/Navis62/mb_thermal_printer), [Navis62 release v1.0.0](https://github.com/Navis62/mb_thermal_printer/releases/tag/v1.0.0)
  - Other forks are arthur-lagenebre/mb_thermal_printer (notes the pinout also works on a Pi Zero 2 W) and arr0nax/momir (forked 2026-09-12) — [arthur-lagenebre fork](https://github.com/arthur-lagenebre/mb_thermal_printer), [arr0nax/momir](https://github.com/arr0nax/momir)
  - A Feb 2024 X post by @IslandGoSAMe amplified a Reddit post of a Pi + thermal printer + Scryfall-image "Momir Basic Machine". The timing matches oboyone's repo, but the link is not confirmed — [X post](https://x.com/IslandGoSAMe/status/1758540327642657199)

- **MoritzHayden/momir-basic-printer ("MBP")**: 33 stars, 6 forks, created 2026-03-02, active through Sept 2026.
  - Main branch: Raspberry Pi 3 B+, Maikrt MC206H thermal printer, 57 mm x 30 mm paper, KY-040 rotary encoder, MakerFocus SSD1306 OLED (128x64), 12V rocker switch, SHNITPWR 60W supply, LM2596 buck converter, and a 4-channel I2C logic level converter for the 5V printer serial. The enclosure STLs are in the repo and sourced from Printables model 1735878.
  - Software: Python with python-escpos and a systemd service. It downloads Scryfall bulk data and art and dithers it on-device. It runs offline after that.
  - Printout: art, name and mana cost, oracle text, and an optional QR code linking to Scryfall.
  - config.ini is extensive. It covers GPIO-based DTR hardware flow control with a timeout, CMC range 0–16, excluded sets and layouts, a text-replacement map for printer-safe characters, and long-press reset — [MoritzHayden/momir-basic-printer](https://github.com/MoritzHayden/momir-basic-printer)
  - esp32 branch: a handheld ESP32-S3 N16R8 (16 MB flash, 8 MB PSRAM) programmed through PlatformIO/Arduino. A Mini 360 buck converter takes 7.8V down to 5V, with a TM1637 display and a KY-040 encoder. A pre-built `momir.bin` creature DB is flashed to LittleFS and loaded into PSRAM, giving O(1) per-CMC lookup. It prints text plus a Scryfall QR code using native ESC/POS `GS ( k`, with oracle text wrapped at 32 chars, and has no art. The README warns: "DO NOT CONNECT" printer TX, which idles at 5V and would damage the ESP32 — [esp32 branch](https://github.com/MoritzHayden/momir-basic-printer/tree/esp32)
  - trentcraighart/momir-basic-printer carries the same README/description (copy/fork) — [trentcraighart](https://github.com/trentcraighart/momir-basic-printer)

- **Printables "Momir Basic All-In-One MTG Printer"** by streamie_weenie (model 1735878): an all-in-one enclosure. Per the search snippet, its parts include a Maikrt thermal printer, a TM1637 display and a rotary encoder, and the code is adapted from two existing GitHub projects. The page itself returned 403 to fetch — [Printables 1735878](https://www.printables.com/model/1735878-momir-basic-all-in-one-mtg-printer)

- **Stefan-Horst/MtG-Printer**: 8 stars, created 2026-06-12.
  - Hardware: Raspberry Pi 1 Model B running DietPi, QR204 58mm printer on UART, 1.54" 128x64 OLED (CH1116 sold as SH1106), KY-040 rotary encoder, LED push button, an 8000mAh UPS with 5V and 9V outputs (9V 2A for the printer), and a USB WiFi dongle.
  - Enclosure: a hand-cut acrylic box.
  - Cost: itemised at about €90 electronics plus €40 materials, about €130 ($150) total.
  - Software: Python, python-escpos[serial], luma.oled and rpi-lgpio.
  - Two print modes: (1) the full card image (Scryfall border_crop), or (2) custom-rendered text with art_crop, using original MTG fonts and the Mana font for symbols.
  - Controls: double-click prints the Momir Vig avatar card, a button shows the last card's info on the display, double-click toggles mode and reprints the last card, and long-presses shut down or restart.
  - Data: fully offline after first sync, with auto-update when online. Data is about 4 GB — [Stefan-Horst/MtG-Printer](https://github.com/Stefan-Horst/MtG-Printer)

- **DonKaktus95/MomirPrinter**: created 2026-07-15. Raspberry Pi 3B+ (developed on an old Pi B rev.1) with a CSN-A5 serial thermal printer from AliExpress. It uses 3 buttons and a TM1637 6-digit 7-segment display, a 5V 3A supply shared by Pi and printer, and a 3D-printed box. Card data comes from Scryfall Oracle Cards bulk data, converted to creatures.jsonl. Art download and formatting (over 1 GB) took just under 2 h on first run and is incremental afterwards. It runs as a systemd service. The author says no AI was used — [DonKaktus95/MomirPrinter](https://github.com/DonKaktus95/MomirPrinter); enclosure: [Printables 1782320 "Printer for Momir Basic"](https://www.printables.com/model/1782320-printer-for-momir-basic) (mirrored at [3dsearch](https://3dsearch.net/model/printer-for-momir-basic-1782320))

- **calvin-young/momir-machine**: v1.0.0, created 2026-10-12.
  - Hardware: Raspberry Pi Zero W, EM5820 58mm printer module over USB (ID 28e9:0289), two Adafruit mechanical decade-counter thumbwheels (tens 0–1, ones 0–9, on 12 GPIO lines) and an LED triangle pushbutton. There is no display (headless).
  - Power: battery, using 2x 18650 cells, a 2S BMS, a USB-C 2S charger board, an MT3608 boost (7V for the printer) and an LM2596 buck (5V for the Pi).
  - Cost: $75.48 per machine, $110.28 including multi-packs.
  - Dial values 17/18/19 act as controls: Pauper-only toggle, Universes Beyond toggle, and print a reference sheet.
  - Data: a catalog pre-built from Scryfall on a bigger machine. Art is pre-dithered to 384px 1-bit.
  - Double-faced cards print with a "FOLD HERE" line.
  - The README lists momir-basic-printer, ape3000.com/momir and a "Deluxe printer version" Reddit post as prior art — [README](https://github.com/calvin-young/momir-machine), [HARDWARE.md](https://github.com/calvin-young/momir-machine/blob/main/docs/HARDWARE.md), [DECISIONS.md](https://github.com/calvin-young/momir-machine/blob/main/docs/DECISIONS.md)

- **devlinmacpherson/MomirBox**: 6 stars, created 2026-03-19. Any Pi (3/4/Zero 2 W) with a 58mm USB thermal printer at /dev/usb/lp0; the author recommends a 5V-input model. It uses an SSD1306 128x64 OLED, a KY-040 encoder, and one 5V 6A supply feeding both printer and Pi through screw terminals. Data is a local SQLite DB built from Scryfall Oracle Cards with pre-dithered art, which takes "a few hours" to build. Software is Python with gpiozero, python-escpos and adafruit-circuitpython-ssd1306, run under PM2. CMC range is 0–16, and a 3 s hold shuts it down — [devlinmacpherson/MomirBox](https://github.com/devlinmacpherson/MomirBox)

- **colefin8/momir-basic-printer ("scryfall-thermal")**: 6 stars, created 2026-02-14. Python 3.9+ CLI that queries the Scryfall random API live for a creature at a given mana value. It renders a receipt image with art, rules text and mana symbols (Scryfall symbology SVGs through CairoSVG) and prints to USB or network ESC/POS 58/80mm printers (384/576px). It has a dry-run PNG mode. Hardware mode on a Pi 3 B uses a rotary encoder and a bare 2-digit common-cathode 7-segment display, multiplexed with 2N2222/TIP120 transistors. It runs as a systemd service — [colefin8/momir-basic-printer](https://github.com/colefin8/momir-basic-printer)

- **datixai/mtg-thermal-printer**: created 2026-03-27. Raspberry Pi 5 (4GB) with a Maikrt MC206H serial printer behind a level shifter with DTR. Display is an SSD1306 OLED and input a KY-040 encoder, powered by a 12V 60W PSU through an LM2596 to the Pi, with an ABS enclosure. This parts list is nearly identical to MoritzHayden's. The offline DB holds 70k+ cards, with toggleable type filters (Artifact, Battle, Creature, Enchantment, Instant, Planeswalker, Sorcery). It prints dithered art and a Scryfall QR code, and has a Flask web dashboard plus a static Vercel site, a simulation mode, and boot in under 30 s — [datixai/mtg-thermal-printer](https://github.com/datixai/mtg-thermal-printer)

- **F3A5T/mtg-thermal-deck ("MTG Console")**: created 2026-03-08. Raspberry Pi Zero 2W with a Pimoroni Display HAT Mini (320x240 IPS with 4 buttons) and a PiSugar Mini battery. It drives any ESC/POS serial printer (58mm recommended; default profile POS-5890 at 9600 baud), with the printer on its own supply.
  - Modes: Momir Basic, Token Printer with A–Z letter filter, a 4-player life tracker, and Info (shows battery level).
  - A Flask web UI adds a card browser, Moxfield/Archidekt decklist printing, a virtual booster draft for 2–8 players, and sealed pool generation.
  - Networking: WiFi AP+STA hotspot.
  - Printing: an Art toggle allows text-only printing. Screen blanks after 30 s to prevent burn-in. Offline local DB — [F3A5T/mtg-thermal-deck](https://github.com/F3A5T/mtg-thermal-deck)

- **SirPoonga/momir-summoner**: created 2026-06-25. A web app hosted on a Raspberry Pi 3 B, with a phone as the controller (PWA). It prints to a Polaroid Mint-compatible Bluetooth photo printer through Bluetooth OBEX FTP (JPEG). Power is a battery pack, and the Pi can host a "Momir" hotspot using dual WiFi (USB adapter as uplink). It uses a local SQLite DB from Scryfall bulk data. It deliberately does not download or cache official card art; previews are generated locally. Features include printed-card tracking and "mark as printed", resummon, DFC front/back printing, and per-printer margin calibration — [SirPoonga/momir-summoner](https://github.com/SirPoonga/momir-summoner)

- **PlazmaEssence/momir-basic**: created 2026-06-26. Python, with MTGJSON AtomicCards loaded into SQLite with an FTS5 name index (about 18,800 creatures). Art is fetched on demand from Scryfall and cached. Printer drivers are swappable (mock PNG, or escpos USB/serial/network) behind a shared print service, so the card app and an image/text upload app don't race for the device. It deploys to a Pi 4 with a control panel at momir.local, a WiFi list and an AP fallback. An optional 2.8" ESP32 touchscreen over USB acts as a physical +/- and hold-to-summon panel — [PlazmaEssence/momir-basic](https://github.com/PlazmaEssence/momir-basic)

- **outsiderXI/Momir-Vig-Printer** (created 2026-03-28) and **outsiderXI/momir-basic-web-app** (2026-04-22). Raspberry Pi or Linux, or an old laptop, with an Epson TM-T88-family USB ESC/POS printer. The console version takes one unified input: a number prints a Momir creature, a token name such as "rat" or "treasure" prints a token, and an exact card name prints that card. Its full offline image cache needs about 60 GB. The web-app version is a headless Pi that prints its own URL at boot, serves a phone PWA, uses live Scryfall lookups, keeps recent print history, and puts a lock around print calls — [Momir-Vig-Printer](https://github.com/outsiderXI/Momir-Vig-Printer), [momir-basic-web-app](https://github.com/outsiderXI/momir-basic-web-app)

- **gljmelton/Momir-Vig-Machine**: created 2026-04-05. Pi with 3 GPIO buttons, using Scryfall bulk oracle data and pre-downloaded monochrome PNGs. Excluded sets and layouts are configurable. Printout: name and CMC, image, type line, oracle text, P/T — [gljmelton/Momir-Vig-Machine](https://github.com/gljmelton/Momir-Vig-Machine)

- **101Lizardman/mmv-machine**: created 2026-04-29. A fullscreen tkinter GUI with buttons for CMC 0–16 and a Momir Vig background image. Data is a SQLite DB of about 18,200 creatures imported from MTGJSON AtomicCards in about 3 s. It prints text to an Epson TM-U220D 9-pin dot-matrix printer through a CH340 USB-serial adapter — [101Lizardman/mmv-machine](https://github.com/101Lizardman/mmv-machine)

- **Cthuloops/momir-vig**: created 2026-05-09. Written in C for Linux/Pi, using libcurl, cJSON and POSIX termios RS232 to a BTP-R180II printer (180 DPI, 57.5mm paper). It caches Scryfall bulk data for 7 days and has Unity unit tests. Image dithering is still on the roadmap — [Cthuloops/momir-vig](https://github.com/Cthuloops/momir-vig)

- **jeromkiller/YetAnotherMomirPrinter**: created 2026-03-24. Python with Scryfall and an Epson TM-T88V. It aims to reproduce nearly all layouts, including split cards and DFCs on one strip with a fold line, and can also run as a REST API — [jeromkiller/YetAnotherMomirPrinter](https://github.com/jeromkiller/YetAnotherMomirPrinter)

- **Sharkcat-public/portable-momir-vig** (2026-03-26): Pi with uv and systemd; the README covers setup only — [repo](https://github.com/Sharkcat-public/portable-momir-vig). **BrentMosier/momir-basic-rust** (2026-09-30): Rust for a Pi and thermal printer; only the Scryfall Oracle download step is done — [repo](https://github.com/BrentMosier/momir-basic-rust). **gmarsi/MomirPi** (2024-12-02): Pi with a USB ESC/POS printer and pre-made 400px 200dpi B/W images — [repo](https://github.com/gmarsi/MomirPi). **jbedette/momir** (2024-11-14): a Pi touch GUI with art crop composited onto a canvas, plus a work-in-progress attempt to reverse-engineer a Bluetooth label printer's app handshake — [repo](https://github.com/jbedette/momir). **dopeysboy/momir_vig** (2026-02-13): a Pi-served website printing to a receipt printer, text only — [repo](https://github.com/dopeysboy/momir_vig). **Haplo064/Momir** (2026-03-26): the author built a Pi, Python and thermal printer box years ago and plans an ESP32 rewrite with a rechargeable battery and better enclosure — [repo](https://github.com/Haplo064/Momir). **knotfield/momir**: empty placeholder — [repo](https://github.com/knotfield/momir)

#### B. Microcontroller builds (Arduino / ESP32 / Pico)

- **BryGuy501/Momir-Printer**: created 2018-11-20, the earliest hardware build found. Arduino with an SD card, rotary encoder, 16x2 I2C LCD, and the Adafruit_Thermal library over SoftwareSerial (sketch `knob_sd_lcd_printer.ino`) — [BryGuy501/Momir-Printer](https://github.com/BryGuy501/Momir-Printer)
- **StevenM-PO/MomirBasicMachine**: created 2024-03-08. Arduino with a 4x4 button matrix and an Adafruit 0.56" 4-digit 7-segment display with backpack. It uses an SD card reader and a thermal printer through Adafruit_Thermal and SoftwareSerial, and the repo includes a schematic PDF and parts list — [StevenM-PO/MomirBasicMachine](https://github.com/StevenM-PO/MomirBasicMachine)
- **1nfinia/mtg-random-creature-printer-esp32s3**: created 2026-07-01. ESP32-S3 on ESP-IDF v6.0.1 with an EC11 rotary encoder and a 0.96" SSD1306 OLED. A microSD card holds pre-built `cards_printer.bin` (GBK + ESC/POS payloads) plus 8-byte offset index files per CMC. It drives a TTL UART printer at 9600 8N1, prints text in Chinese, and has no art. CMC range is 1–15. Roadmap includes Busy/DTR flow control and an enclosure/PCB — [1nfinia repo](https://github.com/1nfinia/mtg-random-creature-printer-esp32s3)
- **kaopectate/ESP32-Momir-Basic-Printer**: created 2026-03-29. ESP32-S3 Arduino sketch with WiFi and a built-in WebServer (web UI), an SSD1306, and live Scryfall `/cards/random?q=` calls through HTTPClient and ArduinoJson. It optionally prints the Scryfall URI — [kaopectate repo](https://github.com/kaopectate/ESP32-Momir-Basic-Printer)
- **gustavolyra/momir**: created 2024-11-14. Raspberry Pi Pico W running CircuitPython, with a QR204 printer, SSD1306 OLED and 3 buttons. It queries Scryfall live over WiFi and prints text only; bitmap art printed as garbage characters — [gustavolyra/momir](https://github.com/gustavolyra/momir)
- **WilliamBCampbell/momir_basic ("Token_Machine")**: created 2026-08-29. A Python prototype being ported to ESP32-S3 (ESP-IDF 5.5.3) with an Adafruit 1.14" 240x135 ST7789 TFT, an Adafruit I2C rotary encoder (5880) and buttons. Its main purpose is token printing, with Momir as a bonus mode. Printer profiles include label_printer and POS-80C — [WilliamBCampbell/momir_basic](https://github.com/WilliamBCampbell/momir_basic)
- **AidanMikhail/Momir-Basic**: created 2026-08-03. An ESP32 with a 4x4 keypad and 128x64 SSD1306 OLED working as a serial (115200 baud) keypad for a PC. Keys send the CMC, request a reprint (A) or exit; there is a 120 s response timeout — [AidanMikhail/Momir-Basic](https://github.com/AidanMikhail/Momir-Basic)
- **ParadoxicalLemon/Momir-Printer** (2024-07-16): "An attempt" at an Arduino fetching a random Scryfall creature and printing its image — [repo](https://github.com/ParadoxicalLemon/Momir-Printer)

#### C. Laptop / desktop / CLI drivers (no dedicated hardware)

- **achimkrause/momir**: created 2014-08-21, the oldest found. Haskell, with MTGJSON AllSets.json and a POS58 USB printer at /dev/usb/lp0. Text only; you type a CMC at the prompt — [achimkrause/momir](https://github.com/achimkrause/momir)
- **pfirpfel/momir-prototype-nodejs**: created 2019-06-23. Node.js console app with about 80 MB of card data, printing to an optional Bluetooth ESC/POS printer — [pfirpfel](https://github.com/pfirpfel/momir-prototype-nodejs)
- **thetearex15/Momir-Printer-Script** (2026-03-31): a Python console script that prints to a Vretti V330M portable printer through a .txt and Notepad margins. It was written to avoid needing a case or 3D printer — [repo](https://github.com/thetearex15/Momir-Printer-Script). **MythicWebsite/momir** (2025-01-10): a Windows Python GUI and EXE that prints tokens to the default (preferably receipt) printer — [repo](https://github.com/MythicWebsite/momir). **dill/thermalvig** (2026-05-30): R code using a Phomemo M110, work in progress — [repo](https://github.com/dill/thermalvig). **electricbrass/momir** (2024-09-30): Rust CLI using the `scryfall` crate — [repo](https://github.com/electricbrass/momir). **Thoross/momir-cli** (2024): TypeScript CLI — [repo](https://github.com/Thoross/momir-cli). **drblain/momir-basic** (2019): Python Scryfall random-creature script — listed in GitHub search. **jacobrockow/token-printer** (2026-08-18): a Dockerised FastAPI + React app printing to a network ESC/POS printer, with a `/momir` mode — [repo](https://github.com/jacobrockow/token-printer)

#### D. Non-thermal / alternative output

- **herterjo/MomirDinA4** (2026-04-18): C# local web server that prints a full A4 page of creatures at one CMC, plus Momir emblems. It downloads the Scryfall DB (about 550 MB) and supports cube-file filters — [repo](https://github.com/herterjo/MomirDinA4)
- **PauperPrincess/MomirsMachine** (2026-07-18): Android app printing to a Canon Ivy 2 (2x3" ZINK sticky paper) with live Scryfall. About 1 minute per print — [repo](https://github.com/PauperPrincess/MomirsMachine)
- **Pajdusakova/kamir** (2021-08-07, Japanese): builds proxy data for "Kamir", a tabletop Momir machine, from MTGJSON AllPrintings.sqlite. A demo was shown on X — [repo](https://github.com/Pajdusakova/kamir)
- **ShadowTemplate/momir-vig-label-bot** (2026-02-26): Telegram bot @MomirVigLabelBot using ImageMagick and pango — [repo](https://github.com/ShadowTemplate/momir-vig-label-bot)
- A curated physical box of 400+ sleeved creatures, profiled in May 2017, is the pre-printer approach — [Card Kingdom Blog](https://blog.cardkingdom.com/momir-basic-irl/)

#### E. Builds known only from secondary coverage
- A Rhystic Studies article (2026-02-13) mentions a VolrathsShapeshifter device ("a thermal printer running Raspberry Pi and Python"), a Toxygene printer (receipt text with a low-res illustration), and Momir machines photographed at MagicCons. No repos were found for these — [Rhystic Studies](https://rhysticstudies.substack.com/p/momirs-vig-magics-luckiest-minigame)
- An X post by @TheAdonisMTG credits KnightAbby and magedissident with a machine featured in a video — [X post](https://x.com/TheAdonisMTG/status/2036201790417272877)
- A YouTube demo, "Playing MTG on a Printer? | Paper Momir Vig", is Android-based per the search snippet. The channel and date could not be extracted — [YouTube](https://www.youtube.com/watch?v=wOXniD9yqFY)
- calvin-young cites a "Deluxe printer version" Reddit post titled "The tiny MTG printer I made now has a full guide" (r/magicTCG). It was not fetchable — [Reddit link via calvin-young README](https://www.reddit.com/r/magicTCG/comments/1tdpp16/the_tiny_mtg_printer_i_made_now_has_a_full_guide/)

### Inferences
- The project count has exploded in 2026: well over 30 repos created between Feb and Oct 2026, compared with fewer than 10 from 2014–2024. This is probably driven by the Rhystic Studies video and article (Feb 2026), with AI-assisted coding visible in some repos (an AGENTS.md in katiewhalen42/MomirPrint).
- The MoritzHayden/datixai/streamie_weenie parts lists (Maikrt MC206H, KY-040, SSD1306, LM2596, level shifter, SHNITPWR 60W PSU, rocker switch) are nearly identical. This suggests a de facto reference BOM is spreading. The streamie_weenie enclosure is used by MoritzHayden, but whether they are the same person is unconfirmed.
- Common printer choices are the QR204, CSN-A5, MC206H and EM5820 TTL/USB panel modules for appliances, Epson TM-T88V for laptop/Pi web builds, and Phomemo/cat printers for phone builds.

### Gaps
- No Hackaday, Hackaday.io or Instructables articles on Momir printers were found.
- No Reddit thread could be read directly. Build details from r/magicTCG and other subreddits, including the "tiny MTG printer" deluxe build and the original Feb 2024 post, are unverified.
- No commercial seller of a finished Momir device was found on Etsy or Tindie, though those sites were not indexed by the search tool. momir.org presents itself as an "MTG Momir Basic printer", but its content could not be read — [momir.org](https://momir.org/)
- The channel and date for the YouTube demo could not be extracted.

## Are there phone/web apps or Bluetooth-printer variants?

### Takeaway
Yes, and there are many. The most polished is momir.io (Devin-Cooper), a static web app using Web Bluetooth to drive Phomemo M02/M02S/M02 Pro/T02/M04S/M04AS printers. It works on Chrome/Edge (Android and desktop) but not iOS. Several native Android apps target Phomemo, "cat printer" (GB01/MX05/GT01/YHK) and generic BLE/SPP ESC/POS printers, and Flutter and React Native cross-platform apps exist. No iOS Bluetooth-printer solution was found.

### Cited Findings
- **momir.io / Devin-Cooper/momir-printer**: created 2026-03-23, MIT.
  - Data: browser-only, with a 4.7 MB (under 1 MB gzipped) creatures.json built from MTGJSON AtomicCards (18,000+ creatures). Card images come from Scryfall.
  - Printing: Floyd-Steinberg dithering on Canvas, then Phomemo ESC/POS `GS v 0` raster over BLE (service FF00, write characteristic FF02).
  - Settings: Auto-print, Include Un-sets, Print Art, and Hide Preview (for surprise).
  - There is also a Python FastAPI version using bleak, plus a BLE tuning script.
  - Protocol detail: the M02 family uses 512-byte chunks. The M04S needs 205-byte chunks in bursts of 3 with 50 ms delay, plus different init bytes, and wide printers auto-rotate to landscape. The official app's L2CAP CoC fast path is unavailable from Web Bluetooth or bleak — [Devin-Cooper/momir-printer](https://github.com/Devin-Cooper/momir-printer), [momir.io](https://momir.io/)
- **acocalypso/Momir-Android**: Kotlin, created 2026-06-07; forked as ralbra/Momir-Android. A native Android port of momir-printer focused on the Phomemo M02S. It bootstraps by downloading AtomicCards into a compact index and does BLE ESC/POS raster with per-model chunking. It detects Phomemo devices by name prefix (M02S, M02 PRO, M02, T02, M04*, Mr.in_) — [acocalypso/Momir-Android](https://github.com/acocalypso/Momir-Android), [ralbra fork](https://github.com/ralbra/Momir-Android)
- **radamantis38/momirBudget ("Mimir MTG")**: Kotlin with Jetpack Compose, created 2026-10-20. It uses Scryfall live and targets BLE "cat printers" (WalkPrint, GB01, MX05, GT01, YHK clones) on 57mm paper. It implements the YHK protocol, including a `1D 49 F0 19` motor-unlock handshake and 12 ms/row pacing. Image processing combines Floyd-Steinberg, a high-pass filter and gamma correction. An APK is provided — [radamantis38/momirBudget](https://github.com/radamantis38/momirBudget)
- **crothen/momir-printer**: a Flutter app created 2026-03-02. It supports the Phomemo T02 (based on vivier/phomemo-tools, over BLE) and generic "Tiny Print" printers (based on Dejniel/TiMini-Print, over classic Bluetooth). Modes: Momir Vig, MoJhoSto (Momir + Jhoira instants/sorceries + Stonecloaker), and photo print. It calls Scryfall `/cards/random?q=type:creature+cmc:X` live — [crothen/momir-printer](https://github.com/crothen/momir-printer)
- **bloodf/momir-basic**: Expo SDK 54 / React Native 0.81, created 2026-03-28 (forked as etbusch). It uses `react-native-thermal-printer-driver` and has Scryfall search, history, a life counter, 11 locales, and an Expo SQLite cache. CI/CD runs to the Play Store. A dev-client build is needed because Expo Go can't drive the printer — [bloodf/momir-basic](https://github.com/bloodf/momir-basic), [etbusch fork](https://github.com/etbusch/momir-basic)
- **casplantje/Momir-Viginator-cs**: a C# Android app tested with a PT-230 Bluetooth receipt printer, which is recognized only if it advertises as PT-2XX. It uses Scryfall live and has a test-page button — [casplantje/Momir-Viginator-cs](https://github.com/casplantje/Momir-Viginator-cs)
- **katiewhalen42/MomirPrint** (Kotlin/Compose, 2026-08-03): Scryfall through Retrofit, Bluetooth ESC/POS with an optional QR code, and a print mode setting — [AGENTS.md](https://github.com/katiewhalen42/MomirPrint)
- **Gandalf-le-Gris/momir-printer** (TypeScript, 2026-08-13): a web app for "Seznik" Bluetooth thermal printers, "might not be compatible with iOS" — [repo](https://github.com/Gandalf-le-Gris/momir-printer)
- **MagieAlex/MomirSunmi** (Kotlin, 2026-08-05): runs on a Sunmi V2 Android POS handheld with a built-in 58 mm printer, fully offline.
  - Data: 30,423 cards and 31,156 artworks (427 MB), built on a PC from Scryfall bulk data and pushed over adb.
  - Rolls six card categories, not just creatures.
  - Prints 88 mm slips (the long edge of a card) with a QR or art layout. Supports 733 tokens, card search, and a camera scan that reads a slip's QR to open its tokens.
  - On-device Scryfall resync at 10 req/s.
  - The search tool also surfaced a MooBaloo/MomirSenraise repo with an identical description, now 404, possibly renamed — [MagieAlex/MomirSunmi](https://github.com/MagieAlex/MomirSunmi)
- **Ape/momir-printer** (JavaScript, 2024-02-24; live at ape3000.com/momir): a browser page that calls Scryfall `/cards/random` and uses `window.print()`. It has Show, Print and "RawBT" modes; RawBT is an Android raw ESC/POS print-service app (inferred from the name), plus a Zen mode — [Ape/momir-printer](https://github.com/Ape/momir-printer), [ape3000.com/momir](https://ape3000.com/momir/)
- **yousukealt-hue/momir** (2026-06-17): a Japanese Streamlit "Momir Web Printer" that fetches Japanese card versions from Scryfall and renders images with Japanese fonts — [repo](https://github.com/yousukealt-hue/momir)
- Older apps: **Epidilius/MomirVigV2**, an iOS app in Objective-C (2016) — listed in GitHub search; **Shade4827/MomirDraw**, a Svelte web app (2025, Japanese); **JVWebb/MomirVigBot**, a Discord bot (2023); **nprez/TTS-Momir-Basic-Tool**, for Tabletop Simulator (2024) — from the GitHub search results.
- Background on the cat-printer protocol: rbaron/catprinter (Python BLE for the GB01 family) and printkitty.js are the reference implementations — [rbaron/catprinter](https://github.com/rbaron/catprinter), [printkitty.js](https://github.com/sophienyaa/printkitty.js)

### Inferences
- Bluetooth phone builds avoid all electronics work but are fragmented by printer protocol: Phomemo FF00/FF02 ESC/POS raster, YHK/cat-printer proprietary, PT-2xx SPP ESC/POS, and TiMini. Each app supports only the family its author owned.
- iOS remains unserved because of the Web Bluetooth restriction. An iOS solution would need a native app or a Pi/ESP32 bridge with a web UI. The Pi-hosted web UIs (outsiderXI, SirPoonga, F3A5T, PlazmaEssence) and kaopectate's ESP32 web server are phone-agnostic alternatives.

### Gaps
- No Momir app was confirmed for MXW01 or PeriPage printers.
- No iOS Bluetooth-printing Momir app was found.

## What features beyond basic go into notable builds?

### Takeaway
Common extras:
- art on/off and text-only modes
- QR codes to Scryfall
- set and layout exclusions (Un-sets, Universes Beyond)
- reprint or show last card
- token printing
- DFC/fold-line printing
- printing the Momir Vig avatar
- offline DB with auto-update
- web/phone control

Rarer ones: MoJhoSto, Pauper-only pools, multi-type rolls, life counters, draft/sealed and decklist printing, color-matched mana costs, and printed-card history.

### Cited Findings
- **Alternate formats**: MoJhoSto (Momir + Jhoira + Stonecloaker) — [crothen](https://github.com/crothen/momir-printer). Six roll categories (permanents, creatures, artifacts, enchantments, planeswalkers, spells) — [MagieAlex/MomirSunmi](https://github.com/MagieAlex/MomirSunmi). Toggles for seven card types — [datixai](https://github.com/datixai/mtg-thermal-printer). A colored-mana-cost matching variant that rolls 60% creature / 30% noncreature permanent / 10% instant or sorcery — [gmarsi/MomirPi](https://github.com/gmarsi/MomirPi).
- **Pool filters**: Pauper-only and Universes Beyond toggles — [calvin-young](https://github.com/calvin-young/momir-machine). Include Un-sets — [momir.io](https://momir.io/). Configurable excluded sets and layouts — [MoritzHayden](https://github.com/MoritzHayden/momir-basic-printer), [gljmelton](https://github.com/gljmelton/Momir-Vig-Machine). Cube file or digital/funny toggles — [herterjo](https://github.com/herterjo/MomirDinA4).
- **Tokens**: a token printer with A–Z filter — [F3A5T](https://github.com/F3A5T/mtg-thermal-deck). Token-name input with P/T and color disambiguation — [outsiderXI](https://github.com/outsiderXI/Momir-Vig-Printer). Printing the tokens a card creates (733 tokens), plus a QR scan of an earlier slip to fetch its tokens — [MagieAlex](https://github.com/MagieAlex/MomirSunmi). A token-first device — [WilliamBCampbell](https://github.com/WilliamBCampbell/momir_basic).
- **Reprint / history**: reprint the last card in the other mode, show the last card on the display, print the avatar card — [Stefan-Horst](https://github.com/Stefan-Horst/MtG-Printer). Reprint key — [AidanMikhail](https://github.com/AidanMikhail/Momir-Basic). Recent print history — [outsiderXI web app](https://github.com/outsiderXI/momir-basic-web-app). Printed-card tracking and resummon — [SirPoonga](https://github.com/SirPoonga/momir-summoner).
- **Print content options**: art toggle or text-only (faster, less paper) — [F3A5T](https://github.com/F3A5T/mtg-thermal-deck), [momir.io](https://momir.io/). Full card image versus custom text render with real fonts and mana symbols — [Stefan-Horst](https://github.com/Stefan-Horst/MtG-Printer). Mana symbols from Scryfall symbology — [colefin8](https://github.com/colefin8/momir-basic-printer). QR code to Scryfall — [MoritzHayden](https://github.com/MoritzHayden/momir-basic-printer), [datixai](https://github.com/datixai/mtg-thermal-printer). Hide preview for surprise — [momir.io](https://momir.io/). Fixed 88 mm slips that shuffle like cards — [MagieAlex](https://github.com/MagieAlex/MomirSunmi). DFC/split cards on one strip with a fold line — [jeromkiller](https://github.com/jeromkiller/YetAnotherMomirPrinter), [calvin-young](https://github.com/calvin-young/momir-machine).
- **Extras**: life tracker, draft, sealed, Moxfield/Archidekt decklist printing — [F3A5T](https://github.com/F3A5T/mtg-thermal-deck). Life counter — [bloodf](https://github.com/bloodf/momir-basic). Print arbitrary images and text — [PlazmaEssence](https://github.com/PlazmaEssence/momir-basic), [Devin-Cooper print dialog](https://github.com/Devin-Cooper/momir-printer). Reference sheet print — [calvin-young](https://github.com/calvin-young/momir-machine). Printing the device's own URL on boot — [outsiderXI web app](https://github.com/outsiderXI/momir-basic-web-app).
- **Operations**: safe-shutdown long-press — [MomirBox](https://github.com/devlinmacpherson/MomirBox), [Stefan-Horst](https://github.com/Stefan-Horst/MtG-Printer). Battery gauge — [F3A5T](https://github.com/F3A5T/mtg-thermal-deck). Hotspot/AP mode — [SirPoonga](https://github.com/SirPoonga/momir-summoner), [PlazmaEssence](https://github.com/PlazmaEssence/momir-basic), [F3A5T](https://github.com/F3A5T/mtg-thermal-deck). Mock/dry-run printer for development — [colefin8](https://github.com/colefin8/momir-basic-printer), [F3A5T](https://github.com/F3A5T/mtg-thermal-deck), [PlazmaEssence](https://github.com/PlazmaEssence/momir-basic).

### Inferences
- Builds that will see repeated table use tend to add three things: a reprint/last-card function (a jam or a torn print is common), safe shutdown or a fast cold boot, and an art toggle, since art is slow and uses paper.

### Gaps
- No build was found with dedicated counters or dice beyond F3A5T's life tracker and the bloodf app.

## What did builders say worked well or badly?

### Takeaway
The recurring lessons are:
- Power the printer separately and adequately (9V 2A or a boost to 7V), and share ground.
- Never feed 5V printer TX into a 3.3V Pi/ESP32 pin; use a level shifter or leave it unconnected.
- Pre-build the card DB and dithered art on a PC rather than on a Pi Zero or Pi 1.
- Arduino and Pico struggle to print images.
- Handle DFC, adventure, prepare and token layouts carefully.
- Plan for safe shutdown and SD-card corruption.
- BLE printers need per-model chunk and pacing tuning.

### Cited Findings
- **Arduino**: oboyone could never get an Arduino UNO to print images with his printer after "many hours" and pivoted to a Pi — [oboyone](https://github.com/oboyone/mb_thermal_printer). A Pico W in CircuitPython printed bitmaps as random characters, so that build went text-only — [gustavolyra](https://github.com/gustavolyra/momir).
- **Logic levels**: printer TX idles at 5V and will damage a 3.3V ESP32-S3, so don't connect it. Power the TM1637 and KY-040 from 3V3 — [MoritzHayden esp32](https://github.com/MoritzHayden/momir-basic-printer/tree/esp32). Use an independent printer supply with a common ground, and never wire 5V TX to ESP32 RX — [1nfinia](https://github.com/1nfinia/mtg-random-creature-printer-esp32s3). Pi builds use an I2C/UART level converter — [MoritzHayden](https://github.com/MoritzHayden/momir-basic-printer), [datixai](https://github.com/datixai/mtg-thermal-printer).
- **Power**:
  - A plain power bank without a buffer may supply unstable power, so Stefan-Horst used a UPS with 5V and 9V outputs. Undervolting the printer requires retuning image contrast and threshold — [Stefan-Horst](https://github.com/Stefan-Horst/MtG-Printer).
  - A 5V-input USB printer simplifies power — [MomirBox](https://github.com/devlinmacpherson/MomirBox).
  - Power the printer from its own supply, not Pi 5V — [F3A5T](https://github.com/F3A5T/mtg-thermal-deck).
  - calvin-young's 2S charger board only accepts plain 5V USB (no PD). The power switch cuts power hard, so the Pi runs fsck every boot — [calvin-young HARDWARE.md](https://github.com/calvin-young/momir-machine/blob/main/docs/HARDWARE.md).
- **Pre-processing and performance**:
  - Pi Zero JSON parsing is slow, so the catalog is pre-built and pickled. Cold boot went from about 52 s to 16 s by starting the service early, dropping the initramfs, disabling BT and display, and caching python-escpos's printer DB — [calvin-young DECISIONS.md](https://github.com/calvin-young/momir-machine/blob/main/docs/DECISIONS.md).
  - Initialisation on a Pi 1 takes over 1 h, compared with under 10 min on a PC — [Stefan-Horst](https://github.com/Stefan-Horst/MtG-Printer).
  - The creatures script crashed on the Pi, so DonKaktus95 ran it on a PC. Art took about 2 h and over 1 GB — [DonKaktus95](https://github.com/DonKaktus95/MomirPrinter).
  - A Pi Zero is slow at downloading thousands of images, so F3A5T fetches on a dev machine and rsyncs — [F3A5T](https://github.com/F3A5T/mtg-thermal-deck).
  - Building the art DB takes hours — [MomirBox](https://github.com/devlinmacpherson/MomirBox).
  - A full image cache needs about 60 GB — [outsiderXI](https://github.com/outsiderXI/Momir-Vig-Printer).
- **Card-pool edge cases**:
  - Transform cards with a non-creature front got included, and prepare cards only print the creature part — [DonKaktus95](https://github.com/DonKaktus95/MomirPrinter).
  - calvin-young documents 13 issues. Examples: a Universes Beyond filter bug where a list was compared to a string, so 2,108 cards were never excluded; 24 token-layout cards leaking in; Adventure halves printed needlessly; MDFC face selection; em dashes needing replacement for the printer charset — [DECISIONS.md](https://github.com/calvin-young/momir-machine/blob/main/docs/DECISIONS.md).
  - CMC 0 yields unplayable Unstable augment cards, and CMC 15 yields B.F.M. halves — [casplantje](https://github.com/casplantje/Momir-Viginator-cs).
  - Flip, level-up and meld layouts are hard — [Pajdusakova/kamir](https://github.com/Pajdusakova/kamir).
  - Card-printing code assumes layout "normal" — [katiewhalen42](https://github.com/katiewhalen42/MomirPrint).
- **Hardware quirks**:
  - An OLED marketed as SH1106 was actually a CH1116 and needed a luma.oled patch. Drilling and cutting acrylic was "painful"; Stefan-Horst destroyed one box — [Stefan-Horst](https://github.com/Stefan-Horst/MtG-Printer).
  - Newer Pi OS disables sysfs GPIO, so use gpiozero with lgpio. CairoSVG needs Cairo DLLs on Windows — [colefin8](https://github.com/colefin8/momir-basic-printer).
  - On Windows the CH340 driver can enter a bad state (error 31) until replugged — [101Lizardman](https://github.com/101Lizardman/mmv-machine).
  - /dev/usb/lp0 permissions must be reset on every connect — [achimkrause](https://github.com/achimkrause/momir).
  - A 2 s button lockout prevents double prints — [calvin-young](https://github.com/calvin-young/momir-machine/blob/main/docs/DECISIONS.md).
  - DTR hardware flow control prevents printer buffer overruns, with a timeout fallback — [MoritzHayden](https://github.com/MoritzHayden/momir-basic-printer).
- **Bluetooth**:
  - The M04S needs 205-byte chunks (below MTU-3 = 244, found via BTSnoop), and L2CAP is not available from browser or bleak, so transfers are slower. iOS is impossible via Web Bluetooth — [Devin-Cooper](https://github.com/Devin-Cooper/momir-printer).
  - BLE write pacing may need tuning per device, and the first bootstrap is slow because of the large JSON — [acocalypso](https://github.com/acocalypso/Momir-Android).
  - The Ivy 2 takes about a minute per print. A game uses about 20 creatures, and ZINK paper costs $49 per 100 sheets. Live Scryfall gets new cards immediately but can hit API errors under load — [PauperPrincess](https://github.com/PauperPrincess/MomirsMachine).
- **Paper handling**: calibrate the distance from print head to tear bar (default 12 mm) so slips come out at a consistent 88 mm — [MagieAlex](https://github.com/MagieAlex/MomirSunmi).
- **Concurrency**: put a lock around USB printing so overlapping web requests don't collide — [outsiderXI web app](https://github.com/outsiderXI/momir-basic-web-app). Use a dedicated print service so two apps don't fight over the device — [PlazmaEssence](https://github.com/PlazmaEssence/momir-basic).
- **Scryfall etiquette**: rate-limit to 10 req/s and identify the client with a User-Agent — [MagieAlex](https://github.com/MagieAlex/MomirSunmi), [kaopectate sketch](https://github.com/kaopectate/ESP32-Momir-Basic-Printer). calvin-young flags their own 8-thread downloader against the guidelines — [DECISIONS.md](https://github.com/calvin-young/momir-machine/blob/main/docs/DECISIONS.md).
- **Simplicity**: a laptop plus a portable printer avoids designing a case — [thetearex15](https://github.com/thetearex15/Momir-Printer-Script). A phone plus an Ivy 2 fits in a deck box — [PauperPrincess](https://github.com/PauperPrincess/MomirsMachine).
- **Reported costs**: about €130 ($150) all-in for an acrylic-boxed Pi 1 build — [Stefan-Horst](https://github.com/Stefan-Horst/MtG-Printer). $75.48 per machine, or $110.28 to buy with multi-packs, for a battery Pi Zero W build excluding the enclosure — [calvin-young](https://github.com/calvin-young/momir-machine/blob/main/docs/HARDWARE.md). The printer alone costs about €20 (QR204-class) or $30 (EM5820) in those builds.

### Inferences
- Most-recommended architecture: an offline pre-built DB with pre-dithered 384px art, generated on a PC. A Pi Zero 2 W or ESP32-S3 with PSRAM is enough at runtime.
- For a portable build, a 2S Li-ion pack with separate buck/boost rails (calvin-young) or a 9V/5V UPS (Stefan-Horst) are the documented working approaches.

### Gaps
- Few builders reported print time per card, paper consumption, or battery runtime in numbers. The exception is PauperPrincess's Ivy 2, at about 1 min per print and about 20 creatures per game.
- Builder commentary from Reddit threads, which would likely hold more "what went wrong" anecdotes, could not be accessed.
