"""טיסות פנים — זוג + ילד + תינוק: internal flights regression tests."""

import allure
import pytest
from playwright.sync_api import Page, BrowserContext

from config import SEARCH_TIMEOUT
from helpers.url_builder import family_internal_flights_url
from helpers.booking_flow import (
    dismiss_popup, complete_booking_flow, handle_new_tab, wait_for_results,
)

RESULT_CARD = ".result-item:visible"
ACTION_BTN = "button.result-action-btn:visible, a.result-action-btn:visible, button:has-text('הזמן'):visible, button:has-text('בחר'):visible"


def pick_index(total: int, position: str) -> int:
    return {"first": 0, "middle": total // 2, "last": total - 1}[position]


@allure.feature("טיסות פנים")
@allure.story("זוג + ילד + תינוק")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.family
@pytest.mark.internal_flights
@pytest.mark.parametrize("package_position", ["first", "middle", "last"])
def test_internal_flights_family(page: Page, context: BrowserContext, package_position: str):
    allure.dynamic.title(f"טיסות פנים — זוג + ילד + תינוק — package {package_position}")
    url = family_internal_flights_url()

    with allure.step("Open search results page"):
        page.goto(url, wait_until="domcontentloaded")
        dismiss_popup(page)

    total = wait_for_results(page, RESULT_CARD, timeout=SEARCH_TIMEOUT)
    cards = page.locator(RESULT_CARD)

    with allure.step(f"Verify at least 3 results (found {total})"):
        assert total >= 3, f"Expected >= 3, got {total}"

    idx = pick_index(total, package_position)

    with allure.step(f"Select flight #{idx + 1} of {total} ({package_position})"):
        card = cards.nth(idx)
        card.scroll_into_view_if_needed()

        btn = card.locator("button.result-action-btn, a.result-action-btn, button:has-text('הזמן'), button:has-text('בחר')").first
        if not btn.is_visible(timeout=3000):
            btn = page.locator(ACTION_BTN).nth(idx)

        new_page = handle_new_tab(context, lambda: btn.click())
        booking_page = new_page if new_page else page

    booking_page.wait_for_timeout(5000)

    with allure.step("Navigate to booking form"):
        book_btn = booking_page.locator(
            "button:has-text('הזמינו'):visible, button:has-text('הזמן'):visible, "
            "a:has-text('הזמינו'):visible, a:has-text('להזמנה'):visible"
        ).first
        if book_btn.is_visible(timeout=5000):
            new_page2 = handle_new_tab(context, lambda: book_btn.click())
            if new_page2:
                booking_page = new_page2
            booking_page.wait_for_load_state("domcontentloaded", timeout=30000)
            booking_page.wait_for_timeout(5000)

    with allure.step("Complete booking flow to payment"):
        complete_booking_flow(booking_page)
