import os
from copy import deepcopy
from datetime import date

import streamlit as st

from employee import completed_service_months, rounded_service_years
from balance import earned_leave_days, remaining_leave_days
from leave import register_leave
from storage import load_employees, load_demo_employees, save_employees


st.set_page_config(
    page_title="HR Management System",
    page_icon="👥",
    layout="wide"
)

today = date.today()

LOCAL_STORAGE = os.getenv("HR_LOCAL_SAVE") == "1"


def commit_changes(updated):
    if LOCAL_STORAGE:
        save_employees(updated)

    st.session_state.employees = updated


if "employees" not in st.session_state:
    try:
        if LOCAL_STORAGE:
            st.session_state.employees = load_employees()
        else:
            st.session_state.employees = load_demo_employees()

    except (OSError, ValueError) as error:
        st.error(str(error))
        st.stop()


employees = st.session_state.employees

st.title("HR Management System")
st.caption("Employee service and leave management")

if "notice" in st.session_state:
    st.success(st.session_state.pop("notice"))


# Sidebar

with st.sidebar:

    st.header("HR Management")
    st.write("Total employees:", len(employees))
    st.write("Current date:", today)

    if LOCAL_STORAGE:
        st.caption("Storage: Local JSON")
    else:
        st.caption("Storage: Temporary demo session")

    st.divider()

    confirm = st.checkbox("Confirm reset to demo data")

    if st.button("Reset data", disabled=not confirm):
        try:
            commit_changes(load_demo_employees())
            st.session_state.pop("selected_employee", None)
            st.session_state["notice"] = "Demo data restored"
            st.rerun()

        except (OSError, ValueError) as error:
            st.error(str(error))


dashboard, add_employee = st.tabs([
    "Employee dashboard",
    "Add employee"
])


# Employee dashboard

with dashboard:

    if not employees:
        st.info("No employees registered")

    else:

        employee_id = st.selectbox(
            "Select employee",
            options=list(employees.keys()),
            format_func=lambda key: (
                key + " - " + employees[key]["name"]
            ),
            key="selected_employee"
        )

        employee = employees[employee_id]

        hire_date = date.fromisoformat(employee["hire_date"])
        opening_used = employee["opening_used_days"]
        history = employee["history"]

        months = completed_service_months(hire_date, today)
        years, extra_months = divmod(months, 12)

        earned = earned_leave_days(months)

        used = opening_used + sum(
            record["days"] for record in history
        )

        balance = remaining_leave_days(months, used)
        rounded = rounded_service_years(months)

        st.subheader(employee["name"])

        st.write("Employee ID:", employee_id)
        st.write("Hire date:", hire_date)

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Actual service", f"{years}y {extra_months}m")
        col2.metric("Earned leave", f"{earned} days")
        col3.metric("Used leave", f"{used} days")
        col4.metric("Remaining balance", f"{balance} days")

        st.caption(
            f"Illustrative rounded service: {rounded} years "
            "(not used for leave calculation)"
        )

        st.divider()

        st.subheader("Register new leave")

        with st.form("register_leave_form"):

            days = st.number_input(
                "Requested leave days",
                min_value=1,
                value=1,
                step=1
            )

            submitted = st.form_submit_button(
                "Register leave"
            )

        if submitted:

            updated = deepcopy(employees)

            try:
                new_balance = register_leave(
                    months,
                    opening_used,
                    updated[employee_id]["history"],
                    days,
                    today
                )

                commit_changes(updated)

                st.session_state["notice"] = (
                    f"Leave registered successfully. "
                    f"Remaining balance: {new_balance} days"
                )

                st.rerun()

            except (ValueError, TypeError, OSError) as error:
                st.error(str(error))

        st.divider()

        st.subheader("Leave history")

        if history:
            st.dataframe(
                history,
                hide_index=True,
                use_container_width=True
            )
        else:
            st.info("No new leave records")


# Add employee

with add_employee:

    st.subheader("Register a new employee")

    with st.form("add_employee_form"):

        new_id = st.text_input("Employee ID", max_chars=20)
        new_name = st.text_input("Full name", max_chars=80)

        new_hire_date = st.date_input(
            "Hire date",
            value=today,
            min_value=date(1900, 1, 1),
            max_value=today
        )

        old_leaves = st.number_input(
            "Previously used leave days",
            min_value=0,
            step=1
        )

        added = st.form_submit_button("Add employee")

    if added:

        new_id = new_id.strip().upper()
        new_name = new_name.strip()

        try:

            if not new_id or not new_name:
                raise ValueError("ID and name are required")

            if new_id in employees:
                raise ValueError("Employee ID already exists")

            service = completed_service_months(
                new_hire_date,
                today
            )

            remaining_leave_days(service, old_leaves)

            updated = deepcopy(employees)

            updated[new_id] = {
                "name": new_name,
                "hire_date": new_hire_date.isoformat(),
                "opening_used_days": old_leaves,
                "history": []
            }

            commit_changes(updated)

            st.session_state["notice"] = "Employee added successfully"

            st.rerun()

        except (ValueError, TypeError, OSError) as error:
            st.error(str(error))