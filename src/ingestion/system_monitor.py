import psutil
import platform
import datetime
import socket

def get_system_stats():
    """
    Fetches real-time system metrics (CPU, Memory, Network)
    without hallucinating data.
    """
    try:
        # 1. CPU & Memory
        cpu_percent = psutil.cpu_percent(interval=None)
        memory = psutil.virtual_memory()
        
        # 2. Network IO (Since Boot)
        net_io = psutil.net_io_counters()
        
        # 3. Active Connections & Listening Ports
        listening_ports = []
        active_conn_count = 0
        try:
            for conn in psutil.net_connections(kind='tcp4'):
                if conn.status == 'LISTEN':
                    listening_ports.append({
                        "port": conn.laddr.port,
                        "pid": conn.pid,
                        "status": conn.status
                    })
                elif conn.status in ['ESTABLISHED', 'SYN_SENT', 'SYN_RECV']:
                    active_conn_count += 1
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            pass # Ignore if we don't have permission

        # 4. System Info
        uname = platform.uname()

        return {
            "timestamp": datetime.datetime.now().isoformat(),
            "cpu": {
                "usage": cpu_percent,
                "cores": psutil.cpu_count(logical=False),
                "threads": psutil.cpu_count(logical=True),
            },
            "memory": {
                "total_gb": round(memory.total / (1024**3), 2),
                "used_gb": round(memory.used / (1024**3), 2),
                "percent": memory.percent
            },
            "network": {
                "bytes_sent_mb": round(net_io.bytes_sent / (1024**2), 2),
                "bytes_recv_mb": round(net_io.bytes_recv / (1024**2), 2),
                "open_ports": len(listening_ports),
                "active_connections": active_conn_count,
                "top_ports": [c["port"] for c in listening_ports[:5]] # Show first 5 ports
            },
            "system": {
                "os": uname.system,
                "release": uname.release,
                "hostname": socket.gethostname()
            }
        }
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    import json
    print(json.dumps(get_system_stats(), indent=2))
