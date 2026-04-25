import os
import requests
from bs4 import BeautifulSoup
from supabase import create_client

# Initialize Supabase Client
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

def get_cal_prices():
    """
    Scrapes CAL website for Unit Trust prices.
    Returns a dictionary of fund names and their prices.
    """
    prices = {}
    try:
        url = "https://cal.lk/unit-trust/current-prices/"
        response = requests.get(url, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Finding the price table (Note: This logic depends on CAL's website structure)
        table = soup.find('table')
        if table:
            rows = table.find_all('tr')
            for row in rows[1:]:  # Skipping header row
                cols = row.find_all('td')
                if len(cols) >= 2:
                    name = cols[0].text.strip()
                    price = float(cols[1].text.strip().replace(',', ''))
                    prices[name] = price
    except Exception as e:
        print(f"Error fetching CAL prices: {e}")
    return prices

def update_portfolio():
    """
    Updates the assets and price_history tables in Supabase.
    """
    # 1. Update CAL Prices
    cal_data = get_cal_prices()
    for fund_name, price in cal_data.items():
        # Update current price in 'assets' table
        supabase.table("assets").update({"current_market_price": price, "last_updated_at": "now()"}).eq("asset_name", fund_name).execute()
        # Insert into 'price_history' for tracking
        supabase.table("price_history").insert({"asset_name": fund_name, "price": price}).execute()

    # 2. Update Stock Prices (Example for ACL and COCR)
    # Note: For CSE stocks, we usually use a financial API or a specific scraper.
    stocks = {
        "ACL": 0.0, # Placeholder: Replace with scraping logic or API call
        "COCR": 0.0
    }
    
    for symbol, price in stocks.items():
        if price > 0:
            supabase.table("assets").update({"current_market_price": price, "last_updated_at": "now()"}).eq("asset_name", symbol).execute()
            supabase.table("price_history").insert({"asset_name": symbol, "price": price}).execute()

if __name__ == "__main__":
    print("Starting Portfolio Update...")
    update_portfolio()
    print("Update Completed Successfully.")
