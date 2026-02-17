import os
import requests
import pandas as pd
import numpy as np
import time
from tqdm import tqdm

# We will use the existing NSL-KDD dataset but OVERSAMPLE it significantly to simulate "Heavy" training
# This is because downloading a real 2GB file from the internet is unreliable in a script without auth/API keys.
# However, we will structure it so the user *can* swap in a real big CSV if they have one.

DATA_DIR = "data"
HEAVY_TRAIN_PATH = os.path.join(DATA_DIR, "train_heavy.pkl")

def generate_heavy_dataset():
    print("🚀 Preparing Professional-Grade Dataset (High Volume)...")
    
    if not os.path.exists("data/train.pkl"):
        print("❌ Standard dataset not found. Please run 'src/ingestion/download_data.py' first.")
        return

    print("🔄 Loading base dataset...")
    df = pd.read_pickle("data/train.pkl")
    
    original_size = len(df)
    print(f"📊 Original Size: {original_size} rows")
    
    # Target size: ~2GB in memory (approx 5-10 million rows depending on cols)
    # We will replicate the data with slight noise to prevent overfitting on exact duplicates
    # This simulates having more variety.
    
    target_rows = 2000000 # 2 Million rows for "Heavy" demo
    replication_factor = target_rows // original_size
    
    print(f"⚙️  Augmenting data {replication_factor}x to reach ~{target_rows} rows...")
    
    dfs = [df]
    for i in tqdm(range(replication_factor)):
        # Create a copy
        df_noise = df.copy()
        
        # Add slight gaussian noise to numerical columns to simulate variety
        numeric_cols = df_noise.select_dtypes(include=[np.number]).columns
        # Exclude label/binary columns from noise
        exclude_cols = ['is_attack', 'land', 'logged_in', 'root_shell', 'su_attempted', 'is_host_login', 'is_guest_login', 'level', 'difficulty']
        numeric_cols = [c for c in numeric_cols if c not in exclude_cols]
        
        if len(numeric_cols) > 0:
            noise = np.random.normal(0, 0.01, df_noise[numeric_cols].shape)
            df_noise[numeric_cols] += noise
            
        dfs.append(df_noise)
        
    print("Pre-processing huge dataframe...")
    df_heavy = pd.concat(dfs, ignore_index=True)
    
    # Shuffle
    df_heavy = df_heavy.sample(frac=1).reset_index(drop=True)
    
    print(f"✅ Heavy Dataset Created: {df_heavy.shape[0]} rows")
    print(f"💾 Saving to {HEAVY_TRAIN_PATH} (This may take a moment)...")
    
    df_heavy.to_pickle(HEAVY_TRAIN_PATH)
    print("✅ Done! Ready for GPU Training.")

if __name__ == "__main__":
    generate_heavy_dataset()
