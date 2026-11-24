
"""Versioned rules for Jobcat's listing intelligence engine."""

RULES_VERSION = "1.0.0"


DETECTIVE_RULES = (

    # =====================================
    # RECRUITMENT SAFETY
    # =====================================

    {
        "id": "upfront_payment",
        "category": "Recruitment safety",
        "title": "Potential upfront payment request",
        "severity": "high",
        "patterns": (
            r"\bpay (?:an? |the )?(?:application|registration|training) fee\b",
            r"\bupfront payment required\b",
            r"\bpurchase (?:your own |our )?equipment from us\b",
        ),
        "explanation": (
            "The listing contains language suggesting "
            "an applicant may be asked to pay money."
        ),
        "recommendation": (
            "Verify the employer independently before "
            "sending money or purchasing equipment."
        ),
    },

    {
        "id": "financial_transfer",
        "category": "Recruitment safety",
        "title": "Potential financial transfer request",
        "severity": "high",
        "patterns": (
            r"\bdeposit (?:a |the )?check\b",
            r"\btransfer funds on our behalf\b",
            r"\breceive and forward payments\b",
            r"\buse your personal bank account\b",
        ),
        "explanation": (
            "The listing references financial activities "
            "that may require additional verification."
        ),
        "recommendation": (
            "Do not transfer employer funds through "
            "your personal financial accounts."
        ),
    },

    {
        "id": "sensitive_information",
        "category": "Recruitment safety",
        "title": "Potential early sensitive data request",
        "severity": "high",
        "patterns": (
            r"\bsend your social security number\b",
            r"\bprovide your bank details to apply\b",
            r"\bsubmit your banking credentials\b",
        ),
        "explanation": (
            "The listing appears to request sensitive "
            "personal or financial information."
        ),
        "recommendation": (
            "Verify the employer and recruitment process "
            "before sharing sensitive information."
        ),
    },

    # =====================================
    # COMPENSATION
    # =====================================

    {
        "id": "commission_only",
        "category": "Compensation",
        "title": "Commission-only compensation",
        "severity": "moderate",
        "patterns": (
            r"\bcommission[- ]only\b",
            r"\b100\s*%\s*commission\b",
            r"\bno base salary\b",
            r"\bno guaranteed income\b",
        ),
        "explanation": (
            "The listing may offer variable compensation "
            "without guaranteed base pay."
        ),
        "recommendation": (
            "Ask about base compensation, expenses, "
            "commission structure and payment timing."
        ),
    },

    {
        "id": "income_promises",
        "category": "Compensation",
        "title": "Unusually strong income promises",
        "severity": "moderate",
        "patterns": (
            r"\bguaranteed six[- ]figure income\b",
            r"\bget rich quick\b",
            r"\bunlimited income with no experience\b",
            r"\bearn thousands per day\b",
        ),
        "explanation": (
            "The listing contains unusually strong "
            "earnings claims."
        ),
        "recommendation": (
            "Request written compensation terms and "
            "independently verifiable earnings information."
        ),
    },

    # =====================================
    # WORKLOAD AND BOUNDARIES
    # =====================================

    {
        "id": "constant_availability",
        "category": "Work-life boundaries",
        "title": "Potential constant availability",
        "severity": "moderate",
        "patterns": (
            r"\bavailable 24\s*/\s*7\b",
            r"\balways available\b",
            r"\bavailable around the clock\b",
            r"\bmust be available at all times\b",
        ),
        "explanation": (
            "The listing may expect availability "
            "outside conventional working hours."
        ),
        "recommendation": (
            "Clarify working hours, on-call duties, "
            "response expectations and overtime."
        ),
    },

    {
        "id": "extreme_pressure",
        "category": "Workload",
        "title": "Potential workload pressure",
        "severity": "moderate",
        "patterns": (
            r"\bwork under extreme pressure\b",
            r"\bextremely high[- ]pressure environment\b",
            r"\bmandatory unpaid overtime\b",
            r"\bwork until the job is done\b",
        ),
        "explanation": (
            "The wording may indicate demanding "
            "workload expectations."
        ),
        "recommendation": (
            "Ask about staffing levels, typical weekly "
            "hours and workload management."
        ),
    },

    {
        "id": "ambiguous_responsibilities",
        "category": "Role clarity",
        "title": "Potentially broad responsibilities",
        "severity": "low",
        "patterns": (
            r"\bwear many hats\b",
            r"\bwhatever it takes\b",
            r"\bno task is too small\b",
            r"\bjack of all trades\b",
        ),
        "explanation": (
            "The employer uses language that may suggest "
            "a broad or evolving scope of responsibility."
        ),
        "recommendation": (
            "Ask which responsibilities are central "
            "to the role and how priorities are managed."
        ),
    },

    # =====================================
    # EMPLOYMENT CULTURE
    # =====================================

    {
        "id": "culture_boundaries",
        "category": "Workplace culture",
        "title": "Culture language worth clarifying",
        "severity": "low",
        "patterns": (
            r"\bwe are (?:like )?a family\b",
            r"\bwork hard[, ]+play hard\b",
            r"\bno excuses\b",
        ),
        "explanation": (
            "The listing uses subjective workplace "
            "culture language."
        ),
        "recommendation": (
            "Ask how the organization handles boundaries, "
            "feedback, time off and employee expectations."
        ),
    },

    {
        "id": "urgency",
        "category": "Recruitment process",
        "title": "Potential recruitment pressure",
        "severity": "moderate",
        "patterns": (
            r"\baccept the offer immediately\b",
            r"\bno time to review the contract\b",
            r"\bpayment required today\b",
        ),
        "explanation": (
            "The listing contains language that may "
            "discourage careful review."
        ),
        "recommendation": (
            "Request sufficient time to verify the "
            "opportunity and review written terms."
        ),
    },

)


# =========================================
# POSITIVE LISTING SIGNALS
# =========================================

POSITIVE_RULES = (

    {
        "id": "flexibility",
        "title": "Flexible working arrangements mentioned",
        "patterns": (
            r"\bflexible working hours\b",
            r"\bflexible schedule\b",
            r"\bflexible work arrangements\b",
        ),
    },

    {
        "id": "paid_leave",
        "title": "Paid leave mentioned",
        "patterns": (
            r"\bpaid time off\b",
            r"\bpaid vacation\b",
            r"\bpaid parental leave\b",
        ),
    },

    {
        "id": "health_benefits",
        "title": "Health benefits mentioned",
        "patterns": (
            r"\bhealth insurance\b",
            r"\bmedical insurance\b",
            r"\bemployer[- ]paid healthcare\b",
        ),
    },

    {
        "id": "professional_development",
        "title": "Professional development mentioned",
        "patterns": (
            r"\bprofessional development budget\b",
            r"\btuition reimbursement\b",
            r"\bpaid professional training\b",
            r"\bcertification reimbursement\b",
        ),
    },

    {
        "id": "retirement",
        "title": "Retirement benefits mentioned",
        "patterns": (
            r"\b401\s*\(?k\)?\s+match\b",
            r"\bemployer retirement contribution\b",
            r"\bpension plan\b",
        ),
    },

    {
        "id": "accessibility",
        "title": "Recruitment accommodations mentioned",
        "patterns": (
            r"\breasonable accommodations\b",
            r"\baccessible recruitment process\b",
            r"\binterview accommodations\b",
        ),
    },

)


# =========================================
# INFORMATION TRANSPARENCY
# =========================================

INFORMATION_RULES = {

    "compensation": {
        "title": "Compensation",
        "patterns": (
            r"\$\s*\d[\d,]*(?:\.\d+)?",
            r"\b(?:USD|EUR|GBP|CAD)\s*\d",
            r"\b\d+(?:\.\d+)?\s*k\s*(?:-|–|to)\s*\d",
        ),
        "question": (
            "What is the base salary or hourly pay range?"
        ),
    },

    "working_hours": {
        "title": "Working hours",
        "patterns": (
            r"\b\d{1,2}\s*hours per week\b",
            r"\bmonday\s*(?:-|–|through|to)\s*friday\b",
            r"\bworking hours\b",
            r"\bwork schedule\b",
        ),
        "question": (
            "What are the expected working hours?"
        ),
    },

    "employment_type": {
        "title": "Employment arrangement",
        "patterns": (
            r"\bfull[- ]time\b",
            r"\bpart[- ]time\b",
            r"\bindependent contractor\b",
            r"\btemporary position\b",
            r"\bpermanent position\b",
            r"\b1099\b",
            r"\bw[- ]?2\b",
        ),
        "question": (
            "Is this permanent, temporary or contract employment?"
        ),
    },

    "work_arrangement": {
        "title": "Work arrangement",
        "patterns": (
            r"\bremote\b",
            r"\bhybrid\b",
            r"\bon[- ]site\b",
            r"\bin[- ]office\b",
        ),
        "question": (
            "Is the position remote, hybrid or on-site?"
        ),
    },

    "benefits": {
        "title": "Benefits",
        "patterns": (
            r"\bhealth insurance\b",
            r"\bpaid time off\b",
            r"\bretirement benefits\b",
            r"\b401\s*\(?k\)?\b",
            r"\bbenefits package\b",
        ),
        "question": (
            "Which benefits are included in the employment package?"
        ),
    },

    "responsibilities": {
        "title": "Responsibilities",
        "patterns": (
            r"\bresponsibilities\b",
            r"\bwhat you will do\b",
            r"\bkey duties\b",
            r"\byour role\b",
        ),
        "question": (
            "What are the primary responsibilities of this role?"
        ),
    },

}
