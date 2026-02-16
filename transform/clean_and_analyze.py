

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import warnings

# Suppress future warnings for cleaner output
warnings.filterwarnings('ignore', category=FutureWarning)

# Set visualization style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 11

# Create output directories
os.makedirs('data/cleaned', exist_ok=True)
os.makedirs('visualizations', exist_ok=True)

print("=" * 70)
print(" PART 2: DATA CLEANING, TRANSFORMATION & VISUALIZATION")
print("=" * 70)

# ============================================================================
# DATASET 1: NEWSDATA.IO ARTICLES
# ============================================================================

print("\n STEP 1: Cleaning NewsData.io articles...")
news_path = 'data/processed/newsdata_processed.csv'

if os.path.exists(news_path):
    # Load the data
    news_df = pd.read_csv(news_path)
    print(f"   Original shape: {news_df.shape[0]} rows × {news_df.shape[1]} columns")
    
    # ========== DATA QUALITY ASSESSMENT ==========
    print("\n    Data Quality Assessment (BEFORE cleaning):")
    print(f"   Missing values per column:")
    missing_counts = news_df.isnull().sum()
    for col, count in missing_counts[missing_counts > 0].items():
        pct = (count / len(news_df)) * 100
        print(f"      - {col}: {count} ({pct:.1f}%)")
    
    duplicates = news_df.duplicated(subset=['link']).sum()
    print(f"   Duplicate articles (by URL): {duplicates}")
    
    # ========== CLEANING & TRANSFORMATION ==========
    print("\n    Applying cleaning operations...")
    
    # 1. Remove duplicate articles (same URL = same article)
    original_len = len(news_df)
    news_df = news_df.drop_duplicates(subset=['link'])
    removed = original_len - len(news_df)
    if removed > 0:
        print(f"       Removed {removed} duplicate articles")
    
    # 2. Handle missing values in text fields
    # For creator: use 'Unknown' to explicitly mark missing data
    news_df['creator'] = news_df['creator'].fillna('Unknown')
    
    # For description and content: empty string (allows text concatenation)
    news_df['description'] = news_df['description'].fillna('')
    news_df['content'] = news_df['content'].fillna('')
    
    print(f"       Filled missing text fields")
    
    # 3. Standardize date format
    news_df['pubDate'] = pd.to_datetime(news_df['pubDate'], errors='coerce')
    invalid_dates = news_df['pubDate'].isna().sum()
    if invalid_dates > 0:
        print(f"      ⚠ Warning: {invalid_dates} dates could not be parsed")
    
    print(f"       Standardized date formats")
    
    # ========== POST-CLEANING QUALITY CHECK ==========
    print("\n    After Cleaning:")
    print(f"   Shape: {news_df.shape[0]} rows × {news_df.shape[1]} columns")
    print(f"   Missing values remaining: {news_df.isnull().sum().sum()}")
    print(f"   Duplicates: {news_df.duplicated(subset=['link']).sum()}")
    
    # ========== SAVE CLEANED DATA ==========
    news_df.to_csv('data/cleaned/newsdata_cleaned.csv', index=False)
    news_df.to_json('data/cleaned/newsdata_cleaned.json', orient='records')
    print("    Cleaned data saved")
    
else:
    print(f"    File not found: {news_path}")
    news_df = pd.DataFrame()

# ============================================================================
# DATASET 2: KAGGLE/GOVERNMENT RENEWABLE ENERGY DATA
# ============================================================================

print("\n STEP 2: Cleaning Kaggle renewable energy dataset...")
kaggle_path = 'data/raw/kaggle_energy.csv'

if os.path.exists(kaggle_path):
    # Load the data
    kaggle_df = pd.read_csv(kaggle_path, low_memory=False)
    print(f"   Original shape: {kaggle_df.shape[0]:,} rows × {kaggle_df.shape[1]} columns")
    
    # ========== DATA QUALITY ASSESSMENT ==========
    print("\n    Data Quality Assessment (BEFORE cleaning):")
    
    # Missing values
    missing_pct = (kaggle_df.isnull().sum() / len(kaggle_df)) * 100
    high_missing = missing_pct[missing_pct > 50].sort_values(ascending=False)
    
    if len(high_missing) > 0:
        print(f"   Columns with >50% missing data: {len(high_missing)}")
        if len(high_missing) <= 5:
            for col, pct in high_missing.items():
                print(f"      - {col}: {pct:.1f}%")
    
    duplicates = kaggle_df.duplicated().sum()
    print(f"   Exact duplicate rows: {duplicates}")
    
    # ========== CLEANING & TRANSFORMATION ==========
    print("\n    Applying cleaning operations...")
    
    # 1. Remove exact duplicates
    original_len = len(kaggle_df)
    kaggle_df = kaggle_df.drop_duplicates()
    removed = original_len - len(kaggle_df)
    if removed > 0:
        print(f"       Removed {removed} duplicate rows")
    
    # 2. Drop columns with >50% missing values
    # These columns are too sparse to be useful
    threshold = len(kaggle_df) * 0.5
    original_cols = kaggle_df.shape[1]
    kaggle_df = kaggle_df.dropna(thresh=threshold, axis=1)
    removed_cols = original_cols - kaggle_df.shape[1]
    
    if removed_cols > 0:
        print(f"       Dropped {removed_cols} columns with >50% missing data")
    
    # 3. Fill missing numeric values with median (robust to outliers)
    numeric_cols = kaggle_df.select_dtypes(include=['float64', 'int64']).columns
    for col in numeric_cols:
        missing_count = kaggle_df[col].isna().sum()
        if missing_count > 0:
            median_val = kaggle_df[col].median()
            kaggle_df[col] = kaggle_df[col].fillna(median_val)
    
    if len(numeric_cols) > 0:
        print(f"       Filled missing numeric values with median")
    
    # 4. Fill missing categorical values with mode (most frequent value)
    categorical_cols = kaggle_df.select_dtypes(include=['object']).columns
    for col in categorical_cols:
        missing_count = kaggle_df[col].isna().sum()
        if missing_count > 0:
            mode_val = kaggle_df[col].mode()
            fill_val = mode_val[0] if not mode_val.empty else 'Unknown'
            kaggle_df[col] = kaggle_df[col].fillna(fill_val)
    
    if len(categorical_cols) > 0:
        print(f"       Filled missing categorical values with mode")
    
    # ========== POST-CLEANING QUALITY CHECK ==========
    print("\n    After Cleaning:")
    print(f"   Shape: {kaggle_df.shape[0]:,} rows × {kaggle_df.shape[1]} columns")
    print(f"   Missing values remaining: {kaggle_df.isnull().sum().sum()}")
    
    # Show summary statistics for numeric columns
    if len(numeric_cols) > 0:
        print(f"\n    Summary Statistics (first 5 numeric columns):")
        stats_cols = numeric_cols[:5] if len(numeric_cols) > 5 else numeric_cols
        print(kaggle_df[stats_cols].describe().round(2))
    
    # ========== SAVE CLEANED DATA ==========
    kaggle_df.to_csv('data/cleaned/kaggle_cleaned.csv', index=False)
    kaggle_df.to_json('data/cleaned/kaggle_cleaned.json', orient='records')
    print("\n    Cleaned data saved")
    
else:
    print(f"    File not found: {kaggle_path}")
    kaggle_df = pd.DataFrame()

# ============================================================================
# DATASET 3: GOOGLE TRENDS DATA
# ============================================================================

print("\n STEP 3: Cleaning Google Trends data...")
trends_path = 'data/raw/trends.csv'

if os.path.exists(trends_path):
    # Load the data
    trends_df = pd.read_csv(trends_path)
    print(f"   Original shape: {trends_df.shape[0]} rows × {trends_df.shape[1]} columns")
    
    # ========== DATA QUALITY ASSESSMENT ==========
    print("\n    Data Quality Assessment (BEFORE cleaning):")
    missing = trends_df.isnull().sum().sum()
    print(f"   Missing values: {missing}")
    print(f"   Duplicates: {trends_df.duplicated().sum()}")
    
    # ========== CLEANING & TRANSFORMATION ==========
    print("\n    Applying cleaning operations...")
    
    # 1. Remove duplicates
    original_len = len(trends_df)
    trends_df = trends_df.drop_duplicates()
    removed = original_len - len(trends_df)
    if removed > 0:
        print(f"       Removed {removed} duplicate rows")
    
    # 2. Standardize date format
    trends_df['date'] = pd.to_datetime(trends_df['date'])
    print(f"       Standardized date format")
    
    # 3. Fill any remaining NaN values with 0
    # For search interest, 0 means "no searches", not missing data
    trends_df = trends_df.fillna(0)
    
    # ========== POST-CLEANING QUALITY CHECK ==========
    print("\n    After Cleaning:")
    print(f"   Shape: {trends_df.shape[0]} rows × {trends_df.shape[1]} columns")
    print(f"   Date range: {trends_df['date'].min().date()} to {trends_df['date'].max().date()}")
    
    # Summary statistics for search interest
    numeric_cols = trends_df.select_dtypes(include=['float64', 'int64']).columns
    if len(numeric_cols) > 0:
        print(f"\n    Search Interest Statistics:")
        print(trends_df[numeric_cols].describe().round(1))
    
    # ========== SAVE CLEANED DATA ==========
    trends_df.to_csv('data/cleaned/trends_cleaned.csv', index=False)
    trends_df.to_json('data/cleaned/trends_cleaned.json', orient='records')
    print("\n    Cleaned data saved")
    
else:
    print(f"    File not found: {trends_path}")
    trends_df = pd.DataFrame()

# ============================================================================
# DATASET 4: YAHOO FINANCE STOCK DATA
# ============================================================================

print("\n STEP 4: Cleaning Yahoo Finance stock data...")
yfinance_path = 'data/raw/yfinance.csv'

if os.path.exists(yfinance_path):
    # Load the data
    yfinance_df = pd.read_csv(yfinance_path)
    print(f"   Original shape: {yfinance_df.shape[0]} rows × {yfinance_df.shape[1]} columns")
    
    # ========== DATA QUALITY ASSESSMENT ==========
    print("\n    Data Quality Assessment (BEFORE cleaning):")
    missing = yfinance_df.isnull().sum()
    for col, count in missing[missing > 0].items():
        print(f"      - {col}: {count}")
    print(f"   Duplicates: {yfinance_df.duplicated().sum()}")
    
    # ========== CLEANING & TRANSFORMATION ==========
    print("\n    Applying cleaning operations...")
    
    # 1. Remove duplicates
    original_len = len(yfinance_df)
    yfinance_df = yfinance_df.drop_duplicates()
    removed = original_len - len(yfinance_df)
    if removed > 0:
        print(f"       Removed {removed} duplicate rows")
    
    # 2. Standardize date format
    yfinance_df['Date'] = pd.to_datetime(yfinance_df['Date'])
    print(f"       Standardized date format")
    
    # 3. Handle missing values in numeric columns
    # For time-series stock data, forward-fill then backward-fill
    # This is appropriate because stock prices carry forward from last known value
    numeric_cols = yfinance_df.select_dtypes(include=['float64', 'int64']).columns
    
    if yfinance_df[numeric_cols].isna().any().any():
        # Use ffill() and bfill() instead of deprecated fillna(method='ffill')
        yfinance_df[numeric_cols] = yfinance_df[numeric_cols].ffill().bfill()
        
        # If still missing (shouldn't happen), fill with 0
        yfinance_df[numeric_cols] = yfinance_df[numeric_cols].fillna(0)
        print(f"      ✓ Filled missing values using forward/backward fill")
    
    # ========== POST-CLEANING QUALITY CHECK ==========
    print("\n    After Cleaning:")
    print(f"   Shape: {yfinance_df.shape[0]} rows × {yfinance_df.shape[1]} columns")
    print(f"   Missing values remaining: {yfinance_df.isnull().sum().sum()}")
    print(f"   Date range: {yfinance_df['Date'].min().date()} to {yfinance_df['Date'].max().date()}")
    
    # Summary statistics
    print(f"\n    Stock Price Statistics:")
    print(yfinance_df[numeric_cols].describe().round(2))
    
    # ========== SAVE CLEANED DATA ==========
    yfinance_df.to_csv('data/cleaned/yfinance_cleaned.csv', index=False)
    yfinance_df.to_json('data/cleaned/yfinance_cleaned.json', orient='records')
    print("\n    Cleaned data saved")
    
else:
    print(f"    File not found: {yfinance_path}")
    yfinance_df = pd.DataFrame()

# ============================================================================
# PART 2: VISUALIZATIONS
# ============================================================================

print("\n" + "=" * 70)
print(" CREATING VISUALIZATIONS")
print("=" * 70)

# ----------------------
# VIZ 1: Temporal Analysis (Google Trends)
# ----------------------
if not trends_df.empty:
    print("\n Visualization 1: Temporal trends (Google Trends)...")
    
    try:
        plt.figure(figsize=(14, 7))
        
        # Plot first 3-4 keywords to avoid clutter
        keywords_to_plot = [col for col in trends_df.columns if col != 'date'][:4]
        
        for col in keywords_to_plot:
            plt.plot(trends_df['date'], trends_df[col], label=col, linewidth=2.5, marker='o', markersize=3)
        
        plt.title('Google Search Interest Over Time: Climate Technology Terms', 
                  fontsize=16, fontweight='bold', pad=20)
        plt.xlabel('Date', fontsize=12)
        plt.ylabel('Search Interest Index (0-100)', fontsize=12)
        plt.legend(loc='best', fontsize=11, framealpha=0.9)
        plt.grid(True, alpha=0.3, linestyle='--')
        plt.tight_layout()
        
        # Save with high resolution
        plt.savefig('visualizations/temporal_trends.png', dpi=300, bbox_inches='tight')
        print("    Saved: visualizations/temporal_trends.png")
        plt.close()
        
    except Exception as e:
        print(f"    Error creating temporal visualization: {e}")

# ----------------------
# VIZ 2: Categorical Analysis (NewsData - Top Sources)
# ----------------------
if not news_df.empty and 'source' in news_df.columns:
    print("\n Visualization 2: Top news sources (bar chart)...")
    
    try:
        # Get top 10 sources
        top_sources = news_df['source'].value_counts().head(10)
        
        plt.figure(figsize=(12, 7))
        
        # Create horizontal bar chart for better readability
        colors = plt.cm.viridis(range(len(top_sources)))
        bars = plt.barh(range(len(top_sources)), top_sources.values, color=colors)
        
        plt.yticks(range(len(top_sources)), top_sources.index, fontsize=11)
        plt.xlabel('Number of Articles', fontsize=12)
        plt.title('Top 10 News Sources Covering Climate Technology', 
                  fontsize=16, fontweight='bold', pad=20)
        
        # Add value labels on bars
        for i, (idx, val) in enumerate(top_sources.items()):
            plt.text(val + 0.1, i, str(val), va='center', fontsize=10)
        
        plt.tight_layout()
        plt.savefig('visualizations/top_sources.png', dpi=300, bbox_inches='tight')
        print("    Saved: visualizations/top_sources.png")
        plt.close()
        
    except Exception as e:
        print(f"    Error creating categorical visualization: {e}")

# ----------------------
# VIZ 3: Correlation/Relationship (Kaggle Dataset)
# ----------------------
if not kaggle_df.empty:
    print("\n Visualization 3: Correlation analysis (scatter plot)...")
    
    try:
        numeric_cols = kaggle_df.select_dtypes(include=['float64', 'int64']).columns
        
        if len(numeric_cols) >= 2:
            # Try to find a year column for x-axis
            year_col = None
            for col in numeric_cols:
                if 'year' in col.lower():
                    year_col = col
                    break
            
            if year_col and len(numeric_cols) > 1:
                # Use year vs first other numeric column
                other_cols = [c for c in numeric_cols if c != year_col]
                y_col = other_cols[0]
                
                plt.figure(figsize=(12, 7))
                plt.scatter(kaggle_df[year_col], kaggle_df[y_col], 
                           alpha=0.6, s=50, c='steelblue', edgecolors='black', linewidth=0.5)
                
                plt.title(f'Renewable Energy Growth: {y_col} vs {year_col}', 
                         fontsize=16, fontweight='bold', pad=20)
                plt.xlabel(year_col, fontsize=12)
                plt.ylabel(y_col, fontsize=12)
                plt.grid(True, alpha=0.3, linestyle='--')
                
            else:
                # Fallback: plot first two numeric columns
                plt.figure(figsize=(12, 7))
                plt.scatter(kaggle_df[numeric_cols[0]], kaggle_df[numeric_cols[1]], 
                           alpha=0.6, s=50, c='steelblue', edgecolors='black', linewidth=0.5)
                
                plt.title(f'{numeric_cols[1]} vs {numeric_cols[0]}', 
                         fontsize=16, fontweight='bold', pad=20)
                plt.xlabel(numeric_cols[0], fontsize=12)
                plt.ylabel(numeric_cols[1], fontsize=12)
                plt.grid(True, alpha=0.3, linestyle='--')
            
            plt.tight_layout()
            plt.savefig('visualizations/kaggle_correlation.png', dpi=300, bbox_inches='tight')
            print("    Saved: visualizations/kaggle_correlation.png")
            plt.close()
            
        else:
            print("     Not enough numeric columns for correlation plot")
            
    except Exception as e:
        print(f"    Error creating correlation visualization: {e}")

# ----------------------
# VIZ 4: Stock Price Trends (Yahoo Finance)
# ----------------------
if not yfinance_df.empty:
    print("\n Visualization 4: Stock price trends (line chart)...")
    
    try:
        plt.figure(figsize=(14, 7))
        
        # Plot each ticker separately
        tickers = yfinance_df['Ticker'].unique()
        colors = plt.cm.Set2(range(len(tickers)))
        
        for i, ticker in enumerate(tickers):
            ticker_data = yfinance_df[yfinance_df['Ticker'] == ticker]
            plt.plot(ticker_data['Date'], ticker_data['Close'], 
                    label=ticker, linewidth=2.5, color=colors[i], marker='o', markersize=3)
        
        plt.title('Stock Price Trends: Electric Vehicle Companies', 
                  fontsize=16, fontweight='bold', pad=20)
        plt.xlabel('Date', fontsize=12)
        plt.ylabel('Close Price (USD)', fontsize=12)
        plt.legend(loc='best', fontsize=11, framealpha=0.9)
        plt.grid(True, alpha=0.3, linestyle='--')
        
        # Format y-axis as currency
        ax = plt.gca()
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:.0f}'))
        
        plt.tight_layout()
        plt.savefig('visualizations/yfinance_trends.png', dpi=300, bbox_inches='tight')
        print("    Saved: visualizations/yfinance_trends.png")
        plt.close()
        
    except Exception as e:
        print(f"    Error creating stock visualization: {e}")

# ============================================================================
# SUMMARY
# ============================================================================

print("\n" + "=" * 70)
print(" PART 2 COMPLETE!")
print("=" * 70)
print(" Cleaned data saved in: data/cleaned/")
print("  Visualizations saved in: visualizations/")
print("\n Summary:")
print(f"   - NewsData.io: {len(news_df) if not news_df.empty else 0} articles cleaned")
print(f"   - Kaggle: {len(kaggle_df) if not kaggle_df.empty else 0} rows cleaned")
print(f"   - Google Trends: {len(trends_df) if not trends_df.empty else 0} weeks cleaned")
print(f"   - Yahoo Finance: {len(yfinance_df) if not yfinance_df.empty else 0} trading days cleaned")
print("\n Next step: Review visualizations and answers in ASSIGNMENT_ANSWERS.md")
print("=" * 70)