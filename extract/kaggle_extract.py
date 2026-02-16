"""
Kaggle/Government Dataset Loader Module
Loads structured renewable energy dataset from local storage.
Expected dataset: Renewable energy generation by country and year.
"""

import pandas as pd
import os

def download_kaggle_dataset():
    """
    Load renewable energy dataset from local storage.
    
    Note: This expects the dataset to be manually downloaded and placed in data/raw/
    Dataset should be named 'kaggle_energy.csv' or similar.
    
    Returns:
        pd.DataFrame: Loaded dataset
    """
    
    print(" Looking for renewable energy dataset...")
    
    # Primary file to look for
    primary_file = 'data/raw/kaggle_energy.csv'
    
    if os.path.exists(primary_file):
        print(f"   Found: {primary_file}")
        
        # Load with low_memory=False to avoid dtype warnings on large files
        df = pd.read_csv(primary_file, low_memory=False)
        
        print(f"   Dataset loaded successfully")
        print(f"   Dimensions: {df.shape[0]:,} rows × {df.shape[1]} columns")
        print(f"   Memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
        
        # Show column names (truncated if too many)
        if df.shape[1] <= 10:
            print(f"   Columns: {list(df.columns)}")
        else:
            print(f"   Sample columns: {list(df.columns[:5])} ... (and {df.shape[1]-5} more)")
        
        return df
    
    # Fallback: Look for any CSV file in data/raw/ that isn't from other sources
    print(f"   {primary_file} not found. Searching for alternative CSV files...")
    
    if os.path.exists('data/raw'):
        # Exclude files we know are from other sources
        excluded = ['newsdata.csv', 'trends.csv', 'yfinance.csv']
        csv_files = [
            f for f in os.listdir('data/raw/') 
            if f.endswith('.csv') and f not in excluded
        ]
        
        if csv_files:
            # Use the first available CSV
            fallback_file = f"data/raw/{csv_files[0]}"
            print(f"   Found alternative: {fallback_file}")
            
            df = pd.read_csv(fallback_file, low_memory=False)
            print(f"   Dataset loaded from {csv_files[0]}")
            print(f"   Dimensions: {df.shape[0]:,} rows × {df.shape[1]} columns")
            
            return df
    
    # No dataset found
    print("   No dataset found!")
    print("\n Instructions:")
    print("   1. Download a renewable energy dataset from:")
    print("      - Kaggle: https://www.kaggle.com/datasets")
    print("      - Data.gov: https://data.gov")
    print("      - EU Open Data: https://data.europa.eu")
    print("   2. Save it as: data/raw/kaggle_energy.csv")
    print("   3. Re-run the pipeline")
    
    return pd.DataFrame()

if __name__ == '__main__':
    # Test the loader
    print("Testing dataset loader...\n")
    df = download_kaggle_dataset()
    
    if not df.empty:
        # Show basic info
        print("\n Dataset Info:")
        print(df.info())
        
        print("\n Sample Data (first 3 rows):")
        print(df.head(3))
        
        print("\n Summary Statistics:")
        print(df.describe())