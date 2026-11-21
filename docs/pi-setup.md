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

## 2. Copy the project over (Mac)

Copy your SSH key so you can log in without typing the password each time:

```bash
ssh-copy-id pi@momir.local
```

Copy the code, the card database and the art. The cache and the venv stay behind.

```bash
rsync -av --exclude .venv --exclude data/cache --exclude '*.egg-info' --exclude cad/vendor ./ pi@momir.local:~/momir-vig-printer/
```

## 3. Root setup and environment (Pi)

`deploy/pi-root-setup.sh` does the steps that need `sudo` (which asks for your password),
then reboots. It:

- frees the UART from the login console and enables it on GPIO14/15;
- adds `dtoverlay=disable-bt`, so GPIO14/15 get the full PL011 UART. Without it, the Pi 4's
  "mini UART" drifts with the CPU clock and garbles prints;
- installs gpiozero, lgpio and the DejaVu font used on the slips;
- lets your user run `systemctl poweroff` without a password, for the knob's shutdown hold.

```bash
ssh -t pi@momir.local 'sudo bash ~/momir-vig-printer/deploy/pi-root-setup.sh'
```

Create the environment. `--system-site-packages` lets it use the apt-installed gpiozero.

```bash
ssh pi@momir.local 'cd ~/momir-vig-printer && python3 -m venv --system-site-packages .venv && .venv/bin/pip install -e ".[pi]" && cp -n deploy/momir.ini.example momir.ini'
```

## 4. Bench test (Pi)

Wire the printer as in [hardware.md](hardware.md):

- 9 V into the printer through the panel jack. **Check the polarity with a multimeter first.**
- Serial, for a **TTL-mode** printer (check its label or manual):
  - Pi pin 8 (TXD) → printer **RX**
  - Pi pin 6 (GND) → printer **GND**
  - Leave the printer's **TX** unconnected.

  For an RS232-mode printer, put the MAX3232 converter in between instead; the wiring is in
  [hardware.md](hardware.md#wiring).

1. **Find the printer's baud rate.** It's on the printer's label or in its manual, or on the
   self-test page: hold FEED while plugging in the 9 V. Ours is 9600, which is the default.
   For anything else, change `baud` in `momir.ini`:

   ```bash
   nano momir.ini
   ```

2. **Print the test pattern**: a grey ramp, checkerboards and text.

   ```bash
   .venv/bin/momir print-test
   ```

   If it's faint, try `heat = 11, 120, 40` in `momir.ini` (higher middle number = darker).
   - **Nothing prints:** check that pin 8 goes to the printer's **RX** (not TX), that GND is
     shared, and that the serial port setup in step 2 took effect (`ls -l /dev/serial0` should
     point at `ttyAMA0`).
   - **Garbage prints:** the baud is wrong, or the printer is actually in RS232 mode.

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

### Power troubleshooting

If the printer stays completely dead (no self-test, no paper feed), check the 9 V path with a
multimeter before anything else. With the adapter plugged in, the panel jack's wires should
read about +9 V, and the + wire must go to the printer's +. Then check that the printer's
2-pin power plug is fully seated in its power socket.

### Speed

At 9600 baud a slip takes about **19–26 seconds with art, or 5–12 seconds without** (`art = no`). The software already skips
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
