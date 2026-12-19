LEAVE_PER_MONTH = 3


def earned_leave_days(months):

    if type(months) is not int:
        raise TypeError("months must be an integer")

    if months < 0:
        raise ValueError("months cannot be negative")

    return months * LEAVE_PER_MONTH


def remaining_leave_days(months, used_days):

    earned = earned_leave_days(months)

    if type(used_days) is not int:
        raise TypeError("leave days must be an integer")

    if used_days < 0:
        raise ValueError("leave days cannot be negative")

    if used_days > earned:
        raise ValueError("insufficient leave balance")

    return earned - used_days