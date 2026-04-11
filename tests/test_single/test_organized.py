"""מאורגנים — יחיד (1 adult): organized tours regression tests."""

import allure
import pytest
from playwright.sync_api import Page, BrowserContext

from config import SEARCH_TIMEOUT
from helpers.url_builder import single_organized_url
from helpers.booking_flow import (
    dismiss_popup, complete_booking_flow, handle_new_tab, wait_for_results,
    screenshot,
)

RESULT_CARD = ".result-item:visible"
ACTION_BTN = "button.result-action-btn-v2:visible, button.result-action-btn:visible, button:has-text('פרטים נוספים'):visible, button:has-text('לפרטים'):visible, button:has-text('הזמן'):visible"


def pick_index(total: int, position: str) -> int:
    return {"first": 0, "middle": total // 2, "last": total - 1}[position]


@allure.feature("מאורגנים")
@allure.story("יחיד")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.single
@pytest.mark.organized
@pytest.mark.parametrize("package_position", ["first", "middle", "last"])
def test_organized_single(page: Page, context: BrowserContext, package_position: str):
    allure.dynamic.title(f"מאורגנים — יחיד — package {package_position}")
    url = single_organized_url()

    with allure.step("Open search results page"):
        page.goto(url, wait_until="domcontentloaded")
        dismiss_popup(page)
        assert "organized" in page.url, f"Wrong URL: {page.url}"

    total = wait_for_results(page, RESULT_CARD, timeout=SEARCH_TIMEOUT)
    cards = page.locator(RESULT_CARD)

    with allure.step(f"Assert at least 3 results (found {total})"):
        assert total >= 3, f"Expected >= 3, got {total}"

    idx = pick_index(total, package_position)

    with allure.step(f"Select tour #{idx + 1} of {total} ({package_position})"):
        card = cards.nth(idx)
        card.scroll_into_view_if_needed()

        btn = card.locator("button.result-action-btn-v2, button.result-action-btn, button:has-text('פרטים נוספים'), button:has-text('לפרטים'), button:has-text('הזמן')").first
        if not btn.is_visible(timeout=3000):
            btn = page.locator(ACTION_BTN).nth(idx)

        new_page = handle_new_tab(context, lambda: btn.click())
        booking_page = new_page if new_page else page

    booking_page.wait_for_timeout(5000)
    screenshot(booking_page, "tour_detail_page")

    with allure.step("Navigate to booking form"):
        book_btn = booking_page.locator(
            "button:has-text('הזמינו'):visible, button:has-text('הזמן'):visible, "
            "a:has-text('הזמינו'):visible, a:has-text('להזמנה'):visible, "
            "button:has-text('להזמנה'):visible"
        ).first
        if book_btn.is_visible(timeout=5000):
            new_page2 = handle_new_tab(context, lambda: book_btn.click())
            if new_page2:
                booking_page = new_page2
            booking_page.wait_for_load_state("domcontentloaded", timeout=30000)
            booking_page.wait_for_timeout(5000)
        assert "/Order" in booking_page.url, f"Not on order page: {booking_page.url}"
        screenshot(booking_page, "order_page_reached")

    with allure.step("Complete booking flow to payment"):
        complete_booking_flow(booking_page)
