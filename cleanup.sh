#!/usr/bin/env bash

echo "======================================"
echo " SDN Load Balancer - Cleanup"
echo "======================================"

echo "[1/2] Cleaning Mininet..."

sudo mn -c

echo "[2/2] Checking Open vSwitch..."

sudo systemctl is-active openvswitch-switch || true

echo ""
echo "Cleanup completed."
echo "Logs and benchmark results are preserved."
