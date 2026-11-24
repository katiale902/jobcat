
"""Validation for personal career preferences."""

from copy import deepcopy

from .jobs import JobcatError

from .preference_catalog import (
    DEFAULT_PREFERENCES,
    WORK_ARRANGEMENTS,
    EMPLOYMENT_TYPES,
    PRIORITIES,
    DEALBREAKERS,
    CURRENCIES,
    PREFERENCE_LEVELS,
    PREFERENCE_VERSION,
)


MAX_SALARY = 100_000_000
MAX_WEEKLY_HOURS = 168
MAX_NOTES_LENGTH = 2000


def default_preferences():
    return deepcopy(DEFAULT_PREFERENCES)


def validate_choice(value, allowed, field):

    if not isinstance(value, str):
        raise JobcatError(
            f"Invalid value for {field}."
        )

    if value not in allowed:
        raise JobcatError(
            f"Invalid selection for {field}."
        )

    return value


def validate_number(value, minimum, maximum, field):

    if value is None or value == "":
        return None

    if isinstance(value, bool):
        raise JobcatError(
            f"Invalid number for {field}."
        )

    if isinstance(value, str):

        value = value.strip()

        if (
            not value.isascii()
            or not value.isdecimal()
            or len(value) > 10
        ):
            raise JobcatError(
                f"{field} must be a whole number."
            )

        value = int(value)

    if not isinstance(value, int):
        raise JobcatError(
            f"{field} must be a whole number."
        )

    if not minimum <= value <= maximum:
        raise JobcatError(
            f"{field} must be between "
            f"{minimum} and {maximum}."
        )

    return value


def validate_multiple(values, allowed, field):

    if not isinstance(values, (list, tuple)):
        raise JobcatError(
            f"Invalid selections for {field}."
        )

    if len(values) > len(allowed):
        raise JobcatError(
            f"Too many selections for {field}."
        )

    result = []

    for value in values:

        validated = validate_choice(
            value,
            allowed,
            field,
        )

        if validated not in result:
            result.append(validated)

    return result


def validate_preferences(preferences):

    if not isinstance(preferences, dict):
        raise JobcatError(
            "Invalid career preferences."
        )

    unknown = (
        set(preferences)
        - set(DEFAULT_PREFERENCES)
    )

    if unknown:
        raise JobcatError(
            "Unknown career preference fields."
        )

    data = default_preferences()
    data.update(preferences)

    notes = data["notes"]

    if not isinstance(notes, str):
        raise JobcatError(
            "Preference notes must be text."
        )

    notes = notes.strip()

    if len(notes) > MAX_NOTES_LENGTH:
        raise JobcatError(
            "Preference notes cannot exceed "
            "2,000 characters."
        )

    return {

        "minimum_salary": validate_number(
            data["minimum_salary"],
            0,
            MAX_SALARY,
            "Minimum annual salary",
        ),

        "currency": validate_choice(
            data["currency"],
            CURRENCIES,
            "Currency",
        ),

        "salary_level": validate_choice(
            data["salary_level"],
            PREFERENCE_LEVELS,
            "Salary importance",
        ),

        "work_arrangement": validate_choice(
            data["work_arrangement"],
            WORK_ARRANGEMENTS,
            "Work arrangement",
        ),

        "arrangement_level": validate_choice(
            data["arrangement_level"],
            PREFERENCE_LEVELS,
            "Work arrangement importance",
        ),

        "maximum_weekly_hours": validate_number(
            data["maximum_weekly_hours"],
            1,
            MAX_WEEKLY_HOURS,
            "Maximum weekly hours",
        ),

        "hours_level": validate_choice(
            data["hours_level"],
            PREFERENCE_LEVELS,
            "Working hours importance",
        ),

        "employment_types": validate_multiple(
            data["employment_types"],
            EMPLOYMENT_TYPES,
            "Employment types",
        ),

        "employment_level": validate_choice(
            data["employment_level"],
            PREFERENCE_LEVELS,
            "Employment type importance",
        ),

        "priorities": validate_multiple(
            data["priorities"],
            PRIORITIES,
            "Professional priorities",
        ),

        "dealbreakers": validate_multiple(
            data["dealbreakers"],
            DEALBREAKERS,
            "Deal-breakers",
        ),

        "notes": notes,
    }


def summarize_preferences(preferences):

    data = validate_preferences(preferences)

    active = []

    if data["minimum_salary"] is not None:
        active.append("minimum_salary")

    if data["work_arrangement"] != "any":
        active.append("work_arrangement")

    if data["maximum_weekly_hours"] is not None:
        active.append("maximum_weekly_hours")

    if data["employment_types"]:
        active.append("employment_types")

    required = []

    field_levels = {
        "minimum_salary": "salary_level",
        "work_arrangement": "arrangement_level",
        "maximum_weekly_hours": "hours_level",
        "employment_types": "employment_level",
    }

    for field in active:

        if data[field_levels[field]] == "required":
            required.append(field)

    return {
        "version": PREFERENCE_VERSION,
        "configured": bool(
            active
            or data["priorities"]
            or data["dealbreakers"]
        ),
        "active_preferences": active,
        "required_preferences": required,
        "active_count": len(active),
        "required_count": len(required),
        "priority_count": len(data["priorities"]),
        "dealbreaker_count": len(data["dealbreakers"]),
    }


def preferences_from_form(form):

    return validate_preferences({

        "minimum_salary": form.get(
            "minimum_salary", ""
        ),

        "currency": form.get(
            "currency", "USD"
        ),

        "salary_level": form.get(
            "salary_level", "preferred"
        ),

        "work_arrangement": form.get(
            "work_arrangement", "any"
        ),

        "arrangement_level": form.get(
            "arrangement_level", "preferred"
        ),

        "maximum_weekly_hours": form.get(
            "maximum_weekly_hours", ""
        ),

        "hours_level": form.get(
            "hours_level", "preferred"
        ),

        "employment_types": form.getlist(
            "employment_types"
        ),

        "employment_level": form.get(
            "employment_level", "preferred"
        ),

        "priorities": form.getlist(
            "priorities"
        ),

        "dealbreakers": form.getlist(
            "dealbreakers"
        ),

        "notes": form.get(
            "notes", ""
        ),

    })
