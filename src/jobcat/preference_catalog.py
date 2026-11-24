
"""Versioned personal career preference definitions."""

PREFERENCE_VERSION = "1.0.0"

WORK_ARRANGEMENTS = {
    "any": "Any work arrangement",
    "remote": "Remote",
    "hybrid": "Hybrid",
    "onsite": "On-site",
}

EMPLOYMENT_TYPES = {
    "full_time": "Full-time",
    "part_time": "Part-time",
    "contract": "Contract",
    "temporary": "Temporary",
    "freelance": "Freelance",
    "internship": "Internship",
}

PRIORITIES = {
    "professional_growth": "Professional growth",
    "flexible_schedule": "Flexible schedule",
    "health_insurance": "Health insurance",
    "paid_time_off": "Paid time off",
    "retirement": "Retirement benefits",
    "professional_development": "Professional development",
    "work_life_balance": "Work-life balance",
    "job_stability": "Job stability",
    "autonomy": "Professional autonomy",
    "meaningful_work": "Meaningful work",
}

DEALBREAKERS = {
    "upfront_payment": "Upfront payments",
    "commission_only": "Commission-only compensation",
    "constant_availability": "Constant availability",
    "unpaid_trial": "Unpaid trial work",
    "unclear_compensation": "Unclear compensation",
    "mandatory_overtime": "Mandatory overtime",
    "financial_transfer": "Personal financial transfers",
}

CURRENCIES = {
    "USD": "US Dollar",
    "EUR": "Euro",
    "GBP": "British Pound",
    "CAD": "Canadian Dollar",
    "AUD": "Australian Dollar",
}

PREFERENCE_LEVELS = {
    "preferred": "Preferred",
    "required": "Required",
}

DEFAULT_PREFERENCES = {
    "minimum_salary": None,
    "currency": "USD",
    "salary_level": "preferred",
    "work_arrangement": "any",
    "arrangement_level": "preferred",
    "maximum_weekly_hours": None,
    "hours_level": "preferred",
    "employment_types": [],
    "employment_level": "preferred",
    "priorities": [],
    "dealbreakers": [],
    "notes": "",
}
