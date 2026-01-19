import pandas as pd
import requests
import io  # Import StringIO from the io module
from config import CONFIG

# Fetch data from the Google Sheet as CSV
def fetch_data_from_google_sheet():
    # Load configuration values from config.py
    sheet_id = CONFIG["google_sheet_id"]
    
    # Construct the CSV download URL
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv"
    
    # Send a GET request to the CSV download URL
    response = requests.get(url)
    
    if response.status_code == 200:
        # Convert the response content to a pandas DataFrame using io.StringIO
        df = pd.read_csv(io.StringIO(response.text))
        return df
    else:
        print(f"Failed to fetch data. Status code: {response.status_code}")
        return None
