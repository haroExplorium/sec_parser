from sec_downloader import Downloader
from edgar import *

dl = Downloader("MyCompanyName", "email@example.com")
all_tickers = list(dl._ticker_to_cik_mapping.keys())
# Tell the SEC who you are
#set_identity("Michael Mccallum mike.mccalum@indigo.com")

#print(all_tickers)

def get_latest_10k_obj(ticker):
    c = Company(ticker)
    filing = c.latest("10-K")source venv/bin/activate
    tenk = filing.obj()
    return tenk


import os
import re

def save_tenk_data(tenk_obj, output_dir, ticker):
    """
    Save the content of tenk object's attributes to separate files.

    Args:
        tenk_obj: The tenk object containing business, risk_factors, and management_discussion attributes
        output_dir: Directory path where files should be saved
    """
    errors = []
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)

    # Get company name and sanitize it for filename use
    company = tenk_obj.company
    # Remove special characters and spaces, convert to lowercase
    safe_company = re.sub(r'[^\w\s-]', '', company)
    safe_company = re.sub(r'[\s]+', '_', safe_company).lower()

    # Attributes to process
    attributes = ['business', 'risk_factors', 'management_discussion']

    # Process each attribute
    for attr in attributes:
        # Get attribute content
        content = getattr(tenk_obj, attr)
        if content:
            # Create filename: company_attributename.txt
            filename = f"{ticker}_{attr}.txt"
            file_path = os.path.join(output_dir, filename)

            # Write content to file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
        else:
            errors.append(attr + " in " + company + " is empty")

    return errors


import os

# Define paths for checkpoints and errors
processed_tickers_file = "/home/haroohar/processed_tickers.txt"
error_log_file = "/home/haroohar/errors.log"

# Load processed tickers from file if it exists
if os.path.exists(processed_tickers_file):
    with open(processed_tickers_file, "r") as f:
        processed_tickers = set(f.read().splitlines())
        print(len(processed_tickers))
else:
    processed_tickers = set()

errors = []

for ticker in all_tickers:
    if ticker in processed_tickers:
        continue  # Skip already processed tickers

    print(ticker)

    try:
        tenk = get_latest_10k_obj(ticker)
        if tenk:
            error = save_tenk_data(tenk, "/home/haroohar/results/", ticker)
            if error:
                errors.append(error)
                with open(error_log_file, "a") as f:
                    f.write(f"Error for ticker {ticker}: {error}\n")
            print(tenk)
        else:
            error_msg = f"10K is none for ticker {ticker}"
            errors.append(error_msg)
            with open(error_log_file, "a") as f:
                f.write(error_msg + "\n")
    except Exception as e:
        error_msg = f"Exception for ticker {ticker}: {str(e)}"
        errors.append(error_msg)
        with open(error_log_file, "a") as f:
            f.write(error_msg + "\n")

    # Mark ticker as processed
    processed_tickers.add(ticker)
    with open(processed_tickers_file, "a") as f:
        f.write(ticker + "\n")



from flask import Flask
app = Flask(__name__)

@app.route('/')
def hello():
    return 'Hello, World!'

if __name__ == '__main__':
    app.run()