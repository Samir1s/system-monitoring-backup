import pandas as pd
import xgboost as xgb
from sklearn.ensemble import IsolationForest
from sklearn.metrics import classification_report, accuracy_score
import pickle
import os
import sys

# Append src to path to import preprocessor
sys.path.append(os.path.abspath("."))
from src.processing.preprocessor import Preprocessor

def train():
    print("🚀 Starting Model Training Pipeline...")
    
    # 1. Load Data
    if not os.path.exists("data/train.pkl"):
        print("❌ Data not found. Run ingestion/download_data.py first.")
        return

    df_train = pd.read_pickle("data/train.pkl")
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
    
    # 3. Train XGBoost Classifier (Supervised)
    print("🧠 Training XGBoost Classifier (Attack Detection)...")
    
    # GPU Configuration
    params = {
        'objective': 'binary:logistic',
        'eval_metric': 'logloss',
        'max_depth': 6,
        'learning_rate': 0.1,
        'n_estimators': 100,
        'tree_method': 'hist', # Default to hist, auto-switch to gpu_hist if available
        'device': 'cuda'
    }
    
    try:
        model_xgb = xgb.XGBClassifier(**params)
        model_xgb.fit(X_train, y_train)
        print("   ✅ XGBoost trained on GPU (if avail).")
    except Exception as e:
        print(f"   ⚠️  GPU training failed ({e}), falling back to CPU.")
        params['device'] = 'cpu'
        model_xgb = xgb.XGBClassifier(**params)
        model_xgb.fit(X_train, y_train)

    # Evaluate
    preds = model_xgb.predict(X_test)
    acc = accuracy_score(y_test, preds)
    print(f"   📊 Accuracy: {acc:.4f}")
    print(classification_report(y_test, preds))
    
    # 4. Train Isolation Forest (Unsupervised Anomaly Detection)
    print("🕵️  Training Isolation Forest (Zero-Day Detection)...")
    # Train ONLY on Normal traffic to learn "Normality"
    X_train_normal = X_train[y_train == 0]
    
    iso_forest = IsolationForest(
        n_estimators=100, 
        contamination=0.01, # Assume 1% outliers in normal data
        random_state=42, 
        n_jobs=-1
    )
    iso_forest.fit(X_train_normal)
    print("   ✅ Isolation Forest trained.")
    
    # 5. Save Models
    os.makedirs("src/models/saved", exist_ok=True)
    model_xgb.save_model("src/models/saved/xgb_model.json")
    
    with open("src/models/saved/iso_forest.pkl", "wb") as f:
        pickle.dump(iso_forest, f)
        
    print("💾 Models saved to src/models/saved/")

if __name__ == "__main__":
    train()
