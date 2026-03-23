"""
Visualization Tools — Automated chart generation.
"""
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import os

def create_dashboard(file_path, output_dir='generated_tools/plots'):
    """Generate a quick exploratory dashboard for a dataset."""
    try:
        os.makedirs(output_dir, exist_ok=True)
        df = pd.read_csv(file_path) if file_path.endswith('.csv') else pd.read_excel(file_path)
        numeric_cols = df.select_dtypes(include=['number']).columns[:4]
        
        plt.figure(figsize=(15, 10))
        for i, col in enumerate(numeric_cols):
            plt.subplot(2, 2, i+1)
            sns.histplot(df[col], kde=True)
            plt.title(f'Distribution of {col}')
            
        plot_path = os.path.join(output_dir, 'preview.png')
        plt.tight_layout()
        plt.savefig(plot_path)
        plt.close()
        
        return {"success": True, "plot_path": os.path.abspath(plot_path)}
    except Exception as e:
        return {"success": False, "error": str(e)}
