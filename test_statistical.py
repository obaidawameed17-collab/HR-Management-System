import csv
import random
from datetime import date
from pathlib import Path

from employee import completed_service_months, rounded_service_years
from balance import earned_leave_days, remaining_leave_days
from leave import register_leave


service_months = [12, 18, 24, 36, 60, 72, 120, 125, 126, 240]
used_days = [0, 1, 2, 3, 5, 6, 8, 10, 15, 20]
requested_days = [1, 2, 3, 5, 7, 10, 14, 20, 30, 60]

reference_date = date(2026, 12, 19)

rng = random.Random(42)

results = []


for months in service_months:

    combinations = [
        (used, requested)
        for used in used_days
        for requested in requested_days
    ]

    selected = rng.sample(combinations, 60)

    for used, requested in selected:

        # Generate a hire date with the required service duration

        total_months = (
            reference_date.year * 12
            + reference_date.month - 1
            - months
        )

        year, month = divmod(total_months, 12)

        hire_date = date(year, month + 1, 19)

        # Expected results

        expected_earned = months * 3
        expected_rounded = (months + 6) // 12
        expected_before = expected_earned - used

        if requested <= expected_before:
            expected_decision = "ACCEPTED"
            expected_after = expected_before - requested
            expected_history = [
                {
                    "days": requested,
                    "date": reference_date.isoformat()
                }
            ]
        else:
            expected_decision = "REJECTED"
            expected_after = expected_before
            expected_history = []

        # Actual execution

        history = []

        actual_months = None
        actual_earned = None
        actual_rounded = None
        actual_before = None
        actual_after = None
        actual_decision = "ERROR"

        error_message = ""

        try:

            actual_months = completed_service_months(
                hire_date, reference_date
            )

            actual_earned = earned_leave_days(actual_months)

            actual_rounded = rounded_service_years(actual_months)

            actual_before = remaining_leave_days(
                actual_months, used
            )

            try:
                actual_after = register_leave(
                    actual_months,
                    used,
                    history,
                    requested,
                    reference_date
                )

                actual_decision = "ACCEPTED"

            except ValueError as error:

                actual_decision = "REJECTED"

                actual_after = remaining_leave_days(
                    actual_months,
                    used + sum(item["days"] for item in history)
                )

                if str(error) != "insufficient leave balance":
                    error_message = str(error)

        except Exception as error:
            error_message = str(error)

        # Compare expected and actual results

        passed = (
            actual_months == months
            and actual_earned == expected_earned
            and actual_rounded == expected_rounded
            and actual_before == expected_before
            and actual_decision == expected_decision
            and actual_after == expected_after
            and history == expected_history
            and not error_message
        )

        results.append({
            "case": len(results) + 1,
            "hire_date": hire_date.isoformat(),
            "reference_date": reference_date.isoformat(),
            "service_months": months,
            "used_days": used,
            "requested_days": requested,
            "actual_months": actual_months,
            "expected_earned": expected_earned,
            "actual_earned": actual_earned,
            "expected_rounded": expected_rounded,
            "actual_rounded": actual_rounded,
            "expected_before": expected_before,
            "actual_before": actual_before,
            "expected_decision": expected_decision,
            "actual_decision": actual_decision,
            "expected_after": expected_after,
            "actual_after": actual_after,
            "history_correct": history == expected_history,
            "result": "PASS" if passed else "FAIL",
            "error": error_message
        })


# Statistical analysis

total = len(results)

passed_count = sum(
    row["result"] == "PASS" for row in results
)

failed_count = total - passed_count

success_rate = passed_count / total * 100

pofod = failed_count / total

population = (
    len(service_months)
    * len(used_days)
    * len(requested_days)
)

accepted_count = sum(
    row["actual_decision"] == "ACCEPTED"
    for row in results
)

rejected_count = sum(
    row["actual_decision"] == "REJECTED"
    for row in results
)


# Save detailed results

output_file = Path(__file__).with_name(
    "statistical_results.csv"
)

with open(output_file, "w", newline="", encoding="utf-8") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=results[0].keys()
    )

    writer.writeheader()
    writer.writerows(results)


# Print results

print("=" * 45)
print("HR SYSTEM - STATISTICAL TESTING")
print("=" * 45)

print(f"Possible scenarios: {population}")
print(f"Executed scenarios: {total}")
print(f"Sample percentage: {total / population * 100:.2f}%")

print(f"Accepted requests: {accepted_count}")
print(f"Rejected requests: {rejected_count}")

print(f"Passed tests: {passed_count}")
print(f"Failed tests: {failed_count}")

print(f"Success rate: {success_rate:.2f}%")
print(f"Estimated POFOD: {pofod:.4f}")

print(f"Results saved to: {output_file.name}")
print("=" * 45)