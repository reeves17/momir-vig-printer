# Troubleshooting

Problems hit while building the box, how each was diagnosed, and the exact fix, so they can be
repeated. Newest first. The timeline of all changes is in [build-log.md](build-log.md).

**Start with a status slip.** Turn the knob below 0 to the pool screen and hold it about 2
seconds. The slip shows, without opening the case or connecting anything:

- whether a Wi-Fi network is configured at all, and if so whether it's connected, with signal and
  address;
- whether the clock has synced;
- whether read-only mode is on;
- power warnings and temperature;
- the code version and the card data.

"NO NETWORK CONFIGURED" on it means the Wi-Fi settings are gone; see the first Wi-Fi entry
below.

## Funny cards that printed wrong or made no sense

**Seen 2026-11-22.** Two cards first:

- B.F.M. (Big Furry Monster) printed as two half-cards with text cut mid-sentence, one of them
  with no cost or P/T.
- Common Curve Filler printed as a MV 0 `*/*` whose number is "chosen during deckbuilding".

A full review of all 897 funny cards by four Haiku subagents found the rest: Loopy Lobster's
stats deleted, flavor-text and watermark cards missing that information, playtest art with the
card frame baked in, and Phyrexian mana printed as "CP".

**Fix:** general renderer and data fixes plus card fixes in `momir/fixes.py`. The method, the
findings, every fix, and how to repeat the review are in [funny-review.md](funny-review.md).

## A print right after boot reports a very long time

**Seen 2026-11-22**, the first print after the first read-only boot: `momir print` reported
"sent in 130.1s". The next print took 23.2 s.

**Cause:** not a slowdown. In read-only mode the clock starts each boot at the time read-only
mode was switched on, and `systemd-timesyncd` jumped it forward about 2 minutes in the middle of
that print (`journalctl -u systemd-timesyncd` shows "Initial clock synchronization"). The
"sent in" time is measured with the wall clock, so it included the jump.

**Fix:** nothing was actually slow. It happened again on 2026-11-22 ("sent in 4201.7s" for
B.F.M., about 70 minutes after read-only mode went on), so the `momir` command's timings now use
a clock that corrections don't affect (`time.monotonic`), like the knob's lockout already did.
Log times are still off until the clock syncs.

## An update stops at "mount point is busy"

**Seen 2026-11-22**, on the second update in read-only mode. `deploy/update-pi.sh` copied the
files, but `momir-rw off` failed with `mount: /media/root-ro: mount point is busy` and didn't
reboot. The Pi kept running the old code, so `momir status` was "invalid choice", and the card
underneath stayed writable.

**Cause:** the update replaced Python files that the running app had loaded. The old copies were
still in use, and ext4 refuses to switch a disk to read-only while replaced files are in use.
The first update only touched docs, so it didn't hit this.

**Fix:** `deploy/momir-rw` now syncs, tries the read-only remount, and reboots either way; the
reboot remounts everything cleanly. The same version fixes `momir-rw status`, which exited with
code 1 when everything was fine. Because the installed helper (`/usr/local/sbin/momir-rw`) is
owned by root, the fixed copy was put onto the still-writable card and installed with one sudo
command, which also rebooted the Pi:

```bash
ssh -t pi@momir.local 'sudo install -m 755 /media/root-ro/home/pi/momir-vig-printer/deploy/momir-rw /media/root-ro/usr/local/sbin/momir-rw && sync && sudo reboot'
```

**Verified** with the next update (commit `2b612b4`): the remount was still busy, the helper
said so and rebooted, and the Pi came back read-only and running the new code.

To reinstall the helper at any other time, with the card read-only, make it writable first:

```bash
ssh -t pi@momir.local 'sudo /usr/local/sbin/momir-rw on && sudo install -m 755 ~/momir-vig-printer/deploy/momir-rw /media/root-ro/usr/local/sbin/momir-rw && sudo /usr/local/sbin/momir-rw off'
```

## Pi boots but never joins Wi-Fi

**Seen 2026-11-22.**

**Symptoms.** The box worked normally: the display showed the mana value, the knob worked and
it printed. But the Pi couldn't be reached over the network:

- `ssh pi@momir.local` failed: "Could not resolve hostname";
- its usual address didn't answer.

It stayed that way through clean restarts and with the box right next to the router.

**Cause.** The Pi had been unplugged without a shutdown while assembling the case. Shortly
before, NetworkManager had rewritten the Wi-Fi settings into `/etc/netplan/90-NM-*.yaml`, which
it does on its own from time to time, and replaced `50-cloud-init.yaml`. The power cut came
before the new files reached the card, so after the next boot `/etc/netplan/` held two
**zero-length** files. The Pi had no Wi-Fi network configured at all, so it never even tried to
connect.

**How it was diagnosed.**

1. A sweep of every address on the home network (a /24, so 254 addresses) found no device with
   the Pi's Wi-Fi MAC address. Replace `192.168.1` with your network's prefix, and `aa:bb:cc`
   with the start of the Pi's MAC (from `ip link` on the Pi, or your router's client list):

   ```bash
   for i in $(seq 1 254); do (ping -c1 -t1 192.168.1.$i >/dev/null 2>&1) & done; wait; arp -an | grep -i aa:bb:cc
   ```

2. Two other Raspberry Pis on the network were ruled out without
   logging in. Their SSH host keys didn't match the one saved for `momir.local` in
   `~/.ssh/known_hosts`:

   ```bash
   ssh-keyscan -t ed25519 <address> | ssh-keygen -lf -
   ssh-keygen -F momir.local -l
   ```

3. The router (an ASUS, through its web admin page) was checked.
   - **Its client list is misleading:** it showed "momir" as online with its old address, because
     it remembers devices for a while.
   - **The live station list is reliable:** *System Log → Wireless Log* (`Main_WStatus_Content.asp`)
     didn't list the Pi at all.
   - **The general log** (*System Log → General Log*) has a `roamast: eth2: add client [mac]` line
     each time a device joins 5 GHz. The Pi's last join was 2026-11-21 23:14 UTC. Nothing after
     that, including two restarts and a test next to the router, so the Pi wasn't trying to
     connect.

4. A one-time diagnostic and repair script, `deploy/wifi-repair.sh`, was put on the card's boot
   partition from the Mac (steps below). Its report showed the empty netplan files.

**Fix.** `deploy/wifi-repair.sh` runs once at boot and does the following:

1. Records the state first, to `momir-wifi-report.txt` on the boot partition: netplan files,
   NetworkManager state, `rfkill`, `dpkg --verify` of the network packages, visible networks.
2. If the netplan config is broken, restores it from the card's own `network-config`.
3. Moves aside NetworkManager runtime files that a power cut can corrupt. NetworkManager
   recreates them.
4. Turns off Wi-Fi power saving.
5. Connects. Then it takes itself out of `cmdline.txt` and reboots normally.

On 2026-11-22 it found the empty files, restored the config, and the Pi joined within a second at
−40 dBm.

To use it, shut the Pi down if you can, take out the SD card and put it in the Mac. The boot
partition mounts as `/Volumes/bootfs`. Then run:

```bash
cp deploy/wifi-repair.sh /Volumes/bootfs/momir-wifi-fix.sh
```

```bash
cp /Volumes/bootfs/cmdline.txt /Volumes/bootfs/cmdline.txt.before-wifi-fix
```

```bash
printf '%s' "$(tr -d '\n' < /Volumes/bootfs/cmdline.txt) systemd.run=/boot/firmware/momir-wifi-fix.sh systemd.run_success_action=reboot systemd.unit=kernel-command-line.target" > /Volumes/bootfs/cmdline.new && mv /Volumes/bootfs/cmdline.new /Volumes/bootfs/cmdline.txt
```

```bash
diskutil eject /Volumes/bootfs
```

`cmdline.txt` must stay a single line. Put the card back and power on; the Pi boots twice and is
back in about 3 minutes. Read the report over SSH (`cat /boot/firmware/momir-wifi-report.txt`)
or from the card on the Mac.

**Prevention.** Read-only mode, [pi-setup.md step 6](pi-setup.md#6-read-only-mode-safe-to-unplug-mac).
With it on, NetworkManager's rewrites go to RAM, and pulling the plug can't damage the card.
Wi-Fi power saving is now turned off by `deploy/pi-root-setup.sh` on fresh setups too.

**Detecting it now.** A status slip (pool screen, hold ~2 s) would have shown
"Wi-Fi: NO NETWORK CONFIGURED" straight away. It was added after this incident for exactly that.

**What turned out not to matter.** The 3D-printed case and its position next to the printer:
the Pi didn't connect next to the router either, and once repaired it had −40 dBm inside the
case.

## Printer completely dead (no lights, no self-test)

**Seen 2026-11-21.** The printer showed no lights and didn't appear over USB on the Mac. The
fault was in the 9 V power path; it was found with a multimeter.

**Check:** with the adapter plugged in, the panel jack's wires should read about +9 V, and the +
wire must go to the printer's +. Then check that the printer's 2-pin power plug is fully seated.

## Printer is TTL, not RS232

**Seen 2026-11-21.** The Amazon listing for the Maikrt MC206H says it ships in RS232 mode. The
unit received is **TTL at 9600 baud**, according to its label and manual. So Pi pin 8 (TXD) goes
straight to the printer's RX, pin 6 to GND, and the printer's TX and DTR stay unconnected (they
may idle at 5 V). The MAX3232 converter is only for an RS232-mode printer. The self-test page
(hold FEED while plugging in 9 V) confirms that printing works.

## `sudo` over SSH asks for a password

Imager's user setup doesn't give passwordless `sudo`. Steps that need root are bundled into
scripts that you run once with `ssh -t ... 'sudo bash <script>'`, typing the password yourself:
`deploy/pi-root-setup.sh`, the boot service in step 5, and `deploy/pi-readonly-setup.sh`. Only
two narrow commands run without a password afterwards:

- `systemctl poweroff`, for the knob shutdown (`/etc/sudoers.d/momir-poweroff`);
- `/usr/local/sbin/momir-rw`, for updates (`/etc/sudoers.d/momir-rw`).
