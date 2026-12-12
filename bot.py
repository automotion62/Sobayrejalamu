import time
from playwright.sync_api import sync_playwright

URL = "https://sabuj-bomb.vercel.app"
PHONE_NUMBER = "01834506151"
ATTACK_ROUNDS = "99"

BROWSER_ARGS = [
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--disable-gpu",
    "--no-zygote",
]


def apply_lightweight_routing(context):
    def handle_route(route):
        req_type = route.request.resource_type
        if req_type in ("image", "media"):
            route.abort()
        else:
            route.continue_()

    context.route("**/*", handle_route)


def clear_and_fill_locator(page, field, value):
    field.scroll_into_view_if_needed(timeout=5000)
    field.click(timeout=5000)
    try:
        field.fill("", timeout=3000)
    except Exception:
        pass
    page.keyboard.press("Control+A")
    page.keyboard.press("Backspace")
    try:
        field.fill(value, timeout=5000)
    except Exception:
        page.keyboard.type(value, delay=20)

    try:
        current_val = field.input_value(timeout=2000)
        if current_val != value:
            field.evaluate(
                """(el, val) => {
                    el.focus();
                    const proto = el.tagName === 'TEXTAREA'
                        ? window.HTMLTextAreaElement.prototype
                        : window.HTMLInputElement.prototype;
                    const setter = Object.getOwnPropertyDescriptor(proto, 'value')?.set;
                    if (setter) {
                        setter.call(el, val);
                    } else {
                        el.value = val;
                    }
                    el.dispatchEvent(new Event('input', { bubbles: true }));
                    el.dispatchEvent(new Event('change', { bubbles: true }));
                }""",
                value,
            )
    except Exception:
        pass


def find_scope_with_fields(context, main_page, timeout_sec=10):
    deadline = time.time() + timeout_sec
    selector = "input:not([type='hidden']), textarea, [contenteditable='true']"
    while time.time() < deadline:
        pages_to_check = list(reversed(context.pages)) if context.pages else [main_page]
        for pg in pages_to_check:
            try:
                for frame in pg.frames:
                    fields = frame.locator(selector)
                    if fields.count() > 0:
                        return pg, frame, fields
            except Exception:
                pass
        time.sleep(0.25)
    return None, None, None


def try_click_entry_button(main_page):
    for label in ("আক্রমণ শুরু করো", "আক্রমণ শুরু করুন"):
        btn = main_page.locator("button, a, [role='button']").filter(has_text=label)
        if btn.count() > 0:
            try:
                btn.first.click(timeout=6000)
                print(f"Clicked '{label}'.", flush=True)
                return
            except Exception:
                pass
        txt = main_page.get_by_text(label, exact=False)
        if txt.count() > 0:
            try:
                txt.first.click(timeout=6000)
                print(f"Clicked '{label}'.", flush=True)
                return
            except Exception:
                pass
    print("Entry button not found or already on form, checking inputs directly...", flush=True)


def run_step(context, main_page):
    print(f"Opening URL: {URL}", flush=True)
    main_page.goto(URL, wait_until="domcontentloaded", timeout=30000)
    print("Current URL:", main_page.url, flush=True)

    try_click_entry_button(main_page)
    main_page.wait_for_timeout(800)

    active_page, target_scope, fields = find_scope_with_fields(context, main_page, timeout_sec=10)
    if fields is None or fields.count() == 0:
        raise RuntimeError("Target input fields not found after clicking entry button.")

    print("Active page URL after click:", active_page.url, flush=True)

    clear_and_fill_locator(active_page, fields.nth(0), PHONE_NUMBER)
    print(f"Set target number: {PHONE_NUMBER}", flush=True)

    if fields.count() > 1:
        clear_and_fill_locator(active_page, fields.nth(1), ATTACK_ROUNDS)
        print(f"Set attack rounds: {ATTACK_ROUNDS}", flush=True)

    start_btn = target_scope.locator("button, [role='button']").filter(has_text="START ATTACK")
    if start_btn.count() > 0:
        start_btn.first.click(timeout=10000)
    else:
        target_scope.get_by_text("START ATTACK", exact=False).first.click(timeout=10000)
    print("Clicked START ATTACK.", flush=True)


def create_session(p):
    browser = p.chromium.launch(headless=True, args=BROWSER_ARGS)
    context = browser.new_context(viewport={"width": 390, "height": 844})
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
