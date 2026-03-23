"""
Data Science Tools — CSV/Excel reading, statistics, and correlation analysis.
"""
import pandas as pd
import json

def analyze_dataset(file_path):
    """Load a dataset and return basic info: shape, columns, dtypes, null counts, and head."""
    try:
        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path)
        elif file_path.endswith(('.xls', '.xlsx')):
            df = pd.read_excel(file_path)
        else:
            return {"success": False, "error": "Unsupported file format. Use CSV or Excel."}
            
        info = {
            "shape": df.shape,
            "columns": list(df.columns),
            "dtypes": df.dtypes.apply(lambda x: str(x)).to_dict(),
            "missing_values": df.isnull().sum().to_dict(),
            "summary_stats": df.describe().to_dict(),
            "head": df.head(5).to_dict(orient='records')
        }
        return {"success": True, "data": info}
    except Exception as e:
        return {"success": False, "error": str(e)}

def compute_correlations(file_path, target_col=None):
    """Compute correlations in a dataset."""
    try:
        df = pd.read_csv(file_path) if file_path.endswith('.csv') else pd.read_excel(file_path)
        # Only numeric columns
        corr = df.select_dtypes(include=['number']).corr()
        if target_col and target_col in corr.columns:
            return {"success": True, "correlations": corr[target_col].sort_values(ascending=False).to_dict()}
        return {"success": True, "correlations": corr.to_dict()}
    except Exception as e:
        return {"success": False, "error": str(e)}
