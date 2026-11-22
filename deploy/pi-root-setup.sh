#!/bin/bash
# One-time root setup for the Momir printer Pi. Run on the Pi:
#   sudo bash ~/momir-vig-printer/deploy/pi-root-setup.sh
# It turns on the UART for the printer, installs the slip font, turns off Wi-Fi
# power saving, lets the knob's 5-second hold shut the Pi down without a
# password, then reboots.
set -euo pipefail

user="${SUDO_USER:?run this with sudo from your normal account}"
config=/boot/firmware/config.txt

echo "== Serial port: no login console, UART on GPIO14/15"
raspi-config nonint do_serial_cons 1
raspi-config nonint do_serial_hw 0

echo "== Full PL011 UART on GPIO14/15 (Bluetooth off)"
grep -q '^dtoverlay=disable-bt' "$config" || echo 'dtoverlay=disable-bt' >> "$config"
systemctl disable hciuart 2>/dev/null || true

echo "== Packages"
apt-get update
apt-get install -y python3-venv python3-gpiozero python3-lgpio fonts-dejavu-core

echo "== Wi-Fi power saving off (a common cause of Pi Wi-Fi dropouts)"
mkdir -p /etc/NetworkManager/conf.d
printf '[connection]\nwifi.powersave = 2\n' > /etc/NetworkManager/conf.d/momir-wifi-powersave.conf

echo "== Allow '$user' to run 'systemctl poweroff' without a password (knob shutdown)"
rule=/etc/sudoers.d/momir-poweroff
echo "$user ALL=(root) NOPASSWD: /usr/bin/systemctl poweroff" > "$rule.tmp"
visudo -cf "$rule.tmp"
chmod 440 "$rule.tmp"
mv "$rule.tmp" "$rule"

echo "== Done. Rebooting in 5 seconds."
sleep 5
reboot
