import pandas as pd
import xgboost as xgb
from sklearn.metrics import classification_report, accuracy_score
import pickle
import os
import sys
import time

# Append src to path
sys.path.append(os.path.abspath("."))
from src.processing.preprocessor import Preprocessor

def train_heavy():
    print("🚀 Starting HEAVY Model Training (Professional Mode)...")
    print("💪 Target: High Accuracy on Large Dataset using GPU")
    
    # 1. Load Data
    data_path = "data/train_heavy.pkl"
    if not os.path.exists(data_path):
        print(f"⚠️  {data_path} not found. Falling back to standard 'train.pkl'")
        data_path = "data/train.pkl"
        
    if not os.path.exists(data_path):
        print("❌ No data found. Run 'src/ingestion/download_heavy.py' first.")
        return

    print(f"📂 Loading dataset: {data_path}...")
    start_time = time.time()
    df_train = pd.read_pickle(data_path)
    load_time = time.time() - start_time
    print(f"   Loaded {len(df_train)} rows in {load_time:.2f}s")

    # Load Test Data (Always use standard test set for fair comparison)
    df_test = pd.read_pickle("data/test.pkl")

    # 2. Preprocess
    print("⚙️  Preprocessing features...")
    processor = Preprocessor()
    processor.fit(df_train)
    processor.save()
    
    X_train = processor.transform(df_train)
    y_train = df_train['is_attack']
    
    X_test = processor.transform(df_test)
    y_test = df_test['is_attack']
    
    # 3. Train XGBoost (GPU Optimized)
    print("🧠 Training XGBoost with GPU acceleration...")
    
    # Professional Hyperparameters for Large Datasets
    params = {
        'objective': 'binary:logistic',
        'eval_metric': 'logloss',
        'max_depth': 12, # Deeper trees for more complex patterns
        'learning_rate': 0.05, # Slower learning for better accuracy
        'n_estimators': 500, # More trees
        'subsample': 0.8,
        'colsample_bytree': 0.8,
        'tree_method': 'hist', # Required for efficient training
        'device': 'cuda', # FORCE GPU
        'grow_policy': 'lossguide'
    }
    
    try:
        start_train = time.time()
        model_xgb = xgb.XGBClassifier(**params)
        model_xgb.fit(X_train, y_train)
        train_time = time.time() - start_train
        print(f"   ✅ Training Complete in {train_time:.2f}s using GPU (CUDA)")
    except Exception as e:
        print(f"   ❌ GPU Error: {e}")
        print("   ⚠️  Falling back to CPU (This will be slow for large data)...")
        params['device'] = 'cpu'
        model_xgb = xgb.XGBClassifier(**params)
        model_xgb.fit(X_train, y_train)

    # 4. Train Isolation Forest (Anomaly Detection)
    # Essential for 'Risk Score' calculation in API
    print("🕵️  Training Isolation Forest (Anomaly Detection)...")
    from sklearn.ensemble import IsolationForest
    model_iso = IsolationForest(n_estimators=100, contamination=0.1, random_state=42, n_jobs=-1)
    model_iso.fit(X_train)

    # 5. Evaluate
    print("🔍 Evaluating Model...")
    preds = model_xgb.predict(X_test)
    acc = accuracy_score(y_test, preds)
    print(f"\n🏆 FINAL ACCURACY: {acc:.5f}")
    print("-" * 30)
    print(classification_report(y_test, preds))
    
    # 6. Save
    print("💾 Saving Professional Models...")
    os.makedirs("src/models/saved", exist_ok=True)
    model_xgb.save_model("src/models/saved/xgb_model.json")
    
    with open("src/models/saved/iso_forest.pkl", "wb") as f:
        pickle.dump(model_iso, f)
        
    print("✅ All Models Saved.")

if __name__ == "__main__":
    train_heavy()
