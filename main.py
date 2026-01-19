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
        print("Processing English Data...")
        english_data = df[df["Preferred Language"] == "English"]
        process_english_data(english_data)  # Pass the English data to the English processing workflow
    
    if LANGUAGES["TAMIL"]:
        print("Processing Tamil Data...")
        tamil_data = df[df["Preferred Language"] == "Tamil"]
        process_tamil_data(tamil_data)  # Pass the Tamil data to the Tamil processing workflow
    
    if LANGUAGES["HINDI"]:
        print("Processing Hindi Data...")
        hindi_data = df[df["Preferred Language"] == "Hindi"]
        process_hindi_data(hindi_data)  # Pass the Hindi data to the Hindi processing workflow
    
    if LANGUAGES["TELUGU"]:
        print("Processing Telugu Data...")
        telugu_data = df[df["Preferred Language"] == "Telugu"]
        process_telugu_data(telugu_data)  # Pass the Telugu data to the Telugu processing workflow
    
    if LANGUAGES["KANNADA"]:
        print("Processing Kannada Data...")
        kannada_data = df[df["Preferred Language"] == "Kannada"]
        process_kannada_data(kannada_data)  # Pass the Kannada data to the Kannada processing workflow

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
