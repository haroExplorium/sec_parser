#from sec_downloader import set_identity

from edgar import *

# Tell the SEC who you are
set_identity("Michael Mccallum mike.mccalum@indigo.com")
from edgar.xbrl.xbrldata import Statement


from flask import Flask
from flask import request
import os
import re
from openai import OpenAI


def get_latest_10k_obj(ticker):
    c = Company(ticker)
    filing = c.latest("10-K")
    tenk = filing.obj()
    return tenk

def retrive_tenk_section_data(ticker, attributes):
    tenk_obj=get_latest_10k_obj(ticker)
    if tenk_obj:
        # Process each attribute
        for attr in attributes:
            # Get attribute content
            content = getattr(tenk_obj, attr)
            if content:
               return content
    return "error"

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
#get_latest_10k_obj("JPM")

def summerize (prompt):
    # Retrieve the API key from the environment variable
    print("summerize")
    # Example of using the API

    client = OpenAI(
        api_key=os.environ.get("API_KEY"),  # This is the default and can be omitted
    )

    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": "Summerize:    " + prompt,
            }
        ],
        model="gpt-4o",
    )
    return chat_completion.choices[0].message.content


app = Flask(__name__)

@app.route('/')
def hello():
    return "hello"


@app.route('/<ticker>/<section>')
def show_section(ticker, section):
    print(ticker)
    print(section)
    section = retrive_tenk_section_data(ticker, [section])
    if isinstance(section, Statement):
        return section.data.to_dict()
    else:
        summery = request.args.get('summery', '')
        print("this is summery: " + summery)
        if summery and summery == "True":
            return summerize(section)
        else:
            return section

@app.route('/business')
def business():
    query = request.args.get('ticker', '')
    if query: 
        return summerize(retrive_tenk_section_data(query, ["business"]))
    return "no ticker"
    # return 'Hello, World!'

if __name__ == '__main__':
    #print(summerize("keep it short"))
    app.run()
    #print(retrive_tenk_section_data("AAPL", ["business"]))