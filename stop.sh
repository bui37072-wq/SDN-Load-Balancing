#!/usr/bin/env bash

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

echo "======================================"
echo " SDN Load Balancer - Stop"
echo "======================================"

# 1. Find and stop Mininet Python process
TOPOLOGY_PIDS="$(pgrep -f '^python3 topology/topology.py$' || true)"

if [ -n "$TOPOLOGY_PIDS" ]; then
    while read -r pid; do
        [ -n "$pid" ] || continue

        echo "Sending SIGINT to Mininet PID=$pid"
        sudo kill -INT "$pid" 2>/dev/null || true

        # Wait for Mininet to execute net.stop()
        for i in {1..10}; do
            if ! sudo kill -0 "$pid" 2>/dev/null; then
                break
            fi
            sleep 1
        done

        if sudo kill -0 "$pid" 2>/dev/null; then
            echo "WARNING: Mininet PID=$pid is still running."
            echo "Please inspect it manually. Not forcing termination."
        else
            echo "Mininet stopped."
        fi
    done <<< "$TOPOLOGY_PIDS"
else
    echo "No Mininet topology process found."
fi

# 2. Find Ryu controller
if [ -f logs/controller.pid ]; then
    RYU_PIDS="$(cat logs/controller.pid)"
else
    RYU_PIDS="$(pgrep -f '[r]yu-manager --ofp-tcp-listen-port 6633 controller/load_balancer.py' || true)"
fi

if [ -n "$RYU_PIDS" ]; then
    while read -r pid; do
        [ -n "$pid" ] || continue

        if sudo kill -0 "$pid" 2>/dev/null; then
            echo "Stopping Ryu PID=$pid"
            sudo kill -TERM "$pid" 2>/dev/null || true
        fi
    done <<< "$RYU_PIDS"
else
    echo "No Ryu controller process found."
fi

rm -f logs/controller.pid

echo "Stop procedure completed."
