import os
import allure
import pytest
from playwright.sync_api import Browser, BrowserContext, Page
from config import HEADLESS, PAGE_TIMEOUT

VIDEO_DIR = os.path.join(os.path.dirname(__file__), "test-videos")


# ---------------------------------------------------------------------------
# Playwright fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def browser_context_args():
    return {
        "viewport": {"width": 1920, "height": 1080},
        "ignore_https_errors": True,
        "record_video_dir": VIDEO_DIR,
        "record_video_size": {"width": 1920, "height": 1080},
    }


@pytest.fixture(scope="session")
def browser_type_launch_args():
    return {
        "headless": HEADLESS,
        "slow_mo": 300,
    }


@pytest.fixture()
def context(browser: Browser, browser_context_args):
    ctx = browser.new_context(**browser_context_args)
    ctx.set_default_timeout(PAGE_TIMEOUT)
    yield ctx
    # Close all pages before closing context
    for p in ctx.pages:
        if not p.is_closed():
            p.close()
    ctx.close()


@pytest.fixture()
def page(context: BrowserContext) -> Page:
    p = context.new_page()
    yield p


# ---------------------------------------------------------------------------
# Allure: attach screenshot on failure + attach video after every test
# ---------------------------------------------------------------------------

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    # --- screenshot on failure ---
    if report.when == "call" and report.failed:
        _attach_failure_screenshots(item)

    # --- attach video after test completes (pass or fail) ---
    if report.when == "call":
        _attach_videos(item)


def _attach_failure_screenshots(item):
    """Take a screenshot from every open page and attach to Allure."""
    page_obj = item.funcargs.get("page")
    if page_obj and not page_obj.is_closed():
        try:
            allure.attach(
                page_obj.screenshot(full_page=True, timeout=10000),
                name="failure_screenshot_main",
                attachment_type=allure.attachment_type.PNG,
            )
        except Exception:
            pass

    context_obj = item.funcargs.get("context")
    if context_obj:
        for i, p in enumerate(context_obj.pages):
            if p != page_obj and not p.is_closed():
                try:
                    allure.attach(
                        p.screenshot(full_page=True, timeout=10000),
                        name=f"failure_screenshot_tab_{i}",
                        attachment_type=allure.attachment_type.PNG,
                    )
                except Exception:
                    pass


def _attach_videos(item):
    """Attach recorded videos from every page in the context to Allure."""
    context_obj = item.funcargs.get("context")
    if not context_obj:
        return

    for i, p in enumerate(context_obj.pages):
        if p.is_closed():
            continue
        try:
            video = p.video
            if video:
                path = video.path()
                p.close()                       # close page to flush the video
                if path and os.path.exists(path):
                    with open(path, "rb") as f:
                        allure.attach(
                            f.read(),
                            name=f"video_tab_{i}",
                            attachment_type=allure.attachment_type.WEBM,
                        )
        except Exception:
            pass
