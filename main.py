import os
import time
from scraper import get_linkedin_jobs
from dotenv import load_dotenv
from agent import process_pipeline
from push_to_sheets import push_to_google_sheets
load_dotenv()

# --- YOUR CONFIGURATION ---
SEARCH_KEYWORD = "Data Scientist"
NUM_JOBS = 5
SHEET_ID = os.getenv("SHEET_ID")
# --------------------------

def run_autonomous_agent():
    print("🚀 INITIALIZING AUTONOMOUS HR AGENT WORKFLOW 🚀\n")
    print(f"Target: {NUM_JOBS} leads for '{SEARCH_KEYWORD}'")
    time.sleep(1)

    # STEP 1: The Hands (Selenium)
    print("\n==================================================")
    print(" 🛠️ STEP 1: SCRAPING RAW DATA")
    print("==================================================")
    get_linkedin_jobs(SEARCH_KEYWORD, num_jobs=NUM_JOBS)

    # STEP 2: The Brain & Memory (Lyzr + Qdrant)
    print("\n==================================================")
    print(" 🧠 STEP 2: LYZR REASONING & QDRANT MEMORY")
    print("==================================================")
    process_pipeline()

    # STEP 3: The Delivery (Google Sheets)
    print("\n==================================================")
    print(" 📊 STEP 3: PUSHING TO LIVE CRM")
    print("==================================================")
    push_to_google_sheets(SHEET_ID)

    print("\n✅ FULLY AUTONOMOUS PIPELINE COMPLETE. Check your Google Sheet!")

if __name__ == "__main__":
    run_autonomous_agent()