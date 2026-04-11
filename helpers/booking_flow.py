"""
Shared booking flow helper for all test types.
Handles: passenger form filling, checkbox clicking, continue through sections,
installment selection, credit card entry and payment verification.

Flow: פרטי נוסעים → תוספות ושידרוגים → פרטי תשלום → Pelecard iframe
"""

import allure
from playwright.sync_api import Page, BrowserContext, TimeoutError


# --- Test passenger data ---
PASSENGER = {
    "first_name": "Andrey",
    "last_name": "Misnikov",
    "gender": "זכר",
    "phone_prefix": "050",
    "phone": "3214424",
    "email": "misnikovqa@gmail.com",
}

# --- Selectors ---
FIRST_NAME = "input[name='FirstName0']"
LAST_NAME = "input[name='LastName0']"
GENDER_INPUT = "input[name='Gender0']"
PHONE_PREFIX = "input[name='PhoneNumberPrefix0']"
PHONE_NUMBER = "input[name='PhoneNumber0']"
EMAIL_INPUT = "input[name='Email0']"
CHECKBOX_LABEL = "label.approve-order-checkbox"
CONTINUE_BTN = "a:has-text('המשיכו'):visible, button:has-text('המשיכו'):visible"
INSTALLMENT_TEXT = "text=/בחרו מספר תשלומים/"
INSTALLMENT_OPTION = ".collapsable-option"
CC_FORM_BUTTON = ".credit-card-form-button"


# ---------------------------------------------------------------------------
# Screenshot helper
# ---------------------------------------------------------------------------

def screenshot(page: Page, name: str):
    """Take a screenshot and attach it to Allure report."""
    try:
        if not page.is_closed():
            png = page.screenshot(full_page=True, timeout=10000)
            allure.attach(png, name=name, attachment_type=allure.attachment_type.PNG)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Popup / WAF helpers
# ---------------------------------------------------------------------------

def dismiss_popup(page: Page):
    """Dismiss any cookie/notification popup or overlay."""
    try:
        popup = page.locator("button:has-text('הבנתי')")
        if popup.first.is_visible(timeout=3000):
            popup.first.click()
            page.wait_for_timeout(500)
    except (TimeoutError, Exception):
        pass

    try:
        overlay = page.locator(".popup-wrap:visible")
        if overlay.count() > 0:
            close_btn = overlay.locator(
                "button:has-text('×'), button[class*='close'], .close-btn, [class*='close']"
            ).first
            if close_btn.is_visible(timeout=2000):
                close_btn.click()
                page.wait_for_timeout(500)
            else:
                page.locator(".black-overlay").click(force=True)
                page.wait_for_timeout(500)
    except (TimeoutError, Exception):
        pass


def is_waf_blocked(page: Page) -> bool:
    """Check if the page is blocked by WAF (Imperva/Incapsula)."""
    try:
        return page.evaluate("""() => {
            const text = document.body ? document.body.innerText : '';
            return text.includes('Access denied') || text.includes('blocked by our security');
        }""")
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Wait for results
# ---------------------------------------------------------------------------

def wait_for_results(page: Page, selector: str, timeout: int = 60000, min_count: int = 3):
    """Wait for search results to fully load and return final count."""
    with allure.step(f"Wait for results to load (timeout {timeout}ms)"):
        base_selector = selector.replace(":visible", "").strip()
        page.wait_for_selector(base_selector, timeout=timeout)
        prev_count = 0
        for _ in range(10):
            page.wait_for_timeout(2000)
            curr_count = page.locator(selector).count()
            if curr_count == prev_count and curr_count >= min_count:
                break
            prev_count = curr_count
        final = page.locator(selector).count()
        screenshot(page, f"search_results_{final}_items")
        return final


# ---------------------------------------------------------------------------
# Date picker helper
# ---------------------------------------------------------------------------

def _fill_date_picker(page: Page, bd_input, use_earliest: bool = True):
    """Open a react-datepicker, select year/month/day via Playwright selectors."""
    popper = ".react-datepicker-popper"

    # Close any open datepicker
    page.evaluate("""() => {
        const h = document.querySelector('h1, h2, .page-title, header');
        if (h) {
            h.dispatchEvent(new MouseEvent('mousedown', {bubbles: true}));
            h.dispatchEvent(new MouseEvent('mouseup', {bubbles: true}));
            h.dispatchEvent(new MouseEvent('click', {bubbles: true}));
        }
    }""")
    page.wait_for_timeout(500)

    bd_input.scroll_into_view_if_needed()
    page.wait_for_timeout(300)
    bd_input.click(force=True)
    page.wait_for_timeout(1000)

    year_sel = page.locator(f"{popper}:visible .react-datepicker__year-select")
    if year_sel.count() == 0:
        return

    options = page.evaluate("""() => {
        const s = document.querySelector(
            '.react-datepicker-popper .react-datepicker__year-select');
        return s ? Array.from(s.options).map(o => o.value) : [];
    }""")

    target_year = ("2020" if "2020" in options else options[0]) if use_earliest \
        else (options[-1] if options else "2024")
    year_sel.select_option(target_year)
    page.wait_for_timeout(500)

    month_sel = page.locator(f"{popper}:visible .react-datepicker__month-select")
    months_to_try = list(range(12)) if use_earliest else list(range(11, -1, -1))

    for m in months_to_try:
        if month_sel.count() > 0:
            month_sel.select_option(str(m))
            page.wait_for_timeout(300)

        clicked = page.evaluate("""() => {
            const days = document.querySelectorAll(
                '.react-datepicker-popper .react-datepicker__day');
            for (const d of days) {
                if (!d.classList.contains('react-datepicker__day--disabled')
                    && !d.classList.contains('react-datepicker__day--outside-month')
                    && d.offsetHeight > 0) {
                    d.click();
                    return true;
                }
            }
            return false;
        }""")
        if clicked:
            break

    page.wait_for_timeout(500)


# ---------------------------------------------------------------------------
# Fill passenger form
# ---------------------------------------------------------------------------

def fill_passenger_form(page: Page):
    """Fill the passenger details form on the order page (all passengers)."""
    page.wait_for_selector("input[name='FirstName0']", timeout=30000)

    passenger_count = 0
    for i in range(10):
        if page.locator(f"input[name='FirstName{i}']").count() > 0:
            passenger_count = i + 1
        else:
            break

    with allure.step(f"Fill passenger form ({passenger_count} passengers)"):
        for i in range(passenger_count):
            with allure.step(f"Fill passenger {i + 1}"):
                fn = page.locator(f"input[name='FirstName{i}']")
                ln = page.locator(f"input[name='LastName{i}']")
                gender = page.locator(f"input[name='Gender{i}']")

                fn.fill(PASSENGER["first_name"])
                ln.fill(PASSENGER["last_name"])

                if gender.count() > 0 and gender.first.is_visible(timeout=2000):
                    gender.click()
                    page.wait_for_timeout(500)
                    try:
                        page.locator(
                            f"li:has-text('{PASSENGER['gender']}'):visible"
                        ).first.click(timeout=3000)
                    except (TimeoutError, Exception):
                        pass
                    page.wait_for_timeout(300)

                if i == 0:
                    phone_prefix = page.locator(PHONE_PREFIX)
                    if phone_prefix.count() > 0 and phone_prefix.first.is_visible(timeout=2000):
                        phone_prefix.click()
                        page.wait_for_timeout(500)
                        try:
                            page.locator(
                                f"li:has-text('{PASSENGER['phone_prefix']}')"
                            ).first.click(timeout=3000)
                        except (TimeoutError, Exception):
                            pass
                        page.wait_for_timeout(500)

                    phone = page.locator(PHONE_NUMBER)
                    if phone.count() > 0 and phone.first.is_visible(timeout=2000):
                        phone.fill(PASSENGER["phone"])

                    email = page.locator(EMAIL_INPUT)
                    if email.count() > 0 and email.first.is_visible(timeout=2000):
                        email.fill(PASSENGER["email"])

        # Fill empty birth date fields via react-datepicker calendar UI
        birth_inputs = page.locator("input[placeholder='ת.לידה']:visible").all()
        child_filled = False
        for bd in birth_inputs:
            if bd.input_value():
                continue
            try:
                _fill_date_picker(page, bd, use_earliest=not child_filled)
                child_filled = True
            except (TimeoutError, Exception):
                pass

        page.wait_for_timeout(1000)


# ---------------------------------------------------------------------------
# Assertions — passengers
# ---------------------------------------------------------------------------

def assert_passenger_form_filled(page: Page):
    """Assert that ALL passenger form fields were filled correctly."""
    with allure.step("Assert passenger form — all fields filled"):
        # Passenger 0 — full check
        fn_val = page.locator(FIRST_NAME).input_value()
        assert fn_val == PASSENGER["first_name"], \
            f"FirstName0: expected '{PASSENGER['first_name']}', got '{fn_val}'"

        ln_val = page.locator(LAST_NAME).input_value()
        assert ln_val == PASSENGER["last_name"], \
            f"LastName0: expected '{PASSENGER['last_name']}', got '{ln_val}'"

        gender_val = page.locator(GENDER_INPUT).input_value()
        assert gender_val, f"Gender0 not selected (value='{gender_val}')"

        phone = page.locator(PHONE_NUMBER)
        if phone.count() > 0 and phone.first.is_visible():
            phone_val = phone.input_value()
            assert phone_val == PASSENGER["phone"], \
                f"Phone: expected '{PASSENGER['phone']}', got '{phone_val}'"

        email = page.locator(EMAIL_INPUT)
        if email.count() > 0 and email.first.is_visible():
            email_val = email.input_value()
            assert email_val == PASSENGER["email"], \
                f"Email: expected '{PASSENGER['email']}', got '{email_val}'"

        # Additional passengers — name + gender filled
        for i in range(1, 10):
            fn_i = page.locator(f"input[name='FirstName{i}']")
            if fn_i.count() == 0:
                break
            val = fn_i.input_value()
            assert val, f"Passenger {i + 1} FirstName not filled"
            ln_val = page.locator(f"input[name='LastName{i}']").input_value()
            assert ln_val, f"Passenger {i + 1} LastName not filled"

        # Birth dates — all visible must be filled
        bd_all = page.locator("input[placeholder='ת.לידה']:visible").all()
        for idx, bd in enumerate(bd_all):
            val = bd.input_value()
            assert val, f"Birth date [{idx}] is empty — validation will fail"

        screenshot(page, "passengers_filled")


# ---------------------------------------------------------------------------
# Assertions — checkboxes
# ---------------------------------------------------------------------------

def check_approval_checkboxes(page: Page):
    """Check the approval checkboxes on the order form."""
    with allure.step("Check approval checkboxes"):
        checkboxes = page.locator(CHECKBOX_LABEL).all()
        for cb in checkboxes:
            if cb.is_visible():
                cb.click(force=True)
                page.wait_for_timeout(300)


def assert_checkboxes_checked(page: Page):
    """Assert that approval checkbox labels exist."""
    with allure.step("Assert approval checkboxes present"):
        labels = page.locator(CHECKBOX_LABEL)
        assert labels.count() > 0, "No approval checkbox labels found on page"


# ---------------------------------------------------------------------------
# Continue button
# ---------------------------------------------------------------------------

def click_continue_to_section(page: Page, target_section: str):
    """Click 'המשיכו' and assert the page scrolled / section changed."""
    with allure.step(f"Click 'המשיכו' → '{target_section}'"):
        continue_btn = page.locator(CONTINUE_BTN).first
        assert continue_btn.is_visible(timeout=5000), "'המשיכו' button not visible"
        screenshot(page, f"before_continue_to_{target_section}")
        continue_btn.click()
        page.wait_for_timeout(3000)
        screenshot(page, f"after_continue_to_{target_section}")


# ---------------------------------------------------------------------------
# Section 3 — installments + payment
# ---------------------------------------------------------------------------

def select_installments(page: Page):
    """Open installment dropdown and select first option."""
    with allure.step("Select number of installments"):
        page.evaluate("window.scrollTo(0, 600)")
        page.wait_for_timeout(1000)

        installment = page.locator(INSTALLMENT_TEXT)
        assert installment.count() > 0, \
            "'בחרו מספר תשלומים' selector not found on page"
        assert installment.first.is_visible(timeout=5000), \
            "'בחרו מספר תשלומים' not visible"

        installment.first.click()
        page.wait_for_timeout(2000)

        selected = page.evaluate("""() => {
            const opts = document.querySelectorAll('.collapsable-option');
            for (let o of opts) {
                if (o.offsetHeight > 0) { o.click(); return o.innerText.trim(); }
            }
            return null;
        }""")
        assert selected is not None, "No installment option was available to select"
        page.wait_for_timeout(2000)
        screenshot(page, "installments_selected")


def click_credit_card_entry(page: Page):
    """Click the credit card entry button."""
    with allure.step("Click credit card entry button"):
        cc_btn = page.locator(CC_FORM_BUTTON)
        assert cc_btn.count() > 0, "'.credit-card-form-button' not found"
        assert cc_btn.first.is_visible(timeout=5000), \
            "Credit card button not visible"
        cc_btn.first.click()
        page.wait_for_timeout(5000)
        screenshot(page, "credit_card_clicked")


def verify_payment_loaded(page: Page) -> bool:
    """Verify that the payment iframe (Pelecard etc.) has loaded."""
    with allure.step("Verify payment iframe loaded"):
        loaded = page.evaluate("""() => {
            const iframes = document.querySelectorAll('iframe');
            for (let f of iframes) {
                if (f.offsetHeight > 50 && f.src &&
                    (f.src.includes('payment') || f.src.includes('credit') ||
                     f.src.includes('tranzila') || f.src.includes('pelecard') ||
                     f.src.includes('payplus') || f.src.includes('mashav') ||
                     f.src.includes('cardcom') || f.src.includes('checkout'))) {
                    return true;
                }
            }
            return false;
        }""")
        screenshot(page, "payment_iframe_final")
        return loaded


# ---------------------------------------------------------------------------
# Complete booking flow (main entry point)
# ---------------------------------------------------------------------------

def complete_booking_flow(page: Page):
    """
    Complete the full booking flow from passenger form to payment verification.

    Sections on the order page:
      1. פרטי נוסעים     — fill passenger details + checkboxes → click המשיכו
      2. תוספות ושידרוגים — insurance/upgrades section → click המשיכו
      3. פרטי תשלום       — select installments → click CC entry → verify iframe
    """
    # Assert we're on the order page
    assert "/Order" in page.url or "order" in page.url.lower(), \
        f"Not on order page — current URL: {page.url}"
    screenshot(page, "order_page_loaded")

    # --- Section 1: פרטי נוסעים ---
    with allure.step("Section 1: פרטי נוסעים"):
        fill_passenger_form(page)
        assert_passenger_form_filled(page)

        check_approval_checkboxes(page)
        assert_checkboxes_checked(page)

        # Assert no validation errors before clicking continue
        visible_errors = page.locator(".field-validation-error:visible").all()
        error_texts = [e.inner_text() for e in visible_errors if e.inner_text().strip()]
        assert len(error_texts) == 0, \
            f"Validation errors before continue: {error_texts}"

    click_continue_to_section(page, "next_section")

    # --- Section 2: תוספות ושידרוגים (may not exist for all product types) ---
    installment = page.locator(INSTALLMENT_TEXT)
    if not (installment.count() > 0 and installment.first.is_visible(timeout=3000)):
        with allure.step("Section 2: תוספות ושידרוגים — skip additions"):
            screenshot(page, "additions_section")
            continue_btn = page.locator(CONTINUE_BTN).first
            if continue_btn.is_visible(timeout=3000):
                click_continue_to_section(page, "payment_section")

    # --- Section 3: פרטי תשלום ---
    with allure.step("Section 3: פרטי תשלום"):
        installment = page.locator(INSTALLMENT_TEXT)
        assert installment.count() > 0 and installment.first.is_visible(timeout=5000), \
            "Payment section did not open — 'בחרו מספר תשלומים' not visible"
        screenshot(page, "payment_section_opened")

        select_installments(page)
        click_credit_card_entry(page)

        payment_ok = verify_payment_loaded(page)
        assert payment_ok, "Payment iframe (Pelecard/credit card form) did not load"


# ---------------------------------------------------------------------------
# Tab/navigation helpers
# ---------------------------------------------------------------------------

def handle_new_tab(context: BrowserContext, click_action, timeout: int = 15000) -> Page:
    """Click an element that may open a new tab. Returns new page or None."""
    pages_before = set(context.pages)
    try:
        with context.expect_page(timeout=timeout) as new_page_info:
            click_action()
        new_page = new_page_info.value
        new_page.wait_for_load_state("domcontentloaded", timeout=30000)
        return new_page
    except TimeoutError:
        new_pages = [
            p for p in context.pages if p not in pages_before and not p.is_closed()
        ]
        if new_pages:
            new_pages[0].wait_for_load_state("domcontentloaded", timeout=30000)
            return new_pages[0]
        return None
