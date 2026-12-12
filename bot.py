import time
from playwright.sync_api import sync_playwright

URL = "https://sabuj-bomb.vercel.app"
TARGET_HOST = "sabuj-bomb.vercel.app"
PHONE_NUMBER = "01834506151"
ATTACK_ROUNDS = "99"

BROWSER_ARGS = [
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--disable-gpu",
    "--no-zygote",
]


def ensure_on_target_site(page):
    current_url = page.url or ""
    if TARGET_HOST not in current_url:
        print(f"Redirected to external URL: {current_url} -> returning back...", flush=True)
        try:
            page.go_back(wait_until="domcontentloaded", timeout=10000)
            page.wait_for_timeout(1000)
        except Exception:
            pass

        if TARGET_HOST not in (page.url or ""):
            page.goto(URL, wait_until="domcontentloaded", timeout=30000)
            page.wait_for_timeout(1500)


def apply_lightweight_routing(context):
    def handle_route(route):
        req_type = route.request.resource_type
        if req_type in ("image", "media", "font"):
            route.abort()
        else:
            route.continue_()

    context.route("**/*", handle_route)


def run_step(page):
    print(f"Opening URL: {URL}", flush=True)
    page.goto(URL, wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(1500)
    print("Current URL:", page.url, flush=True)
    ensure_on_target_site(page)

    first_btn = page.get_by_text("আক্রমণ শুরু করো", exact=False)
    if first_btn.count() > 0:
        first_btn.first.wait_for(state="visible", timeout=15000)
        first_btn.first.click()
    else:
        page.locator("button:visible").first.wait_for(state="visible", timeout=15000)
        page.locator("button:visible").first.click()
    print("Clicked 'আক্রমণ শুরু করো'.", flush=True)

    page.wait_for_timeout(1500)
    ensure_on_target_site(page)

    inputs = page.locator("input:visible")
    if inputs.count() < 2:
        inputs = page.locator("input")

    inputs.nth(0).click()
    inputs.nth(0).fill(PHONE_NUMBER)
    print(f"Filled phone number: {PHONE_NUMBER}", flush=True)

    inputs.nth(1).click()
    inputs.nth(1).fill(ATTACK_ROUNDS)
    print(f"Filled attack rounds: {ATTACK_ROUNDS}", flush=True)

    ensure_on_target_site(page)

    start_btn = page.get_by_text("START ATTACK", exact=False)
    if start_btn.count() > 0:
        start_btn.first.wait_for(state="visible", timeout=15000)
        start_btn.first.click()
    else:
        page.locator("button:visible").last.wait_for(state="visible", timeout=15000)
        page.locator("button:visible").last.click()
    print("Clicked START ATTACK button.", flush=True)

    page.wait_for_timeout(1500)
    ensure_on_target_site(page)


def main():
    print("BOT STARTED", flush=True)
    print("Continuous loop initialized (sleep disabled)", flush=True)

    while True:
        print("Starting Playwright session...", flush=True)
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True, args=BROWSER_ARGS)
                try:
                    context = browser.new_context(viewport={"width": 1280, "height": 720})
                    apply_lightweight_routing(context)
                    page = context.new_page()
                    page.set_default_timeout(30000)
                    run_step(page)
                finally:
                    try:
                        context.close()
                    except Exception:
                        pass
                    try:
                        browser.close()
                    except Exception:
                        pass
        except Exception as e:
            print(f"ERROR: {e}", flush=True)
            time.sleep(1)


if __name__ == "__main__":
    main()
