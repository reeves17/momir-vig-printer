#!/bin/bash
# One-time Wi-Fi repair and report for the Momir Pi, for when it boots but
# won't join Wi-Fi (e.g. after being unplugged without a shutdown).
#
# Use it from a computer, with the Pi's SD card plugged in:
#   1. copy this file to the card's boot partition (bootfs) as momir-wifi-fix.sh
#   2. append to the single line in bootfs/cmdline.txt:
#        systemd.run=/boot/firmware/momir-wifi-fix.sh systemd.run_success_action=reboot systemd.unit=kernel-command-line.target
#   3. put the card back and power the Pi on. It runs this once, writes
#      bootfs/momir-wifi-report.txt, takes itself out of cmdline.txt, and
#      reboots normally.

B=/boot/firmware

# Never run twice: remove ourselves from cmdline.txt before anything else.
sed -i 's| systemd.run.*||g' "$B/cmdline.txt"

exec > "$B/momir-wifi-report.txt" 2>&1
echo "== momir wifi repair $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
run() { echo; echo "\$ $*"; timeout 60 "$@"; }

echo; echo "==================== state before repair"
run findmnt / "$B"
run journalctl -b --no-pager -u systemd-fsck-root
run journalctl --list-boots --no-pager
run journalctl -b -1 --no-pager -u NetworkManager -n 80
run journalctl -b -1 --no-pager -p err -n 60
run dmesg --level=err,warn
run rfkill list
run ls -la /var/lib/systemd/rfkill /var/lib/NetworkManager /etc/netplan \
           /etc/NetworkManager/system-connections /etc/NetworkManager/conf.d
run cat /var/lib/NetworkManager/NetworkManager.state
echo; echo "\$ cat /etc/netplan/*.yaml   (password hidden)"
sed -E 's/(password:).*/\1 <hidden>/' /etc/netplan/*.yaml
# Files changed since install = damaged by the power cut (if any show up here).
run dpkg --verify network-manager wpasupplicant netplan.io libnetplan1 \
                  firmware-brcm80211 systemd libc6 dbus
run ls -la /lost+found

echo; echo "==================== repairs"
BK=/root/momir-wifi-backup
mkdir -p "$BK"

echo "- unblock radios"
rfkill unblock all

echo "- check netplan config; restore it from the card's network-config if broken"
if ! netplan generate || ! grep -q 'access-points' /etc/netplan/*.yaml 2>/dev/null; then
    cp -a /etc/netplan "$BK/netplan" 2>/dev/null
    cp "$B/network-config" /etc/netplan/50-cloud-init.yaml
    chmod 600 /etc/netplan/50-cloud-init.yaml
    echo "  restored /etc/netplan/50-cloud-init.yaml"
    netplan generate
fi

echo "- move aside NetworkManager runtime files a power cut can corrupt (it recreates them)"
for f in /var/lib/NetworkManager/NetworkManager.state \
         /var/lib/NetworkManager/NetworkManager-intern.conf \
         /var/lib/NetworkManager/timestamps \
         /var/lib/NetworkManager/seen-bssids \
         /var/lib/NetworkManager/secret_key \
         /var/lib/NetworkManager/*.lease; do
    [ -e "$f" ] && mv "$f" "$BK/" && echo "  moved $f"
done

echo "- turn off Wi-Fi power saving (a common cause of Pi Wi-Fi dropouts)"
mkdir -p /etc/NetworkManager/conf.d
printf '[connection]\nwifi.powersave = 2\n' > /etc/NetworkManager/conf.d/momir-wifi-powersave.conf

echo; echo "==================== try to connect"
run systemctl restart NetworkManager
for i in $(seq 1 45); do
    nmcli -t -f DEVICE,STATE dev 2>/dev/null | grep -q '^wlan0:connected$' && break
    sleep 2
done
run nmcli radio
run nmcli -f GENERAL.STATE,GENERAL.CONNECTION,IP4.ADDRESS dev show wlan0
echo; echo "\$ nmcli dev wifi list   (home networks only)"
nmcli -f SSID,CHAN,SIGNAL,SECURITY dev wifi list 2>&1 | grep -E '^SSID|HomeNet|HomeNet-2G'
run iw dev wlan0 link
run journalctl -b --no-pager -u NetworkManager -n 60

echo; echo "== done $(date -u '+%H:%M:%S UTC'); rebooting normally"
sync
exit 0
