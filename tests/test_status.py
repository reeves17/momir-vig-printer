"""Status report probes on fake Pi output, the slip, and the knob gesture."""

import random

from momir import render, status
from momir.app import MomirApp
from momir.controls import Event
from momir.db import CardDB, write_db

PI_RUN = {
    "timedatectl show -p NTPSynchronized --value": "yes",
    "nmcli -t -f NAME,TYPE con show": "netplan-wlan0-NULL:802-11-wireless\nlo:loopback",
    "nmcli -t -f DEVICE,TYPE,STATE dev": "wlan0:wifi:connected\neth0:ethernet:unavailable\nlo:loopback:connected (externally)",
    "nmcli -t -f ACTIVE,SSID,CHAN,FREQ dev wifi list --rescan no": "no:HomeNet-2G:1:2412 MHz\nyes:HomeNet:157:5785 MHz",
    "hostname -I": "192.168.1.50 fd00::1",
    "vcgencmd get_throttled": "throttled=0x0",
}
PI_READ = {
    "/proc/net/wireless": "Inter-| sta-|   Quality        |\n face | tus | link level noise |\n"
                          " wlan0: 0000   54.  -56.  -256        0      0      0      0      0        0",
    "/proc/cmdline": "overlayroot=tmpfs console=tty1 root=PARTUUID=a3869ae6-02",
    "/proc/mounts": "/dev/mmcblk0p2 /media/root-ro ext4 ro,relatime 0 0",
    "/sys/class/thermal/thermal_zone0/temp": "53500",
    "/proc/uptime": "8000.5 7000.1",
    "/proc/meminfo": "MemTotal: 926000 kB\nMemAvailable:  706560 kB",
}


def fake(run_overrides=None, read_overrides=None):
    r = dict(PI_RUN, **(run_overrides or {}))
    f = dict(PI_READ, **(read_overrides or {}))
    return (lambda cmd: r.get(" ".join(cmd), "")), (lambda path: f.get(path, ""))


def rows(sections):
    return {k: v for _, rs in sections for k, v in rs}


def test_healthy_pi():
    run, read = fake()
    clock, sections = status.gather(None, "funny", 9600, run=run, read=read, now=0)
    r = rows(sections)
    assert r["Wi-Fi"] == '"HomeNet", 5 GHz, ch 157'
    assert r["Signal"] == "-56 dBm (good)"
    assert r["Address"].startswith("192.168.1.50 ")
    assert r["Time sync"] == "OK"
    assert r["Read-only"] == "ON, safe to unplug"
    assert r["Power"] == "OK"
    assert r["Temp"] == "54 °C"
    assert r["Up"] == "2 h 13 min"
    assert r["RAM free"] == "690 MB"
    assert r["Pool"] == "funny" and r["Printer"] == "9600 baud"
    assert "not synced" not in clock


def test_wiped_wifi_config_is_called_out():
    # 2026-11-22: a power cut left /etc/netplan empty, so no Wi-Fi network was configured.
    run, read = fake({"nmcli -t -f NAME,TYPE con show": "lo:loopback",
                      "nmcli -t -f DEVICE,TYPE,STATE dev": "wlan0:wifi:disconnected",
                      "nmcli -t -f ACTIVE,SSID,CHAN,FREQ dev wifi list --rescan no": "no:HomeNet:157:5785 MHz",
                      "hostname -I": "", "timedatectl show -p NTPSynchronized --value": "no"})
    clock, sections = status.gather(None, run=run, read=read, now=0)
    r = rows(sections)
    assert r["Wi-Fi"].startswith("NO NETWORK CONFIGURED")
    assert "Signal" not in r
    assert r["Address"].startswith("none")
    assert "not synced" in clock


def test_configured_but_disconnected_and_power_problems():
    run, read = fake({"nmcli -t -f DEVICE,TYPE,STATE dev": "wlan0:wifi:disconnected",
                      "nmcli -t -f ACTIVE,SSID,CHAN,FREQ dev wifi list --rescan no": "no:HomeNet:157:5785 MHz",
                      "vcgencmd get_throttled": "throttled=0x50005"},
                     {"/proc/cmdline": "console=tty1", "/proc/mounts": ""})
    r = rows(status.gather(None, run=run, read=read, now=0)[1])
    assert r["Wi-Fi"] == "not connected (disconnected)"
    assert r["Power"] == "UNDER-VOLTAGE NOW, throttled now, under-voltage since boot, throttled since boot"
    assert r["Read-only"].startswith("OFF")


def test_ssid_with_colon_and_writable_card():
    run, read = fake({"nmcli -t -f ACTIVE,SSID,CHAN,FREQ dev wifi list --rescan no": "yes:Home\\:Net:6:2437 MHz"},
                     {"/proc/mounts": "/dev/mmcblk0p2 /media/root-ro ext4 rw,relatime 0 0"})
    r = rows(status.gather(None, run=run, read=read, now=0)[1])
    assert r["Wi-Fi"] == '"Home:Net", 2.4 GHz, ch 6'
    assert r["Read-only"].endswith("(card WRITABLE now)")


def test_off_the_pi_everything_is_unknown():
    r = rows(status.gather(None, run=lambda c: "", read=lambda p: "", now=0)[1])
    assert r["Wi-Fi"].startswith("unknown") and r["Read-only"] == "unknown" and r["Power"] == "unknown"


def test_status_slip_renders():
    run, read = fake()
    clock, sections = status.gather(None, run=run, read=read, now=0)
    img = render.render_status(clock, sections)
    assert img.width == 384 and img.mode == "1" and 300 < img.height < 1200
    assert "HomeNet" in status.as_text(clock, sections)


def _app(tmp_path, slips):
    path = tmp_path / "s.db"
    write_db(path, [{"oracle_id": "a", "name": "Alpha", "mv": 0, "layout": "normal",
                     "faces": [{"name": "Alpha", "type_line": "Creature"}], "art_url": None, "artist": "A",
                     "set_code": "t", "set_type": "expansion", "scryfall_uri": None, "funny_set": 0,
                     "vintage_banned": 0}], {"source": "t"})

    class P:
        images = []

        def print_image(self, img):
            self.images.append(img)

    class D:
        shown = []

        def show(self, t):
            self.shown.append(t)

    def slip(app):
        slips.append(app.pool)
        return render.render_status("now", [("SYSTEM", [("Power", "OK")])])

    return MomirApp(CardDB(path), P(), D(), start_mv=0, art=False, rng=random.Random(0), threaded=False,
                    lockout_s=0, status_slip=slip)


def test_hold_on_pool_screen_prints_status_not_reprint(tmp_path):
    slips = []
    a = _app(tmp_path, slips)
    a.handle(Event("press"))                      # print Alpha at MV 0
    a.handle(Event("turn", -1))                   # pool screen
    a.handle(Event("holding", 2.0))
    assert a.display.shown[-1] == "StAt"
    a.handle(Event("hold", 2.0))
    assert slips == ["both"] and len(a.printer.images) == 2
    assert a.last_name == "Alpha"                 # a later reprint still reprints the card
    a.handle(Event("turn", +1))
    a.handle(Event("holding", 2.0))
    assert a.display.shown[-1] == "rEPr"
    a.handle(Event("hold", 2.0))
    assert len(a.printer.images) == 3 and slips == ["both"]
