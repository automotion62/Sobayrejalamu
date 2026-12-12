import os
import sys
import time
from datetime import datetime
from playwright.sync_api import sync_playwright

URL = os.getenv("BOT_URL", "https://sabuj-bomber-xxz.vercel.app")
START_BUTTON_TEXT = os.getenv("BOT_START_BUTTON", "আক্রমণ শুরু করো")
FIRST_VALUE = os.getenv("BOT_FIRST", "01834506151")
SECOND_VALUE = os.getenv("BOT_SECOND", "99")
SUBMIT_BUTTON_TEXT = os.getenv("BOT_SUBMIT_BUTTON", "START ATTACK")
INTERVAL_SECONDS = int(os.getenv("BOT_INTERVAL", "30"))


def log(msg: str):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{now}] {msg}", flush=True)


def clear_and_fill(locator, value: str):
    locator.wait_for(state="visible", timeout=20000)
    locator.click()
    locator.press("Control+A")
    locator.press("Backspace")
    locator.fill(value)


def run_once(page):
    page.goto(URL, wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(4000)

    if START_BUTTON_TEXT.strip():
        page.get_by_text(START_BUTTON_TEXT.strip(), exact=False).click()
        page.wait_for_timeout(1500)

    first_box = page.locator("input").nth(0)
    clear_and_fill(first_box, FIRST_VALUE)

    second_box = page.locator("input").nth(1)
    clear_and_fill(second_box, SECOND_VALUE)

    page.get_by_text(SUBMIT_BUTTON_TEXT.strip(), exact=False).click()


def main():
    if not URL.strip() or not SUBMIT_BUTTON_TEXT.strip():
        log("BOT_URL and BOT_SUBMIT_BUTTON are required.")
        sys.exit(1)

    while True:
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    headless=True,
                    args=["--no-sandbox", "--disable-dev-shm-usage"],
                )
                context = browser.new_context()
                page = context.new_page()

                run_once(page)
                log("Completed.")

                context.close()
                browser.close()
        except Exception as e:
            log(f"Error: {e}")

        time.sleep(INTERVAL_SECONDS)


if __name__ == "__main__":
    main()
