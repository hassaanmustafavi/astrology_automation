import pandas as pd
import requests
import io
from config import CONFIG

# Fetch data from the Google Sheet as CSV
def fetch_data_from_google_sheet():
    sheet_id = CONFIG["google_sheet_id"]
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv"

    response = requests.get(url, timeout=30)

    if response.status_code == 200:
        # Force correct decoding (Google Sheets CSV is UTF-8, often with BOM)
        csv_text = response.content.decode("utf-8-sig", errors="strict")

        df = pd.read_csv(io.StringIO(csv_text))
        return df

    print(f"Failed to fetch data. Status code: {response.status_code}")
    return None
