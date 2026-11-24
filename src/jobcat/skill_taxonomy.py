
"""Jobcat's versioned, locally maintained skill taxonomy."""

TAXONOMY_VERSION = "1.0.0"

SKILL_TAXONOMY = {

    "Accounting & Finance": {
        "bookkeeping": ["bookkeeping", "bookkeeper"],
        "accounts_payable": ["accounts payable"],
        "accounts_receivable": ["accounts receivable"],
        "payroll": ["payroll", "payroll processing"],
        "reconciliation": [
            "bank reconciliation",
            "account reconciliation",
            "reconciling accounts"
        ],
        "financial_reporting": ["financial reporting"],
        "budgeting": ["budgeting", "budget management"],
        "quickbooks": ["quickbooks", "quickbooks online"],
        "financial_analysis": ["financial analysis"],
        "auditing": ["auditing", "financial audit"]
    },

    "Technology & Engineering": {
        "python": ["python"],
        "javascript": ["javascript"],
        "typescript": ["typescript"],
        "swift": ["swift programming", "swift development"],
        "html": ["html", "html5"],
        "css": ["css", "css3"],
        "sql": ["sql"],
        "django": ["django"],
        "flask": ["flask"],
        "git": ["git", "github"],
        "api_integration": ["api integration", "rest api"],
        "automation": [
            "workflow automation",
            "process automation",
            "task automation"
        ],
        "software_testing": [
            "software testing",
            "unit testing",
            "integration testing"
        ],
        "cybersecurity": ["cybersecurity", "information security"],
        "database_management": ["database management"]
    },

    "Legal & Compliance": {
        "legal_research": ["legal research"],
        "legal_support": ["legal support", "paralegal"],
        "legal_writing": ["legal writing", "legal drafting"],
        "ediscovery": ["ediscovery", "e-discovery"],
        "litigation_support": ["litigation support"],
        "compliance": ["regulatory compliance", "compliance"],
        "contract_management": ["contract management"],
        "contract_review": ["contract review"],
        "investigations": [
            "investigations",
            "investigative research"
        ],
        "background_screening": [
            "background checks",
            "background screening",
            "background investigations"
        ],
        "risk_assessment": ["risk assessment"],
        "fraud_detection": ["fraud detection", "fraud investigation"],
        "due_diligence": ["due diligence"]
    },

    "Operations & Management": {
        "project_management": [
            "project management",
            "project coordination"
        ],
        "business_operations": ["business operations"],
        "process_improvement": ["process improvement"],
        "quality_assurance": ["quality assurance"],
        "quality_control": ["quality control"],
        "team_management": ["team management", "staff supervision"],
        "inventory_management": ["inventory management"],
        "vendor_management": ["vendor management"],
        "logistics": ["logistics", "supply chain"],
        "strategic_planning": ["strategic planning"]
    },

    "Human Resources": {
        "recruiting": ["recruiting", "recruitment"],
        "talent_acquisition": ["talent acquisition"],
        "onboarding": ["employee onboarding", "onboarding"],
        "employee_relations": ["employee relations"],
        "human_resources": ["human resources"],
        "candidate_screening": ["candidate screening"],
        "interviewing": ["candidate interviewing"],
        "workforce_planning": ["workforce planning"]
    },

    "Data & Research": {
        "data_analysis": ["data analysis", "data analytics"],
        "data_entry": ["data entry"],
        "data_visualization": ["data visualization"],
        "research": ["research methods", "research experience"],
        "reporting": ["report preparation", "report writing"],
        "excel": ["microsoft excel", "excel spreadsheets"],
        "data_validation": ["data validation"],
        "documentation": ["technical documentation"]
    },

    "Creative & Communication": {
        "technical_writing": ["technical writing"],
        "copywriting": ["copywriting"],
        "editing": ["copy editing", "proofreading"],
        "graphic_design": ["graphic design"],
        "ux_design": ["ux design", "user experience design"],
        "ui_design": ["ui design", "user interface design"],
        "customer_service": ["customer service"],
        "client_relations": ["client relations"],
        "negotiation": ["contract negotiation", "negotiation"]
    }

}


TRANSFERABLE_SKILLS = {

    "bookkeeping": [
        "Financial record management",
        "Numerical accuracy"
    ],

    "reconciliation": [
        "Discrepancy identification",
        "Financial verification"
    ],

    "investigations": [
        "Evidence evaluation",
        "Analytical research"
    ],

    "background_screening": [
        "Information verification",
        "Risk identification"
    ],

    "quality_assurance": [
        "Process evaluation",
        "Error identification"
    ],

    "recruiting": [
        "Qualification assessment",
        "Stakeholder communication"
    ],

    "project_management": [
        "Task prioritization",
        "Resource coordination"
    ],

    "compliance": [
        "Policy interpretation",
        "Regulatory awareness"
    ],

    "automation": [
        "Workflow optimization",
        "Systems thinking"
    ],

    "data_analysis": [
        "Pattern recognition",
        "Evidence-based reasoning"
    ],

    "legal_research": [
        "Document interpretation",
        "Structured research"
    ],

    "technical_writing": [
        "Information organization",
        "Complex concept communication"
    ]

}
