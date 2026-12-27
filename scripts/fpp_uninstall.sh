#!/bin/bash
set -eu
systemctl disable --now horn-motor.service
rm -f /etc/systemd/system/horn-motor.service /usr/local/lib/horn-motor.py
systemctl daemon-reload
