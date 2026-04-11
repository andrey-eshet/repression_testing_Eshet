"""מלונות חו"ל — יחיד (1 adult): hotels abroad regression tests."""

import allure
import pytest
from playwright.sync_api import Page, BrowserContext

from config import SEARCH_TIMEOUT
from helpers.url_builder import single_hotels_abroad_url
from helpers.booking_flow import (
    dismiss_popup, complete_booking_flow, handle_new_tab, wait_for_results,
    screenshot,
)

RESULT_CARD = ".result-item:visible"
ACTION_BTN = "button.result-action-btn:visible, a.result-action-btn:visible, button:has-text('בחרו חדר'):visible, button:has-text('הזמן'):visible, button:has-text('בחר'):visible"


def pick_index(total: int, position: str) -> int:
    return {"first": 0, "middle": total // 2, "last": total - 1}[position]


@allure.feature("מלונות חו\"ל")
@allure.story("יחיד")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.single
@pytest.mark.hotels
@pytest.mark.parametrize("package_position", ["first", "middle", "last"])
def test_hotels_abroad_single(page: Page, context: BrowserContext, package_position: str):
    allure.dynamic.title(f"מלונות חו\"ל — יחיד — package {package_position}")
    url = single_hotels_abroad_url()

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
        card = cards.nth(idx)
        card.scroll_into_view_if_needed()

        btn = card.locator("button.result-action-btn, a.result-action-btn, button:has-text('בחרו חדר'), button:has-text('הזמן')").first
        if not btn.is_visible(timeout=3000):
            btn = page.locator(ACTION_BTN).nth(idx)

        new_page = handle_new_tab(context, lambda: btn.click())
        booking_page = new_page if new_page else page

    booking_page.wait_for_timeout(5000)
    dismiss_popup(booking_page)
    screenshot(booking_page, "hotel_detail_page")

    with allure.step("Click booking button on hotel detail page"):
        book_btn = booking_page.locator(
            "button.product-page-action-btn-v2:visible, "
            "button:has-text('הזמינו'):visible"
        ).first
        assert book_btn.is_visible(timeout=5000), "'הזמינו' button not found on hotel page"
        book_btn.scroll_into_view_if_needed()
        booking_page.wait_for_timeout(500)
        book_btn.click(force=True)
        booking_page.wait_for_load_state("domcontentloaded", timeout=30000)
        booking_page.wait_for_timeout(5000)

        if "/Order" not in booking_page.url:
            book_btn = booking_page.locator(
                "button.product-page-action-btn-v2:visible, "
                "button:has-text('הזמינו'):visible"
            ).first
            if book_btn.is_visible(timeout=3000):
                book_btn.click(force=True)
                booking_page.wait_for_load_state("domcontentloaded", timeout=30000)
                booking_page.wait_for_timeout(5000)

        assert "/Order" in booking_page.url, f"Not on order page: {booking_page.url}"

    with allure.step("Complete booking flow to payment"):
        complete_booking_flow(booking_page)
