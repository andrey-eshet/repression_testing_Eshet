"""פנים — זוג + ילד + תינוק: domestic hotels regression tests."""

import allure
import pytest
from playwright.sync_api import Page, BrowserContext

from config import SEARCH_TIMEOUT
from helpers.url_builder import family_domestic_hotels_url
from helpers.booking_flow import (
    dismiss_popup, complete_booking_flow, handle_new_tab, wait_for_results,
    screenshot,
)

RESULT_CARD = "button.result-action-btn:visible"


def pick_index(total: int, position: str) -> int:
    return {"first": 0, "middle": total // 2, "last": total - 1}[position]


@allure.feature("פנים")
@allure.story("זוג + ילד + תינוק")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.family
@pytest.mark.domestic
@pytest.mark.parametrize("package_position", ["first", "middle", "last"])
def test_domestic_hotels_family(page: Page, context: BrowserContext, package_position: str):
    allure.dynamic.title(f"פנים — זוג + ילד + תינוק — package {package_position}")
    url = family_domestic_hotels_url()

    with allure.step("Open search results page"):
        page.goto(url, wait_until="domcontentloaded")
        dismiss_popup(page)
        assert "domestichotels" in page.url, f"Wrong URL: {page.url}"

    total = wait_for_results(page, RESULT_CARD, timeout=SEARCH_TIMEOUT)
    cards = page.locator(RESULT_CARD)

    with allure.step(f"Assert at least 3 results (found {total})"):
        assert total >= 3, f"Expected >= 3, got {total}"

    idx = pick_index(total, package_position)

    with allure.step(f"Click room #{idx + 1} of {total} ({package_position})"):
        target_btn = cards.nth(idx)
        target_btn.scroll_into_view_if_needed()

        new_page = handle_new_tab(context, lambda: target_btn.click())
        booking_page = new_page if new_page else page
        booking_page.wait_for_timeout(5000)
        screenshot(booking_page, "hotel_detail_page")
        assert not booking_page.is_closed(), "Booking page closed unexpectedly"

    with allure.step("Click 'הזמינו' on hotel detail page"):
        book_btn = booking_page.locator("button:has-text('הזמינו'):visible").first
        assert book_btn.is_visible(timeout=5000), "'הזמינו' button not found"
        book_btn.click()
        booking_page.wait_for_load_state("domcontentloaded", timeout=30000)
        booking_page.wait_for_timeout(5000)
        assert "/Order" in booking_page.url, f"Not on order page: {booking_page.url}"

    with allure.step("Complete booking flow to payment"):
        complete_booking_flow(booking_page)
