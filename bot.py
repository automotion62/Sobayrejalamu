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
        except Exception:
            pass

        if TARGET_HOST not in (page.url or ""):
            page.goto(URL, wait_until="domcontentloaded", timeout=30000)


def apply_lightweight_routing(context):
    def handle_route(route):
        req_type = route.request.resource_type
        if req_type in ("image", "media"):
            route.abort()
        else:
            route.continue_()

    context.route("**/*", handle_route)


def clear_and_type(page, field, value):
    field.scroll_into_view_if_needed(timeout=5000)
    field.click(timeout=5000)
    field.fill("", timeout=5000)
    page.keyboard.press("Control+A")
    page.keyboard.press("Backspace")
    field.fill(value, timeout=5000)


def get_active_page_with_inputs(context, main_page):
    pages = context.pages
    for p in reversed(pages):
        try:
            if p.locator("input").count() > 0:
                return p
        except Exception:
            pass
    return pages[-1] if pages else main_page


def run_step(context, main_page):
    print(f"Opening URL: {URL}", flush=True)
    main_page.goto(URL, wait_until="domcontentloaded", timeout=30000)
    print("Current URL:", main_page.url, flush=True)
    ensure_on_target_site(main_page)

    first_btn = main_page.get_by_text("আক্রমণ শুরু করো", exact=False)
    if first_btn.count() > 0:
        first_btn.first.click(timeout=10000)
    else:
        main_page.locator("button:visible").first.click(timeout=10000)
    print("Clicked 'আক্রমণ শুরু করো'.", flush=True)

    main_page.wait_for_timeout(800)
    active_page = get_active_page_with_inputs(context, main_page)
    print("Active page URL after click:", active_page.url, flush=True)
    ensure_on_target_site(active_page)

    inputs = active_page.locator("input")
    inputs.first.wait_for(state="attached", timeout=8000)

    clear_and_type(active_page, inputs.nth(0), PHONE_NUMBER)
    print(f"Cleared old number & filled: {PHONE_NUMBER}", flush=True)

    if inputs.count() > 1:
        clear_and_type(active_page, inputs.nth(1), ATTACK_ROUNDS)
        print(f"Cleared old rounds & filled: {ATTACK_ROUNDS}", flush=True)

    ensure_on_target_site(active_page)

    start_btn = active_page.get_by_text("START ATTACK", exact=False)
    if start_btn.count() > 0:
        start_btn.first.click(timeout=10000)
    else:
        active_page.locator("button").last.click(timeout=10000)
    print("Clicked START ATTACK button.", flush=True)

    ensure_on_target_site(active_page)


def create_session(p):
    browser = p.chromium.launch(headless=True, args=BROWSER_ARGS)
    context = browser.new_context(viewport={"width": 1280, "height": 720})
    apply_lightweight_routing(context)
    page = context.new_page()
    page.set_default_timeout(15000)
    return browser, context, page


def close_session(browser, context):
    for obj in (context, browser):
        if obj is not None:
            try:
                obj.close()
            except Exception:
                pass


def main():
    print("BOT STARTED", flush=True)
    print("Single-session continuous loop initialized", flush=True)

    while True:
        browser = None
        context = None
        try:
            with sync_playwright() as p:
                browser, context, page = create_session(p)
                print("Playwright session ready.", flush=True)
                while True:
                    run_step(context, page)
        except Exception as e:
            print(f"ERROR: {e}", flush=True)
            close_session(browser, context)
            time.sleep(1)


if __name__ == "__main__":
    main()
