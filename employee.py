from calendar import monthrange
from datetime import date


def completed_service_months(hire_date, reference_date):

    if type(hire_date) is not date or type(reference_date) is not date:
        raise TypeError("invalid date type")

    if hire_date > reference_date:
        raise ValueError("hire date cannot be in the future")

    months = (reference_date.year - hire_date.year) * 12
    months += reference_date.month - hire_date.month

    last_day = monthrange(
        reference_date.year, reference_date.month
    )[1]

    anniversary_day = min(hire_date.day, last_day)

    if reference_date.day < anniversary_day:
        months -= 1

    return months


def rounded_service_years(months):

    if type(months) is not int:
        raise TypeError("months must be an integer")

    if months < 0:
        raise ValueError("months cannot be negative")

    years, remaining_months = divmod(months, 12)

    if remaining_months >= 6:
        return years + 1

    return years