import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams

# Load the API keys from your .env file
load_dotenv()

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

print("🔌 Connecting to Qdrant Cloud...")

# Initialize the Qdrant connection
client = QdrantClient(
    url=QDRANT_URL,
    api_key=QDRANT_API_KEY,
)

COLLECTION_NAME = "linkedin_jobs"

# Check if the memory bank already exists; if not, build it.
try:
    if not client.collection_exists(COLLECTION_NAME):
        print(f"🏗️ Building memory collection '{COLLECTION_NAME}'...")
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=1536, distance=Distance.COSINE),
        )
        print("✅ Success: Qdrant Memory is initialized and ready!")
    else:
        print(f"✅ Success: Collection '{COLLECTION_NAME}' already exists. We are good to go.")

except Exception as e:
    print(f"❌ Error connecting to Qdrant: {e}")
    print("Double-check your QDRANT_URL and QDRANT_API_KEY in the .env file.")

client.delete_collection(collection_name="linkedin_jobs")
print("🗑️ Memory wiped. Ready for a high-quality re-run!")