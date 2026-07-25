#!/usr/bin/env bash
set -euo pipefail
sudo apt update
sudo apt install -y python3 python3-venv python3-pip nginx
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt
mkdir -p data logs reports
sudo cp deployment/monitor-checklist.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now monitor-checklist
sudo systemctl status monitor-checklist --no-pager
