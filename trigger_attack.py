import requests
import json
import random
import time

# Extreme values to trigger "Attack" classification
PAYLOAD = {
    "duration": 99999, 
    "protocol_type": "tcp", 
    "service": "http", 
    "flag": "SF", 
    "src_bytes": 10000000, # Huge upload
    "dst_bytes": 0, 
    "land": 1, # Land attack
    "wrong_fragment": 3, 
    "urgent": 5, 
    "hot": 10, 
    "num_failed_logins": 50, # Brute force signal
    "logged_in": 0, 
    "num_compromised": 10,
    "root_shell": 1,
    "su_attempted": 1,
    "num_root": 5,
    "num_file_creations": 20,
    "num_shells": 2,
    "num_access_files": 10,
    "num_outbound_cmds": 0,
    "is_host_login": 0,
    "is_guest_login": 0,
    "count": 500, # DoS flood
    "srv_count": 500,
    "serror_rate": 1.0, # 100% SYN errors
    "srv_serror_rate": 1.0,
    "rerror_rate": 0.0,
    "srv_rerror_rate": 0.0,
    "same_srv_rate": 1.0,
    "diff_srv_rate": 0.0,
    "srv_diff_host_rate": 0.0,
    "dst_host_count": 255,
    "dst_host_srv_count": 255,
    "dst_host_same_srv_rate": 1.0,
    "dst_host_diff_srv_rate": 0.0,
    "dst_host_same_src_port_rate": 1.0,
    "dst_host_srv_diff_host_rate": 0.0,
    "dst_host_serror_rate": 1.0,
    "dst_host_srv_serror_rate": 1.0,
    "dst_host_rerror_rate": 0.0,
    "dst_host_srv_rerror_rate": 0.0
}

def attack():
    print("🚨 LAUNCHING MANUAL TEST ATTACK...")
    try:
        response = requests.post("http://localhost:8000/analyze", json={"features": PAYLOAD})
        if response.status_code == 200:
            res = response.json()
            score = res.get("risk_score", 0)
            print(f"💥 Attack Result: Risk Score {score:.1f}%")
            if score > 80:
                print("✅ SUCCESS: System BLOCKED the attack!")
            else:
                print("⚠️ WARNING: System did not flag this highly enough.")
        else:
            print(f"❌ Failed: API returned {response.status_code}")
    except Exception as e:
        print(f"❌ Connection Error: {e}")

if __name__ == "__main__":
    attack()
