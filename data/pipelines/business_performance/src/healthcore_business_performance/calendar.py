"""Ratified synthetic public references, not actual HealthCore clinic holidays."""
from datetime import UTC, date, datetime, timedelta

from healthcore_business_performance.scheduler import CalendarUnavailable

HOLIDAYS = {
    'US': frozenset(date.fromisoformat(value) for value in (
        '2027-01-01', '2027-01-18', '2027-02-15', '2027-05-31', '2027-06-18',
        '2027-07-05', '2027-09-06', '2027-10-11', '2027-11-11', '2027-11-25',
        '2027-12-24', '2027-12-31')),
    'UK': frozenset(date.fromisoformat(value) for value in (
        '2027-01-01', '2027-03-26', '2027-03-29', '2027-05-03', '2027-05-31',
        '2027-08-30', '2027-12-27', '2027-12-28')),
}


def monthly_deadlines(month):
    if month.year != 2027 or month.day != 1:
        raise CalendarUnavailable('CALENDAR_YEAR_UNAVAILABLE')
    deadlines = {}
    for country, holidays in HOLIDAYS.items():
        working = month
        while working.weekday() >= 5 or working in holidays:
            working += timedelta(days=1)
        deadlines[country] = datetime(working.year, working.month, working.day, 9, tzinfo=UTC)
    return dict(regional=deadlines, global_deadline=min(deadlines.values()))
