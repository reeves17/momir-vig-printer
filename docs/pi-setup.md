# Raspberry Pi setup

From a blank SD card to a box that prints when you press the knob. Commands in **Mac** blocks
run in this repo on your computer, and commands in **Pi** blocks run over SSH on the Pi.
Replace `pi` with whatever username you choose in step 1.

## 0. Before the parts arrive (Mac)

Build the card index and the dithered art. The art is a one-time download of about 1.4 GB
and takes roughly 20–40 minutes.

```bash
.venv/bin/momir build-data
```

```bash
.venv/bin/momir build-art
```

Try the whole app with no hardware: the keyboard stands in for the knob, the terminal for
the display, and slips are saved as PNGs in `data/samples/printed/`.

```bash
.venv/bin/momir run --mock
```

## 1. Flash the SD card

In **Raspberry Pi Imager**, choose Raspberry Pi 4, then **Raspberry Pi OS Lite (64-bit)**, then
your card. Under *Edit settings*, set:

- hostname `momir`
- a username and password
- your Wi-Fi
- *Services → Enable SSH*

Then write the card, put it in the Pi, and power the Pi from its USB-C supply. No printer is
needed yet.

## 2. Turn on the serial port for the printer (Pi)

```bash
ssh pi@momir.local
```

Free the UART from the login console, enable it on GPIO14/15, and give it the full PL011
UART. Without that last step, the Pi 4's default "mini UART" drifts with the CPU clock and
garbles prints.

```bash
sudo raspi-config nonint do_serial_cons 1 && sudo raspi-config nonint do_serial_hw 0
```

```bash
echo 'dtoverlay=disable-bt' | sudo tee -a /boot/firmware/config.txt && sudo systemctl disable hciuart && sudo reboot
```

If `raspi-config nonint` complains, use the menus instead: `sudo raspi-config` →
*Interface Options* → *Serial Port* → login shell **No**, hardware **Yes**.

## 3. Install packages and copy the project (Pi, then Mac)

On the Pi:

```bash
sudo apt update && sudo apt install -y python3-venv python3-gpiozero python3-lgpio fonts-dejavu-core
```

On the Mac, copy the code, the card database and the art over. The cache and the venv stay
behind.

```bash
rsync -av --exclude .venv --exclude data/cache --exclude '*.egg-info' ./ pi@momir.local:~/momir-vig-printer/
```

On the Pi, create the environment. `--system-site-packages` lets it use the apt-installed
gpiozero.

```bash
cd ~/momir-vig-printer && python3 -m venv --system-site-packages .venv && .venv/bin/pip install -e '.[pi]'
```

## 4. Bench test (Pi)

Wire the printer as in [hardware.md](hardware.md):

- 9 V into the printer through the panel jack. **Check the polarity with a multimeter first.**
- Serial through the MAX3232 converter, because the printer ships in RS232 mode:
  - Pi pin 4 (5 V) → converter VCC
  - Pi pin 6 (GND) → converter GND
  - Pi pin 8 (TXD) → converter TTL **TXD**
  - converter DB9 → printer: GND on DB9 pin 5, and the converter's RS232 output to printer RX.

  **Find the RS232 output pin with a multimeter.** Power the Pi and converter. With black on
  DB9 pin 5, check pins 2 and 3: the output idles at about **−5 to −6 V**. Male jumper pins
  push into the DB9 socket; a dab of tape keeps them there.

1. **Find the printer's baud rate.** Hold the printer's FEED button while plugging in its
   9 V; it prints a self-test page listing the baud. Put that number in `momir.ini`:

   ```bash
   cp deploy/momir.ini.example momir.ini && nano momir.ini
   ```

2. **Print the test pattern**: a grey ramp, checkerboards and text.

   ```bash
   .venv/bin/momir print-test
   ```

   If it's faint, try `heat = 11, 120, 40` in `momir.ini` (higher middle number = darker).
   - **Nothing prints:** move the Pi's pin 8 wire from the converter's TXD to its RXD pin (the
     labels vary by board), and recheck which DB9 pin idles negative.
   - **Garbage prints:** the baud is wrong, or the converter is in the path while the printer
     is already in TTL mode. Wire Pi pin 8 straight to printer RX to compare.

3. **Print a real card:**

   ```bash
   .venv/bin/momir print 3
   ```

4. **Check the display**, wired as in hardware.md:

   ```bash
   .venv/bin/momir display-test
   ```

   If "123456" shows scrambled, change `digit_order` in `momir.ini`.

5. **Try the full app.** Turn the knob, press to print, and press Ctrl-C to stop.

   ```bash
   .venv/bin/momir run
   ```

   If clockwise turns go down, set `encoder_reverse = yes`.

### Speed

At 9600 baud a slip with art takes about **25 seconds** to send. The software already skips
blank space, saving about 30%. If the self-test page's settings mode lets you raise the
printer to **115200 baud**, do it and set `baud = 115200`: slips then take about 2–3 seconds.
If prints come out with missing chunks at high baud, set `max_rows_per_sec = 400`.

Setting `art = no` roughly halves the time at any baud.

## 5. Start at boot (Pi)

```bash
sudo cp deploy/momir@.service /etc/systemd/system/ && sudo systemctl enable --now momir@$USER
```

The display should show ` 3.4533` (mana value 3, 4,533 creatures). To check the logs:

```bash
journalctl -u momir@$USER -f
```

## Using it

| Knob | Does |
|---|---|
| Turn | Change mana value 0–16. The display shows `MV.POOL`, e.g. `8. 204`; `14.  --` means no creatures. |
| Press | Print a random creature with that mana value. The display shows `PrInt` meanwhile. |
| Hold ~2 s, release | Reprint the last slip (display shows `rEPr` while held) |
| Hold ~5 s, release | Shut the Pi down (display shows `OFF`), then unplug |

## Updating the card pool after a new set (Mac, then Pi)

Rebuild on the Mac:

```bash
.venv/bin/momir build-data && .venv/bin/momir verify --update-snapshot && .venv/bin/momir build-art
```

Copy the new data to the Pi:

```bash
rsync -av data/momir.db data/art pi@momir.local:~/momir-vig-printer/data/
```

Restart the app on the Pi:

```bash
ssh pi@momir.local sudo systemctl restart momir@pi
```
