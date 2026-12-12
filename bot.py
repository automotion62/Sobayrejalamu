import os
import time
from datetime import datetime
from playwright.sync_api import sync_playwright

print("BOT STARTED", flush=True)

URL = os.getenv("BOT_URL", "https://sabuj-bomb.vercel.app")
START_BUTTON_TEXT = os.getenv("BOT_START_BUTTON_TEXT", "আক্রমণ শুরু করো")
FIRST_VALUE = os.getenv("BOT_FIRST", "01834506151")
SECOND_VALUE = os.getenv("BOT_SECOND", "99")
SUBMIT_BUTTON_TEXT = os.getenv("BOT_SUBMIT_BUTTON_TEXT", "START ATTACK")
INTERVAL_SECONDS = int(os.getenv("BOT_INTERVAL_SECONDS", "60"))


def log(msg: str):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{now}] {msg}", flush=True)


def run_once():
    log("Starting Playwright session...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        log(f"Opening URL: {URL}")
        page.goto(URL, wait_until="networkidle", timeout=60000)

        start_btn = page.get_by_role("button", name=START_BUTTON_TEXT)
        start_btn.wait_for(state="visible", timeout=20000)
        start_btn.click()
        log(f"Clicked start button: {START_BUTTON_TEXT}")

        inputs = page.locator("input")
        inputs.nth(0).wait_for(state="visible", timeout=20000)
        inputs.nth(0).click()
        inputs.nth(0).fill("")
        inputs.nth(0).fill(FIRST_VALUE)
        log(f"Filled first input with: {FIRST_VALUE}")

        inputs.nth(1).wait_for(state="visible", timeout=20000)
        inputs.nth(1).click()
        inputs.nth(1).fill("")
        inputs.nth(1).fill(SECOND_VALUE)
        log(f"Filled second input with: {SECOND_VALUE}")

        submit_btn = page.get_by_role("button", name=SUBMIT_BUTTON_TEXT)
        submit_btn.wait_for(state="visible", timeout=20000)
        submit_btn.click()
        log(f"Clicked submit button: {SUBMIT_BUTTON_TEXT}")

        page.wait_for_timeout(3000)
        browser.close()
        log("Round finished and browser closed.")


def main():
    log("Main loop initialized")
    while True:
        try:
            run_once()
        except Exception as e:
            log(f"ERROR: {e}")
        log(f"Sleeping for {INTERVAL_SECONDS} seconds...")
        time.sleep(INTERVAL_SECONDS)


if __name__ == "__main__":
    main()
