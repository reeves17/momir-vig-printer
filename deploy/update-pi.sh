#!/bin/bash
# Copy the code, card database and art from this computer to the Momir Pi,
# then reload the app. Run from the repo root:
#   deploy/update-pi.sh            (host defaults to pi@momir.local)
#   deploy/update-pi.sh pi@192.168.1.50
#
# Works whether or not the Pi is in read-only mode. In read-only mode the files
# go onto the card underneath (/media/root-ro) and the Pi reboots to load them,
# which takes about a minute; otherwise the app just restarts.
set -euo pipefail

host="${1:-pi@momir.local}"
cd "$(dirname "$0")/.."

ro=$(ssh -o BatchMode=yes "$host" 'grep -q overlayroot=tmpfs /proc/cmdline && echo yes || echo no')
if [ "$ro" = yes ]; then
    dest=/media/root-ro/home/${host%%@*}/momir-vig-printer/
    ssh -o BatchMode=yes "$host" 'sudo -n /usr/local/sbin/momir-rw on'
else
    dest="~/momir-vig-printer/"
fi

echo "== copying to $host:$dest"
rsync -a --timeout=60 --stats \
    --exclude .venv --exclude data/cache --exclude '*.egg-info' --exclude .pytest_cache \
    --exclude __pycache__ --exclude cad/vendor --exclude momir.ini --exclude data/samples \
    ./ "$host:$dest" | grep -E "files transferred|Total transferred"

if [ "$ro" = yes ]; then
    echo "== making the card read-only again and rebooting the Pi"
    ssh -o BatchMode=yes "$host" 'sudo -n /usr/local/sbin/momir-rw off' || true
    echo "The Pi is rebooting; the display comes back in about a minute."
else
    ssh -o BatchMode=yes "$host" 'sync; sudo -n /usr/local/sbin/momir-rw restart 2>/dev/null || sudo systemctl restart "momir@$USER"'
    echo "== app restarted"
fi
