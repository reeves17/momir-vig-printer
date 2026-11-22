#!/bin/bash
# One-time: make the Momir Pi's SD card read-only while it runs, so it's safe
# to unplug at any moment. Run on the Pi:
#   sudo bash ~/momir-vig-printer/deploy/pi-readonly-setup.sh
#
# It installs overlayroot and turns on Raspberry Pi OS's overlay file system
# (all changes go to RAM and vanish at reboot) plus a read-only boot partition,
# installs the momir-rw helper for updates, lets your user run that helper
# without a password, then reboots.
#
# To undo it later:  sudo raspi-config nonint do_overlayfs 1 && sudo reboot
# (then, once rebooted, sudo raspi-config nonint disable_bootro if wanted)
set -euo pipefail

user="${SUDO_USER:?run this with sudo from your normal account}"
here="$(cd "$(dirname "$0")" && pwd)"

if grep -q "overlayroot=tmpfs" /proc/cmdline; then
    echo "Read-only mode is already on."
    exit 0
fi

echo "== Install the momir-rw helper"
install -m 755 "$here/momir-rw" /usr/local/sbin/momir-rw

echo "== Let '$user' run momir-rw without a password (updates and app restarts)"
rule=/etc/sudoers.d/momir-rw
echo "$user ALL=(root) NOPASSWD: /usr/local/sbin/momir-rw" > "$rule.tmp"
visudo -cf "$rule.tmp"
chmod 440 "$rule.tmp"
mv "$rule.tmp" "$rule"

echo "== Install overlayroot (this also rebuilds the initramfs; takes a minute)"
apt-get update
apt-get install -y overlayroot

echo "== Turn on the overlay file system and a read-only boot partition"
raspi-config nonint do_overlayfs 0
grep -q "overlayroot=tmpfs" /boot/firmware/cmdline.txt || { echo "overlay not enabled in cmdline.txt"; exit 1; }

sync
echo "== Done. Rebooting into read-only mode in 5 seconds."
sleep 5
reboot
