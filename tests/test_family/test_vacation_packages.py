"""חבילות נופש — זוג + ילד + תינוק: vacation packages regression tests."""

import allure
import pytest
from playwright.sync_api import Page, BrowserContext

from config import SEARCH_TIMEOUT
from helpers.url_builder import family_vacation_packages_url
from helpers.booking_flow import (
    dismiss_popup, complete_booking_flow, handle_new_tab, wait_for_results,
    is_waf_blocked, screenshot,
)

RESULT_CARD = ".result-item:visible"
ACTION_BTN = "button.result-action-btn-v2:visible, button.result-action-btn:visible, button:has-text('בחרו חדר'):visible, button:has-text('הזמן'):visible, button:has-text('בחר'):visible"


def pick_index(total: int, position: str) -> int:
    return {"first": 0, "middle": total // 2, "last": total - 1}[position]


@allure.feature("חבילות נופש")
@allure.story("זוג + ילד + תינוק")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.family
@pytest.mark.packages
@pytest.mark.parametrize("package_position", ["first", "middle", "last"])
def test_vacation_packages_family(page: Page, context: BrowserContext, package_position: str):
    allure.dynamic.title(f"חבילות נופש — זוג + ילד + תינוק — package {package_position}")
    url = family_vacation_packages_url()

    with allure.step("Open search results page"):
        page.goto(url, wait_until="domcontentloaded")
        dismiss_popup(page)
        assert "flight-hotel" in page.url, f"Wrong URL: {page.url}"

    total = wait_for_results(page, RESULT_CARD, timeout=SEARCH_TIMEOUT)
    cards = page.locator(RESULT_CARD)

    with allure.step(f"Assert at least 3 results (found {total})"):
        assert total >= 3, f"Expected >= 3, got {total}"

    idx = pick_index(total, package_position)

    with allure.step(f"Select package #{idx + 1} of {total} ({package_position})"):
        card = cards.nth(idx)
        card.scroll_into_view_if_needed()

        btn = card.locator("button.result-action-btn-v2, button.result-action-btn, button:has-text('בחרו חדר'), button:has-text('הזמן'), button:has-text('בחר')").first
        if not btn.is_visible(timeout=3000):
            btn = page.locator(ACTION_BTN).nth(idx)

        new_page = handle_new_tab(context, lambda: btn.click())
        booking_page = new_page if new_page else page

        if booking_page.is_closed():
            open_pages = [p for p in context.pages if not p.is_closed()]
            assert open_pages, "All pages closed after clicking package button"
            booking_page = open_pages[-1]

    booking_page.wait_for_timeout(5000)
    screenshot(booking_page, "deal_detail_page")

    if is_waf_blocked(booking_page):
        with allure.step("WAF blocked — retrying with nearby result"):
            screenshot(booking_page, "waf_blocked")
            booking_page.go_back(wait_until="domcontentloaded")
            booking_page.wait_for_timeout(3000)
            alt_idx = max(0, idx - 1) if idx > 0 else 1
            card = cards.nth(alt_idx)
            card.scroll_into_view_if_needed()
            btn = card.locator("button.result-action-btn-v2, button.result-action-btn, button:has-text('בחרו חדר'), button:has-text('הזמן'), button:has-text('בחר')").first
            new_page = handle_new_tab(context, lambda: btn.click())
            booking_page = new_page if new_page else page
            booking_page.wait_for_timeout(5000)

    assert not is_waf_blocked(booking_page), "Page still WAF-blocked after retry"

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
        assert "/Order" in booking_page.url, f"Not on order page: {booking_page.url}"

    with allure.step("Complete booking flow to payment"):
        complete_booking_flow(booking_page)
