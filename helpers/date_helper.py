"""
Dynamic date calculation for Eshet Tours regression tests.
Calculates check-in (Sunday) and check-out (Thursday/Friday) dates.
"""

from datetime import date, timedelta


def get_next_sunday(start: date) -> date:
    """Find the nearest Sunday on or after the given date."""
    days_ahead = 6 - start.weekday()  # Sunday = weekday 6
    if days_ahead < 0:
        days_ahead += 7
    return start + timedelta(days=days_ahead)


def get_search_dates(nights: int = 4) -> tuple[date, date]:
    """
    Calculate dynamic search dates.

    Rules:
    - startdate: today + 14..16 days, must land on Sunday (weekday 6)
    - enddate: startdate + nights (default 4 = Thursday)

    Returns:
        (startdate, enddate) as date objects
    """
    today = date.today()
    earliest = today + timedelta(days=14)

    if earliest.weekday() == 6:
        startdate = earliest
    else:
        startdate = get_next_sunday(earliest)

    enddate = startdate + timedelta(days=nights)
    return startdate, enddate


def format_date(d: date) -> str:
    """Format date as DD.MM.YYYY for URL parameters."""
    return d.strftime("%d.%m.%Y")


def get_formatted_dates(nights: int = 4) -> tuple[str, str]:
    """
    Get formatted date strings ready for URL insertion.

    Returns:
        (startdate_str, enddate_str) in DD.MM.YYYY format
    """
    startdate, enddate = get_search_dates(nights)
    return format_date(startdate), format_date(enddate)
