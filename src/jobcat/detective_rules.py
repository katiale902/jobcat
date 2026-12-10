
"""Versioned rules for Jobcat's listing intelligence engine."""

RULES_VERSION = "1.2.0"

# Each warning rule has a kind:
#   "scam"      - a recruitment fraud warning sign
#   "workplace" - a legitimate-job concern worth clarifying (pay model,
#                 hours, culture), not evidence of fraud
RULE_KINDS = ("scam", "workplace")


DETECTIVE_RULES = (

    # =====================================
    # RECRUITMENT SAFETY
    # =====================================

    {
        "id": "upfront_payment",
        "kind": "scam",
        "category": "Recruitment safety",
        "title": "Potential upfront payment request",
        "severity": "high",
        "patterns": (
            r"\bpay (?:an? |the )?(?:application|registration|training|onboarding|processing|placement) fee\b",
            r"\b(?:application|registration|training|onboarding|processing|placement|starter kit) fee (?:of \$?\d[\d,.]* )?(?:is |will be )?(?:required|due|payable)\b",
            r"\b(?:one-time|refundable) (?:\$\d[\d,.]* )?(?:fee|deposit)\b",
            r"\bupfront payment required\b",
            r"\bpay for (?:your )?(?:own )?(?:training|training materials|starter kit|background check|equipment|software license)\b",
            r"\bpurchase (?:your own |our )?equipment from us\b",
            r"\b(?:buy|purchase) (?:your )?(?:equipment|supplies|laptop) from (?:our|an?) (?:approved|preferred|designated) vendor\b",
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
        "kind": "scam",
        "category": "Recruitment safety",
        "title": "Potential financial transfer request",
        "severity": "high",
        "patterns": (
            r"\bdeposit (?:a |the )?check\b",
            r"\b(?:mail|send) you a (?:check|cheque)\b[^.!?\n]{0,60}\b(?:buy|purchase|equipment|supplies|vendor)\b",
            r"\b(?:send|return|wire|transfer) (?:back )?the (?:remainder|difference|excess|rest)\b[^.!?\n]{0,40}\b(?:Zelle|Cash ?App|Venmo|PayPal|wire transfer|Western Union|MoneyGram|bitcoin|gift cards?)\b",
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
        "kind": "scam",
        "category": "Recruitment safety",
        "title": "Potential early sensitive data request",
        "severity": "high",
        "patterns": (
            r"\bsend your social security number\b",
            r"\bprovide your bank details to apply\b",
            r"\bsubmit your banking credentials\b",
            r"\b(?:send|provide|submit|share|email|text) (?:us |me )?(?:your |a copy of your |a photo of your )?(?:SSN|social security (?:number|card))\b",
            r"\b(?:send|provide|submit|share|email|text) (?:us |me )?(?:your )?(?:bank account|routing) (?:and routing )?(?:number|details|information)\b",
            r"\b(?:SSN|social security number|bank (?:account|details)|routing number|photo of your (?:ID|driver'?s license|passport))\b[^.!?\n]{0,60}\bbefore (?:the|your|an|any) (?:interview|offer)\b",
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

    {
        "id": "off_platform_interview",
        "kind": "scam",
        "category": "Recruitment safety",
        "title": "Interview moved to a chat app",
        "severity": "high",
        "patterns": (
            r"\b(?:interview|interviews|screening)[^.!?\n]{0,60}\b(?:on|via|through|over) (?:Telegram|WhatsApp|Signal|Wickr|Google Hangouts|Hangouts|Skype chat|text message)\b",
            r"\b(?:add|contact|message|text) (?:our |the )?(?:hiring manager|recruiter|HR|supervisor)[^.!?\n]{0,40}\b(?:on|via) (?:Telegram|WhatsApp|Signal|Wickr)\b",
            r"\bno (?:phone|video) (?:call|interview)s? (?:needed|required)\b",
        ),
        "explanation": (
            "Legitimate employers rarely interview through "
            "text-only chat apps. Moving a hiring conversation "
            "to Telegram, WhatsApp or similar apps is a common "
            "pattern in job scams."
        ),
        "recommendation": (
            "Ask for a video or phone interview and confirm the "
            "recruiter through the employer's official website "
            "or main phone number."
        ),
    },

    {
        "id": "gift_cards",
        "kind": "scam",
        "category": "Recruitment safety",
        "title": "Asked to buy gift cards",
        "severity": "high",
        "patterns": (
            r"\b(?:you (?:will|would|must|need to|may need to)|asked to|task (?:is|will be) to|required to) (?:buy|purchase) (?:\w+ )?gift cards?\b",
            r"\b(?:buy|purchase) (?:\w+ )?gift cards? (?:for|on behalf of) (?:our |the )?(?:clients|company|us|manager|supervisor|CEO|office)\b",
            r"\bsend (?:us |me )?(?:the )?(?:gift card )?codes\b",
        ),
        "explanation": (
            "Employers do not ask staff to buy gift cards and send "
            "the codes. Gift card payments are hard to trace or "
            "reverse, which is why they are common in job scams."
        ),
        "recommendation": (
            "Do not buy gift cards for an employer, even with a "
            "promise of reimbursement."
        ),
    },

    {
        "id": "crypto_payment",
        "kind": "scam",
        "category": "Compensation",
        "title": "Pay offered in cryptocurrency",
        "severity": "moderate",
        "patterns": (
            r"\b(?:get paid|paid|pay you|salary|wages)[^.!?\n]{0,20}\b(?:in|via|with) (?:bitcoin|BTC|USDT|crypto(?:currency)?|ethereum)\b",
        ),
        "explanation": (
            "Wages paid in cryptocurrency are unusual and hard to "
            "recover if something goes wrong. Some legitimate "
            "crypto companies offer it as an option."
        ),
        "recommendation": (
            "Ask whether standard payroll in your currency is "
            "available and how taxes are withheld."
        ),
    },

    {
        "id": "reshipping",
        "kind": "scam",
        "category": "Recruitment safety",
        "title": "Package reshipping duties",
        "severity": "high",
        "patterns": (
            r"\b(?:package |parcel )?reshipping (?:coordinator|agent|manager|assistant|specialist|inspector|job|position|role)\b",
            r"\bpackage (?:forwarding|reshipping) (?:job|position|role|work)\b",
            r"\breceive (?:packages|parcels|merchandise) (?:at|to) your (?:home|address|residence)\b",
            r"\b(?:relabel|repackage) (?:them|packages|parcels|the items)\b[^.!?\n]{0,60}\b(?:forward|ship|send)\b",
        ),
        "explanation": (
            "Receiving and forwarding packages from home is a "
            "common way to move goods bought with stolen "
            "payment details."
        ),
        "recommendation": (
            "Verify the company independently. Do not accept or "
            "forward packages for an employer you have not "
            "confirmed."
        ),
    },

    {
        "id": "home_clerical_role",
        "kind": "scam",
        "category": "Recruitment safety",
        "title": "Home-based clerical role",
        "severity": "moderate",
        "patterns": (
            r"\b(?:home[- ]based|work from home|work-from-home)\b[^.!?\n]{0,80}\b(?:data entry|typist|clerk|clerical|payroll)\b",
            r"\b(?:data entry|typist|clerk|clerical)\b[^.!?\n]{0,80}\b(?:home[- ]based|work from home)\b",
        ),
        "explanation": (
            "Home-based data entry, typing and payroll clerk roles are "
            "among the most common fake job postings. Many genuine "
            "remote roles exist, so this is a prompt to verify, not a "
            "verdict."
        ),
        "recommendation": (
            "Find the role on the employer's own careers site and "
            "confirm how you would be paid before sharing personal "
            "details."
        ),
    },

    {
        "id": "personal_email_contact",
        "kind": "scam",
        "category": "Recruitment process",
        "title": "Recruiter uses a personal email address",
        "severity": "low",
        "patterns": (
            r"(?<![\w.+-])[\w.+-]{1,64}@(?:gmail|yahoo|outlook|hotmail|aol|proton(?:mail)?|icloud)\.(?:com|me)\b",
        ),
        "explanation": (
            "Hiring contacts at established employers usually "
            "use a company email domain. A free personal address "
            "is not proof of fraud but is worth checking."
        ),
        "recommendation": (
            "Confirm the contact on the employer's official "
            "careers page before sending documents."
        ),
    },

    # =====================================
    # COMPENSATION
    # =====================================

    {
        "id": "commission_only",
        "kind": "workplace",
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
        "kind": "scam",
        "category": "Compensation",
        "title": "Unusually strong income promises",
        "severity": "moderate",
        "patterns": (
            r"\bguaranteed six[- ]figure income\b",
            r"\bget rich quick\b",
            r"\bunlimited income with no experience\b",
            r"\bearn thousands per day\b",
            r"\bearn (?:up to |over )?\$\s?\d[\d,]*\+? (?:per|a|every) (?:day|week)\b[^.!?\n]{0,60}\b(?:no experience|from (?:your )?(?:home|phone))\b",
            r"\bno experience (?:needed|required|necessary)\b[^.!?\n]{0,60}\$\s?\d[\d,]* (?:per|a|every) (?:day|week)\b",
            r"\bearn (?:up to |over |as much as )?\$\s?\d[\d,]*(?:\s*(?:-|–|to)\s*\$?\s?\d[\d,]*)?\+? ?(?:daily|per day|a day)\b",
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
        "kind": "workplace",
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
        "kind": "workplace",
        "category": "Workload",
        "title": "Potential workload pressure",
        "severity": "moderate",
        "patterns": (
            r"\bwork under extreme pressure\b",
            r"\bextremely high[- ]pressure environment\b",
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
        "id": "mandatory_overtime",
        "kind": "workplace",
        "category": "Workload",
        "title": "Mandatory overtime",
        "severity": "moderate",
        "patterns": (
            r"\bmandatory (?:unpaid )?overtime\b",
            r"\bovertime (?:is )?(?:mandatory|required|expected)\b",
            r"\b(?:must|required to|expected to) work overtime\b",
            r"\bunpaid overtime\b",
        ),
        "explanation": (
            "The listing says overtime is required rather "
            "than occasional or voluntary."
        ),
        "recommendation": (
            "Ask how often overtime happens, whether it is "
            "paid and how much notice is given."
        ),
    },

    {
        "id": "unpaid_trial",
        "kind": "workplace",
        "category": "Compensation",
        "title": "Unpaid trial work",
        "severity": "moderate",
        "patterns": (
            r"\bunpaid (?:trial|test|probation(?:ary)?)(?: period| shift| day| week| project| task)?\b",
            r"\b(?:trial|test) (?:shift|day|week|project|task)s? (?:is |are )?(?:unpaid|not paid|without pay)\b",
            r"\bfree (?:sample|test) (?:work|project|task)\b",
        ),
        "explanation": (
            "The listing asks for work before hiring "
            "without pay."
        ),
        "recommendation": (
            "Ask whether trial work is paid, how long it "
            "lasts and who owns what you produce."
        ),
    },

    {
        "id": "ambiguous_responsibilities",
        "kind": "workplace",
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
        "kind": "workplace",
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
        "kind": "scam",
        "category": "Recruitment process",
        "title": "Potential recruitment pressure",
        "severity": "moderate",
        "patterns": (
            r"\baccept the offer immediately\b",
            r"\bno time to review the contract\b",
            r"\bpayment required today\b",
            r"\b(?:must|need to) (?:respond|reply|accept|decide) within (?:\d+|one|two|24|48) (?:hours?|minutes)\b",
            r"\bonly \d+ (?:spots|positions|seats) left\b",
            r"\b(?:urgently (?:hiring|needed|required|looking)|urgent(?:ly)? (?:requirement|opening|vacancy|position))\b",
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
