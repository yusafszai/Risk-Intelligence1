"""
Machine Learning Tools — Regression, Classification, and Clustering utilities.
"""
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import mean_squared_error, accuracy_score, r2_score
import pandas as pd
import numpy as np

def train_basic_model(file_path, target_col, task='classification'):
    """Quickly train a model and return performance metrics."""
    try:
        df = pd.read_csv(file_path) if file_path.endswith('.csv') else pd.read_excel(file_path)
        
        # Simple preprocessing: drop strings for now, fill NA
        X = df.drop(columns=[target_col]).select_dtypes(include=['number']).fillna(0)
        y = df[target_col]
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        if task == 'classification':
            model = RandomForestClassifier(n_estimators=100)
            model.fit(X_train, y_train)
            preds = model.predict(X_test)
            score = accuracy_score(y_test, preds)
            return {"success": True, "metrics": {"accuracy": score}}
        else:
            model = RandomForestRegressor(n_estimators=100)
            model.fit(X_train, y_train)
            preds = model.predict(X_test)
            r2 = r2_score(y_test, preds)
            mse = mean_squared_error(y_test, preds)
            return {"success": True, "metrics": {"r2": r2, "mse": mse}}
    except Exception as e:
        return {"success": False, "error": str(e)}
