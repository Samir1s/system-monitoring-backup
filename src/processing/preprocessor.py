import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, MinMaxScaler
import pickle
import os

class Preprocessor:
    def __init__(self):
        self.encoders = {}
        self.scaler = MinMaxScaler()
        self.categorical_cols = ["protocol_type", "service", "flag", "label", "difficulty"] # Label is target, keep separate usually
        self.feature_cols = None
        
    def fit(self, df):
        # Fit encoders for categorical columns
        for col in ["protocol_type", "service", "flag"]:
            le = LabelEncoder()
            # Handle unknown labels in future by appending a generic 'unknown' if needed, 
            # for now, fit on full training data
            le.fit(df[col])
            self.encoders[col] = le
            
        # Fit scaler on numerical columns
        # Filter out object columns and target
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        numeric_cols = [c for c in numeric_cols if c not in ["is_attack", "difficulty", "label"]]
        
        self.scaler.fit(df[numeric_cols])
        self.feature_cols = numeric_cols + ["protocol_type", "service", "flag"]
        
    def transform(self, df):
        df_encoded = df.copy()
        for col, le in self.encoders.items():
            # Handle unseen labels by mapping to a safe default if possible, or error
            # For hackathon, we assume test set matches train categories mostly.
            # A robust way is to use .map and fillna
            known_classes = set(le.classes_)
            df_encoded[col] = df_encoded[col].apply(lambda x: x if x in known_classes else le.classes_[0])
            df_encoded[col] = le.transform(df_encoded[col])
            
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        # Keep only known numeric cols for scaling
        cols_to_scale = [c for c in numeric_cols if c in self.scaler.feature_names_in_]
        
        df_encoded[cols_to_scale] = self.scaler.transform(df_encoded[cols_to_scale])
        
        # Reorder columns to match training feature order
        # We need to construct the feature matrix X
        # Concatenate scaled numerics + encoded categoricals
        
        return df_encoded[self.feature_cols]

    def save(self, path="src/processing/preprocessor.pkl"):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            pickle.dump(self, f)
            
    @staticmethod
    def load(path="src/processing/preprocessor.pkl"):
        with open(path, "rb") as f:
            return pickle.load(f)

if __name__ == "__main__":
    # Test run
    try:
        df = pd.read_pickle("data/train.pkl")
        p = Preprocessor()
        p.fit(df)
        p.save()
        print("✅ Preprocessor fitted and saved.")
    except Exception as e:
        print(f"Skipping preprocessor run: {e}")
