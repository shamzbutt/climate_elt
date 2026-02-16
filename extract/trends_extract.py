"""
Google Trends Extraction Module
Extracts search interest time-series data for climate technology keywords.
Handles rate limiting with appropriate delays between requests.
"""

import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

from pytrends.request import TrendReq
import pandas as pd
import time

def extract_google_trends():
    """
    Extract Google Trends data for climate technology related keywords.
    
    Returns:
        pd.DataFrame: DataFrame with dates and search interest values (0-100 scale)
    """
    
    print("  Initializing Google Trends connection...")
    
    # Initialize pytrends client
    pytrends = TrendReq(hl='en-US', tz=360)
    
    # Define climate technology keywords to track
    keywords = [
        'solar panel',
        'wind turbine', 
        'electric vehicle',
        'carbon credit',
        'renewable energy'
    ]
    
    print(f"  Tracking {len(keywords)} keywords: {', '.join(keywords)}")
    
    all_data = []
    
    # Process keywords in batches of 5 (Google Trends API limit)
    for i in range(0, len(keywords), 5):
        batch = keywords[i:i+5]
        
        try:
            print(f"\n  Processing batch: {batch}")
            
            # Build payload for this batch
            pytrends.build_payload(
                kw_list=batch,
                timeframe='today 12-m',  # Past 12 months
                geo='',  # Worldwide
                cat=0,   # All categories
                gprop=''  # Web search
            )
            
            # Get interest over time
            df = pytrends.interest_over_time()
            
            if not df.empty:
                # Remove 'isPartial' column if present (indicates incomplete data for current week)
                if 'isPartial' in df.columns:
                    df = df.drop(columns=['isPartial'])
                
                # Reset index to make date a column
                df.reset_index(inplace=True)
                
                all_data.append(df)
                print(f"  Retrieved data for {batch} ({len(df)} weeks)")
            else:
                print(f"   No data returned for {batch}")
            
            # Add delay to avoid rate limiting
            # Google Trends doesn't specify limits, but 3 seconds is conservative
            if i + 5 < len(keywords):  # Don't sleep after last batch
                print("  Waiting 3 seconds to avoid rate limits...")
                time.sleep(3)
                
        except Exception as e:
            print(f"  Error processing {batch}: {e}")
            print("   This might be a rate limit. Try again in a few minutes.")
    
    # Combine all batches into single DataFrame
    if all_data:
        # Merge on date column
        final_df = all_data[0]
        for df in all_data[1:]:
            # Merge on date, keeping all columns
            final_df = pd.merge(final_df, df, on='date', how='outer')
        
        # Remove any duplicate columns (shouldn't happen, but just in case)
        final_df = final_df.loc[:, ~final_df.columns.duplicated()]
        
        print(f"\n Total: {len(final_df)} weeks of data extracted")
        print(f"   Date range: {final_df['date'].min()} to {final_df['date'].max()}")
        print(f"   Keywords tracked: {[col for col in final_df.columns if col != 'date']}")
        
        return final_df
    else:
        print("\n  No data extracted. Check your internet connection or try again later.")
        return pd.DataFrame()

if __name__ == '__main__':
    # Test the extraction
    print("Testing Google Trends extraction...\n")
    df = extract_google_trends()
    
    if not df.empty:
        # Save test output
        df.to_csv('../data/raw/trends_test.csv', index=False)
        df.to_json('../data/raw/trends_test.json', orient='records')
        print("\n  Test data saved!")
        
        # Show sample statistics
        print("\n  Sample Statistics:")
        print(df.describe())