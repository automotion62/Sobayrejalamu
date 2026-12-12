import time
from playwright.sync_api import sync_playwright

URL = "https://sabuj-bomb.vercel.app"
PHONE_NUMBER = "01834506151"
ATTACK_ROUNDS = "99"
SLEEP_SECONDS = 6

BROWSER_ARGS = [
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--disable-gpu",
    "--disable-software-rasterizer",
    "--js-flags=--max-old-space-size=256",
]


def safe_back(page):
    try:
        page.go_back(wait_until="domcontentloaded", timeout=10000)
    except Exception:
        pass


def run_step(page):
    # Round 1: enter link -> go back right after load
    print(f"[1/2] Opening URL: {URL}", flush=True)
    page.goto(URL, wait_until="domcontentloaded", timeout=30000)
    safe_back(page)
    print("[1/2] Went back.", flush=True)
    page.wait_for_timeout(1000)

    # Round 2: enter link again -> go back right after load
    print(f"[2/2] Opening URL again: {URL}", flush=True)
    page.goto(URL, wait_until="domcontentloaded", timeout=30000)
    safe_back(page)
    print("[2/2] Went back.", flush=True)
    page.wait_for_timeout(1000)

    # Main flow: open link, wait 2s, click start button, fill inputs, click START ATTACK
    print(f"Opening URL for main flow: {URL}", flush=True)
    page.goto(URL, wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(2000)

    first_btn = page.get_by_text("আক্রমণ শুরু করো", exact=False)
    if first_btn.count() > 0:
        first_btn.first.wait_for(state="visible", timeout=15000)
        first_btn.first.click()
    else:
        page.locator("button:visible").first.wait_for(state="visible", timeout=15000)
        page.locator("button:visible").first.click()
    print("Clicked 'আক্রমণ শুরু করো'.", flush=True)

    page.wait_for_timeout(2000)

    inputs = page.locator("input:visible")
    if inputs.count() < 2:
        inputs = page.locator("input")

    inputs.nth(0).click()
    inputs.nth(0).fill(PHONE_NUMBER)
    print(f"Filled phone number: {PHONE_NUMBER}", flush=True)

    inputs.nth(1).click()
    inputs.nth(1).fill(ATTACK_ROUNDS)
    print(f"Filled attack rounds: {ATTACK_ROUNDS}", flush=True)

    start_btn = page.get_by_text("START ATTACK", exact=False)
    if start_btn.count() > 0:
        start_btn.first.wait_for(state="visible", timeout=15000)
        start_btn.first.click()
    else:
        page.locator("button:visible").last.wait_for(state="visible", timeout=15000)
        page.locator("button:visible").last.click()
    print("Clicked START ATTACK button.", flush=True)

    page.wait_for_timeout(2000)


def main():
    print("BOT STARTED", flush=True)
    print("Main loop initialized", flush=True)

    while True:
        print("Starting Playwright session...", flush=True)
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True, args=BROWSER_ARGS)
                try:
                    page = browser.new_page(viewport={"width": 1280, "height": 720})
                    page.set_default_timeout(30000)
                    run_step(page)
                finally:
                    try:
                        browser.close()
                    except Exception:
                        pass
        except Exception as e:
            print(f"ERROR: {e}", flush=True)

        print(f"Sleeping for {SLEEP_SECONDS} seconds...", flush=True)
        time.sleep(SLEEP_SECONDS)


if __name__ == "__main__":
    main()
