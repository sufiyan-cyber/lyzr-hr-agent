import os
import json
import datetime
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.http import models

# --- LYZR AUTOMATA IMPORTS ---
from lyzr_automata import Agent, Task, LinearSyncPipeline
from lyzr_automata.ai_models.model_base import AIModel
from google import genai
from google.genai import types

# -----------------------------

# Load our API Keys
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

print("🔌 Connecting to Services...")

# Initialize Qdrant
qdrant_client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
COLLECTION_NAME = "linkedin_jobs"


# --- CUSTOM LYZR GEMINI WRAPPER ---
class CustomGeminiLyzr(AIModel):
    """Custom wrapper to perfectly merge Gemini's free API with Lyzr's Framework"""

    def __init__(self, api_key):
        self.client = genai.Client(api_key=api_key)

    def generate_text(self, task=None, **kwargs):
        # Lyzr Automata passes the entire 'Task' object here.
        # We dynamically extract the Agent's Persona and the Task Instructions.
        if task is not None:
            persona = task.agent.prompt_persona if task.agent else ""
            instructions = task.instructions if task.instructions else ""
            full_prompt = f"{persona}\n\n{instructions}"
        else:
            # Fallback just in case Lyzr calls it differently
            full_prompt = kwargs.get('prompt', str(kwargs))

        response = self.client.models.generate_content(
            model='gemini-2.5-flash',
            contents=full_prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json"),
        )
        return response.text

    def generate_image(self, task=None, **kwargs):
        # Dummy method to satisfy Lyzr's abstract base class rules
        return "Image generation not needed for this pipeline."


# Initialize our custom Lyzr Model
lyzr_gemini_model = CustomGeminiLyzr(api_key=GEMINI_API_KEY)


# ----------------------------------

def setup_qdrant():
    try:
        if not qdrant_client.collection_exists(COLLECTION_NAME):
            qdrant_client.create_collection(
                collection_name=COLLECTION_NAME,
                vectors_config=models.VectorParams(size=1536, distance=models.Distance.COSINE),
            )
    except Exception:
        pass


def check_if_processed(post_id):
    try:
        qdrant_id = int(post_id[-6:])
        results = qdrant_client.retrieve(collection_name=COLLECTION_NAME, ids=[qdrant_id])
        return len(results) > 0
    except Exception:
        return False


def extract_job_data_with_lyzr(raw_text, post_id, url):
    """Uses Lyzr Automata Tasks and Agents to handle the extraction."""

    # 1. Create the Lyzr Agent
    hr_agent = Agent(
        role="Senior HR Data Intelligence Agent",
        prompt_persona="You are a strict data extraction agent. You only output valid JSON. You infer market salaries if they are missing based on location and experience."
    )

    # 2. Define the exact Task for Lyzr
    extraction_instructions = f"""
    Extract data from the following scraped LinkedIn job post and return a PERFECT JSON object.

    CRITICAL INSTRUCTION: Your JSON must contain EXACTLY these 20 keys:
    "Post ID", "Role", "Company Name", "Location", "Primary Skills", "Secondary Skills", 
    "Must To Have", "Years of Experience", "Looking For College Students", "Intern", 
    "Salary Package", "Email", "Phone", "Hiring Intent", "Author Name", "Author LinkedIn URL", 
    "Post URL", "Date Posted", "Date Processed", "Keyword Matched"

    DETECTIVE RULES:
    1. Salary Package: Look for ranges. IF ABSENT: Calculate an 'Estimated Market Range' based on the Role and Location (e.g., 'Estimated: 6-9 LPA'). 
    2. Hiring Intent: If urgent, set to 'High'. 
    3. Contact Info: If missing, write 'Not Publicly Listed'.
    4. Missing Data: Use 'N/A'.

    POST ID: {post_id}
    POST URL: {url}

    RAW TEXT:
    {raw_text}
    """

    extraction_task = Task(
        name="Extract Job JSON",
        model=lyzr_gemini_model,
        agent=hr_agent,
        instructions=extraction_instructions
    )

    # 3. Run the Lyzr Pipeline
    pipeline = LinearSyncPipeline(
        name="HR Extraction Pipeline",
        completion_message="Extraction Complete",
        tasks=[extraction_task]
    )

    # WE CHANGED THIS FROM .execute() to .run()
    output = pipeline.run()

    # Clean the output
    raw_response = output[0]['task_output']
    cleaned_response = raw_response.replace("```json", "").replace("```", "").strip()

    return json.loads(cleaned_response)


def process_pipeline():
    print("🧠 Booting up Lyzr Automata Pipeline...")
    setup_qdrant()

    with open("raw_jobs.json", "r", encoding="utf-8") as f:
        raw_jobs = json.load(f)

    clean_jobs = []

    for job in raw_jobs:
        post_id = job["post_id"]

        if check_if_processed(post_id):
            print(f"⏭️ Skipping {post_id}: Already in memory.")
            continue

        print(f"⚙️ Processing {post_id} with Lyzr Agent...")
        try:
            clean_data = extract_job_data_with_lyzr(job["raw_text"], post_id, job["url"])
            clean_data["Date Processed"] = str(datetime.date.today())
            clean_data["Keyword Matched"] = job.get("keyword", "Unknown")

            clean_jobs.append(clean_data)

            # Save to Qdrant Memory
            qdrant_client.upsert(
                collection_name=COLLECTION_NAME,
                points=[
                    models.PointStruct(id=int(post_id[-6:]), vector=[0.0] * 1536, payload=clean_data)
                ]
            )
            print(f"💾 Saved {post_id} to Qdrant.")
        except Exception as e:
            print(f"❌ Failed to process {post_id}: {e}")

    if clean_jobs:
        with open("structured_jobs.json", "w", encoding="utf-8") as f:
            json.dump(clean_jobs, f, indent=4)
        print(f"✅ SUCCESS: Structured {len(clean_jobs)} jobs!")
    else:
        print("✅ Finished. No new jobs to process.")


if __name__ == "__main__":
    process_pipeline()