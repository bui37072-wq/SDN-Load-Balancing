#!/usr/bin/env bash
set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

MODE="${1:-EQUAL}"
MODE="$(echo "$MODE" | tr '[:lower:]' '[:upper:]')"

case "$MODE" in
    EQUAL|K1|K2) ;;
    *)
        echo "Usage: ./start.sh [EQUAL|K1|K2]"
        exit 1
        ;;
esac

RYU_MANAGER="$HOME/ryu-env/bin/ryu-manager"
CONTROLLER="controller/load_balancer.py"

mkdir -p logs

if [ ! -x "$RYU_MANAGER" ]; then
    echo "ERROR: Không tìm thấy Ryu tại $RYU_MANAGER"
    exit 1
fi

if pgrep -f '[r]yu-manager.*controller/' >/dev/null; then
    echo "ERROR: Đã có Ryu controller đang chạy."
    echo "Hãy dừng controller cũ trước khi chạy start.sh."
    exit 1
fi

if pgrep -f '[p]ython3 topology/topology.py' >/dev/null; then
    echo "ERROR: Mininet topology đang chạy."
    echo "Hãy dừng topology cũ trước khi chạy start.sh."
    exit 1
fi

echo "Starting Ryu controller..."
nohup "$RYU_MANAGER" --ofp-tcp-listen-port 6633 "$CONTROLLER" \
    > logs/controller.log 2>&1 &

CONTROLLER_PID=$!
echo "$CONTROLLER_PID" > logs/controller.pid

sleep 3

if ! kill -0 "$CONTROLLER_PID" 2>/dev/null; then
    echo "ERROR: Ryu không khởi động được. Kiểm tra logs/controller.log"
    exit 1
fi

echo "Ryu started. PID=$CONTROLLER_PID"
echo "Starting Mininet with MODE=$MODE..."
echo "Nhấn Ctrl+C tại Mininet CLI để kết thúc topology."

sudo env MODE="$MODE" /usr/bin/python3 topology/topology.py
