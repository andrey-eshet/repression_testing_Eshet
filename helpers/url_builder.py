"""
URL builder for Eshet Tours search result pages.
Constructs full URLs with dynamic date parameters.
"""

from urllib.parse import urlencode
from config import BASE_URL
from helpers.date_helper import get_formatted_dates


def build_search_url(path: str, params: dict, include_dates: bool = True) -> str:
    """
    Build a full search URL with optional dynamic dates.

    Args:
        path: URL path (e.g. /flights/searchresults)
        params: Query parameters dict
        include_dates: Whether to add startdate/enddate params

    Returns:
        Full URL string
    """
    if include_dates:
        startdate, enddate = get_formatted_dates()
        params.setdefault("startdate", startdate)
        params.setdefault("enddate", enddate)

    query = urlencode(params, safe="_-.")
    base = BASE_URL.rstrip("/")
    return f"{base}{path}?{query}"


# ---------------------------------------------------------------------------
# Single (1 adult) URL builders
# ---------------------------------------------------------------------------

def single_organized_url() -> str:
    return build_search_url(
        "/organized/searchresults",
        {"capacity": "1_0_0", "subject": "6"},
        include_dates=False,
    )


def single_vacation_packages_url() -> str:
    return build_search_url(
        "/flight-hotel/searchresults",
        {
            "origin": "53492",
            "destination": "50022",
            "r0": "1_",
            "subject": "27",
            "dealDates": "true",
        },
    )


def single_flights_url() -> str:
    return build_search_url(
        "/flights/searchresults",
        {
            "capacity": "1_0_0_0_0",
            "s0": "TLV-LON",
            "s1": "LON-TLV",
            "destination": "LON",
        },
    )


def single_hotels_abroad_url() -> str:
    return build_search_url(
        "/hotels/searchresults",
        {"destination": "50022", "r0": "1_"},
    )


def single_domestic_hotels_url() -> str:
    return build_search_url(
        "/domestichotels/searchresults",
        {"hotel": "5252", "area": "NET", "r0": "1_0_0"},
    )


def single_flight_hotel_url() -> str:
    return build_search_url(
        "/flight-hotel/searchresults",
        {
            "origin": "53492",
            "destination": "50022",
            "r0": "1_",
            "subject": "27",
            "isdynamicsearch": "true",
            "dealDates": "false",
        },
    )


def single_internal_flights_url() -> str:
    return build_search_url(
        "/internalflights/SearchResults",
        {"origin": "TLV", "destination": "ETM", "capacity": "1_0"},
    )


# ---------------------------------------------------------------------------
# Family (2 adults + child + infant) URL builders
# ---------------------------------------------------------------------------

def family_organized_url() -> str:
    return build_search_url(
        "/organized/searchresults",
        {"capacity": "2_1_1"},
        include_dates=False,
    )


def family_vacation_packages_url() -> str:
    return build_search_url(
        "/flight-hotel/searchresults",
        {
            "origin": "53492",
            "destination": "50022",
            "r0": "2_1-6",
            "subject": "27",
            "dealDates": "true",
        },
    )


def family_flights_url() -> str:
    return build_search_url(
        "/flights/searchresults",
        {
            "capacity": "2_1_1_0_0",
            "s0": "TLV-AMS",
            "s1": "AMS-TLV",
            "destination": "AMS",
        },
    )


def family_hotels_abroad_url() -> str:
    return build_search_url(
        "/hotels/searchresults",
        {"destination": "57746", "r0": "2_1-6"},
    )


def family_domestic_hotels_url() -> str:
    return build_search_url(
        "/domestichotels/searchresults",
        {"hotel": "5252", "area": "NET", "r0": "2_1_1"},
    )


def family_flight_hotel_url() -> str:
    return build_search_url(
        "/flight-hotel/searchresults",
        {
            "origin": "53492",
            "destination": "50560",
            "r0": "2_1-6",
            "subject": "27",
            "dealDates": "true",
        },
    )


def family_internal_flights_url() -> str:
    return build_search_url(
        "/internalflights/SearchResults",
        {"origin": "TLV", "destination": "ETM", "capacity": "2_1_1"},
    )
