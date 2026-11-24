
"""Curated occupational pathways for career discovery.

These are illustrative career profiles, not official
occupational standards or current labor-market statistics.
"""

CATALOG_VERSION = "1.0.0"

CAREER_CATALOG = (

    {
        "id": "legal_technology",
        "title": "Legal Technology Specialist",
        "category": "Legal & Technology",
        "description": (
            "Improve legal workflows through software, "
            "automation and information management."
        ),
        "core_skills": (
            "legal_support",
            "automation",
            "documentation",
            "process_improvement",
        ),
        "supporting_skills": (
            "python",
            "javascript",
            "legal_research",
            "ediscovery",
            "database_management",
        ),
        "search_titles": (
            "Legal Technology Specialist",
            "Legal Automation Specialist",
            "Legal Systems Analyst",
        ),
        "project": (
            "Build a document intake and legal "
            "workflow automation application."
        ),
    },

    {
        "id": "financial_crime",
        "title": "Financial Crime Analyst",
        "category": "Finance & Investigations",
        "description": (
            "Examine financial activity and investigate "
            "potential fraud or suspicious patterns."
        ),
        "core_skills": (
            "investigations",
            "risk_assessment",
            "financial_analysis",
            "compliance",
        ),
        "supporting_skills": (
            "bookkeeping",
            "reconciliation",
            "fraud_detection",
            "research",
            "data_analysis",
        ),
        "search_titles": (
            "Financial Crime Analyst",
            "Fraud Analyst",
            "AML Analyst",
        ),
        "project": (
            "Create a synthetic transaction investigation "
            "dashboard with explainable anomaly rules."
        ),
    },

    {
        "id": "regulatory_technology",
        "title": "Regulatory Technology Specialist",
        "category": "Compliance & Technology",
        "description": (
            "Use technology to support regulatory "
            "monitoring and compliance processes."
        ),
        "core_skills": (
            "compliance",
            "automation",
            "risk_assessment",
            "documentation",
        ),
        "supporting_skills": (
            "python",
            "sql",
            "data_analysis",
            "api_integration",
            "auditing",
        ),
        "search_titles": (
            "RegTech Analyst",
            "Compliance Systems Analyst",
            "Compliance Automation Specialist",
        ),
        "project": (
            "Build a versioned compliance requirements "
            "tracker with evidence and review controls."
        ),
    },

    {
        "id": "forensic_accounting_support",
        "title": "Forensic Accounting Associate",
        "category": "Finance & Investigations",
        "description": (
            "Support financial investigations through "
            "record examination and reconciliation."
        ),
        "core_skills": (
            "bookkeeping",
            "reconciliation",
            "financial_analysis",
            "investigations",
        ),
        "supporting_skills": (
            "auditing",
            "excel",
            "fraud_detection",
            "documentation",
            "research",
        ),
        "search_titles": (
            "Forensic Accounting Associate",
            "Forensic Accounting Assistant",
            "Financial Investigations Associate",
        ),
        "project": (
            "Prepare a fictional financial investigation "
            "with reconciliations and documented findings."
        ),
    },

    {
        "id": "ediscovery",
        "title": "eDiscovery Analyst",
        "category": "Legal & Data",
        "description": (
            "Support electronic evidence collection, "
            "processing, review and organization."
        ),
        "core_skills": (
            "ediscovery",
            "legal_support",
            "data_validation",
            "documentation",
        ),
        "supporting_skills": (
            "litigation_support",
            "database_management",
            "investigations",
            "quality_assurance",
            "sql",
        ),
        "search_titles": (
            "eDiscovery Analyst",
            "Litigation Technology Analyst",
            "Legal Data Specialist",
        ),
        "project": (
            "Build a synthetic document review workspace "
            "with tagging, search and audit history."
        ),
    },

    {
        "id": "business_systems",
        "title": "Business Systems Analyst",
        "category": "Operations & Technology",
        "description": (
            "Translate business needs into improved "
            "systems and operational workflows."
        ),
        "core_skills": (
            "business_operations",
            "process_improvement",
            "documentation",
            "data_analysis",
        ),
        "supporting_skills": (
            "sql",
            "automation",
            "project_management",
            "api_integration",
            "software_testing",
        ),
        "search_titles": (
            "Business Systems Analyst",
            "Business Process Analyst",
            "Business Applications Analyst",
        ),
        "project": (
            "Map a fictional business workflow and "
            "build an automated replacement."
        ),
    },

    {
        "id": "financial_systems",
        "title": "Financial Systems Analyst",
        "category": "Finance & Technology",
        "description": (
            "Improve accounting systems, financial "
            "workflows and data integrations."
        ),
        "core_skills": (
            "bookkeeping",
            "financial_reporting",
            "process_improvement",
            "data_validation",
        ),
        "supporting_skills": (
            "quickbooks",
            "sql",
            "api_integration",
            "automation",
            "reconciliation",
        ),
        "search_titles": (
            "Financial Systems Analyst",
            "Accounting Systems Specialist",
            "Finance Automation Analyst",
        ),
        "project": (
            "Build a synthetic accounting reconciliation "
            "tool with exception reporting."
        ),
    },

    {
        "id": "due_diligence",
        "title": "Due Diligence Analyst",
        "category": "Research & Risk",
        "description": (
            "Research organizations and evaluate "
            "documented commercial or compliance risks."
        ),
        "core_skills": (
            "research",
            "investigations",
            "due_diligence",
            "risk_assessment",
        ),
        "supporting_skills": (
            "background_screening",
            "compliance",
            "reporting",
            "documentation",
            "data_validation",
        ),
        "search_titles": (
            "Due Diligence Analyst",
            "Third Party Risk Analyst",
            "Corporate Research Analyst",
        ),
        "project": (
            "Create a fictional vendor risk assessment "
            "with traceable supporting evidence."
        ),
    },

    {
        "id": "quality_systems",
        "title": "Quality Systems Analyst",
        "category": "Quality & Operations",
        "description": (
            "Evaluate operational quality and improve "
            "process reliability."
        ),
        "core_skills": (
            "quality_assurance",
            "process_improvement",
            "documentation",
            "data_validation",
        ),
        "supporting_skills": (
            "quality_control",
            "auditing",
            "reporting",
            "data_analysis",
            "software_testing",
        ),
        "search_titles": (
            "Quality Systems Analyst",
            "Quality Operations Analyst",
            "Process Quality Specialist",
        ),
        "project": (
            "Develop a quality exception tracker "
            "with corrective-action reporting."
        ),
    },

    {
        "id": "people_analytics",
        "title": "People Analytics Analyst",
        "category": "Human Resources & Data",
        "description": (
            "Analyze workforce information to support "
            "human resources and operational decisions."
        ),
        "core_skills": (
            "human_resources",
            "data_analysis",
            "reporting",
            "workforce_planning",
        ),
        "supporting_skills": (
            "recruiting",
            "excel",
            "sql",
            "data_visualization",
            "payroll",
        ),
        "search_titles": (
            "People Analytics Analyst",
            "HR Data Analyst",
            "Workforce Analytics Specialist",
        ),
        "project": (
            "Build a workforce analytics dashboard "
            "using fictional, non-identifiable records."
        ),
    },

    {
        "id": "revenue_operations",
        "title": "Revenue Operations Analyst",
        "category": "Finance & Operations",
        "description": (
            "Improve revenue-related workflows, "
            "reporting and operational coordination."
        ),
        "core_skills": (
            "business_operations",
            "data_analysis",
            "reporting",
            "process_improvement",
        ),
        "supporting_skills": (
            "accounts_receivable",
            "client_relations",
            "excel",
            "automation",
            "financial_analysis",
        ),
        "search_titles": (
            "Revenue Operations Analyst",
            "Sales Operations Analyst",
            "Commercial Operations Analyst",
        ),
        "project": (
            "Build a fictional sales-to-payment "
            "pipeline and revenue exception dashboard."
        ),
    },

    {
        "id": "technical_documentation",
        "title": "Technical Documentation Specialist",
        "category": "Technology & Communication",
        "description": (
            "Translate complex systems and processes "
            "into clear, usable documentation."
        ),
        "core_skills": (
            "technical_writing",
            "documentation",
            "editing",
            "research",
        ),
        "supporting_skills": (
            "html",
            "git",
            "software_testing",
            "process_improvement",
            "ux_design",
        ),
        "search_titles": (
            "Technical Documentation Specialist",
            "Technical Writer",
            "Knowledge Management Specialist",
        ),
        "project": (
            "Create a complete documentation portal "
            "for an original software application."
        ),
    },

    {
        "id": "data_governance",
        "title": "Data Governance Analyst",
        "category": "Data & Compliance",
        "description": (
            "Support data quality, accountability "
            "and information management standards."
        ),
        "core_skills": (
            "data_validation",
            "compliance",
            "documentation",
            "database_management",
        ),
        "supporting_skills": (
            "sql",
            "quality_assurance",
            "risk_assessment",
            "auditing",
            "data_analysis",
        ),
        "search_titles": (
            "Data Governance Analyst",
            "Data Quality Analyst",
            "Information Governance Specialist",
        ),
        "project": (
            "Build a data dictionary and validation "
            "system for a synthetic business dataset."
        ),
    },

    {
        "id": "workflow_automation",
        "title": "Workflow Automation Specialist",
        "category": "Technology & Operations",
        "description": (
            "Reduce repetitive administrative work "
            "through reliable software automation."
        ),
        "core_skills": (
            "automation",
            "process_improvement",
            "api_integration",
            "documentation",
        ),
        "supporting_skills": (
            "python",
            "javascript",
            "sql",
            "business_operations",
            "software_testing",
        ),
        "search_titles": (
            "Workflow Automation Specialist",
            "Business Automation Analyst",
            "Process Automation Specialist",
        ),
        "project": (
            "Automate a fictional document-to-database "
            "workflow with human approval checkpoints."
        ),
    },

    {
        "id": "product_operations",
        "title": "Product Operations Specialist",
        "category": "Product & Operations",
        "description": (
            "Coordinate product processes, feedback "
            "and cross-functional improvements."
        ),
        "core_skills": (
            "business_operations",
            "project_management",
            "process_improvement",
            "documentation",
        ),
        "supporting_skills": (
            "data_analysis",
            "ux_design",
            "quality_assurance",
            "client_relations",
            "reporting",
        ),
        "search_titles": (
            "Product Operations Specialist",
            "Product Operations Analyst",
            "Product Coordinator",
        ),
        "project": (
            "Design a product feedback and feature "
            "prioritization workspace."
        ),
    },

)
