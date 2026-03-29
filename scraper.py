import time
import json
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def destroy_popup(driver):
    """Reusable weapon to destroy the LinkedIn login modal whenever it appears."""
    try:
        close_button = WebDriverWait(driver, 3).until(
            EC.presence_of_element_located((
                By.CSS_SELECTOR,
                "button.contextual-sign-in-modal__modal-dismiss, button[data-tracking-control-name='public_jobs_contextual-sign-in-modal_modal_dismiss'], button.modal__dismiss"
            ))
        )
        time.sleep(0.5)
        driver.execute_script("arguments[0].click();", close_button)
        print("💥 Pop-up destroyed!")
        time.sleep(1)
    except Exception:
        # If it doesn't appear within 3 seconds, we just move on.
        pass


def get_linkedin_jobs(keyword, num_jobs=2):
    print("🚀 Booting up the Scraper Engine...")

    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    # 1. SEARCH PAGE
    search_url = f"https://www.linkedin.com/jobs/search?keywords={keyword}&location=India"
    driver.get(search_url)
    print(f"🌐 Searching LinkedIn for: '{keyword}'...")

    print("⏳ Checking for initial pop-up...")
    destroy_popup(driver)

    driver.execute_script("window.scrollTo(0, document.body.scrollHeight/3);")
    time.sleep(3)

    job_links = []
    try:
        links = driver.find_elements(By.XPATH, "//a[contains(@href, '/jobs/view/')]")
        for link in links:
            href = link.get_attribute("href")
            if href not in job_links:
                job_links.append(href)
            if len(job_links) >= num_jobs:
                break
    except Exception as e:
        print(f"⚠️ Error finding job links: {e}")

    if not job_links:
        print("❌ No jobs found. Try running it again.")
        driver.quit()
        return

    print(f"🎯 Found {len(job_links)} job URLs. Extracting raw text...")

    raw_jobs_data = []

    # 2. INDIVIDUAL JOB PAGES
    for idx, url in enumerate(job_links):
        print(f"📄 Scraping Job {idx + 1}...")
        driver.get(url)
        time.sleep(3)  # Let the page load

        # ---> KILL THE RESPAWNED POPUP HERE <---
        destroy_popup(driver)

        try:
            # Expand the description if possible
            try:
                show_more = driver.find_element(By.CSS_SELECTOR, "button.show-more-less-html__button")
                driver.execute_script("arguments[0].click();", show_more)
                time.sleep(1)
            except:
                pass

                # Grab the body text
            raw_text = driver.find_element(By.TAG_NAME, "body").text
            post_id = url.split('?')[0].split('-')[-1]

            raw_jobs_data.append({
                "post_id": post_id,
                "url": url,
                "raw_text": raw_text,
                "keyword": keyword
            })
        except Exception as e:
            print(f"⚠️ Error reading job {idx + 1}: {e}")

    driver.quit()

    with open("raw_jobs.json", "w", encoding="utf-8") as f:
        json.dump(raw_jobs_data, f, indent=4)

    print("✅ SUCCESS: Saved raw job data to 'raw_jobs.json'. Engine shutdown.")

if __name__ == "__main__":
    # Let's try Python Developer for a great mix of startups and big tech
    get_linkedin_jobs("Cloud Security Engineer", num_jobs=5)