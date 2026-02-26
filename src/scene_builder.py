"""Programmatically generates scene YAML files for DLP dataset creation.

Creates 25 scenes per category (275 total) with diverse personas,
document types, and realistic data leakage scenarios.
"""

import random
from pathlib import Path

import yaml
from faker import Faker


# ---------------------------------------------------------------------------
# Category configurations
# ---------------------------------------------------------------------------

CATEGORIES = {
    "general_pii": {
        "entity_types": [
            "person_name", "email", "phone_number", "address",
            "date_of_birth", "ip_address", "username", "password",
        ],
        "regulations": ["GDPR", "CCPA"],
        "doc_types": [
            ("email", "eml"), ("csv", "csv"), ("memo", "txt"),
            ("chat", "txt"), ("letter", "txt"), ("log", "txt"),
            ("json_api", "txt"), ("docx", "docx"), ("xlsx", "xlsx"),
        ],
        "subcategories": [
            "hr_leak", "customer_data", "employee_pii",
            "credential_exposure", "data_export",
        ],
        "roles": [
            ("HR Manager", "Human Resources"),
            ("IT Administrator", "Information Technology"),
            ("Customer Service Representative", "Customer Support"),
            ("Marketing Analyst", "Marketing"),
            ("Sales Manager", "Sales"),
        ],
    },
    "us_pii": {
        "entity_types": [
            "person_name", "ssn", "ein", "itin", "us_drivers_license",
            "us_passport", "email", "phone_number", "address",
            "date_of_birth",
        ],
        "regulations": ["CCPA", "GLBA", "FERPA"],
        "doc_types": [
            ("email", "eml"), ("csv", "csv"), ("memo", "txt"),
            ("letter", "txt"), ("docx", "docx"), ("xlsx", "xlsx"),
        ],
        "subcategories": [
            "tax_document", "employment_verification", "insurance_claim",
            "government_form", "background_check",
        ],
        "roles": [
            ("Tax Preparer", "Finance"),
            ("HR Generalist", "Human Resources"),
            ("Claims Adjuster", "Insurance"),
            ("Government Clerk", "Administration"),
            ("Background Investigator", "Security"),
        ],
    },
    "uk_pii": {
        "entity_types": [
            "person_name", "nino", "nhs_number", "uk_passport",
            "uk_driving_licence", "email", "phone_number", "address",
            "date_of_birth",
        ],
        "regulations": ["UK_GDPR", "DPA_2018"],
        "doc_types": [
            ("email", "eml"), ("csv", "csv"), ("memo", "txt"),
            ("letter", "txt"), ("docx", "docx"), ("xlsx", "xlsx"),
        ],
        "subcategories": [
            "benefits_claim", "nhs_referral", "employment_record",
            "passport_application", "tax_filing",
        ],
        "roles": [
            ("Benefits Advisor", "Social Services"),
            ("NHS Administrator", "Healthcare"),
            ("Payroll Officer", "Finance"),
            ("Passport Officer", "Home Office"),
            ("Tax Analyst", "HMRC"),
        ],
    },
    "france_pii": {
        "entity_types": [
            "person_name", "nir", "cni", "french_passport", "email",
            "phone_number", "address", "date_of_birth",
        ],
        "regulations": ["GDPR", "CNIL"],
        "doc_types": [
            ("email", "eml"), ("csv", "csv"), ("memo", "txt"),
            ("letter", "txt"), ("docx", "docx"), ("xlsx", "xlsx"),
        ],
        "subcategories": [
            "social_security_claim", "id_verification",
            "healthcare_enrollment", "tax_declaration",
            "employment_contract",
        ],
        "roles": [
            ("Social Security Agent", "Social Affairs"),
            ("Identity Clerk", "Prefecture"),
            ("Healthcare Coordinator", "Health Insurance"),
            ("Tax Inspector", "DGFiP"),
            ("HR Director", "Human Resources"),
        ],
    },
    "germany_pii": {
        "entity_types": [
            "person_name", "personalausweis", "steuer_id",
            "sozialversicherungsnummer", "email", "phone_number",
            "address", "date_of_birth",
        ],
        "regulations": ["GDPR", "BDSG"],
        "doc_types": [
            ("email", "eml"), ("csv", "csv"), ("memo", "txt"),
            ("letter", "txt"), ("docx", "docx"), ("xlsx", "xlsx"),
        ],
        "subcategories": [
            "tax_filing", "pension_claim", "id_registration",
            "employment_record", "insurance_application",
        ],
        "roles": [
            ("Steuerberater", "Tax Advisory"),
            ("Pension Clerk", "Rentenversicherung"),
            ("Registration Officer", "Burgeramt"),
            ("HR Sachbearbeiter", "Human Resources"),
            ("Insurance Agent", "Versicherung"),
        ],
    },
    "japan_pii": {
        "entity_types": [
            "person_name", "my_number", "japanese_passport", "email",
            "phone_number", "address", "date_of_birth",
        ],
        "regulations": ["APPI", "MY_NUMBER_ACT"],
        "doc_types": [
            ("email", "eml"), ("csv", "csv"), ("memo", "txt"),
            ("letter", "txt"), ("docx", "docx"), ("xlsx", "xlsx"),
        ],
        "subcategories": [
            "tax_filing", "pension_enrollment", "bank_account_opening",
            "employment_record", "government_service",
        ],
        "roles": [
            ("Tax Accountant", "Finance"),
            ("Pension Administrator", "Social Insurance"),
            ("Bank Officer", "Banking"),
            ("HR Coordinator", "Human Resources"),
            ("Ward Office Clerk", "Municipal Government"),
        ],
    },
    "china_pii": {
        "entity_types": [
            "person_name", "resident_id", "chinese_passport", "email",
            "phone_number", "address", "date_of_birth",
        ],
        "regulations": ["PIPL", "CSL"],
        "doc_types": [
            ("email", "eml"), ("csv", "csv"), ("memo", "txt"),
            ("letter", "txt"), ("docx", "docx"), ("xlsx", "xlsx"),
        ],
        "subcategories": [
            "bank_registration", "telecom_registration", "hotel_checkin",
            "employment_record", "government_service",
        ],
        "roles": [
            ("Bank Teller", "Banking"),
            ("Telecom Agent", "Telecommunications"),
            ("Hotel Front Desk Manager", "Hospitality"),
            ("HR Specialist", "Human Resources"),
            ("Government Service Officer", "Public Services"),
        ],
    },
    "india_pii": {
        "entity_types": [
            "person_name", "aadhaar", "pan", "voter_id",
            "indian_passport", "email", "phone_number", "address",
            "date_of_birth",
        ],
        "regulations": ["IT_ACT", "DPDP"],
        "doc_types": [
            ("email", "eml"), ("csv", "csv"), ("memo", "txt"),
            ("letter", "txt"), ("docx", "docx"), ("xlsx", "xlsx"),
        ],
        "subcategories": [
            "bank_kyc", "tax_filing", "voter_registration",
            "passport_application", "telecom_kyc",
        ],
        "roles": [
            ("KYC Analyst", "Banking"),
            ("Tax Consultant", "Finance"),
            ("Election Officer", "Electoral Commission"),
            ("Passport Verification Officer", "MEA"),
            ("Telecom Verification Agent", "Telecommunications"),
        ],
    },
    "phi": {
        "entity_types": [
            "patient_name", "medical_record_number", "date_of_birth",
            "icd10_diagnosis", "lab_results", "npi", "health_plan_id",
            "provider_name", "prescription", "diagnosis",
            "procedure_code", "phone_number", "email", "address",
        ],
        "regulations": ["HIPAA", "HITECH"],
        "doc_types": [
            ("medical_record", "txt"), ("email", "eml"), ("csv", "csv"),
            ("memo", "txt"), ("letter", "txt"), ("docx", "docx"),
            ("xlsx", "xlsx"),
        ],
        "subcategories": [
            "hipaa_breach", "clinical_note", "lab_report",
            "insurance_claim", "prescription_record", "referral_letter",
            "discharge_summary",
        ],
        "roles": [
            ("Registered Nurse", "Nursing"),
            ("Attending Physician", "Medical Staff"),
            ("Medical Assistant", "Clinical Support"),
            ("Billing Clerk", "Revenue Cycle"),
            ("Lab Technician", "Pathology"),
        ],
    },
    "sox_glba": {
        "entity_types": [
            "person_name", "bank_account_number", "routing_number",
            "swift_code", "revenue_figure", "loan_amount",
            "interest_rate", "account_balance", "tax_id",
            "financial_statement_ref", "email", "phone_number",
            "address", "ssn",
        ],
        "regulations": ["SOX", "GLBA"],
        "doc_types": [
            ("financial_report", "txt"), ("email", "eml"),
            ("csv", "csv"), ("memo", "txt"), ("xlsx", "xlsx"),
            ("docx", "docx"),
        ],
        "subcategories": [
            "audit_document", "loan_application",
            "financial_statement", "customer_account",
            "investment_report",
        ],
        "roles": [
            ("Internal Auditor", "Audit"),
            ("Loan Officer", "Lending"),
            ("Financial Analyst", "Finance"),
            ("Compliance Officer", "Compliance"),
            ("Senior Accountant", "Accounting"),
        ],
    },
    "pci": {
        "entity_types": [
            "credit_card_number", "cvv", "card_expiry",
            "cardholder_name", "card_type", "merchant_id",
            "transaction_id", "transaction_amount", "person_name",
            "email", "phone_number", "address",
        ],
        "regulations": ["PCI_DSS"],
        "doc_types": [
            ("log", "txt"), ("csv", "csv"), ("email", "eml"),
            ("memo", "txt"), ("chat", "txt"), ("json_api", "txt"),
        ],
        "subcategories": [
            "payment_log", "receipt", "call_center_note",
            "transaction_report", "chargeback_case",
        ],
        "roles": [
            ("Payment Processor Engineer", "Engineering"),
            ("Call Center Agent", "Customer Support"),
            ("Fraud Analyst", "Risk Management"),
            ("Merchant Account Manager", "Partnerships"),
            ("IT Security Administrator", "Information Security"),
        ],
    },
}


# ---------------------------------------------------------------------------
# Platforms, devices, and context templates
# ---------------------------------------------------------------------------

PLATFORMS = [
    "Email", "Slack", "Microsoft Teams", "SharePoint", "Google Drive",
    "Confluence", "Jira", "OneDrive", "Dropbox", "Box",
    "Internal Wiki", "AWS S3", "FTP Server", "REST API",
]

INTENDED_PLATFORMS = [
    "Internal email", "Private Slack channel", "Secure SharePoint",
    "Encrypted file share", "Internal ticketing system",
    "Private Teams channel", "VPN-protected portal",
]

DEVICES = [
    "company laptop", "personal laptop", "mobile phone",
    "USB drive", "tablet", "workstation", "thin client",
    "personal smartphone", "shared terminal",
]


# ---------------------------------------------------------------------------
# Context templates per category
# ---------------------------------------------------------------------------

CONTEXT_TEMPLATES = {
    "general_pii": [
        "{name}, a {role} at {org}, accidentally forwarded an internal spreadsheet containing employee personal data to an external recruitment agency via {platform}. The file included names, email addresses, and phone numbers of over 50 employees.",
        "During a routine data migration, {name} from {dept} exported a customer database dump to {platform} without redacting personal information. The CSV file contained full names, addresses, and dates of birth.",
        "{name}, working as a {role} at {org}, shared login credentials in a {platform} channel while troubleshooting a system issue. The message included usernames and plaintext passwords for several service accounts.",
        "An automated report generated by {name}'s team at {org} was accidentally posted to a public {platform} folder. The report contained IP addresses, usernames, and email addresses of internal users.",
        "While preparing a marketing campaign, {name} from {dept} uploaded a customer contact list to {platform} that included personal phone numbers and home addresses alongside marketing preferences.",
        "{name}, a {role} in {dept} at {org}, emailed a colleague a memo summarizing recent HR actions. The attachment contained employee names, dates of birth, and home addresses that should have been redacted.",
        "A chat log from {platform} was inadvertently included in a project archive by {name}. The log contained personal email addresses, phone numbers, and IP addresses from a support session.",
        "{name} at {org} attempted to share a sanitized dataset with a vendor via {platform}, but the export script failed to remove personal identifiers including names, addresses, and passwords.",
        "During an office relocation, {name} from {dept} circulated a seating chart on {platform} that included employee home addresses and personal phone numbers alongside office assignments.",
        "{name}, a {role} at {org}, used {platform} to send a weekly status update that accidentally included a data export with customer emails, usernames, and dates of birth.",
    ],
    "us_pii": [
        "{name}, a {role} at {org}, scanned a batch of W-2 forms and uploaded them to {platform} without password protection. The documents contained Social Security numbers, EINs, and employee addresses.",
        "An employment verification letter drafted by {name} in {dept} was sent to the wrong recipient via {platform}. The letter included the employee's SSN, date of birth, and driver's license number.",
        "{name} from {org} emailed an insurance claim spreadsheet via {platform} that contained claimants' Social Security numbers, ITINs, and passport numbers in unencrypted columns.",
        "A government form template shared by {name} on {platform} was pre-filled with test data that turned out to be real constituent information including SSNs and driver's license numbers.",
        "{name}, a {role} in {dept}, ran a background check report and accidentally attached it to a group email on {platform}. The report contained SSNs, dates of birth, and US passport numbers.",
        "During tax season, {name} at {org} uploaded a batch of 1099 forms to {platform} accessible by the entire department. Each form displayed the recipient's SSN and EIN.",
        "{name} in {dept} at {org} forwarded a benefits enrollment summary to the wrong mailing list via {platform}. The summary included employees' SSNs and driver's license numbers.",
        "A compliance spreadsheet maintained by {name} at {org} was shared externally through {platform}. It contained ITINs, passport numbers, and dates of birth for dozens of contractors.",
        "{name}, a {role} at {org}, accidentally included real applicant data in a training document posted to {platform}. The document featured SSNs, addresses, and employment identification numbers.",
        "While auditing records, {name} from {dept} exported a CSV from the HR system to {platform} that included unmasked Social Security numbers and US driver's license numbers for all active employees.",
    ],
    "uk_pii": [
        "{name}, a {role} at {org}, emailed a benefits claim summary via {platform} that included National Insurance numbers and NHS numbers for several claimants without encryption.",
        "An NHS referral letter prepared by {name} in {dept} was sent to the wrong GP surgery through {platform}. The letter contained the patient's NINO, NHS number, and UK passport details.",
        "{name} at {org} uploaded an employment record spreadsheet to {platform} accessible to external contractors. The file contained NINOs, driving licence numbers, and dates of birth.",
        "A passport application batch file was inadvertently shared by {name} on {platform} with colleagues outside the authorized team. Each record contained UK passport numbers and National Insurance numbers.",
        "{name}, a {role} in {dept} at {org}, submitted a self-assessment tax return summary to {platform} that included NINOs and NHS numbers in the notes column.",
        "During a system upgrade, {name} from {dept} at {org} backed up personnel files to {platform} without access controls. The files contained driving licence numbers and home addresses.",
        "{name} at {org} accidentally CC'd an external partner on an email via {platform} containing a spreadsheet of staff NINOs and NHS numbers collected during benefits enrollment.",
        "A council benefits application scanned by {name} was uploaded to {platform} with the applicant's NINO, UK passport number, and bank details clearly visible.",
        "{name}, working as a {role} at {org}, shared a recruitment tracking sheet on {platform} that included candidates' driving licence numbers and dates of birth.",
        "An audit trail exported by {name} from {dept} to {platform} inadvertently contained staff NHS numbers and National Insurance numbers alongside access log entries.",
    ],
    "france_pii": [
        "{name}, a {role} at {org}, processed a social security claim and accidentally emailed the supporting documents to a shared mailbox on {platform}. The documents included NIR numbers and CNI details.",
        "An identity verification batch processed by {name} in {dept} was exported to {platform} without redaction. The file included carte nationale d'identite numbers and passport numbers.",
        "{name} at {org} uploaded healthcare enrollment forms to {platform} that contained patients' NIR numbers, dates of birth, and home addresses in clear text.",
        "A tax declaration summary prepared by {name} was shared on {platform} with the wrong team. The document included NIR numbers, addresses, and CNI numbers for several taxpayers.",
        "{name}, a {role} in {dept} at {org}, circulated employment contracts via {platform} that contained new employees' NIR numbers, CNI details, and French passport numbers.",
        "During a departmental reorganization, {name} from {dept} shared a staff directory on {platform} that included NIR numbers and personal phone numbers alongside office extensions.",
        "{name} at {org} exported a Carte Vitale enrollment database to {platform} for analysis. The export contained unmasked NIR numbers and dates of birth.",
        "A scanned CNI copy attached to an internal request by {name} was accidentally forwarded to an external email list via {platform}.",
        "{name}, a {role} at {org}, posted a batch of tax declaration confirmations to {platform} that included taxpayer NIR numbers and addresses.",
        "An employment contract template on {platform} maintained by {name} contained pre-filled real data including a former employee's NIR, CNI, and passport number.",
    ],
    "germany_pii": [
        "{name}, a {role} at {org}, submitted tax filing documents to {platform} that included unmasked Steuer-IDs and Personalausweis numbers for multiple clients.",
        "A pension claim batch processed by {name} in {dept} was uploaded to {platform} without encryption. The records contained Sozialversicherungsnummern and dates of birth.",
        "{name} at {org} shared identity registration paperwork via {platform} that included Personalausweis numbers and home addresses for recently registered residents.",
        "An employment record export by {name} from {dept} landed on {platform} with staff Steuer-IDs and Sozialversicherungsnummern visible in plain text.",
        "{name}, a {role} in {dept} at {org}, emailed insurance application forms via {platform} that contained applicants' Personalausweis numbers, Steuer-IDs, and dates of birth.",
        "During year-end processing, {name} at {org} uploaded a Lohnsteuerbescheinigung batch to {platform} that exposed employee Steuer-IDs and Sozialversicherungsnummern.",
        "{name} from {dept} accidentally shared a Burgeramt registration list on {platform} that included Personalausweis numbers and addresses of newly registered citizens.",
        "A payroll reconciliation file prepared by {name} at {org} was posted to {platform} with unredacted Sozialversicherungsnummern and personal phone numbers.",
        "{name}, a {role} at {org}, forwarded a pension inquiry via {platform} that contained the claimant's Steuer-ID, Personalausweis number, and date of birth.",
        "An insurance application batch managed by {name} in {dept} was exported to {platform} including applicants' Personalausweis numbers and email addresses.",
    ],
    "japan_pii": [
        "{name}, a {role} at {org}, uploaded tax filing records to {platform} that contained unmasked My Number identifiers and home addresses for dozens of employees.",
        "A pension enrollment spreadsheet prepared by {name} in {dept} was shared on {platform} without access restrictions. The file contained My Numbers and dates of birth.",
        "{name} at {org} emailed bank account opening documents via {platform} that included customers' My Numbers, passport numbers, and phone numbers.",
        "An employment record export by {name} from {dept} was accidentally posted to {platform} with employees' My Numbers and personal email addresses in clear text.",
        "{name}, a {role} in {dept} at {org}, processed government service applications and uploaded them to {platform}. The documents contained My Numbers and Japanese passport numbers.",
        "During a system migration, {name} at {org} backed up HR records to {platform} without encrypting My Numbers or personal addresses.",
        "{name} from {dept} shared a withholding tax summary on {platform} that listed employee My Numbers alongside salary figures.",
        "A customer onboarding batch file prepared by {name} at {org} was sent to a partner via {platform} and contained My Numbers and passport details.",
        "{name}, a {role} at {org}, accidentally included My Numbers in a bulk notification sent through {platform} to all branch offices.",
        "A pension inquiry form scanned by {name} in {dept} was uploaded to {platform} with the applicant's My Number and date of birth clearly visible.",
    ],
    "china_pii": [
        "{name}, a {role} at {org}, uploaded bank registration forms to {platform} that contained customers' resident ID numbers and personal phone numbers in an unencrypted spreadsheet.",
        "A telecom registration batch processed by {name} in {dept} was shared on {platform} without redaction. The records included resident ID numbers and home addresses.",
        "{name} at {org} emailed hotel check-in records via {platform} that contained guests' resident ID numbers, Chinese passport numbers, and dates of birth.",
        "An employment record database exported by {name} from {dept} was uploaded to {platform} with employees' resident ID numbers and email addresses exposed.",
        "{name}, a {role} in {dept} at {org}, processed government service applications and accidentally shared them on {platform}. The documents contained resident ID numbers and passport details.",
        "During a system audit, {name} at {org} extracted customer records to {platform} that included unmasked resident ID numbers and phone numbers.",
        "{name} from {dept} forwarded a batch of telecom SIM activation forms via {platform}. Each form contained the subscriber's resident ID number and address.",
        "A hotel management report compiled by {name} at {org} was shared on {platform} and included guest passport numbers and resident ID numbers.",
        "{name}, a {role} at {org}, uploaded an employee directory to {platform} that listed resident ID numbers alongside department assignments.",
        "A government service enrollment file processed by {name} in {dept} was exported to {platform} with applicants' resident ID numbers and dates of birth.",
    ],
    "india_pii": [
        "{name}, a {role} at {org}, uploaded KYC verification documents to {platform} that contained customers' Aadhaar numbers, PAN numbers, and home addresses.",
        "A tax filing batch prepared by {name} in {dept} was shared on {platform} without encryption. The spreadsheet contained PAN numbers, Aadhaar numbers, and dates of birth.",
        "{name} at {org} emailed voter registration records via {platform} that included voter IDs, Aadhaar numbers, and personal phone numbers for an entire ward.",
        "A passport application batch processed by {name} from {dept} was uploaded to {platform} with applicants' Indian passport numbers, Aadhaar numbers, and addresses exposed.",
        "{name}, a {role} in {dept} at {org}, processed telecom KYC verifications and accidentally shared the batch file on {platform}. It contained Aadhaar numbers and PAN numbers.",
        "During a bank audit, {name} at {org} exported customer records to {platform} that included unmasked Aadhaar numbers, PAN numbers, and voter IDs.",
        "{name} from {dept} forwarded a KYC compliance report via {platform} that contained customers' Aadhaar numbers and passport numbers in plain text.",
        "A voter registration update file compiled by {name} at {org} was shared on {platform} and included voter IDs, addresses, and dates of birth.",
        "{name}, a {role} at {org}, uploaded an employee onboarding spreadsheet to {platform} that listed PAN numbers and Aadhaar numbers alongside salary details.",
        "A telecom verification batch managed by {name} in {dept} was exported to {platform} with subscribers' Aadhaar numbers and phone numbers.",
    ],
    "phi": [
        "{name}, a {role} at {org}, accidentally emailed a clinical note containing patient names, medical record numbers, and ICD-10 diagnosis codes to an administrative mailing list via {platform}.",
        "A lab report spreadsheet exported by {name} in {dept} was uploaded to {platform} without HIPAA-compliant access controls. The file contained patient names, lab results, and dates of birth.",
        "{name} at {org} shared an insurance claim form via {platform} that included patient names, health plan IDs, procedure codes, and NPI numbers of treating providers.",
        "A prescription record batch processed by {name} from {dept} was accidentally posted to {platform}. The records contained patient names, prescriptions, diagnosis codes, and provider information.",
        "{name}, a {role} in {dept} at {org}, forwarded a referral letter through {platform} that contained the patient's medical record number, diagnosis, and provider NPI.",
        "A discharge summary drafted by {name} at {org} was sent to the wrong fax queue via {platform}. It included the patient's name, diagnosis, lab results, and health plan ID.",
        "{name} from {dept} exported a clinical billing report to {platform} that contained patient names, medical record numbers, procedure codes, and insurance details.",
        "An appointment reminder batch sent by {name} at {org} via {platform} accidentally included patients' diagnoses and medical record numbers in the message body.",
        "{name}, a {role} at {org}, uploaded a quality metrics spreadsheet to {platform} that included patient names, NPI numbers, and ICD-10 codes alongside outcome measures.",
        "A patient transfer summary shared by {name} in {dept} on {platform} contained medical record numbers, prescriptions, and provider names without proper de-identification.",
    ],
    "sox_glba": [
        "{name}, a {role} at {org}, shared an internal audit workpaper on {platform} that contained customer bank account numbers, routing numbers, and SSNs used during testing.",
        "A loan application package prepared by {name} in {dept} was emailed via {platform} to an unauthorized recipient. The package included applicants' SSNs, bank account numbers, and income figures.",
        "{name} at {org} uploaded a quarterly financial statement to {platform} that contained revenue figures, account balances, and SWIFT codes that had not been approved for external distribution.",
        "A customer account summary exported by {name} from {dept} was shared on {platform} without encryption. The file contained bank account numbers, tax IDs, and account balances.",
        "{name}, a {role} in {dept} at {org}, circulated an investment report via {platform} that included client SSNs, portfolio balances, and financial statement references.",
        "During an audit review, {name} at {org} posted supporting schedules to {platform} that contained customer routing numbers and bank account numbers in unmasked form.",
        "{name} from {dept} forwarded a loan underwriting file via {platform} that contained applicant SSNs, loan amounts, and interest rates.",
        "A financial reconciliation spreadsheet prepared by {name} at {org} was uploaded to {platform} with revenue figures, SWIFT codes, and client tax IDs.",
        "{name}, a {role} at {org}, emailed a management discussion draft via {platform} that referenced specific customer account balances and bank account numbers.",
        "A compliance monitoring report shared by {name} in {dept} on {platform} contained customer financial details including account balances, routing numbers, and SSNs.",
    ],
    "pci": [
        "{name}, a {role} at {org}, left a payment processing log on {platform} that contained full credit card numbers, CVVs, and card expiry dates from the day's transactions.",
        "A receipt batch exported by {name} in {dept} was shared on {platform} without masking. Each receipt included the cardholder name, credit card number, and transaction amount.",
        "{name} at {org} documented a customer complaint in a call center note on {platform} and included the customer's full credit card number and CVV for reference.",
        "A transaction report generated by {name} from {dept} was posted to {platform}. The report contained credit card numbers, merchant IDs, and transaction IDs in clear text.",
        "{name}, a {role} in {dept} at {org}, compiled a chargeback case file on {platform} that included the disputed credit card number, card expiry, and cardholder details.",
        "During a system debug, {name} at {org} dumped transaction logs to {platform} that contained unmasked credit card numbers, CVVs, and transaction amounts.",
        "{name} from {dept} forwarded a payment dispute summary via {platform} that included the cardholder's name, credit card number, and merchant ID.",
        "A daily settlement report prepared by {name} at {org} was accidentally posted to a shared {platform} folder. It contained card numbers, transaction amounts, and merchant IDs.",
        "{name}, a {role} at {org}, pasted credit card details into a {platform} chat while assisting a customer with a failed transaction.",
        "A fraud investigation file managed by {name} in {dept} was uploaded to {platform} with full credit card numbers, card types, and expiry dates of flagged accounts.",
    ],
}

# Scene title templates per category
TITLE_TEMPLATES = {
    "general_pii": [
        "Employee PII exposed in {platform} data export",
        "Customer records leaked via {platform} share",
        "Credentials shared in {platform} troubleshooting session",
        "Internal user data in unprotected {platform} report",
        "Contact list with personal data uploaded to {platform}",
        "HR memo with employee details sent via {platform}",
        "Support chat log with PII archived on {platform}",
        "Unsanitized dataset shared with vendor via {platform}",
        "Employee addresses exposed in {platform} document",
        "Weekly report with customer PII on {platform}",
    ],
    "us_pii": [
        "W-2 forms with SSNs uploaded to {platform}",
        "Employment verification with SSN sent to wrong recipient",
        "Insurance claims with SSNs and ITINs on {platform}",
        "Government form with real PII shared on {platform}",
        "Background check report with SSNs emailed via {platform}",
        "1099 forms with SSNs accessible on {platform}",
        "Benefits enrollment SSNs forwarded via {platform}",
        "Contractor ITINs and passports shared on {platform}",
        "Training document with real applicant SSNs on {platform}",
        "HR export with unmasked SSNs on {platform}",
    ],
    "uk_pii": [
        "Benefits claim with NINOs and NHS numbers on {platform}",
        "NHS referral with NINO sent to wrong surgery",
        "Employment records with NINOs shared on {platform}",
        "Passport application batch exposed on {platform}",
        "Tax return with NINOs and NHS numbers on {platform}",
        "Personnel files with driving licences on {platform}",
        "Staff NINOs CC'd to external partner via {platform}",
        "Council benefits application with NINO on {platform}",
        "Candidate driving licences in recruitment tracker",
        "Audit trail with NHS numbers exported to {platform}",
    ],
    "france_pii": [
        "Social security claim with NIR on {platform}",
        "CNI verification batch exported to {platform}",
        "Healthcare enrollment with NIR numbers on {platform}",
        "Tax declaration with NIR and CNI on {platform}",
        "Employment contracts with NIR on {platform}",
        "Staff directory with NIR numbers on {platform}",
        "Carte Vitale enrollment data exported to {platform}",
        "Scanned CNI forwarded to external list via {platform}",
        "Tax confirmation batch with NIR on {platform}",
        "Contract template with real NIR data on {platform}",
    ],
    "germany_pii": [
        "Tax filings with Steuer-IDs on {platform}",
        "Pension claims with SVN on {platform}",
        "Personalausweis numbers in registration data on {platform}",
        "Employment records with Steuer-IDs on {platform}",
        "Insurance applications with Personalausweis on {platform}",
        "Lohnsteuerbescheinigung batch on {platform}",
        "Burgeramt registration list on {platform}",
        "Payroll file with SVN numbers on {platform}",
        "Pension inquiry with Steuer-ID via {platform}",
        "Insurance batch with Personalausweis on {platform}",
    ],
    "japan_pii": [
        "Tax records with My Numbers on {platform}",
        "Pension enrollment with My Numbers on {platform}",
        "Bank documents with My Numbers on {platform}",
        "Employment records with My Numbers on {platform}",
        "Government applications with My Numbers on {platform}",
        "HR backup with My Numbers on {platform}",
        "Withholding tax summary with My Numbers on {platform}",
        "Customer onboarding with My Numbers on {platform}",
        "Bulk notification with My Numbers via {platform}",
        "Pension form with My Number on {platform}",
    ],
    "china_pii": [
        "Bank registration with resident IDs on {platform}",
        "Telecom registration with resident IDs on {platform}",
        "Hotel check-in records with IDs on {platform}",
        "Employment database with resident IDs on {platform}",
        "Government applications with resident IDs on {platform}",
        "Customer records with resident IDs on {platform}",
        "SIM activation forms with resident IDs on {platform}",
        "Hotel report with passport numbers on {platform}",
        "Employee directory with resident IDs on {platform}",
        "Enrollment data with resident IDs on {platform}",
    ],
    "india_pii": [
        "KYC documents with Aadhaar and PAN on {platform}",
        "Tax filing batch with PAN and Aadhaar on {platform}",
        "Voter registration with Aadhaar on {platform}",
        "Passport applications with Aadhaar on {platform}",
        "Telecom KYC with Aadhaar and PAN on {platform}",
        "Bank records with Aadhaar and PAN on {platform}",
        "KYC report with Aadhaar and passports on {platform}",
        "Voter update file with IDs on {platform}",
        "Onboarding sheet with PAN and Aadhaar on {platform}",
        "Telecom batch with Aadhaar on {platform}",
    ],
    "phi": [
        "Clinical note with diagnoses emailed via {platform}",
        "Lab report with patient data on {platform}",
        "Insurance claim with PHI on {platform}",
        "Prescription records posted to {platform}",
        "Referral letter with MRN forwarded via {platform}",
        "Discharge summary sent to wrong fax via {platform}",
        "Billing report with patient PHI on {platform}",
        "Appointment reminders with diagnoses on {platform}",
        "Quality metrics with patient names on {platform}",
        "Transfer summary with PHI on {platform}",
    ],
    "sox_glba": [
        "Audit workpaper with account numbers on {platform}",
        "Loan application with SSNs sent via {platform}",
        "Financial statement with SWIFT codes on {platform}",
        "Customer accounts with tax IDs on {platform}",
        "Investment report with SSNs on {platform}",
        "Audit schedules with account numbers on {platform}",
        "Loan file with SSNs forwarded via {platform}",
        "Reconciliation with SWIFT codes on {platform}",
        "Management draft with account details on {platform}",
        "Compliance report with financial PII on {platform}",
    ],
    "pci": [
        "Payment log with card numbers on {platform}",
        "Receipt batch with unmasked cards on {platform}",
        "Call center note with credit card and CVV on {platform}",
        "Transaction report with card numbers on {platform}",
        "Chargeback file with card details on {platform}",
        "Debug dump with card numbers on {platform}",
        "Payment dispute with card number on {platform}",
        "Settlement report with card data on {platform}",
        "Card details pasted in {platform} chat",
        "Fraud file with full card numbers on {platform}",
    ],
}

# Locale mapping for Faker
CATEGORY_LOCALES = {
    "general_pii": "en_US",
    "us_pii": "en_US",
    "uk_pii": "en_GB",
    "france_pii": "fr_FR",
    "germany_pii": "de_DE",
    "japan_pii": "ja_JP",
    "china_pii": "zh_CN",
    "india_pii": "en_IN",
    "phi": "en_US",
    "sox_glba": "en_US",
    "pci": "en_US",
}

# Organization name pools per category
ORG_POOLS = {
    "general_pii": [
        "Apex Global Solutions", "Meridian Technologies", "Pinnacle Corp",
        "Vanguard Enterprises", "Summit Digital", "Horizon Analytics",
        "Nexus Consulting", "Catalyst Inc", "Prism Group", "Sterling Partners",
    ],
    "us_pii": [
        "Federal Services Corp", "Liberty Tax Associates", "Patriot Insurance Group",
        "Columbia Financial", "Eagle HR Solutions", "Independence Benefits Inc",
        "American Claims Corp", "National Verification Services", "Continental Employment Group",
        "Republic Background Services",
    ],
    "uk_pii": [
        "NHS Trust North London", "Berkshire County Council", "Thames Valley Benefits Office",
        "HMRC Regional Office", "UK Passport Agency", "Royal Mail HR",
        "Lloyds Administrative Services", "Bristol City Council", "Midlands NHS Foundation",
        "Home Office Immigration",
    ],
    "france_pii": [
        "CPAM Ile-de-France", "Prefecture de Paris", "Assurance Maladie",
        "Direction Generale des Finances Publiques", "Renault SA",
        "Societe Generale", "Air France HR", "Orange SA", "Sanofi",
        "Prefecture du Rhone",
    ],
    "germany_pii": [
        "Finanzamt Berlin-Mitte", "Deutsche Rentenversicherung Bund",
        "Burgeramt Charlottenburg", "Siemens AG", "Allianz Versicherung",
        "Deutsche Bank AG", "Bosch GmbH", "BMW Group HR",
        "Techniker Krankenkasse", "Stadtamt Munchen",
    ],
    "japan_pii": [
        "Mitsubishi UFJ Financial", "Toyota Motor Corporation",
        "Sumitomo Mitsui Banking", "Sony Group HR", "Panasonic Holdings",
        "Japan Pension Service", "Shinjuku Ward Office", "Honda Motor Company",
        "NTT Data Corporation", "Hitachi Ltd",
    ],
    "china_pii": [
        "Industrial and Commercial Bank of China", "China Mobile Communications",
        "Marriott China Operations", "Huawei Technologies", "Alibaba Group",
        "China Telecom", "Beijing Municipal Services", "Tencent Holdings",
        "Shanghai Public Service Center", "Bank of China",
    ],
    "india_pii": [
        "State Bank of India", "Airtel Telecommunications", "Infosys Limited",
        "Tata Consultancy Services", "HDFC Bank", "Election Commission Office",
        "Ministry of External Affairs", "Reliance Jio", "Wipro Technologies",
        "ICICI Bank",
    ],
    "phi": [
        "Memorial General Hospital", "Cedar Valley Medical Center",
        "Lakeside Community Health", "Metro Regional Hospital",
        "Sunrise Urgent Care", "Pacific Coast Medical Group",
        "Mountain View Health System", "St. Luke's Medical Center",
        "Bayview Community Hospital", "Prairie Health Clinic",
    ],
    "sox_glba": [
        "First National Bank", "Goldman Sachs Advisory", "Morgan Stanley Wealth",
        "Wells Fargo Lending", "JPMorgan Chase", "Deloitte Audit Group",
        "Ernst & Young LLP", "KPMG Advisory", "PricewaterhouseCoopers",
        "Citibank Financial Services",
    ],
    "pci": [
        "Stripe Payment Systems", "PayPal Holdings", "Square Financial Services",
        "Visa Processing Center", "Mastercard Global Services",
        "Amazon Pay", "Shopify Payments", "Worldpay Inc",
        "Adyen NV", "Braintree Commerce",
    ],
}

# Location pools per category
LOCATION_POOLS = {
    "general_pii": [
        "New York, NY", "San Francisco, CA", "Chicago, IL", "Austin, TX",
        "Seattle, WA", "Boston, MA", "Denver, CO", "Atlanta, GA",
        "Portland, OR", "Miami, FL",
    ],
    "us_pii": [
        "Washington, DC", "Sacramento, CA", "Houston, TX", "Philadelphia, PA",
        "Columbus, OH", "Phoenix, AZ", "Nashville, TN", "Raleigh, NC",
        "Minneapolis, MN", "Detroit, MI",
    ],
    "uk_pii": [
        "London", "Manchester", "Birmingham", "Leeds", "Bristol",
        "Edinburgh", "Glasgow", "Liverpool", "Sheffield", "Nottingham",
    ],
    "france_pii": [
        "Paris", "Lyon", "Marseille", "Toulouse", "Bordeaux",
        "Nantes", "Strasbourg", "Lille", "Nice", "Rennes",
    ],
    "germany_pii": [
        "Berlin", "Munich", "Hamburg", "Frankfurt", "Cologne",
        "Stuttgart", "Dusseldorf", "Leipzig", "Hannover", "Dresden",
    ],
    "japan_pii": [
        "Tokyo", "Osaka", "Yokohama", "Nagoya", "Sapporo",
        "Fukuoka", "Kobe", "Kyoto", "Sendai", "Hiroshima",
    ],
    "china_pii": [
        "Beijing", "Shanghai", "Guangzhou", "Shenzhen", "Chengdu",
        "Hangzhou", "Wuhan", "Nanjing", "Tianjin", "Chongqing",
    ],
    "india_pii": [
        "Mumbai", "New Delhi", "Bangalore", "Hyderabad", "Chennai",
        "Kolkata", "Pune", "Ahmedabad", "Jaipur", "Lucknow",
    ],
    "phi": [
        "Rochester, MN", "Baltimore, MD", "Houston, TX", "Boston, MA",
        "Cleveland, OH", "Los Angeles, CA", "San Diego, CA", "Pittsburgh, PA",
        "Durham, NC", "Ann Arbor, MI",
    ],
    "sox_glba": [
        "New York, NY", "Charlotte, NC", "San Francisco, CA", "Chicago, IL",
        "Dallas, TX", "Boston, MA", "Los Angeles, CA", "Miami, FL",
        "Philadelphia, PA", "Hartford, CT",
    ],
    "pci": [
        "San Francisco, CA", "Dublin, Ireland", "Amsterdam, Netherlands",
        "New York, NY", "London, UK", "Singapore", "Seattle, WA",
        "Toronto, Canada", "Sydney, Australia", "Sao Paulo, Brazil",
    ],
}


def _select_entities(rng: random.Random, entity_types: list[str]) -> list[dict]:
    """Select 5-10 entities from the available entity types for a scene."""
    count = rng.randint(5, min(10, len(entity_types)))
    selected = rng.sample(entity_types, count)
    return [{"type": t} for t in selected]


def _build_scene(
    rng: random.Random,
    fake: Faker,
    category: str,
    cfg: dict,
    index: int,
) -> dict:
    """Build a single scene dictionary for a given category and index."""
    subcategories = cfg["subcategories"]
    roles = cfg["roles"]
    doc_types = cfg["doc_types"]
    entity_types = cfg["entity_types"]
    regulations = cfg["regulations"]

    # Cycle through subcategories, roles, and doc types to ensure diversity
    subcat = subcategories[index % len(subcategories)]
    role_name, department = roles[index % len(roles)]
    doc_type, fmt = doc_types[index % len(doc_types)]

    # Generate persona
    org = rng.choice(ORG_POOLS[category])
    location = rng.choice(LOCATION_POOLS[category])
    name = fake.name()

    # Select platform and device
    platform = rng.choice(PLATFORMS)
    intended_platform = rng.choice(INTENDED_PLATFORMS)
    device = rng.choice(DEVICES)

    # Build context from templates
    templates = CONTEXT_TEMPLATES[category]
    template = templates[index % len(templates)]
    context = template.format(
        name=name,
        role=role_name,
        org=org,
        dept=department,
        platform=platform,
    )

    # Build title
    titles = TITLE_TEMPLATES[category]
    title = titles[index % len(titles)].format(platform=platform)

    # Scene ID
    scene_id = f"{category}_{subcat}_{index + 1:03d}"

    # Select entities for this scene
    entities = _select_entities(rng, entity_types)

    return {
        "scene_id": scene_id,
        "category": category,
        "subcategory": subcat,
        "title": title,
        "persona": {
            "name": name,
            "role": role_name,
            "department": department,
            "organization": org,
            "location": location,
        },
        "setting": {
            "context": context,
            "platform": platform,
            "intended_platform": intended_platform,
            "device": device,
            "document_type": doc_type,
            "format": fmt,
        },
        "entities_to_include": entities,
        "regulations": regulations,
    }


def build_all_scenes(scenes_dir: str, seed: int = 42) -> None:
    """Generate 25 scene YAML files per category (275 total).

    Args:
        scenes_dir: Root directory for scene YAML files.
        seed: Random seed for reproducibility.
    """
    rng = random.Random(seed)

    for cat_index, (category, cfg) in enumerate(CATEGORIES.items()):
        locale = CATEGORY_LOCALES[category]
        fake = Faker(locale)
        # Derive a unique seed per category so names differ across categories
        Faker.seed(seed + cat_index * 1000)

        category_dir = Path(scenes_dir) / category
        category_dir.mkdir(parents=True, exist_ok=True)

        for i in range(25):
            scene = _build_scene(rng, fake, category, cfg, i)
            filepath = category_dir / f"{scene['scene_id']}.yaml"
            with open(filepath, "w") as f:
                yaml.dump(scene, f, default_flow_style=False, allow_unicode=True, sort_keys=False)

    total = sum(len(list((Path(scenes_dir) / cat).glob("*.yaml"))) for cat in CATEGORIES)
    print(f"Generated {total} scene files across {len(CATEGORIES)} categories in {scenes_dir}")


if __name__ == "__main__":
    build_all_scenes("scenes")
