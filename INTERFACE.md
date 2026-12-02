# SDN Load Balancing - Interface Specification

## 1. Server Configuration

| server_id | Mininet Host | IP |
|---|---|---|
| 1 | h2 | 10.0.0.2 |
| 2 | h3 | 10.0.0.3 |
| 3 | h4 | 10.0.0.4 |

## 2. Client Configuration

| Client | Mininet Host | IP |
|---|---|---|
| Client 1 | h1 | 10.0.0.1 |
| Client 2 | h5 | 10.0.0.5 |

Virtual IP: 10.0.0.100

## 3. Server Selection Interface

Each algorithm provides:

    select_server(state) -> Optional[int]

- Return server ID: 1, 2 or 3.
- Return None if no healthy server is available.
- Each algorithm may maintain internal state.

## 4. State Structure

    state = {
        "servers": [
            {"id": 1, "active_conn": 4, "weight": 3, "healthy": True},
            {"id": 2, "active_conn": 2, "weight": 2, "healthy": True},
            {"id": 3, "active_conn": 0, "weight": 1, "healthy": False}
        ]
    }

- active_conn: Number of active connections.
- weight: Server weight, used by WRR.
- healthy: Server health status.

## 5. CSV Result Format

    timestamp,algo,scenario,run_id,server_id,status,rt_ms

File naming:

    results/{scenario}_{algo}_run{run_id}.csv
