#!/usr/bin/env bash
set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$HOME/ryu-env"

echo "======================================"
echo " SDN Load Balancer - Environment Setup"
echo "======================================"

# 1. Cài các gói hệ thống
echo "[1/4] Installing system dependencies..."

sudo apt-get update

sudo apt-get install -y \
    mininet \
    openvswitch-switch \
    python3 \
    python3-pip \
    python3-venv \
    iproute2 \
    iputils-ping \
    net-tools \
    curl \
    wget \
    git

# 2. Kiểm tra Python hệ thống và Mininet
echo "[2/4] Checking Mininet..."

/usr/bin/python3 -c "from mininet.topo import Topo; print('Mininet: OK')"

# 3. Kiểm tra môi trường Ryu
echo "[3/4] Checking Ryu environment..."

if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment: $VENV_DIR"
    python3 -m venv "$VENV_DIR"
fi

if [ ! -x "$VENV_DIR/bin/ryu-manager" ]; then
    echo "Installing Ryu 4.34..."
    "$VENV_DIR/bin/pip" install --upgrade pip
    "$VENV_DIR/bin/pip" install "ryu==4.34"
else
    echo "Existing Ryu environment found."
fi

"$VENV_DIR/bin/ryu-manager" --version

# 4. Kiểm tra cấu trúc project
echo "[4/4] Checking project directories..."

mkdir -p "$PROJECT_DIR/logs"
mkdir -p "$PROJECT_DIR/results"
mkdir -p "$PROJECT_DIR/scripts"

echo ""
echo "======================================"
echo " SETUP COMPLETED"
echo "======================================"
echo "Project: $PROJECT_DIR"
echo "Mininet: /usr/bin/python3"
echo "Ryu:     $VENV_DIR/bin/ryu-manager"
echo ""
echo "To activate Ryu environment:"
echo "source $VENV_DIR/bin/activate"
