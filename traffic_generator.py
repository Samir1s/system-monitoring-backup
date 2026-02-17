
import sys
import time
import random
import threading
import socket
import argparse

# Force UTF-8 for Windows console
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

# Configuration
TARGET_HOST = "127.0.0.1"
TARGET_PORTS = [8000, 3000, 8080]

def random_user_agent():
    agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0",
        "Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Mobile/15E148 Safari/604.1"
    ]
    return random.choice(agents)

def normal_browsing_worker():
    """Simulates a user browsing the site normally."""
    import requests
    while True:
        try:
            # Random delay between "clicks"
            sleep_time = random.uniform(1.0, 4.0)
            time.sleep(sleep_time)
            
            headers = {"User-Agent": random_user_agent()}
            
            # Use 8000 as the main target for normal traffic (API/Docs)
            port = 8000
            path = random.choice(["/", "/docs", "/openapi.json", "/system-stats"])
            url = f"http://{TARGET_HOST}:{port}{path}"
            
            try:
                requests.get(url, headers=headers, timeout=2)
                sys.stdout.write(".")
                sys.stdout.flush()
            except:
                pass
            
        except Exception:
            pass

def attack_flood_worker():
    """Simulates a High-Volume TCP Connection Flood."""
    while True:
        # Create a burst of connections
        sockets = []
        for _ in range(random.randint(5, 15)): # Burst size per thread
            try:
                # Target random port from list
                port = random.choice(TARGET_PORTS)
                
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(0.5)
                result = s.connect_ex((TARGET_HOST, port))
                
                if result == 0:
                    sockets.append(s)
            except:
                pass
        
        # Hold them briefly to ensure psutil picks them up
        # We need them to overlap largely to increase 'count'
        time.sleep(random.uniform(0.5, 2.0))
        
        # Cleanup
        for s in sockets:
            try:
                s.close()
            except:
                pass

def main():
    parser = argparse.ArgumentParser(description="Real-time Traffic Generator")
    parser.add_argument("mode", choices=["normal", "attack"], help="Traffic mode")
    parser.add_argument("--threads", type=int, default=10, help="Concurrency level (default 10 for attack)")
    
    args = parser.parse_args()
    
    # Auto-scale threads for attack mode if not specified
    if args.mode == "attack" and args.threads == 10:
        args.threads = 50  # Aggressive default for attack
        
    print(f"🚀 Starting Traffic Generator in {args.mode.upper()} mode...")
    print(f"   Target: {TARGET_HOST}")
    print(f"   Threads: {args.threads}")
    print(f"   Burst Size: {'High' if args.mode == 'attack' else 'Low'}")
    
    threads = []
    
    if args.mode == "normal":
        target = normal_browsing_worker
    else:
        target = attack_flood_worker
        
    for _ in range(args.threads):
        t = threading.Thread(target=target)
        t.daemon = True
        t.start()
        threads.append(t)
        
    try:
        print("   Running... Press Ctrl+C to stop.")
        while True:
            time.sleep(1)
            # if args.mode == "attack":
            #     sys.stdout.write("⚔️ ")
            #     sys.stdout.flush()
    except KeyboardInterrupt:
        print("\nStopping traffic generator...")

if __name__ == "__main__":
    main()
