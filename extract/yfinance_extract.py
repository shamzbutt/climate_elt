"""
Yahoo Finance Extraction Module
Extracts stock price data for electric vehicle (EV) companies.
Useful for analyzing financial market response to climate tech.
"""

import yfinance as yf
import pandas as pd

def extract_yfinance(tickers=['TSLA', 'NIO', 'F'], period='6mo'):
    """
    Extract stock price data from Yahoo Finance.
    
    Args:
        tickers (list): List of stock ticker symbols
            Examples: TSLA (Tesla), NIO (Chinese EV), F (Ford)
        period (str): Time period to fetch
            Options: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
    
    Returns:
        pd.DataFrame: Combined stock data for all tickers
    """
    
    print(f"   Fetching stock data for: {', '.join(tickers)}")
    print(f"   Period: {period}")
    
    all_data = {}
    
    for ticker in tickers:
        try:
            print(f"\n Processing {ticker}...")
            
            # Create ticker object
            stock = yf.Ticker(ticker)
            
            # Get historical data
            hist = stock.history(period=period)
            
            if hist.empty:
                print(f"  No data available for {ticker}")
                continue
            
            # Add ticker column to identify which stock each row belongs to
            hist['Ticker'] = ticker
            
            # Reset index to make Date a column instead of index
            hist.reset_index(inplace=True)
            
            all_data[ticker] = hist
            print(f"  {ticker}: {len(hist)} trading days retrieved")
            
            # Show date range
            print(f"   Date range: {hist['Date'].min().date()} to {hist['Date'].max().date()}")
            print(f"   Price range: ${hist['Close'].min():.2f} - ${hist['Close'].max():.2f}")
            
        except Exception as e:
            print(f"   Error fetching {ticker}: {e}")
            print(f"   Check if {ticker} is a valid ticker symbol")
    
    # Combine all stock data into single DataFrame
    if all_data:
        combined_df = pd.concat(all_data.values(), ignore_index=True)
        
        print(f"\n  Total: {len(combined_df)} rows across {len(all_data)} stocks")
        print(f"   Columns: {list(combined_df.columns)}")
        
        return combined_df
    else:
        print("\n  No stock data retrieved")
        return pd.DataFrame()

if __name__ == '__main__':
    # Test the extraction
    print("Testing Yahoo Finance extraction...\n")
    
    # Test with EV-related stocks
    ev_stocks = ['TSLA', 'NIO', 'F']
    df = extract_yfinance(ev_stocks, period='3mo')
    
    if not df.empty:
        # Save test output
        df.to_csv('../data/raw/yfinance_test.csv', index=False)
        df.to_json('../data/raw/yfinance_test.json', orient='records')
        print("\n  Test data saved!")
        
        # Show sample data
        print("\n  Sample Data (first 3 rows):")
        print(df.head(3))
        
        # Show summary statistics by ticker
        print("\n  Summary by Ticker:")
        for ticker in ev_stocks:
            ticker_data = df[df['Ticker'] == ticker]
            if not ticker_data.empty:
                avg_close = ticker_data['Close'].mean()
                avg_volume = ticker_data['Volume'].mean()
                print(f"   {ticker}: Avg Close=${avg_close:.2f}, Avg Volume={avg_volume:,.0f}")