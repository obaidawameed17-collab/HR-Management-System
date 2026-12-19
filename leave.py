from datetime import date
from balance import remaining_leave_days


def register_leave(months, opening_used_days, history, days, leave_date):

    if type(days) is not int:
        raise TypeError("leave days must be an integer")

    if days <= 0:
        raise ValueError("leave days must be positive")

    if type(leave_date) is not date:
        raise TypeError("invalid date")

    remaining_leave_days(months, opening_used_days)

    used_days = opening_used_days + sum(
        record["days"] for record in history
    )

    new_balance = remaining_leave_days(months, used_days + days)

    history.append({
        "days": days,
        "date": leave_date.isoformat()
    })

    return new_balance