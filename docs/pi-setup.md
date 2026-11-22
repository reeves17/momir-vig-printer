# Raspberry Pi setup

From a blank SD card to a box that prints when you press the knob. Commands in **Mac** blocks
run in this repo on your computer, and commands in **Pi** blocks run over SSH on the Pi.
Replace `pi` with whatever username you choose in step 1.

Following steps 0–6 in order rebuilds the box exactly as it runs now. Anything that went wrong
along the way, and how it was fixed, is in [troubleshooting.md](troubleshooting.md).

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

The current build used Raspberry Pi Imager 2.0.12 and Raspberry Pi OS Lite (64-bit) based on
Debian 13 "trixie" (Python 3.13), user `pi`, password login, Wi-Fi on the home 5 GHz network.
Imager writes these settings as cloud-init files on the card's boot partition (`user-data`,
`network-config`, `meta-data`); `network-config` is also the backup the Wi-Fi repair in
troubleshooting.md restores from.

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
- turns off Wi-Fi power saving (`/etc/NetworkManager/conf.d/momir-wifi-powersave.conf`);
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

More problems and their fixes are in [troubleshooting.md](troubleshooting.md).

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

## 5. Start at boot (Mac)

```bash
ssh -t pi@momir.local 'cd ~/momir-vig-printer && sudo cp deploy/momir@.service /etc/systemd/system/ && sudo systemctl enable --now momir@$USER'
```

The display should show ` 3.4601` (mana value 3, 4,601 creatures in the default `both` pool).
To check the logs:

```bash
ssh pi@momir.local journalctl -u momir@pi -f
```

## 6. Read-only mode: safe to unplug (Mac)

Without this, pulling the plug while the Pi is writing can corrupt files on the SD card. That
happened on 2026-11-22 and wiped the Wi-Fi settings (see
[troubleshooting.md](troubleshooting.md#pi-boots-but-never-joins-wi-fi)).
`deploy/pi-readonly-setup.sh` turns on Raspberry Pi OS's overlay file system: while the box runs,
every change goes to RAM and is dropped at the next boot, and the card itself is never written.

```bash
ssh -t pi@momir.local 'sudo bash ~/momir-vig-printer/deploy/pi-readonly-setup.sh'
```

It:

- installs the `momir-rw` helper to `/usr/local/sbin` and lets your user run it without a
  password (`/etc/sudoers.d/momir-rw`). Updates use it to make the card writable for a moment;
- installs `overlayroot` (Debian's overlay package, which rebuilds the initramfs);
- runs `raspi-config nonint do_overlayfs 0`, which adds `overlayroot=tmpfs` to `cmdline.txt`
  and marks the boot partition read-only in `/etc/fstab`;
- reboots.

Check it from the Mac:

```bash
ssh pi@momir.local /usr/local/sbin/momir-rw status
```

It should say `read-only mode: ON`, and `findmnt /media/root-ro` should show `ro`. Turned on
and verified 2026-11-22: an update through `deploy/update-pi.sh` survived the reboot, and slips
still print in about 23 s. From now on, unplug whenever you like; the 5-second knob shutdown is
optional.

Each boot starts with the clock at the time read-only mode was switched on, because the Pi can't
save its clock to the card any more. It corrects itself as soon as it reaches an internet time
server, usually within a couple of minutes. Until then, log times are off, and so is any
"sent in" timing that spans the jump. Knob timing isn't affected. Changes made on the Pi by hand are lost at the next boot, so make them with
the update script below, or turn read-only mode off first.

To turn it off (for bigger changes such as `apt` upgrades):

```bash
ssh -t pi@momir.local 'sudo raspi-config nonint do_overlayfs 1 && sudo reboot'
```

The boot partition stays read-only until `sudo raspi-config nonint disable_bootro`, which only
works once the overlay is off. Turn it back on with step 6's script again.

## Using it

| Knob | Does |
|---|---|
| Turn | Change mana value 0–16. The display shows `MV.POOL`, e.g. `8. 204`; `14.  --` means no creatures. |
| Turn below 0 | The pool screen: `bOtH`, `SErIUS` or `FUnnY`. Each further click down (or a press) switches pool; turn back up to play. The counts on the display follow the pool. |
| Press | Print a random creature with that mana value. The display shows `PrInt` meanwhile. |
| Hold ~2 s on the pool screen | Print a **status slip**: Wi-Fi network, signal and address, whether the clock has synced, read-only mode, power and temperature, code version and card data. The display shows `StAt` while held. The same report from a computer: `ssh pi@momir.local 'cd momir-vig-printer && .venv/bin/momir status'`. |
| Hold ~2 s, release | Reprint the last slip (display shows `rEPr` while held) |
| Hold ~5 s, release | Shut the Pi down (display shows `OFF`). Optional once read-only mode (step 6) is on: you can just unplug. |

## Updating the card pool after a new set (Mac, then Pi)

Rebuild on the Mac:

```bash
.venv/bin/momir build-data && .venv/bin/momir verify --update-snapshot && .venv/bin/momir build-art
```

Copy the new code and data to the Pi and reload the app:

```bash
deploy/update-pi.sh
```

In read-only mode it makes the card writable (`momir-rw on`), copies the files onto the card
underneath (`/media/root-ro/home/pi/momir-vig-printer`), makes it read-only again and reboots
the Pi (`momir-rw off`); the display is back in about a minute. Without read-only mode it copies
straight to `~/momir-vig-printer` and restarts the app. It never copies `momir.ini`, the venv
or the download cache.

The same script deploys code changes. Commit before deploying: the status slip's "Code" line
reads the commit from the Pi's copy of `.git`. A change to Python dependencies
(`pyproject.toml`) also needs `pip install -e '.[pi]'` on the Pi with read-only mode off.

If a change to `PLAYTEST_ART_TRIM` in `momir/pool.py` is part of the update, re-dither that art
before deploying:

```bash
.venv/bin/momir build-art --trimmed --redither
```

The whole history of changes, with commits and the exact commands, is in
[build-log.md](build-log.md).
