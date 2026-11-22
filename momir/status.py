"""The box's own health report: network, power, storage and software.

Printed as a slip from the knob (pool screen, hold ~2 s) or shown with
`momir status`, so problems like a lost Wi-Fi config can be diagnosed without
opening the case. Every probe is best-effort: a missing tool or file shows as
"unknown" instead of failing, so this also runs (mostly empty) on a Mac.
"""

from __future__ import annotations

import re
import socket
import subprocess
import time
from pathlib import Path
from typing import Callable, List, Optional, Tuple

from .paths import REPO_ROOT

Section = Tuple[str, List[Tuple[str, str]]]


def _run(cmd: List[str]) -> str:
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        return out.stdout.strip() if out.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def _read(path: str) -> str:
    try:
        return Path(path).read_text().strip()
    except OSError:
        return ""


def _nm_fields(line: str) -> List[str]:
    """Split one `nmcli -t` line (':' separated, '\\:' escaped)."""
    return [f.replace("\\:", ":") for f in re.split(r"(?<!\\):", line)]


def signal_label(dbm: int) -> str:
    if dbm >= -60:
        return "good"
    if dbm >= -70:
        return "ok"
    return "weak"


def wifi_dbm(proc_net_wireless: str, iface: str = "wlan0") -> Optional[int]:
    for line in proc_net_wireless.splitlines():
        if line.strip().startswith(iface + ":"):
            parts = line.split()
            try:
                return int(float(parts[3]))
            except (IndexError, ValueError):
                return None
    return None


THROTTLE_BITS = [
    (0x1, "UNDER-VOLTAGE NOW"), (0x4, "throttled now"), (0x8, "temperature limit now"),
    (0x10000, "under-voltage since boot"), (0x40000, "throttled since boot"),
]


def power_text(throttled: str) -> str:
    m = re.search(r"0x([0-9a-fA-F]+)", throttled)
    if not m:
        return "unknown"
    flags = int(m.group(1), 16)
    found = [label for bit, label in THROTTLE_BITS if flags & bit]
    return "OK" if not found else ", ".join(found)


def code_version(repo: Path = REPO_ROOT) -> str:
    head = _read(str(repo / ".git" / "HEAD"))
    if head.startswith("ref: "):
        ref = head[5:]
        sha = _read(str(repo / ".git" / ref))
        if not sha:
            for line in _read(str(repo / ".git" / "packed-refs")).splitlines():
                if line.endswith(" " + ref):
                    sha = line.split()[0]
        return sha[:7] or "unknown"
    return head[:7] or "unknown"


def mdns_name() -> str:
    host = socket.gethostname()
    return host if host.endswith(".local") else host + ".local"


def _date(stamp: str) -> str:
    """'2026-11-21T22:01...' or '20261121220157' -> '2026-11-21'."""
    digits = re.sub(r"\D", "", stamp)
    return f"{digits[:4]}-{digits[4:6]}-{digits[6:8]}" if len(digits) >= 8 else stamp


def _duration(seconds: float) -> str:
    m = int(seconds // 60)
    h, m = divmod(m, 60)
    d, h = divmod(h, 24)
    return f"{d} d {h} h" if d else f"{h} h {m} min" if h else f"{m} min"


def gather(db=None, pool: str = "both", baud: Optional[int] = None,
           run: Callable[[List[str]], str] = _run, read: Callable[[str], str] = _read,
           now: Optional[float] = None) -> Tuple[str, List[Section]]:
    """(time line, sections) describing the box right now."""
    now = time.time() if now is None else now
    synced = run(["timedatectl", "show", "-p", "NTPSynchronized", "--value"])
    clock = time.strftime("%Y-%m-%d %H:%M %Z", time.localtime(now))
    if synced == "no":
        clock += " (clock not synced yet)"

    # ---------------------------------------------------------------- network
    net: List[Tuple[str, str]] = []
    connections = run(["nmcli", "-t", "-f", "NAME,TYPE", "con", "show"])
    has_wifi_config = "802-11-wireless" in connections
    dev_state = ""
    for line in run(["nmcli", "-t", "-f", "DEVICE,TYPE,STATE", "dev"]).splitlines():
        f = _nm_fields(line)
        if len(f) >= 3 and f[1] == "wifi":
            dev_state = f[2]
    active = None
    for line in run(["nmcli", "-t", "-f", "ACTIVE,SSID,CHAN,FREQ", "dev", "wifi", "list", "--rescan", "no"]).splitlines():
        f = _nm_fields(line)
        if len(f) >= 4 and f[0] == "yes":
            active = f
    if not connections and not dev_state:
        net.append(("Wi-Fi", "unknown (no NetworkManager)"))
    elif not has_wifi_config:
        net.append(("Wi-Fi", "NO NETWORK CONFIGURED - see troubleshooting.md"))
    elif active:
        band = "5 GHz" if active[3].startswith("5") else "2.4 GHz"
        net.append(("Wi-Fi", f'"{active[1]}", {band}, ch {active[2]}'))
    else:
        net.append(("Wi-Fi", f"not connected ({dev_state or 'unknown'})"))
    dbm = wifi_dbm(read("/proc/net/wireless"))
    if dbm is not None and active:
        net.append(("Signal", f"{dbm} dBm ({signal_label(dbm)})"))
    addrs = [a for a in run(["hostname", "-I"]).split() if ":" not in a]
    net.append(("Address", f"{' '.join(addrs) or 'none'}  ({mdns_name()})"))
    net.append(("Time sync", {"yes": "OK", "no": "not yet (no internet?)"}.get(synced, "unknown")))

    # ---------------------------------------------------------------- system
    sysinfo: List[Tuple[str, str]] = []
    cmdline = read("/proc/cmdline")
    if "overlayroot=tmpfs" in cmdline:
        lower_rw = any(l.split()[1] == "/media/root-ro" and l.split()[3].startswith("rw")
                       for l in read("/proc/mounts").splitlines() if len(l.split()) > 3)
        sysinfo.append(("Read-only", "ON, safe to unplug" + (" (card WRITABLE now)" if lower_rw else "")))
    elif cmdline:
        sysinfo.append(("Read-only", "OFF - shut down before unplugging"))
    else:
        sysinfo.append(("Read-only", "unknown"))
    sysinfo.append(("Power", power_text(run(["vcgencmd", "get_throttled"]))))
    temp = read("/sys/class/thermal/thermal_zone0/temp")
    if temp.isdigit():
        sysinfo.append(("Temp", f"{int(temp) / 1000:.0f} °C"))
    up = read("/proc/uptime").split()
    if up:
        sysinfo.append(("Up", _duration(float(up[0]))))
    m = re.search(r"MemAvailable:\s+(\d+)", read("/proc/meminfo"))
    if m:
        sysinfo.append(("RAM free", f"{int(m.group(1)) // 1024} MB"))

    # ---------------------------------------------------------------- software
    sw: List[Tuple[str, str]] = [("Code", code_version())]
    if db is not None:
        both = sum(db.counts("both").values())
        funny = sum(db.counts("funny").values())
        built = _date(db.meta().get("bulk_updated_at") or "")
        sw.append(("Cards", f"{both:,} ({both - funny:,} serious, {funny:,} funny)"))
        if built:
            sw.append(("Card data", f"Scryfall {built}"))
    sw.append(("Pool", pool))
    if baud:
        sw.append(("Printer", f"{baud} baud"))

    return clock, [("NETWORK", net), ("SYSTEM", sysinfo), ("SOFTWARE", sw)]


def as_text(clock: str, sections: List[Section]) -> str:
    lines = [f"MOMIR STATUS  {clock}"]
    for title, rows in sections:
        lines.append("")
        lines.append(title)
        lines += [f"  {k:<10} {v}" for k, v in rows]
    return "\n".join(lines)
