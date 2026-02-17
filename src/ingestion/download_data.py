import os
import requests
import pandas as pd
import numpy as np
import time

# URLs for NSL-KDD dataset (Standard benchmark for NIDS)
TRAIN_URL = "https://raw.githubusercontent.com/defcom17/NSL_KDD/master/KDDTrain%2B.txt"
TEST_URL = "https://raw.githubusercontent.com/defcom17/NSL_KDD/master/KDDTest%2B.txt"

COLUMNS = [
    "duration", "protocol_type", "service", "flag", "src_bytes", "dst_bytes",
    "land", "wrong_fragment", "urgent", "hot", "num_failed_logins",
    "logged_in", "num_compromised", "root_shell", "su_attempted", "num_root",
    "num_file_creations", "num_shells", "num_access_files", "num_outbound_cmds",
    "is_host_login", "is_guest_login", "count", "srv_count", "serror_rate",
    "srv_serror_rate", "rerror_rate", "srv_rerror_rate", "same_srv_rate",
    "diff_srv_rate", "srv_diff_host_rate", "dst_host_count", "dst_host_srv_count",
    "dst_host_same_srv_rate", "dst_host_diff_srv_rate", "dst_host_same_src_port_rate",
    "dst_host_srv_diff_host_rate", "dst_host_serror_rate", "dst_host_srv_serror_rate",
    "dst_host_rerror_rate", "dst_host_srv_rerror_rate", "label", "difficulty"
]

DATA_DIR = "data"

def download_file(url, filename):
    filepath = os.path.join(DATA_DIR, filename)
    if os.path.exists(filepath):
        print(f"✅ {filename} already exists.")
        return filepath
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    print(f"⬇️ Downloading {filename}...")
    for attempt in range(3):
        try:
            response = requests.get(url, headers=headers, stream=True, timeout=30)
            if response.status_code == 200:
                with open(filepath, 'wb') as f:
                    for chunk in response.iter_content(1024):
                        f.write(chunk)
                print(f"✅ Downloaded {filename} ({os.path.getsize(filepath) / 1024:.2f} KB)")
                return filepath
            else:
                print(f"❌ Failed to download {filename}: {response.status_code}")
        except Exception as e:
            print(f"⚠️ Attempt {attempt+1} failed: {e}")
            time.sleep(2)
            
    return None

def load_data():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
        
    train_path = download_file(TRAIN_URL, "KDDTrain+.txt")
    test_path = download_file(TEST_URL, "KDDTest+.txt")
    
    if not train_path or not test_path:
        raise Exception("Failed to download dataset. Please check internet connection.")

    print("🔄 Loading DataFrames...")
    try:
        df_train = pd.read_csv(train_path, names=COLUMNS)
        df_test = pd.read_csv(test_path, names=COLUMNS)
        
        # Basic Preprocessing
        df_train['is_attack'] = df_train['label'].apply(lambda x: 0 if x == 'normal' else 1)
        df_test['is_attack'] = df_test['label'].apply(lambda x: 0 if x == 'normal' else 1)
        
        print(f"📊 Training Data: {df_train.shape}")
        print(f"📊 Test Data: {df_test.shape}")
        
        df_train.to_pickle(os.path.join(DATA_DIR, "train.pkl"))
        df_test.to_pickle(os.path.join(DATA_DIR, "test.pkl"))
        print("✅ Data processing complete. Saved to .pkl files.")
    except Exception as e:
        print(f"❌ Error reading CSV: {e}")

if __name__ == "__main__":
    load_data()
