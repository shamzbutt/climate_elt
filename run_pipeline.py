"""
Climate Technology ELT Pipeline - Main Orchestrator
This script coordinates the extraction and loading of data from multiple sources.

"""

import os
import pandas as pd
from datetime import datetime

# Import extraction modules
from extract.newsdata_extract import extract_newsdata
from extract.kaggle_extract import download_kaggle_dataset
from extract.trends_extract import extract_google_trends
from extract.yfinance_extract import extract_yfinance

def main():
    """
    Main pipeline function that orchestrates data extraction from all sources.
    Creates necessary directories, extracts data, and saves in multiple formats.
    """
    
    # Create necessary folders if they don't exist
    folders = ['data/raw', 'data/processed', 'data/cleaned']
    for folder in folders:
        os.makedirs(folder, exist_ok=True)
        print(f" Directory ready: {folder}")
    
    print("\n" + "=" * 60)
    print(" STARTING ELT PIPELINE")
    print("=" * 60)
    
    # ==========================================
    # STEP 1: NEWSDATA.IO EXTRACTION
    # ==========================================
    print("\n STEP 1: NEWSDATA.IO API EXTRACTION")
    print("Extracting news articles about climate technology...")
    
    news_df = extract_newsdata(
        query='renewable energy OR climate technology', 
        max_pages=2  # Limited to 2 pages to conserve API credits
    )
    
    if not news_df.empty:
        # Save raw data in both CSV and JSON formats
        news_df.to_csv('data/raw/newsdata.csv', index=False)
        news_df.to_json('data/raw/newsdata.json', orient='records')
        
        # Save to processed (with initial transformations)
        news_df.to_csv('data/processed/newsdata_processed.csv', index=False)
        news_df.to_json('data/processed/newsdata_processed.json', orient='records')
        print(f" Success: {len(news_df)} articles saved to raw/ and processed/")
    else:
        print(" Warning: No data retrieved from NewsData.io")
    
    # ==========================================
    # STEP 2: KAGGLE/GOVERNMENT DATASET
    # ==========================================
    print("\n STEP 2: KAGGLE DATASET EXTRACTION")
    print("Loading renewable energy dataset...")
    
    kaggle_df = download_kaggle_dataset()
    
    if not kaggle_df.empty:
        # Save raw data
        kaggle_df.to_csv('data/raw/kaggle.csv', index=False)
        kaggle_df.to_json('data/raw/kaggle.json', orient='records')
        
        # Save to processed
        kaggle_df.to_csv('data/processed/kaggle_processed.csv', index=False)
        kaggle_df.to_json('data/processed/kaggle_processed.json', orient='records')
        print(f" Success: {kaggle_df.shape[0]} rows, {kaggle_df.shape[1]} columns saved to raw/ and processed/")
    else:
        print(" Warning: Dataset not found. Please download manually.")
    
    # ==========================================
    # STEP 3: GOOGLE TRENDS EXTRACTION
    # ==========================================
    print("\n STEP 3: GOOGLE TRENDS EXTRACTION")
    print("Fetching search interest data for climate tech keywords...")
    
    trends_df = extract_google_trends()
    
    if not trends_df.empty:
        # Save raw data
        trends_df.to_csv('data/raw/trends.csv', index=False)
        trends_df.to_json('data/raw/trends.json', orient='records')
        
        # Save to processed
        trends_df.to_csv('data/processed/trends_processed.csv', index=False)
        trends_df.to_json('data/processed/trends_processed.json', orient='records')
        print(f" Success: {len(trends_df)} rows saved to raw/ and processed/")
    else:
        print(" Warning: No data retrieved from Google Trends")
    
    # ==========================================
    # STEP 4: YAHOO FINANCE EXTRACTION (BONUS)
    # ==========================================
    print("\n STEP 4: YAHOO FINANCE EXTRACTION")
    print("Fetching stock data for EV companies...")
    
    # Extract stock data for major EV companies over past 3 months
    yfinance_df = extract_yfinance(['TSLA', 'NIO', 'F'], period='3mo')
    
    if not yfinance_df.empty:
        # Save raw data
        yfinance_df.to_csv('data/raw/yfinance.csv', index=False)
        yfinance_df.to_json('data/raw/yfinance.json', orient='records')
        
        # Save to processed
        yfinance_df.to_csv('data/processed/yfinance_processed.csv', index=False)
        yfinance_df.to_json('data/processed/yfinance_processed.json', orient='records')
        print(f" Success: {len(yfinance_df)} rows saved to raw/ and processed/")
    else:
        print(" Warning: No data retrieved from Yahoo Finance")
    
    # ==========================================
    # PIPELINE COMPLETION SUMMARY
    # ==========================================
    print("\n" + "=" * 60)
    print(" PIPELINE EXECUTION COMPLETE!")
    print(f" Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(" Data saved in 3 layers:")
    print("   • data/raw/       - Original extracted data")
    print("   • data/processed/ - Initial transformations")
    print("   • data/cleaned/   - Ready after running clean_and_analyze.py")
    print("=" * 60)
    
    # Display summary of generated files
    print("\n GENERATED FILES:")
    if os.path.exists('data/raw'):
        for file in sorted(os.listdir('data/raw')):
            file_path = f'data/raw/{file}'
            size_kb = os.path.getsize(file_path) / 1024
            
            # Format size display based on magnitude
            if size_kb > 1024:
                size_mb = size_kb / 1024
                print(f"    {file:<25} - {size_mb:.2f} MB")
            else:
                print(f"    {file:<25} - {size_kb:.2f} KB")
    
    print("\n Next Steps:")
    print("   1. Review the extracted data in data/raw/")
    print("   2. Run data cleaning: python transform/clean_and_analyze.py")
    print("   3. Check visualizations in visualizations/")

if __name__ == '__main__':
    main()