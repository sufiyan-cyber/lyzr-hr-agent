import os
import json
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

# The exact 20 columns the judges asked for
HEADERS = [
    "Post ID", "Role", "Company Name", "Location", "Primary Skills", "Secondary Skills",
    "Must To Have", "Years of Experience", "Looking For College Students", "Intern",
    "Salary Package", "Email", "Phone", "Hiring Intent", "Author Name", "Author LinkedIn URL",
    "Post URL", "Date Posted", "Date Processed", "Keyword Matched"
]


def push_to_google_sheets(spreadsheet_id):
    print("🚀 Connecting to Google Sheets...")

    # 1. Authenticate using the credentials file we downloaded in Phase 1
    SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
    creds = Credentials.from_service_account_file('credentials.json', scopes=SCOPES)
    service = build('sheets', 'v4', credentials=creds)

    # 2. Load our structured data
    try:
        with open("structured_jobs.json", "r", encoding="utf-8") as f:
            jobs = json.load(f)
    except FileNotFoundError:
        print("❌ Error: structured_jobs.json not found.")
        return

    if not jobs:
        print("⚠️ No jobs to push. Did you run agent.py?")
        return

    # 3. Format the data into rows and columns
    values = []

    # Add the headers as the first row (If you already typed them in your sheet, comment this out)
    values.append(HEADERS)

    for job in jobs:
        row = []
        for header in HEADERS:
            # Grab the AI's extracted value, default to "Not Provided" if missing
            row.append(str(job.get(header, "Not Provided")))
        values.append(row)

    body = {
        'values': values
    }

    # 4. Push the data! (Appending to 'Sheet1')
    range_name = 'Sheet1!A1'

    try:
        result = service.spreadsheets().values().append(
            spreadsheetId=spreadsheet_id, range=range_name,
            valueInputOption='USER_ENTERED', body=body).execute()

        print(f"✅ SUCCESS: {result.get('updates').get('updatedCells')} cells updated in Google Sheets!")
    except Exception as e:
        print(f"❌ Error pushing to sheets: {e}")


if __name__ == "__main__":
    # Your ID from the screenshot (No trailing slashes!)
    SHEET_ID = "1e5zOg5AQ2QzvlHq_1hqZmsoih8RHXg8_7Q34JOJQTck"

    # Run the push
    push_to_google_sheets(SHEET_ID)