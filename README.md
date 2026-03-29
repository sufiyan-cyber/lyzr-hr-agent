# 🤖 Autonomous HR Intelligence Agent
**Submission for Track 2: Lyzr x Qdrant Hackathon**

An execution-first, autonomous AI pipeline that scrapes unstructured LinkedIn job postings, uses **Qdrant** vector memory for strict deduplication, and leverages **Lyzr Automata** to reason, extract, and enrich missing data before pushing it to a live Google Sheets CRM.

## 🎯 How It Solves Track 2
* **Execution-First Innovation:** This is not a chatbot. It is an autonomous 3-stage pipeline (Scrape ➡️ Reason ➡️ Deliver) operated by a master controller script.
* **Qdrant Vector Memory:** Integrates Qdrant to check the vector space for previously processed `Post IDs`. It natively skips duplicates, saving LLM compute costs and keeping the CRM clean.
* **Agentic Data Enrichment:** When mandatory fields (like Salary) are hidden by LinkedIn, the Lyzr Agent doesn't fail. It dynamically calculates an *Estimated Market Range* based on the scraped role, location, and required experience.
* **Structured Output:** Transforms chaotic HTML/text into a strict 20-column JSON schema and securely pipes it into a live Google Sheet.

## 🏗️ Architecture & Workflow
1. **The Hands (`scraper.py`):** A custom Selenium engine bypasses standard API blocks to scrape live, unstructured job descriptions from LinkedIn.
2. **The Brain & Memory (`agent.py`):** * Checks the **Qdrant DB** for existing Post IDs.
   * Uses **Lyzr Automata** (Tasks & Agents) powered by Gemini 2.5 Flash to extract data and enforce the 20-key JSON schema.
3. **The Delivery (`push_to_sheets.py`):** Authenticates via Google Service Accounts to append the structured data into a cloud CRM.
4. **The Master Controller (`main.py`):** Orchestrates the entire pipeline with a single terminal command.

## ⚙️ Tech Stack
* **Framework:** Lyzr Automata
* **Vector Database:** Qdrant (Cloud)
* **LLM:** Google Gemini 2.5 Flash (via Custom Lyzr Wrapper)
* **Extraction:** Selenium WebDriver
* **Delivery:** Google Sheets API v4

---

## 🚀 How to Run Locally

### 1. Prerequisites
You will need Python 3.10+ and the following API keys:
* Gemini API Key
* Qdrant Cluster URL & API Key
* Google Cloud Service Account JSON (`credentials.json`) for Sheets API.

### 2. Installation
Clone the repo and install the required dependencies:
```bash
git clone [https://github.com/YOUR_USERNAME/lyzr-hr-agent.git](https://github.com/sufiyan-cyber/lyzr-hr-agent.git)
cd lyzr-hr-agent
pip install -r requirements.txt --ignore-requires-python
```
*(Note: `--ignore-requires-python` is used to bypass Lyzr's strict 3.11 version lock if running on Python 3.12+)*

### 3. Environment Variables
Create a `.env` file in the root directory and add your keys:
```env
GEMINI_API_KEY=your_gemini_key_here
QDRANT_URL=your_qdrant_cluster_url
QDRANT_API_KEY=your_qdrant_api_key
```
*Also ensure your Google `credentials.json` is placed in the root directory.*

### 4. Execution
To run the fully autonomous pipeline from start to finish:
```bash
python main.py
```

---

## 🧰 Included Utilities
* **`init_qdrant.py`**: A database management script used to clear the Qdrant vector space. Included to demonstrate environment testing and to allow reviewers to verify the deduplication logic from a clean state.

---
*Built by Sufiyan Khan S. for the Lyzr x Qdrant Hackathon.*
```

### Next Steps:
1. Make sure you replace `YOUR_USERNAME` in the installation link with your actual GitHub username.
2. You will also need to push a `requirements.txt` file so the judges know what to install. Run this command in your terminal to generate it automatically:
```bash
pip freeze > requirements.txt
```
Then add, commit, and push that `requirements.txt` file to your GitHub alongside this README!
