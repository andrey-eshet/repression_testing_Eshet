"""מלונות חו"ל — זוג + ילד + תינוק: hotels abroad regression tests."""

import allure
import pytest
from playwright.sync_api import Page, BrowserContext

from config import SEARCH_TIMEOUT
from helpers.url_builder import family_hotels_abroad_url
from helpers.booking_flow import (
    dismiss_popup, complete_booking_flow, handle_new_tab, wait_for_results,
    screenshot,
)

RESULT_CARD = ".result-item:visible"
ACTION_BTN = "button.result-action-btn:visible, a.result-action-btn:visible, button:has-text('בחרו חדר'):visible, button:has-text('הזמן'):visible, button:has-text('בחר'):visible"

BOOK_BTN = (
    "button.product-page-action-btn-v2:visible, "
    "button:has-text('הזמינו'):visible"
)


def pick_index(total: int, position: str) -> int:
    return {"first": 0, "middle": total // 2, "last": total - 1}[position]


def _try_open_hotel_and_book(page, context, cards, idx):
    """Click a result card, open hotel detail, and try to click 'הזמינו'.

    Returns the booking page (on /Order) or None if the hotel has no book button.
    """
    card = cards.nth(idx)
    card.scroll_into_view_if_needed()
    page.wait_for_timeout(500)

    btn = card.locator(
        "button.result-action-btn, a.result-action-btn, "
        "button:has-text('בחרו חדר'), button:has-text('הזמן')"
    ).first
    if not btn.is_visible(timeout=3000):
        return None

    new_page = handle_new_tab(context, lambda: btn.click())
    detail_page = new_page if new_page else page

    detail_page.wait_for_timeout(5000)
    dismiss_popup(detail_page)
    screenshot(detail_page, f"hotel_detail_attempt_{idx}")

    book_btn = detail_page.locator(BOOK_BTN).first
    if not book_btn.is_visible(timeout=5000):
        if detail_page != page:
            detail_page.close()
        return None

    detail_page.evaluate("window.scrollTo(0, 0)")
    detail_page.wait_for_timeout(500)
    book_btn.click(force=True)
    detail_page.wait_for_load_state("domcontentloaded", timeout=30000)
    detail_page.wait_for_timeout(5000)

    if "/Order" not in detail_page.url:
        detail_page.evaluate("""() => {
            for (const b of document.querySelectorAll('button')) {
                if (b.offsetHeight > 0 && b.innerText.includes('הזמינו')) {
                    b.click(); return;
                }
            }
        }""")
        detail_page.wait_for_timeout(5000)

    return detail_page


@allure.feature("מלונות חו\"ל")
@allure.story("זוג + ילד + תינוק")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.family
@pytest.mark.hotels
@pytest.mark.parametrize("package_position", ["first", "middle", "last"])
def test_hotels_abroad_family(page: Page, context: BrowserContext, package_position: str):
    allure.dynamic.title(f"מלונות חו\"ל — זוג + ילד + תינוק — package {package_position}")
    url = family_hotels_abroad_url()

    with allure.step("Open search results page"):
        page.goto(url, wait_until="domcontentloaded")
        dismiss_popup(page)
        assert "hotels" in page.url, f"Wrong URL: {page.url}"

    total = wait_for_results(page, RESULT_CARD, timeout=SEARCH_TIMEOUT)
    cards = page.locator(RESULT_CARD)

    with allure.step(f"Assert at least 3 results (found {total})"):
        assert total >= 3, f"Expected >= 3, got {total}"

    idx = pick_index(total, package_position)

    with allure.step(f"Select hotel #{idx + 1} of {total} ({package_position})"):
        booking_page = None
        for offset in [0, 1, -1, 2, -2, 3, -3, 4, -4, 5]:
            attempt_idx = max(0, min(total - 1, idx + offset))
            try:
                booking_page = _try_open_hotel_and_book(page, context, cards, attempt_idx)
                if booking_page:
                    break
            except Exception:
                continue
        assert booking_page is not None, "No bookable hotel found near the target index"
        screenshot(booking_page, "hotel_booked_order_page")

    with allure.step("Complete booking flow to payment"):
        complete_booking_flow(booking_page)
