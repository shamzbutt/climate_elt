"""
NewsData.io API Extraction Module
Extracts climate technology news articles using NewsData.io API
Handles pagination and rate limiting appropriately.
"""

import requests
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()

def extract_newsdata(query='renewable energy', max_pages=3):
    """
    Extract news articles from NewsData.io API.
    
    Args:
        query (str): Search query for news articles
        max_pages (int): Maximum number of pages to retrieve (each page = 10 credits)
    
    Returns:
        pd.DataFrame: DataFrame containing extracted news articles
    """
    
    api_key = os.getenv('NEWSDATA_API_KEY')
    
    if not api_key:
        print("   ERROR: NEWSDATA_API_KEY not found in .env file")
        print("   Please add your API key to the .env file")
        return pd.DataFrame()
    
    base_url = 'https://newsdata.io/api/1/latest'
    all_articles = []
    current_page = None  # First page doesn't need a page token
    page_count = 0
    
    while page_count < max_pages:
        # Prepare request parameters
        params = {
            'apikey': api_key,
            'q': query,
            'language': 'en',
            'size': 10,  # Free plan allows max 10 results per request
        }
        
        # Add page token if we're fetching subsequent pages
        if current_page:
            params['page'] = current_page
        
        print(f"  Fetching page {page_count + 1}...")
        
        try:
            response = requests.get(base_url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('status') == 'success':
                    articles = data.get('results', [])
                    
                    # Extract relevant fields from each article
                    for article in articles:
                        all_articles.append({
                            'title': article.get('title'),
                            'description': article.get('description'),
                            'content': article.get('content'),
                            'source': article.get('source_id'),
                            'creator': ', '.join(article.get('creator', [])) if article.get('creator') else None,
                            'pubDate': article.get('pubDate'),
                            'country': ', '.join(article.get('country', [])) if article.get('country') else None,
                            'category': ', '.join(article.get('category', [])) if article.get('category') else None,
                            'link': article.get('link'),
                            'query_term': query
                        })
                    
                    print(f"  Retrieved {len(articles)} articles")
                    
                    # Get token for next page
                    current_page = data.get('nextPage')
                    page_count += 1
                    
                    # If no next page token, we've reached the end
                    if not current_page:
                        print("📭 No more pages available")
                        break
                else:
                    error_msg = data.get('results', {}).get('message', 'Unknown error')
                    print(f"  API error: {error_msg}")
                    break
            else:
                print(f"  HTTP Error {response.status_code}: {response.text[:200]}")
                break
                
        except requests.exceptions.Timeout:
            print(f"  Request timeout on page {page_count + 1}")
            break
        except requests.exceptions.RequestException as e:
            print(f"  Network error: {e}")
            break
    
    # Convert to DataFrame
    df = pd.DataFrame(all_articles)
    print(f"\n Total: {len(df)} articles extracted across {page_count} pages")
    
    return df

if __name__ == '__main__':
    # Test the extraction with limited pages
    print("Testing NewsData.io extraction...")
    df = extract_newsdata('renewable energy OR climate technology', max_pages=2)
    
    if not df.empty:
        # Save test output
        df.to_csv('../data/raw/newsdata_test.csv', index=False)
        df.to_json('../data/raw/newsdata_test.json', orient='records')
        print("\n  Test data saved!")
        print(f"   Columns: {list(df.columns)}")
        print(f"   Sample title: {df['title'].iloc[0]}")