import os
import sys
import logging
from pathlib import Path
from datetime import datetime, timedelta
import pandas as pd
from data_loader import fetch_data_from_google_sheet
from lang_scripts.english import process_english_data
from lang_scripts.tamil import process_tamil_data
from lang_scripts.hindi import process_hindi_data
from lang_scripts.telugu import process_telugu_data
from lang_scripts.kannada import process_kannada_data
from config import LANGUAGES

def setup_logging(retention_days: int = 10) -> Path:
    base_dir = Path(__file__).resolve().parent
    logs_dir = base_dir / "logs"
    logs_dir.mkdir(exist_ok=True)

    log_file = logs_dir / f"run_{datetime.now().strftime('%Y-%m-%d_%H%M%S')}.log"

    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    fh = logging.FileHandler(log_file, encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    sh = logging.StreamHandler(sys.__stdout__)
    sh.setFormatter(fmt)
    logger.addHandler(sh)

    class PrintToLogger:
        def write(self, message):
            message = message.strip()
            if message:
                logging.info(message)
        def flush(self):
            pass

    sys.stdout = PrintToLogger()
    sys.stderr = PrintToLogger()

    cutoff = datetime.now() - timedelta(days=retention_days)
    for f in logs_dir.glob("run_*.log"):
        try:
            if datetime.fromtimestamp(f.stat().st_mtime) < cutoff:
                f.unlink()
        except Exception:
            pass

    logging.info(f"Logging started: {log_file}")
    return log_file

# Start logging immediately (captures all prints)
setup_logging(retention_days=10)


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


def main():
    df = fetch_data_from_google_sheet()

    if df is not None:
        print("Fetched Data from Google Sheet:")
        print(df.head())
        process_data(df)
    else:
        print("No data returned from Google Sheet (df is None).")


if __name__ == "__main__":
    main()
