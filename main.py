import pandas as pd
from data_loader import fetch_data_from_google_sheet
from lang_scripts.english import process_english_data
from lang_scripts.tamil import process_tamil_data
from lang_scripts.hindi import process_hindi_data
from lang_scripts.telugu import process_telugu_data
from lang_scripts.kannada import process_kannada_data
from config import LANGUAGES

# Function to process the data based on preferred language
def process_data(df):
    if LANGUAGES["ENGLISH"]:
        english_data = df[df["Preferred Language"] == "English"]
        if not english_data.empty:
            print("Processing English Data...")
            process_english_data(english_data)

    if LANGUAGES["TAMIL"]:
        tamil_data = df[df["Preferred Language"] == "Tamil"]
        if not tamil_data.empty:
            print("Processing Tamil Data...")
            process_tamil_data(tamil_data)

    if LANGUAGES["HINDI"]:
        hindi_data = df[df["Preferred Language"] == "Hindi"]
        if not hindi_data.empty:
            print("Processing Hindi Data...")
            process_hindi_data(hindi_data)

    if LANGUAGES["TELUGU"]:
        telugu_data = df[df["Preferred Language"] == "Telugu"]
        if not telugu_data.empty:
            print("Processing Telugu Data...")
            process_telugu_data(telugu_data)

    if LANGUAGES["KANNADA"]:
        kannada_data = df[df["Preferred Language"] == "Kannada"]
        if not kannada_data.empty:
            print("Processing Kannada Data...")
            process_kannada_data(kannada_data)


# Main function to execute the script
def main():
    # Fetch the data from the Google Sheet
    df = fetch_data_from_google_sheet()

    if df is not None:
        # Print the first few rows of data for verification
        print("Fetched Data from Google Sheet:")
        print(df.head())  # Display first few rows of the DataFrame

        # Process the data based on language preference
        process_data(df)

# Run the script
if __name__ == "__main__":
    main()
