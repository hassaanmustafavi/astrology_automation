# config.py

# Configuration for Google Sheet and other settings
CONFIG = {
    "google_sheet_id": "1BmdzQUqbJYzsIo4dx2d25TPTklGKTXw6hYpMLCCCRYs",  # Google Sheet ID
    "sheet_range": "Sheet1!A1:K1000",  # Range to fetch data from
    "columns": {
        "full_name": "Full Name",
        "country_code": "Country Code",
        "whatsapp_number": "Whatsapp Number",
        "email": "Email Address",
        "gender": "Gender",
        "dob": "Date of Birth",
        "time_of_birth": "Time of Birth",
        "place_of_birth": "Place of Birth",
        "birth_district": "Birth District",
        "birth_state": "Birth State",
        "birth_country": "Birth Country",
        "preferred_language": "Preferred Language",
        "chart_style":"Chart Style"
    }
}

# Global config to control which language workflow to run
LANGUAGES = {
    "ENGLISH": True,   # Set to True to process English workflow
    "HINDI": True,    # Set to True to process Hindi workflow
    "TAMIL": True,    # Set to True to process Tamil workflow
    "TELUGU": True,   # Set to True to process Telugu workflow
    "KANNADA": True,  # Set to True to process Kannada workflow
}
