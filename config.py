"""
Configuration File for Climate Technology ELT Pipeline
Centralizes configuration settings and constants.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ==========================================
# API CREDENTIALS
# ==========================================

# NewsData.io API key (stored in .env file)
NEWSDATA_API_KEY = os.getenv('NEWSDATA_API_KEY')

# ==========================================
# GOOGLE TRENDS KEYWORDS
# ==========================================

# Climate technology related search terms to track
TRENDS_KEYWORDS = [
    'solar panel',
    'wind turbine',
    'carbon credit',
    'electric vehicle',
    'renewable energy'
]

# ==========================================
# DATA SOURCE CONFIGURATIONS
# ==========================================

# Kaggle dataset identifier
# Update this if using a different renewable energy dataset
KAGGLE_DATASET = 'anshtanwar/renewable-power-generation'

# NewsData.io search parameters
NEWS_QUERY = 'renewable energy OR climate technology'
NEWS_MAX_PAGES = 2  # Each page costs 10 API credits

# Google Trends parameters
TRENDS_TIMEFRAME = 'today 12-m'  # Past 12 months
TRENDS_GEO = ''  # Worldwide (use country code for specific region, e.g., 'US')

# Yahoo Finance stock tickers for EV companies
STOCK_TICKERS = ['TSLA', 'NIO', 'F']  # Tesla, NIO, Ford
STOCK_PERIOD = '3mo'  # 3 months of historical data

# ==========================================
# FILE PATHS
# ==========================================

# Data directories
RAW_DATA_DIR = 'data/raw'
PROCESSED_DATA_DIR = 'data/processed'
CLEANED_DATA_DIR = 'data/cleaned'
VIZ_DIR = 'visualizations'

# ==========================================
# DATA CLEANING PARAMETERS
# ==========================================

# Threshold for dropping columns with too many missing values
MISSING_THRESHOLD = 0.5  # Drop columns with >50% missing

# ==========================================
# VISUALIZATION SETTINGS
# ==========================================

VIZ_DPI = 300  # High resolution for professional quality
VIZ_STYLE = 'whitegrid'  # Seaborn style