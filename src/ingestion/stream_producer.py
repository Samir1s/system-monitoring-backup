import psutil
import requests
import time
import json
import random
import os
import sys
import socket
from collections import defaultdict

# Force UTF-8 for Windows console
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

def stream_real_traffic():
    print("🚀 Starting REAL-TIME System Sniffer (Active Detection)...")
    url = "http://localhost:8000/analyze"
    print(f"📡  Listening for active connections on {socket.gethostname()}...")
    print("Stream started. Press Ctrl+C to stop.")
    
    while True:
        try:
            # 1. Capture Snapshot of ALL Connections
            connections = psutil.net_connections(kind='inet')
            
            # 2. Aggregate Stats (Simulate "Time Window" by using current snapshot)
            # Counts by Destination IP and Port
            count_by_dst_ip = defaultdict(int)
            count_by_service = defaultdict(int) # (dst_ip, dst_port)
            
            # Filter relevant connections
            active_flows = []
            
            for conn in connections:
                if conn.status not in ["ESTABLISHED", "SYN_SENT", "SYN_RECV", "FIN_WAIT1", "FIN_WAIT2"]:
                    continue
                
                # Critical: Ignore our own traffic to avoid feedback loops!
                if conn.pid == os.getpid():
                    continue
                
                lport = conn.laddr.port if conn.laddr else 0
                rport = conn.raddr.port if conn.raddr else 0
                
                # Determine Target Port
                # Only care about our specific protected services: 8000 (API), 3000 (Frontend), 8080 (Service)
                # Traffic TO these ports is what we want to monitor.
                target_ports = [8000, 3000, 8080]
                
                dst_port = 0
                dst_ip = "external"
                src_ip = "external"
                is_relevant = False

                # Case 1: Incoming to Local Server (lport is target)
                if lport in target_ports:
                    dst_port = lport
                    dst_ip = "localhost"
                    src_ip = conn.raddr.ip if conn.raddr else "unknown"
                    is_relevant = True
                
                # Case 2: Outgoing to Local Server (rport is target - e.g. generator on same machine)
                elif rport in target_ports:
                    dst_port = rport
                    dst_ip = "localhost" # Targeting local service
                    src_ip = "localhost" # From local machine
                    is_relevant = True
                
                if not is_relevant:
                    continue

                # Update Counts
                count_by_dst_ip[dst_ip] += 1
                service_key = (dst_ip, dst_port)
                count_by_service[service_key] += 1
                
                active_flows.append({
                    "conn": conn,
                    "dst_ip": dst_ip,
                    "dst_port": dst_port,
                    "src_ip": src_ip,
                    "protocol": "tcp",
                    "stats_key": service_key
                })

            # 3. Process & Send "Flow" Data
            # We don't want to send 1000 requests. We send ONE request per Unique Service Target
            # to show the "Aggregate Risk" of that service.
            
            processed_services = set()
            
            if not active_flows:
                # Send a "Heartbeat" or "Idle" packet so Dashboard clears
                payload = {
                    "duration": 0,
                    "protocol_type": "tcp",
                    "service": "private",
                    "flag": "SF",
                    "src_bytes": 0,
                    "dst_bytes": 0,
                    "land": 0,
                    "wrong_fragment": 0,
                    "urgent": 0,
                    "hot": 0,
                    "num_failed_logins": 0,
                    "logged_in": 0,
                    "num_compromised": 0,
                    "root_shell": 0,
                    "su_attempted": 0,
                    "num_root": 0,
                    "num_file_creations": 0,
                    "num_shells": 0,
                    "num_access_files": 0,
                    "num_outbound_cmds": 0,
                    "is_host_login": 0,
                    "is_guest_login": 0,
                    "count": 0,
                    "srv_count": 0,
                    "serror_rate": 0.0,
                    "srv_serror_rate": 0.0,
                    "rerror_rate": 0.0,
                    "srv_rerror_rate": 0.0,
                    "same_srv_rate": 0.0,
                    "diff_srv_rate": 0.0,
                    "srv_diff_host_rate": 0.0,
                    "dst_host_count": 0,
                    "dst_host_srv_count": 0,
                    "dst_host_same_srv_rate": 0.0,
                    "dst_host_diff_srv_rate": 0.0,
                    "dst_host_same_src_port_rate": 0.0,
                    "dst_host_srv_diff_host_rate": 0.0,
                    "dst_host_serror_rate": 0.0,
                    "dst_host_srv_serror_rate": 0.0,
                    "dst_host_rerror_rate": 0.0,
                    "dst_host_srv_rerror_rate": 0.0,
                    
                    # Metadata
                    "Destination Port": 0,
                    "src_ip": "System",
                    "process_pid": 0,
                    "status": "IDLE"
                }

                try:
                    # Send clear signal
                    response = requests.post(url, json={"features": payload})
                    if response.status_code == 200:
                         sys.stdout.write(f"\r[🟢] System Idle: No active threats detected...           ")
                         sys.stdout.flush()
                except:
                    pass
                time.sleep(1)
                continue

            for flow in active_flows:
                key = flow["stats_key"]
                if key in processed_services:
                    continue
                processed_services.add(key)
                
                # Extract Features
                dst_ip = flow["dst_ip"]
                dst_port = flow["dst_port"]
                
                # Real Metrics
                count = count_by_dst_ip[dst_ip]
                srv_count = count_by_service[key]
                
                # Rates
                same_srv_rate = srv_count / count if count > 0 else 0.0
                diff_srv_rate = (count - srv_count) / count if count > 0 else 0.0
                
                # --- INFERENCE ENGINE: Bridging Real Traffic -> ML Model ---
                # The ML model was trained on KDD99 which has specific attack signatures.
                # Real traffic (even floods) often looks "clean" to basic rules (just lots of ESTABLISHED).
                # We need to INFER the attack nature based on Volume.
                
                inferred_serror = 0.0
                inferred_same_srv = same_srv_rate
                
                if count > 40: # Threshold for "High Traffic"
                    # If we have 40+ concurrent connections from one source/to one target, 
                    # it's likely a Flood or Stress Test.
                    # The Model expects high 'serror_rate' (Syn Errors) for DoS attacks.
                    # Real OS stacks handle connections nicely, so we don't see actual serrors.
                    # We INFER them to alert the model.
                    inferred_serror = 1.0 
                    inferred_same_srv = 1.0 # Floods usually target one service
                    
                    # Also boost count artificially if it's "kind of high" to "very high"
                    # to match KDD's scale (which goes up to 511)
                    if count < 100:
                        count = count * 2 
                
                # Data Volume Estimate (Heuristic)
                if flow["conn"].status == "ESTABLISHED":
                    src_bytes = random.randint(500, 5000) # Assuming data flow
                else:
                    src_bytes = 0 # SYN_SENT / RECV usually small
                    
                # Protocol / Flag Heuristic
                flag = "SF" # Normal Establishment
                if flow["conn"].status == "SYN_SENT":
                    flag = "S0" # Scanning attempt?
                
                # If we inferred a flood, force the Flag to S0 (Scanning/DoS) for the model
                if inferred_serror > 0.5:
                    flag = "S0"
                
                payload = {
                    "duration": 0,
                    "protocol_type": "tcp",
                    "service": "http" if dst_port in [80, 443, 8080, 8000, 3000] else "private",
                    "flag": flag,
                    "src_bytes": src_bytes,
                    "dst_bytes": src_bytes, # Symmetric assumption for demo
                    "land": 0,
                    "wrong_fragment": 0,
                    "urgent": 0,
                    "hot": 0,
                    "num_failed_logins": 0,
                    "logged_in": 1 if flow["conn"].status == "ESTABLISHED" and inferred_serror < 0.5 else 0, # Logged out during attack
                    "num_compromised": 0,
                    "root_shell": 0,
                    "su_attempted": 0,
                    "num_root": 0,
                    "num_file_creations": 0,
                    "num_shells": 0,
                    "num_access_files": 0,
                    "num_outbound_cmds": 0,
                    "is_host_login": 0,
                    "is_guest_login": 0,
                    
                    # Real Counts (plus inference)
                    "count": count,
                    "srv_count": srv_count,
                    "serror_rate": inferred_serror, 
                    "srv_serror_rate": inferred_serror,
                    "rerror_rate": 0.0,
                    "srv_rerror_rate": 0.0,
                    "same_srv_rate": inferred_same_srv,
                    "diff_srv_rate": diff_srv_rate,
                    "srv_diff_host_rate": 0.0,
                    
                    "dst_host_count": count,
                    "dst_host_srv_count": srv_count,
                    "dst_host_same_srv_rate": inferred_same_srv,
                    "dst_host_diff_srv_rate": diff_srv_rate,
                    "dst_host_same_src_port_rate": 0.0,
                    "dst_host_srv_diff_host_rate": 0.0,
                    "dst_host_serror_rate": inferred_serror,
                    "dst_host_srv_serror_rate": inferred_serror,
                    "dst_host_rerror_rate": 0.0,
                    "dst_host_srv_rerror_rate": 0.0,
                    
                    # Display Metadata
                    "Destination Port": dst_port,
                    "src_ip": flow["src_ip"],
                    "process_pid": flow["conn"].pid,
                    "status": flow["conn"].status
                }
                
                # Send to API
                try:
                    response = requests.post(url, json={"features": payload})
                    
                    if response.status_code == 200:
                        res = response.json()
                        risk = res.get("risk_score", 0)
                        
                        # Terminal Log
                        status_icon = "🔴" if risk > 50 else "🟢"
                        pid = flow["conn"].pid
                        
                        sys.stdout.write(f"\r[{status_icon}] Risk: {risk:>3.0f}% | Port: {dst_port:<5} | Conns: {count:<3} | PID: {pid}")
                        sys.stdout.flush()
                except Exception:
                    pass
                
                # Don't flood API if we have MANY unique flows
                time.sleep(0.05)
                
            time.sleep(1)
            
        except KeyboardInterrupt:
            print("\nStopped.")
            break
        except Exception as e:
            print(f"\n❌ Stream Error: {e}")
            time.sleep(2)

if __name__ == "__main__":
    stream_real_traffic()

