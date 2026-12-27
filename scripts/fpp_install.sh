#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
test "$(id -u)" = 0
test -c /dev/gpiochip0
getent group gpio >/dev/null
getent group www-data >/dev/null
if ! /usr/bin/python3 -c 'import gpiozero,lgpio'; then
 apt-get install -y python3-gpiozero python3-lgpio
fi
/usr/bin/python3 -c 'from gpiozero.pins.lgpio import LGPIOFactory'
install -m 0644 motor.py /usr/local/lib/horn-motor.py
cat >/etc/systemd/system/horn-motor.service <<'UNIT'
[Unit]
Description=Horn bench motor control
[Service]
User=fpp
Group=www-data
SupplementaryGroups=gpio
StateDirectory=horn-motor
StateDirectoryMode=0750
RuntimeDirectory=horn-motor
WorkingDirectory=/run/horn-motor
RuntimeDirectoryMode=0750
ExecStart=/usr/bin/python3 /usr/local/lib/horn-motor.py
NoNewPrivileges=true
Restart=no
[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable horn-motor
systemctl restart horn-motor
sleep 1
systemctl is-active horn-motor
